# collection_manager.py - VERSIÓN COMPLETA CON SOPORTE PARA IMÁGENES DE EJEMPLARES
import pandas as pd
from datetime import datetime
import os

class CollectionManager:
    def __init__(self, db_manager):
        self.db = db_manager
        self.ejemplar_id_counter = self._obtener_max_id_ejemplar() + 1
    
    def _obtener_max_id_ejemplar(self):
        """Obtener el máximo ID de ejemplar"""
        try:
            df = self.db.df['Coleccion']
            if not df.empty and 'ID_Ejemplar' in df.columns:
                max_id = df['ID_Ejemplar'].max()
                return int(max_id) if pd.notna(max_id) else 0
            return 0
        except Exception as e:
            print(f"Error obteniendo máximo ID de ejemplar: {e}")
            return 0
    
    def obtener_ejemplares_sello(self, sello_id):
        """Obtener todos los ejemplares de un sello"""
        try:
            df = self.db.df['Coleccion']
            # Filtrar por ID_Sello
            if 'ID_Sello' in df.columns:
                datos = df[df['ID_Sello'] == sello_id]
                
                if not datos.empty:
                    return datos.to_dict('records')
            return []
        except Exception as e:
            print(f"Error obteniendo ejemplares del sello: {e}")
            return []
    
    def obtener_ejemplar(self, ejemplar_id):
        """Obtener un ejemplar específico"""
        try:
            df = self.db.df['Coleccion']
            if 'ID_Ejemplar' in df.columns:
                datos = df[df['ID_Ejemplar'] == ejemplar_id]
                
                if not datos.empty:
                    return datos.iloc[0].to_dict()
            return None
        except Exception as e:
            print(f"Error obteniendo ejemplar: {e}")
            return None
    
    def agregar_ejemplar(self, sello_id, datos_ejemplar):
        """Agregar un nuevo ejemplar para un sello"""
        try:
            df = self.db.df['Coleccion']
            
            # Asignar ID único
            datos_ejemplar['ID_Ejemplar'] = self.ejemplar_id_counter
            self.ejemplar_id_counter += 1
            
            datos_ejemplar['ID_Sello'] = sello_id
            datos_ejemplar['Fecha_registro'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Campos de imágenes - asegurar que existan
            campos_imagenes = [
                'imagen_principal', 'ruta_imagen_principal', 'notas_imagenes',
                'calidad_imagen', 'imagenes_adicionales'
            ]
            
            for campo in campos_imagenes:
                if campo not in datos_ejemplar:
                    datos_ejemplar[campo] = ''
            
            # Agregar al DataFrame
            nuevo_df = pd.DataFrame([datos_ejemplar])
            self.db.df['Coleccion'] = pd.concat([df, nuevo_df], ignore_index=True)
            
            # Guardar
            return self.db.guardar_excel()
        except Exception as e:
            print(f"Error agregando ejemplar: {e}")
            return False
    
    def actualizar_ejemplar(self, ejemplar_id, datos_ejemplar):
        """Actualizar datos de un ejemplar"""
        try:
            df = self.db.df['Coleccion']
            
            if 'ID_Ejemplar' not in df.columns:
                print("Error: Columna 'ID_Ejemplar' no encontrada en la tabla Coleccion")
                return False
            
            idx = df[df['ID_Ejemplar'] == ejemplar_id].index
            
            if len(idx) > 0:
                datos_ejemplar['Ultima_actualizacion'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Campos de imágenes - asegurar que existan
                campos_imagenes = [
                    'imagen_principal', 'ruta_imagen_principal', 'notas_imagenes',
                    'calidad_imagen', 'imagenes_adicionales'
                ]
                
                for campo in campos_imagenes:
                    if campo not in datos_ejemplar:
                        datos_ejemplar[campo] = ''
                
                for key, value in datos_ejemplar.items():
                    df.at[idx[0], key] = value
                
                return self.db.guardar_excel()
            else:
                print(f"Error: Ejemplar con ID {ejemplar_id} no encontrado")
                return False
        except Exception as e:
            print(f"Error actualizando ejemplar: {e}")
            return False
    
    def eliminar_ejemplar(self, ejemplar_id):
        """Eliminar un ejemplar específico"""
        try:
            df = self.db.df['Coleccion']
            
            if 'ID_Ejemplar' in df.columns:
                # Antes de eliminar, borrar imágenes asociadas
                ejemplar = self.obtener_ejemplar(ejemplar_id)
                if ejemplar:
                    self.eliminar_imagenes_ejemplar(ejemplar)
                
                self.db.df['Coleccion'] = df[df['ID_Ejemplar'] != ejemplar_id]
                return self.db.guardar_excel()
            else:
                print("Error: Columna 'ID_Ejemplar' no encontrada")
                return False
        except Exception as e:
            print(f"Error eliminando ejemplar: {e}")
            return False
    
    def eliminar_imagenes_ejemplar(self, ejemplar):
        """Eliminar las imágenes asociadas a un ejemplar"""
        try:
            # Eliminar imagen principal si existe
            if 'imagen_principal' in ejemplar and ejemplar['imagen_principal']:
                ruta_principal = ejemplar.get('ruta_imagen_principal', '')
                if ruta_principal and os.path.exists(ruta_principal):
                    os.remove(ruta_principal)
                    print(f"Imagen principal eliminada: {ruta_principal}")
            
            # Eliminar imágenes adicionales si existen
            if 'imagenes_adicionales' in ejemplar and ejemplar['imagenes_adicionales']:
                # Obtener datos del sello para construir rutas
                sello_id = ejemplar.get('ID_Sello')
                if sello_id:
                    sello = self.db.obtener_sello(sello_id)
                    if sello:
                        pais = sello.get('País', '')
                        año = sello.get('Año_Emisión', '')
                        
                        # Procesar lista de imágenes adicionales
                        imagenes = ejemplar['imagenes_adicionales'].split(',')
                        for imagen_nombre in imagenes:
                            imagen_nombre = imagen_nombre.strip()
                            if imagen_nombre:
                                # Buscar y eliminar la imagen
                                ruta = self._buscar_ruta_imagen_ejemplar(imagen_nombre, pais, año)
                                if ruta and os.path.exists(ruta):
                                    os.remove(ruta)
                                    print(f"Imagen adicional eliminada: {ruta}")
        except Exception as e:
            print(f"Error eliminando imágenes del ejemplar: {e}")
    
    def _buscar_ruta_imagen_ejemplar(self, nombre_imagen, pais, año):
        """Buscar la ruta de una imagen de ejemplar"""
        if not nombre_imagen:
            return None
        
        # Limpiar nombres para rutas
        def limpiar_nombre(nombre):
            if not nombre or pd.isna(nombre):
                return "Sin_clasificar"
            caracteres_invalidos = '<>:"/\\|?*'
            nombre_str = str(nombre)
            for char in caracteres_invalidos:
                nombre_str = nombre_str.replace(char, '_')
            return nombre_str.strip()
        
        pais_limpio = limpiar_nombre(pais)
        año_limpio = str(año).strip() if año else "Sin_año"
        
        # Buscar en diferentes ubicaciones posibles
        ubicaciones = [
            os.path.join("imagenes", "ejemplares", pais_limpio, año_limpio, nombre_imagen),
            os.path.join("imagenes", "ejemplares", "Sin_clasificar", nombre_imagen),
            os.path.join("imagenes", "Por_clasificar", nombre_imagen),
            os.path.join("imagenes_sellos", nombre_imagen),
        ]
        
        for ubicacion in ubicaciones:
            if os.path.exists(ubicacion):
                return ubicacion
        
        return None

    def obtener_evolucion_valor(self, sello_id):
        """Obtener evolución del valor de un sello"""
        try:
            ejemplares = self.obtener_ejemplares_sello(sello_id)
            
            if not ejemplares:
                return None
            
            evolucion = {
                'valor_facial': 0,
                'precio_pagado_total': 0,
                'valor_actual_total': 0,
                'rentabilidad': 0,
                'ejemplares_por_estado': {},
                'valor_por_estado': {}
            }
            
            for ejemplar in ejemplares:
                estado = ejemplar.get('Estado', 'Sin estado')
                
                # Contar por estado
                if estado not in evolucion['ejemplares_por_estado']:
                    evolucion['ejemplares_por_estado'][estado] = 0
                evolucion['ejemplares_por_estado'][estado] += 1
                
                # Sumar valores
                try:
                    valor_facial = float(ejemplar.get('Valor_facial', 0) or 0)
                    precio_compra = float(ejemplar.get('Precio_compra', 0) or 0)
                    valor_actual = float(ejemplar.get('Valor_actual', 0) or 0)
                    
                    evolucion['valor_facial'] += valor_facial
                    evolucion['precio_pagado_total'] += precio_compra
                    evolucion['valor_actual_total'] += valor_actual
                    
                    # Acumular valor por estado
                    if estado not in evolucion['valor_por_estado']:
                        evolucion['valor_por_estado'][estado] = 0
                    evolucion['valor_por_estado'][estado] += valor_actual
                except:
                    pass
            
            # Calcular rentabilidad
            if evolucion['precio_pagado_total'] > 0:
                evolucion['rentabilidad'] = ((evolucion['valor_actual_total'] - evolucion['precio_pagado_total']) / 
                                            evolucion['precio_pagado_total'] * 100)
            
            return evolucion
        except Exception as e:
            print(f"Error obteniendo evolución del valor: {e}")
            return None

    
    def obtener_estadisticas_detalladas(self):
        """Obtener estadísticas detalladas de la colección"""
        try:
            df_sellos = self.db.df['Sellos']
            df_coleccion = self.db.df['Coleccion']
            
            # Estadísticas generales
            stats = {
                'total_sellos': len(df_sellos),
                'total_ejemplares': len(df_coleccion),
                'paises_unicos': df_sellos['País'].nunique() if 'País' in df_sellos.columns else 0,
                'epocas_unicas': df_sellos['Época_Grupo'].nunique() if 'Época_Grupo' in df_sellos.columns else 0,
                'años_cubiertos': df_sellos['Año_Emisión'].nunique() if 'Año_Emisión' in df_sellos.columns else 0,
                'valor_total': 0,
                'inversion_total': 0,
                'distribucion_estado': {},
                'distribucion_ubicacion': {},
                'valor_por_epoca': {},
                'sellos_con_imagenes': 0,
                'ejemplares_con_imagenes': 0
            }
            
            # Valoración por estado
            if not df_coleccion.empty:
                try:
                    # Calcular valor total
                    if 'Valor_actual' in df_coleccion.columns:
                        stats['valor_total'] = pd.to_numeric(df_coleccion['Valor_actual'], errors='coerce').fillna(0).sum()
                    
                    # Calcular inversión total
                    if 'Precio_compra' in df_coleccion.columns:
                        stats['inversion_total'] = pd.to_numeric(df_coleccion['Precio_compra'], errors='coerce').fillna(0).sum()
                    
                    # Distribución por estado
                    if 'Estado' in df_coleccion.columns:
                        stats['distribucion_estado'] = df_coleccion['Estado'].value_counts().to_dict()
                    
                    # Distribución por ubicación
                    if 'Clasificador' in df_coleccion.columns and 'Caja' in df_coleccion.columns:
                        stats['distribucion_ubicacion'] = df_coleccion.groupby(['Clasificador', 'Caja']).size().to_dict()
                    
                    # Valor por época
                    valor_por_epoca = {}
                    if 'ID_Sello' in df_coleccion.columns and 'Valor_actual' in df_coleccion.columns:
                        for _, ejemplar in df_coleccion.iterrows():
                            sello_id = ejemplar.get('ID_Sello')
                            if pd.notna(sello_id):
                                sello = df_sellos[df_sellos['ID'] == sello_id]
                                if not sello.empty:
                                    epoca = sello.iloc[0].get('Época_Grupo')
                                    if pd.notna(epoca):
                                        valor = pd.to_numeric(ejemplar.get('Valor_actual', 0), errors='coerce')
                                        if pd.notna(valor):
                                            epoca_str = str(epoca)
                                            if epoca_str not in valor_por_epoca:
                                                valor_por_epoca[epoca_str] = 0
                                            valor_por_epoca[epoca_str] += valor
                    
                    stats['valor_por_epoca'] = valor_por_epoca
                    
                    # Contar ejemplares con imágenes
                    if 'imagen_principal' in df_coleccion.columns:
                        stats['ejemplares_con_imagenes'] = df_coleccion['imagen_principal'].notna().sum()
                    
                except Exception as e:
                    print(f"Error calculando estadísticas detalladas: {e}")
            
            # Contar sellos con imágenes
            if not df_sellos.empty and 'Imagen' in df_sellos.columns:
                stats['sellos_con_imagenes'] = df_sellos['Imagen'].notna().sum()
            
            return stats
        except Exception as e:
            print(f"Error obteniendo estadísticas detalladas: {e}")
            return {}
    
    def obtener_resumen_sello(self, sello_id):
        """Obtener resumen de todos los ejemplares de un sello"""
        try:
            ejemplares = self.obtener_ejemplares_sello(sello_id)
            
            if not ejemplares:
                return None
            
            resumen = {
                'total_ejemplares': len(ejemplares),
                'estados': {},
                'valor_total': 0,
                'inversion_total': 0,
                'ejemplares_con_imagenes': 0
            }
            
            for ejemplar in ejemplares:
                estado = ejemplar.get('Estado', 'Sin estado')
                if estado not in resumen['estados']:
                    resumen['estados'][estado] = 0
                resumen['estados'][estado] += 1
                
                # Sumar valores
                try:
                    valor = float(ejemplar.get('Valor_actual', 0) or 0)
                    inversion = float(ejemplar.get('Precio_compra', 0) or 0)
                    resumen['valor_total'] += valor
                    resumen['inversion_total'] += inversion
                except:
                    pass
                
                # Contar ejemplares con imágenes
                if ejemplar.get('imagen_principal'):
                    resumen['ejemplares_con_imagenes'] += 1
            
            return resumen
            
        except Exception as e:
            print(f"Error obteniendo resumen del sello: {e}")
            return None
    
    # ============ MÉTODOS DE COMPATIBILIDAD ============
    
    def obtener_estadisticas(self):
        """Obtener estadísticas de la colección - ALIAS para compatibilidad"""
        return self.obtener_estadisticas_detalladas()
    
    def obtener_datos_coleccion(self, sello_id):
        """Obtener datos de colección para un sello - COMPATIBILIDAD"""
        # En la nueva versión, un sello puede tener múltiples ejemplares
        # Devuelve el primer ejemplar o None
        ejemplares = self.obtener_ejemplares_sello(sello_id)
        if ejemplares:
            return ejemplares[0]
        return None
    
    def guardar_datos_coleccion(self, sello_id, datos):
        """Guardar datos de colección - COMPATIBILIDAD"""
        # En la nueva versión, esto crea un nuevo ejemplar
        return self.agregar_ejemplar(sello_id, datos)
    
    def eliminar_datos_coleccion(self, sello_id):
        """Eliminar datos de colección - COMPATIBILIDAD"""
        try:
            df = self.db.df['Coleccion']
            if 'ID_Sello' in df.columns:
                self.db.df['Coleccion'] = df[df['ID_Sello'] != sello_id]
                return self.db.guardar_excel()
            return False
        except Exception as e:
            print(f"Error eliminando datos de colección: {e}")
            return False
    
    # ============ MÉTODOS PARA GESTIÓN DE IMÁGENES ============
    
    def obtener_imagenes_ejemplar(self, ejemplar_id):
        """Obtener información de las imágenes de un ejemplar"""
        ejemplar = self.obtener_ejemplar(ejemplar_id)
        if not ejemplar:
            return {}
        
        imagenes_info = {
            'principal': {
                'nombre': ejemplar.get('imagen_principal', ''),
                'ruta': ejemplar.get('ruta_imagen_principal', '')
            },
            'adicionales': [],
            'notas': ejemplar.get('notas_imagenes', ''),
            'calidad': ejemplar.get('calidad_imagen', '')
        }
        
        # Procesar imágenes adicionales
        if 'imagenes_adicionales' in ejemplar and ejemplar['imagenes_adicionales']:
            lista_imagenes = [img.strip() for img in ejemplar['imagenes_adicionales'].split(',') if img.strip()]
            imagenes_info['adicionales'] = lista_imagenes
        
        return imagenes_info
    
    def agregar_imagen_principal(self, ejemplar_id, nombre_imagen, ruta_imagen):
        """Agregar o actualizar imagen principal de un ejemplar"""
        try:
            datos = {
                'imagen_principal': nombre_imagen,
                'ruta_imagen_principal': ruta_imagen
            }
            return self.actualizar_ejemplar(ejemplar_id, datos)
        except Exception as e:
            print(f"Error agregando imagen principal: {e}")
            return False
    
    def agregar_imagen_adicional(self, ejemplar_id, nombre_imagen):
        """Agregar una imagen adicional a un ejemplar"""
        try:
            ejemplar = self.obtener_ejemplar(ejemplar_id)
            if not ejemplar:
                return False
            
            # Obtener lista actual de imágenes adicionales
            imagenes_actuales = ejemplar.get('imagenes_adicionales', '')
            if imagenes_actuales:
                lista_imagenes = [img.strip() for img in imagenes_actuales.split(',') if img.strip()]
            else:
                lista_imagenes = []
            
            # Agregar la nueva imagen
            lista_imagenes.append(nombre_imagen)
            
            # Actualizar el ejemplar
            datos = {
                'imagenes_adicionales': ','.join(lista_imagenes)
            }
            return self.actualizar_ejemplar(ejemplar_id, datos)
        except Exception as e:
            print(f"Error agregando imagen adicional: {e}")
            return False
    
    def eliminar_imagen_adicional(self, ejemplar_id, nombre_imagen):
        """Eliminar una imagen adicional de un ejemplar"""
        try:
            ejemplar = self.obtener_ejemplar(ejemplar_id)
            if not ejemplar:
                return False
            
            # Obtener lista actual de imágenes adicionales
            imagenes_actuales = ejemplar.get('imagenes_adicionales', '')
            if not imagenes_actuales:
                return True  # No hay imágenes para eliminar
            
            lista_imagenes = [img.strip() for img in imagenes_actuales.split(',') if img.strip()]
            
            # Eliminar la imagen especificada
            lista_imagenes = [img for img in lista_imagenes if img != nombre_imagen]
            
            # Actualizar el ejemplar
            datos = {
                'imagenes_adicionales': ','.join(lista_imagenes)
            }
            return self.actualizar_ejemplar(ejemplar_id, datos)
        except Exception as e:
            print(f"Error eliminando imagen adicional: {e}")
            return False
    
    def actualizar_notas_imagenes(self, ejemplar_id, notas):
        """Actualizar las notas sobre las imágenes de un ejemplar"""
        try:
            datos = {
                'notas_imagenes': notas
            }
            return self.actualizar_ejemplar(ejemplar_id, datos)
        except Exception as e:
            print(f"Error actualizando notas de imágenes: {e}")
            return False
    
    def actualizar_calidad_imagen(self, ejemplar_id, calidad):
        """Actualizar la calidad de imagen de un ejemplar"""
        try:
            datos = {
                'calidad_imagen': calidad
            }
            return self.actualizar_ejemplar(ejemplar_id, datos)
        except Exception as e:
            print(f"Error actualizando calidad de imagen: {e}")
            return False
    
    # ============ MÉTODOS DE BÚSQUEDA AVANZADA ============
    
    def buscar_ejemplares(self, criterios):
        """Buscar ejemplares según criterios"""
        try:
            df = self.db.df['Coleccion'].copy()
            
            for campo, valor in criterios.items():
                if valor and str(valor).strip() != '':
                    if campo in df.columns:
                        # Convertir a string para búsqueda
                        df[campo] = df[campo].astype(str).replace('nan', '')
                        
                        # Búsqueda parcial
                        valor_str = str(valor).strip()
                        df = df[df[campo].str.contains(valor_str, case=False, na=False)]
            
            return df.to_dict('records')
        except Exception as e:
            print(f"Error buscando ejemplares: {e}")
            return []
    
    def obtener_ejemplares_por_estado(self, estado):
        """Obtener todos los ejemplares con un estado específico"""
        try:
            df = self.db.df['Coleccion']
            if 'Estado' in df.columns:
                datos = df[df['Estado'] == estado]
                return datos.to_dict('records')
            return []
        except Exception as e:
            print(f"Error obteniendo ejemplares por estado: {e}")
            return []
    
    def obtener_ejemplares_por_ubicacion(self, clasificador, caja):
        """Obtener ejemplares por ubicación"""
        try:
            df = self.db.df['Coleccion']
            
            if 'Clasificador' in df.columns and 'Caja' in df.columns:
                if clasificador and caja:
                    datos = df[(df['Clasificador'] == clasificador) & (df['Caja'] == caja)]
                elif clasificador:
                    datos = df[df['Clasificador'] == clasificador]
                elif caja:
                    datos = df[df['Caja'] == caja]
                else:
                    return []
                
                return datos.to_dict('records')
            return []
        except Exception as e:
            print(f"Error obteniendo ejemplares por ubicación: {e}")
            return []
    
    # ============ MÉTODOS PARA ESTADÍSTICAS DE IMÁGENES ============
    
    def obtener_estadisticas_imagenes(self):
        """Obtener estadísticas de imágenes de la colección"""
        try:
            df = self.db.df['Coleccion']
            stats = {
                'total_ejemplares': len(df),
                'con_imagen_principal': 0,
                'con_imagenes_adicionales': 0,
                'total_imagenes': 0,
                'calidad_imagenes': {
                    'Excelente': 0,
                    'Buena': 0,
                    'Regular': 0,
                    'Mala': 0,
                    'Muy mala': 0,
                    'Sin especificar': 0
                }
            }
            
            if not df.empty:
                # Contar ejemplares con imagen principal
                if 'imagen_principal' in df.columns:
                    stats['con_imagen_principal'] = df['imagen_principal'].notna().sum()
                
                # Contar ejemplares con imágenes adicionales
                if 'imagenes_adicionales' in df.columns:
                    stats['con_imagenes_adicionales'] = df['imagenes_adicionales'].notna().sum()
                
                # Contar total de imágenes
                stats['total_imagenes'] = stats['con_imagen_principal'] + stats['con_imagenes_adicionales']
                
                # Distribución por calidad de imagen
                if 'calidad_imagen' in df.columns:
                    for calidad, count in df['calidad_imagen'].value_counts().items():
                        if calidad in stats['calidad_imagenes']:
                            stats['calidad_imagenes'][calidad] = count
                        else:
                            stats['calidad_imagenes']['Sin especificar'] += count
                
                # Contar ejemplares sin calidad especificada
                if 'calidad_imagen' in df.columns:
                    stats['calidad_imagenes']['Sin especificar'] += df['calidad_imagen'].isna().sum()
            
            return stats
        except Exception as e:
            print(f"Error obteniendo estadísticas de imágenes: {e}")
            return {}
    
    def obtener_ejemplares_sin_imagenes(self):
        """Obtener lista de ejemplares sin imágenes"""
        try:
            df = self.db.df['Coleccion']
            
            if 'imagen_principal' in df.columns:
                # Filtrar ejemplares sin imagen principal y sin imágenes adicionales
                sin_imagen_principal = df['imagen_principal'].isna()
                sin_imagenes_adicionales = df['imagenes_adicionales'].isna() if 'imagenes_adicionales' in df.columns else pd.Series([True] * len(df))
                
                ejemplares_sin_imagenes = df[sin_imagen_principal & sin_imagenes_adicionales]
                return ejemplares_sin_imagenes.to_dict('records')
            
            return []
        except Exception as e:
            print(f"Error obteniendo ejemplares sin imágenes: {e}")
            return []