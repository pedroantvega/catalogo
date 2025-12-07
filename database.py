import pandas as pd
import os
from datetime import datetime
import shutil
import time
import numpy as np

class DatabaseManager:
    def __init__(self, excel_path="data/coleccion.xlsx"):
        self.excel_path = excel_path
        self.ensure_directory()
        self.df = self.cargar_excel()
        
    def ensure_directory(self):
        """Crear directorios si no existen"""
        os.makedirs(os.path.dirname(self.excel_path), exist_ok=True)
        
    def cargar_excel(self):
        """Cargar o crear archivo Excel con manejo de tipos de datos"""
        max_intentos = 3
        intento = 0
        
        while intento < max_intentos:
            try:
                if os.path.exists(self.excel_path):
                    # Cargar el archivo
                    df_dict = pd.read_excel(self.excel_path, sheet_name=None)
                    
                    # Procesar columnas específicas
                    if 'Sellos' in df_dict:
                        # Convertir año a string para búsqueda más flexible
                        if 'Año_Emisión' in df_dict['Sellos'].columns:
                            # Primero convertir a string manteniendo NaN
                            df_dict['Sellos']['Año_Emisión'] = df_dict['Sellos']['Año_Emisión'].astype(str)
                            # Reemplazar 'nan' con string vacío
                            df_dict['Sellos']['Año_Emisión'] = df_dict['Sellos']['Año_Emisión'].replace('nan', '')
                        
                        # Asegurar que el ID sea entero
                        if 'ID' in df_dict['Sellos'].columns:
                            df_dict['Sellos']['ID'] = df_dict['Sellos']['ID'].astype('Int64')
                        
                        # Asegurar que Época_Grupo sea string
                        if 'Época_Grupo' in df_dict['Sellos'].columns:
                            df_dict['Sellos']['Época_Grupo'] = df_dict['Sellos']['Época_Grupo'].astype(str).replace('nan', '')
                    
                    return df_dict
                else:
                    return self.crear_excel_vacio()
                    
            except PermissionError as e:
                intento += 1
                if intento == max_intentos:
                    print(f"Error crítico cargando Excel después de {max_intentos} intentos: {e}")
                    return self.crear_excel_vacio()
                print(f"Intento {intento}: Archivo bloqueado, reintentando...")
                time.sleep(1)
            except Exception as e:
                print(f"Error cargando Excel: {e}")
                return self.crear_excel_vacio()
                
        return self.crear_excel_vacio()
    
    def crear_excel_vacio(self):
        """Crear estructura inicial del Excel"""
        df_sellos = pd.DataFrame(columns=[
            'ID', 'Título', 'Número_sello', 'Año_Emisión', 'Descripción',
            'Ficha_técnica', 'Imagen', 'URL_producto', 'URL_colnet', 
            'Época_Grupo', 'Edifil', 'País', 'Fecha_ingreso', 'Ultima_actualizacion',
            
            # Campos de Colnet
            'colnet_nombre', 'colnet_serie', 'colnet_codigo_catalogo',
            'colnet_fecha_emision', 'colnet_fecha_caducidad', 'colnet_espesor',
            'colnet_altura', 'colnet_marca_agua', 'colnet_formato', 'colnet_emision',
            'colnet_perforacion', 'colnet_impresion', 'colnet_papel', 'colnet_goma',
            'colnet_ord_mi', 'colnet_ord_sn', 'colnet_ord_yt', 'colnet_ord_sg',
            'colnet_moneda', 'colnet_valor_facial', 'colnet_tiraje', 'colnet_parent_item',
            'colnet_variantes', 'colnet_overprint_variant', 'colnet_puntuacion',
            'colnet_precision', 'colnet_colores', 'colnet_disenador', 'colnet_impresor',
            'colnet_temas', 'colnet_descripcion_colnet', 'colnet_enlace', 'colnet_listado',
            'colnet_cantidad_colnet', 'colnet_estado_colnet', 'colnet_nota_publica',
            'colnet_nota_privada', 'colnet_edifil_colnet', 'colnet_fecha_importacion'
        ])


        df_sellos = pd.DataFrame(columns=[
            'ID', 'Título', 'Número_sello', 'Año_Emisión', 'Descripción',
            'Ficha_técnica', 'Imagen', 'URL_producto', 'URL_colnet', 
            'Época_Grupo', 'Edifil', 'País', 'Fecha_ingreso', 'Ultima_actualizacion',
            
            # Campos de Colnet
            'colnet_nombre', 'colnet_serie', 'colnet_codigo_catalogo',
            'colnet_fecha_emision', 'colnet_fecha_caducidad', 'colnet_espesor',
            'colnet_altura', 'colnet_marca_agua', 'colnet_formato', 'colnet_emision',
            'colnet_perforacion', 'colnet_impresion', 'colnet_papel', 'colnet_goma',
            'colnet_ord_mi', 'colnet_ord_sn', 'colnet_ord_yt', 'colnet_ord_sg',
            'colnet_moneda', 'colnet_valor_facial', 'colnet_tiraje', 'colnet_parent_item',
            'colnet_variantes', 'colnet_overprint_variant', 'colnet_puntuacion',
            'colnet_precision', 'colnet_colores', 'colnet_disenador', 'colnet_impresor',
            'colnet_temas', 'colnet_descripcion_colnet', 'colnet_enlace', 'colnet_listado',
            'colnet_cantidad_colnet', 'colnet_estado_colnet', 'colnet_nota_publica',
            'colnet_nota_privada', 'colnet_edifil_colnet', 'colnet_fecha_importacion',
            
            # NUEVOS CAMPOS: Valoración histórica
            'valor_facial_original',
            'unidad_monetaria_original',
            'valor_facial_euros',
            'tasa_conversion',
            'fecha_tasa_conversion',
            'valor_ajustado_inflacion',
            'notas_monetarias'
        ])


        df_coleccion = pd.DataFrame(columns=[
            'ID_Sello', 'ID_Ejemplar', 'Estado', 'Conservacion', 'Tipo', 'Ubicacion',
            'Precio_compra', 'Fecha_compra', 'Procedencia', 'Cantidad',
            'Valor_actual', 'Notas', 'Clasificador', 'Caja', 'Pagina',
            'Ultima_actualizacion', 'Fecha_registro',
            
            # Campos de imágenes
            'imagen_principal', 'ruta_imagen_principal', 'notas_imagenes',
            'calidad_imagen', 'imagenes_adicionales',
            
            # NUEVOS CAMPOS: Ubicación jerárquica
            # Nivel 1: Habitación/Cuarto
            'ubicacion_HB',
            # Nivel 2: Mueble/Estantería
            'ubicacion_MU',
            # Nivel 3: Cajón/Nicho
            'ubicacion_CJ',
            # Nivel 4: Caja/Contenedor
            'ubicacion_CA',
            # Nivel 5: Álbum/Carpeta
            'ubicacion_AL',
            # Nivel 6: Página/Posición
            'ubicacion_PG',
            # Nivel 7: Subposición
            'ubicacion_SP',
            
            # Campos adicionales
            'ubicacion_codigo',
            'ubicacion_ultimo_cambio',
            'ubicacion_notas',
            
            # Campos de valor facial histórico
            'valor_facial_original',
            'unidad_monetaria_original',
            'valor_facial_euros',
            'fecha_conversion',
            'tasa_conversion_usada'
        ])

        
        # Configurar tipos de datos
        df_sellos = df_sellos.astype({
            'ID': 'Int64',
            'Año_Emisión': 'str',  # Cambiado a string para búsqueda flexible
            'Número_sello': 'str',
            'Edifil': 'str',
            'Época_Grupo': 'str',  # Asegurar que es string
            'colnet_valor_facial': 'float',
            'colnet_tiraje': 'Int64',
            'colnet_puntuacion': 'float',
            'colnet_precision': 'float'
        })
        
        df_coleccion = pd.DataFrame(columns=[
            'ID_Sello', 'Estado', 'Conservacion', 'Tipo', 'Ubicacion',
            'Precio_compra', 'Fecha_compra', 'Procedencia', 'Cantidad',
            'Valor_actual', 'Notas', 'Clasificador', 'Caja', 'Pagina',
            'Ultima_actualizacion'
        ])
        
        df_coleccion = df_coleccion.astype({
            'ID_Sello': 'Int64',
            'Cantidad': 'Int64'
        })
        
        return {'Sellos': df_sellos, 'Coleccion': df_coleccion}
    
    def guardar_excel(self):
        """Guardar todos los DataFrames al Excel con backup"""
        try:
            # Crear backup si existe el archivo original
            if os.path.exists(self.excel_path):
                backup_path = self.excel_path.replace('.xlsx', f'_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx')
                shutil.copy2(self.excel_path, backup_path)
            
            # Asegurar que el directorio existe
            os.makedirs(os.path.dirname(self.excel_path), exist_ok=True)
            
            # Guardar con pandas ExcelWriter
            with pd.ExcelWriter(self.excel_path, engine='openpyxl') as writer:
                for sheet_name, df in self.df.items():
                    # Convertir columnas a tipos apropiados antes de guardar
                    if sheet_name == 'Sellos':
                        # Asegurar que el año sea string para búsqueda flexible
                        if 'Año_Emisión' in df.columns:
                            df['Año_Emisión'] = df['Año_Emisión'].astype(str).replace('nan', '')
                        
                        # Asegurar que Época_Grupo sea string
                        if 'Época_Grupo' in df.columns:
                            df['Época_Grupo'] = df['Época_Grupo'].astype(str).replace('nan', '')
                    
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            print(f"Excel guardado exitosamente: {self.excel_path}")
            return True
            
        except PermissionError as e:
            print(f"ERROR PERMISO: No se puede guardar {self.excel_path}")
            print(f"Asegúrate de que el archivo no esté abierto en Excel")
            return False
        except Exception as e:
            print(f"Error guardando Excel: {type(e).__name__}: {e}")
            return False
    
    def agregar_sello(self, datos_sello):
        """Agregar un nuevo sello al catálogo"""
        try:
            df_sellos = self.df['Sellos']
            
            # Generar ID único
            if len(df_sellos) > 0 and 'ID' in df_sellos.columns:
                nuevo_id = int(df_sellos['ID'].max()) + 1
            else:
                nuevo_id = 1
            
            # Convertir año a string
            if 'Año_Emisión' in datos_sello:
                datos_sello['Año_Emisión'] = str(datos_sello['Año_Emisión']).strip()
            
            # Asegurar que Época_Grupo sea string
            if 'Época_Grupo' in datos_sello:
                datos_sello['Época_Grupo'] = str(datos_sello['Época_Grupo']).strip()
            
            # Agregar metadatos
            datos_sello['ID'] = nuevo_id
            datos_sello['Fecha_ingreso'] = datetime.now().strftime("%Y-%m-%d")
            datos_sello['Ultima_actualizacion'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Agregar al DataFrame
            nuevo_df = pd.DataFrame([datos_sello])
            self.df['Sellos'] = pd.concat([df_sellos, nuevo_df], ignore_index=True)
            
            # Guardar
            if self.guardar_excel():
                return nuevo_id
            else:
                return None
                
        except Exception as e:
            print(f"Error agregando sello: {e}")
            return None
    
    def actualizar_sello(self, sello_id, datos_actualizados):
        """Actualizar datos de un sello existente"""
        try:
            df_sellos = self.df['Sellos']
            idx = df_sellos[df_sellos['ID'] == sello_id].index
            
            if len(idx) > 0:
                for key, value in datos_actualizados.items():
                    # Convertir año y época a string si es necesario
                    if key == 'Año_Emisión':
                        value = str(value).strip()
                    elif key == 'Época_Grupo':
                        value = str(value).strip()
                    
                    df_sellos.at[idx[0], key] = value
                
                df_sellos.at[idx[0], 'Ultima_actualizacion'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                if self.guardar_excel():
                    return True
                else:
                    return False
            return False
        except Exception as e:
            print(f"Error actualizando sello: {e}")
            return False
    
    def eliminar_sello(self, sello_id):
        """Eliminar un sello del catálogo"""
        try:
            df_sellos = self.df['Sellos']
            df_coleccion = self.df['Coleccion']
            
            # Eliminar de sellos
            self.df['Sellos'] = df_sellos[df_sellos['ID'] != sello_id]
            
            # Eliminar de colección
            self.df['Coleccion'] = df_coleccion[df_coleccion['ID_Sello'] != sello_id]
            
            return self.guardar_excel()
        except Exception as e:
            print(f"Error eliminando sello: {e}")
            return False
    
    def obtener_sello(self, sello_id):
        """Obtener datos de un sello por ID"""
        try:
            df_sellos = self.df['Sellos']
            sello = df_sellos[df_sellos['ID'] == sello_id]
            
            if len(sello) > 0:
                return sello.iloc[0].to_dict()
            return None
        except Exception as e:
            print(f"Error obteniendo sello: {e}")
            return None
    
    def obtener_todos_sellos(self):
        """Obtener todos los sellos"""
        try:
            return self.df['Sellos'].to_dict('records')
        except Exception as e:
            print(f"Error obteniendo sellos: {e}")
            return []
    
    def buscar_sellos(self, criterios):
        """Buscar sellos según criterios - CORREGIDA CON ESCAPE DE REGEX"""
        try:
            import re  # Agregar import al inicio del archivo
        
            df = self.df['Sellos'].copy()
        
            for key, value in criterios.items():
                if value and value != '':
                    if key in df.columns:
                        # ESCAPAR caracteres especiales de regex en el valor
                        valor_escapado = re.escape(str(value))
                    
                        df = df[df[key].astype(str).str.contains(
                            valor_escapado, case=False, na=False, regex=True
                        )]
        
            return df.to_dict('records')
        except Exception as e:
            print(f"Error buscando sellos: {e}")
            return []
    
    def buscar_avanzada(self, criterios):
        """Búsqueda avanzada con múltiples criterios - VERSIÓN CORREGIDA"""
        try:
            df = self.df['Sellos'].copy()
        
            # DEBUG: Imprimir información
            print(f"\n=== DEBUG BUSQUEDA AVANZADA ===")
            print(f"Criterios recibidos: {criterios}")
        
            # Mostrar épocas disponibles
            if 'Época_Grupo' in df.columns:
                epocas = df['Época_Grupo'].dropna().unique()
                print(f"Épocas en BD: {len(epocas)}")
                for i, epoca in enumerate(sorted(epocas)[:10]):  # Mostrar primeras 10
                    print(f"  {i+1}. {epoca}")
        
            # Aplicar cada criterio
            for campo, valor in criterios.items():
                if valor and str(valor).strip() != '':
                    if campo in df.columns:
                        # Preparar el campo
                        df[campo] = df[campo].astype(str).replace('nan', '')
                    
                        # Búsqueda literal (escapando caracteres especiales)
                        valor_busqueda = str(valor).strip()
                    
                        # Para campos con paréntesis, buscar de manera más flexible
                        if '(' in valor_busqueda and ')' in valor_busqueda:
                            # Buscar la parte antes del paréntesis
                            parte_principal = valor_busqueda.split('(')[0].strip()
                            print(f"Buscando '{parte_principal}' en campo '{campo}'")
                            df = df[df[campo].str.contains(parte_principal, case=False, na=False)]
                        else:
                            print(f"Buscando '{valor_busqueda}' en campo '{campo}'")
                            df = df[df[campo].str.contains(valor_busqueda, case=False, na=False)]
                    
                        print(f"  Registros después del filtro: {len(df)}")
        
            print(f"=== FIN DEBUG ===\n")
            return df.to_dict('records')
        except Exception as e:
            print(f"Error en búsqueda avanzada: {e}")
            return []

    
    def get_paises(self):
        """Obtener lista de países únicos"""
        try:
            df = self.df['Sellos']
            if 'País' in df.columns:
                # Convertir a string, reemplazar NaN y obtener únicos
                paises = df['País'].astype(str).replace('nan', '').unique().tolist()
                return sorted([p.strip() for p in paises if p.strip() != ''])
            return []
        except:
            return []
    
    def obtener_epocas(self):
        """Obtener lista de épocas/grupos únicos - CORREGIDO"""
        try:
            df = self.df['Sellos']
            if 'Época_Grupo' in df.columns:
                # Convertir a string, reemplazar NaN
                epocas = df['Época_Grupo'].astype(str).replace('nan', '').unique().tolist()
                return sorted([str(e).strip() for e in epocas if str(e).strip() != ''])
            return []
        except Exception as e:
            print(f"Error obteniendo épocas: {e}")
            return []
    
    def obtener_anios(self):
        """Obtener lista de años únicos para filtros"""
        try:
            df = self.df['Sellos']
            if 'Año_Emisión' in df.columns:
                # Convertir a string, reemplazar NaN
                anios = df['Año_Emisión'].astype(str).replace('nan', '').unique().tolist()
                # Ordenar numéricamente si es posible
                anios_numericos = []
                anios_no_numericos = []
                
                for anio in anios:
                    if anio.strip() and anio.strip().isdigit():
                        anios_numericos.append(int(anio.strip()))
                    elif anio.strip():
                        anios_no_numericos.append(anio.strip())
                
                anios_numericos.sort()
                anios_no_numericos.sort()
                
                return [str(a) for a in anios_numericos] + anios_no_numericos
            return []
        except:
            return []
    
    def obtener_rango_anios(self):
        """Obtener rango de años disponibles"""
        try:
            df = self.df['Sellos']
            if 'Año_Emisión' in df.columns:
                anios = df['Año_Emisión'].dropna().unique()
                # Filtrar solo valores numéricos
                anios_numericos = [int(a) for a in anios if str(a).strip().isdigit()]
                if len(anios_numericos) > 0:
                    return min(anios_numericos), max(anios_numericos)
            return (1800, datetime.now().year)
        except:
            return (1800, datetime.now().year)
    
    def importar_excel(self, archivo):
        """Importar datos desde otro Excel"""
        try:
            nuevo_df = pd.read_excel(archivo, sheet_name=None)
            
            for sheet in nuevo_df:
                if sheet in self.df:
                    # Fusionar DataFrames
                    self.df[sheet] = pd.concat([self.df[sheet], nuevo_df[sheet]], ignore_index=True)
                    # Eliminar duplicados basados en ID
                    self.df[sheet] = self.df[sheet].drop_duplicates(subset=['ID'], keep='last')
            
            if self.guardar_excel():
                return True
            else:
                return False
        except Exception as e:
            print(f"Error importando Excel: {e}")
            return False
    
    def exportar_excel(self, archivo):
        """Exportar datos a Excel"""
        try:
            with pd.ExcelWriter(archivo, engine='openpyxl') as writer:
                for sheet_name, df in self.df.items():
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
            return True
        except Exception as e:
            print(f"Error exportando Excel: {e}")
            return False

# Agregar al final de database.py

    def obtener_estructura_epocas(self):
        """Obtener estructura organizada por época -> año -> sellos"""
        try:
            df = self.df['Sellos']
            estructura = {}
            
            for _, sello in df.iterrows():
                epoca = str(sello.get('Época_Grupo', 'Sin Época')).strip()
                año = str(sello.get('Año_Emisión', 'Sin Año')).strip()
                
                if epoca not in estructura:
                    estructura[epoca] = {}
                
                if año not in estructura[epoca]:
                    estructura[epoca][año] = []
                
                estructura[epoca][año].append(sello.to_dict())
            
            # Ordenar épocas
            for epoca in estructura:
                # Ordenar años (intentar como números primero)
                años_ordenados = []
                otros_años = []
                
                for año in estructura[epoca]:
                    if año.isdigit():
                        años_ordenados.append((int(año), año))
                    else:
                        otros_años.append(año)
                
                años_ordenados.sort()
                años_final = [a[1] for a in años_ordenados] + sorted(otros_años)
                
                # Reconstruir diccionario ordenado
                estructura[epoca] = {año: estructura[epoca][año] for año in años_final}
            
            return estructura
            
        except Exception as e:
            print(f"Error obteniendo estructura de épocas: {e}")
            return {}
 
# Añadir esto al final de database.py en la clase DatabaseManager
# después de la definición de las tablas existentes

    def crear_tabla_imagenes_sellos(self):
        """Crear tabla para almacenar imágenes de sellos"""
        try:
            if 'ImagenesSellos' not in self.df:
                self.df['ImagenesSellos'] = pd.DataFrame(columns=[
                    'ID_Imagen',
                    'ID_Sello',
                    'Nombre_archivo',
                    'Ruta_imagen',
                    'Tipo_imagen',
                    'Descripcion_imagen',
                    'Orden',
                    'Fecha_agregada',
                    'Es_principal'
                ])
        except Exception as e:
            print(f"Error creando tabla de imágenes: {e}")

    def agregar_imagen_sello(self, id_sello, nombre_archivo, ruta_imagen, tipo_imagen='general', 
                             descripcion='', orden=0, es_principal=False):
        """Agregar una imagen a un sello"""
        try:
            if 'ImagenesSellos' not in self.df:
                self.crear_tabla_imagenes_sellos()
        
            # Obtener próximo ID
            if not self.df['ImagenesSellos'].empty and 'ID_Imagen' in self.df['ImagenesSellos'].columns:
                nuevo_id = self.df['ImagenesSellos']['ID_Imagen'].max() + 1 if not self.df['ImagenesSellos']['ID_Imagen'].isna().all() else 1
            else:
               nuevo_id = 1
        
            nueva_imagen = {
                'ID_Imagen': nuevo_id,
                'ID_Sello': id_sello,
                'Nombre_archivo': nombre_archivo,
                'Ruta_imagen': ruta_imagen,
                'Tipo_imagen': tipo_imagen,
                'Descripcion_imagen': descripcion,
                'Orden': orden,
                'Fecha_agregada': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'Es_principal': es_principal
            }
        
            # Si se marca como principal, desmarcar otras imágenes principales
            if es_principal:
                df_imagenes = self.df['ImagenesSellos']
                mask = (df_imagenes['ID_Sello'] == id_sello) & (df_imagenes['Es_principal'] == True)
                if not df_imagenes[mask].empty:
                    df_imagenes.loc[mask, 'Es_principal'] = False
        
            # Agregar nueva imagen
            self.df['ImagenesSellos'] = pd.concat([
                self.df['ImagenesSellos'], 
                pd.DataFrame([nueva_imagen])
            ], ignore_index=True)
        
            self.guardar_excel()
            return nuevo_id
        except Exception as e:
            print(f"Error agregando imagen: {e}")
            return None

    def obtener_imagenes_sello(self, id_sello):
        """Obtener todas las imágenes de un sello"""
        try:
            if 'ImagenesSellos' in self.df and not self.df['ImagenesSellos'].empty:
                imagenes = self.df['ImagenesSellos'][self.df['ImagenesSellos']['ID_Sello'] == id_sello]
                return imagenes.to_dict('records')
            return []
        except Exception as e:
            print(f"Error obteniendo imágenes: {e}")
            return []

    def eliminar_imagen_sello(self, id_imagen):
        """Eliminar una imagen"""
        try:
            if 'ImagenesSellos' in self.df:
                self.df['ImagenesSellos'] = self.df['ImagenesSellos'][self.df['ImagenesSellos']['ID_Imagen'] != id_imagen]
                self.guardar_excel()
                return True
            return False
        except Exception as e:
            print(f"Error eliminando imagen: {e}")
            return False

    def obtener_imagen_principal_sello(self, id_sello):
        """Obtener la imagen principal de un sello"""
        try:
            if 'ImagenesSellos' in self.df and not self.df['ImagenesSellos'].empty:
                imagenes = self.df['ImagenesSellos'][self.df['ImagenesSellos']['ID_Sello'] == id_sello]
                principales = imagenes[imagenes['Es_principal'] == True]
                if not principales.empty:
                    return principales.iloc[0].to_dict()
            return None
        except Exception as e:
            print(f"Error obteniendo imagen principal: {e}")
            return None

    def actualizar_imagen_sello(self, id_imagen, datos_actualizados):
        """Actualizar datos de una imagen"""
        try:
            if 'ImagenesSellos' in self.df:
                idx = self.df['ImagenesSellos'][self.df['ImagenesSellos']['ID_Imagen'] == id_imagen].index
                if len(idx) > 0:
                    for key, value in datos_actualizados.items():
                        self.df['ImagenesSellos'].at[idx[0], key] = value
                
                    # Si se marca como principal, desmarcar otras
                    if datos_actualizados.get('Es_principal') == True:
                        id_sello = self.df['ImagenesSellos'].at[idx[0], 'ID_Sello']
                        mask = (self.df['ImagenesSellos']['ID_Sello'] == id_sello) & \
                               (self.df['ImagenesSellos']['ID_Imagen'] != id_imagen) & \
                               (self.df['ImagenesSellos']['Es_principal'] == True)
                        if not self.df['ImagenesSellos'][mask].empty:
                            self.df['ImagenesSellos'].loc[mask, 'Es_principal'] = False
                
                    self.guardar_excel()
                    return True
            return False
        except Exception as e:
            print(f"Error actualizando imagen: {e}")
            return False

   
    def obtener_epocas_ordenadas(self):
        """Obtener lista de épocas ordenadas"""
        try:
            df = self.df['Sellos']
            if 'Época_Grupo' in df.columns:
                epocas = df['Época_Grupo'].dropna().unique().tolist()
                return sorted([str(e).strip() for e in epocas if str(e).strip()])
            return []
        except:
            return []
    
    def obtener_años_por_epoca(self, epoca):
        """Obtener años disponibles para una época específica"""
        try:
            df = self.df['Sellos']
            if 'Época_Grupo' in df.columns and 'Año_Emisión' in df.columns:
                # Filtrar por época
                mask = df['Época_Grupo'].astype(str).str.strip() == epoca
                años = df.loc[mask, 'Año_Emisión'].dropna().unique().tolist()
                
                # Ordenar años
                años_numericos = []
                años_no_numericos = []
                
                for año in años:
                    año_str = str(año).strip()
                    if año_str.isdigit():
                        años_numericos.append(int(año_str))
                    elif año_str:
                        años_no_numericos.append(año_str)
                
                años_numericos.sort()
                años_no_numericos.sort()
                
                return [str(a) for a in años_numericos] + años_no_numericos
            return []
        except:
            return []
    
    def obtener_sellos_por_epoca_año(self, epoca, año):
        """Obtener sellos para una época y año específicos"""
        try:
            df = self.df['Sellos']
            
            # Crear máscara de filtro
            mask = (df['Época_Grupo'].astype(str).str.strip() == epoca) & \
                   (df['Año_Emisión'].astype(str).str.strip() == año)
            
            sellos = df.loc[mask].to_dict('records')
            
            # Ordenar por número de sello si está disponible
            if sellos and 'Número_sello' in df.columns:
                def ordenar_por_numero(sello):
                    num = str(sello.get('Número_sello', '')).strip()
                    # Intentar extraer número
                    if num.isdigit():
                        return int(num)
                    # Buscar números en el texto
                    import re
                    numeros = re.findall(r'\d+', num)
                    if numeros:
                        return int(numeros[0])
                    return 999999  # Valor alto para los que no tienen número
                
                sellos.sort(key=ordenar_por_numero)
            
            return sellos
            
        except Exception as e:
            print(f"Error obteniendo sellos por época/año: {e}")
            return []

    def obtener_datos_coleccion(self, sello_id):
        """Obtener datos de colección para un sello específico (para compatibilidad)"""
        try:
            df = self.df['Coleccion']
            datos = df[df['ID_Sello'] == sello_id]
        
            if not datos.empty:
                return datos.iloc[0].to_dict()
            return None
        except Exception as e:
            print(f"Error obteniendo datos de colección: {e}")
            return None
