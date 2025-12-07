# [file name]: colnet_importer.py
import pandas as pd
import os
from datetime import datetime

class ColnetImporter:
    def __init__(self, colnet_excel_path):
        self.colnet_excel_path = colnet_excel_path
        self.colnet_data = None
        self.cargar_datos()
    
    def cargar_datos(self):
        """Cargar datos del Excel de Colnet"""
        try:
            if os.path.exists(self.colnet_excel_path):
                self.colnet_data = pd.read_excel(self.colnet_excel_path)
                print(f"Datos de Colnet cargados: {len(self.colnet_data)} registros")
                return True
            else:
                print(f"Archivo de Colnet no encontrado: {self.colnet_excel_path}")
                return False
        except Exception as e:
            print(f"Error cargando datos de Colnet: {e}")
            return False
    
    def buscar_por_edifil(self, edifil):
        """Buscar datos por número Edifil"""
        if self.colnet_data is None or edifil is None:
            return None
        
        # Convertir edifil a string para búsqueda
        edifil_str = str(edifil).strip()
        
        # Buscar coincidencia exacta en la columna Edifil
        if 'Edifil' in self.colnet_data.columns:
            resultado = self.colnet_data[self.colnet_data['Edifil'].astype(str).str.strip() == edifil_str]
        elif 'Edi' in self.colnet_data.columns:
            resultado = self.colnet_data[self.colnet_data['Edi'].astype(str).str.strip() == edifil_str]
        elif 'Edifil:' in self.colnet_data.columns:
            resultado = self.colnet_data[self.colnet_data['Edifil:'].astype(str).str.strip() == edifil_str]
        else:
            # Buscar en cualquier columna que contenga 'Edifil' en el nombre
            edifil_columnas = [col for col in self.colnet_data.columns if 'edifil' in col.lower()]
            if edifil_columnas:
                columna = edifil_columnas[0]
                resultado = self.colnet_data[self.colnet_data[columna].astype(str).str.strip() == edifil_str]
            else:
                return None
        
        if not resultado.empty:
            return resultado.iloc[0].to_dict()
        return None
    
    def buscar_por_titulo_pais_año(self, titulo, pais, año):
        """Buscar datos por título, país y año (para cuando no hay Edifil)"""
        if self.colnet_data is None:
            return None
        
        # Filtrar por país si está disponible
        resultado = self.colnet_data.copy()
        
        if 'País' in resultado.columns and pais:
            pais_str = str(pais).strip().lower()
            resultado = resultado[resultado['País'].astype(str).str.strip().str.lower() == pais_str]
        
        # Filtrar por título si está disponible
        if 'Nombre' in resultado.columns and titulo:
            titulo_str = str(titulo).strip().lower()
            # Búsqueda parcial en el título
            resultado = resultado[resultado['Nombre'].astype(str).str.strip().str.lower().str.contains(titulo_str)]
        
        # Filtrar por año si está disponible
        if 'Fecha emisión' in resultado.columns and año:
            año_str = str(año).strip()
            # Buscar el año en la fecha de emisión
            resultado = resultado[resultado['Fecha emisión'].astype(str).str.contains(año_str)]
        
        if not resultado.empty:
            # Devolver el primer resultado
            return resultado.iloc[0].to_dict()
        return None
    
    def obtener_todos_campos(self):
        """Obtener lista de todos los campos disponibles en el Excel de Colnet"""
        if self.colnet_data is not None:
            return list(self.colnet_data.columns)
        return []
    
    def mapear_datos_colnet(self, datos_colnet):
        """Mapear datos de Colnet a la estructura de nuestra base de datos"""
        if datos_colnet is None:
            return {}
        
        mapeo = {
            'colnet_nombre': datos_colnet.get('Nombre', ''),
            'colnet_serie': datos_colnet.get('Serie', ''),
            'colnet_codigo_catalogo': datos_colnet.get('Código de catálogo', ''),
            'colnet_fecha_emision': datos_colnet.get('Fecha emisión', ''),
            'colnet_fecha_caducidad': datos_colnet.get('Fecha de caducidad', ''),
            'colnet_espesor': datos_colnet.get('Espesor', ''),
            'colnet_altura': datos_colnet.get('altura', datos_colnet.get('Altura', '')),
            'colnet_marca_agua': datos_colnet.get('Marca de agua', ''),
            'colnet_formato': datos_colnet.get('Formato', ''),
            'colnet_emision': datos_colnet.get('Emisión', ''),
            'colnet_perforacion': datos_colnet.get('Perforación', ''),
            'colnet_impresion': datos_colnet.get('Impresión', ''),
            'colnet_papel': datos_colnet.get('Papel', ''),
            'colnet_goma': datos_colnet.get('Goma', ''),
            'colnet_ord_mi': datos_colnet.get('Ord Mi', ''),
            'colnet_ord_sn': datos_colnet.get('Ord Sn', ''),
            'colnet_ord_yt': datos_colnet.get('Ord Yt', ''),
            'colnet_ord_sg': datos_colnet.get('Ord Sg', ''),
            'colnet_moneda': datos_colnet.get('Moneda', ''),
            'colnet_valor_facial': datos_colnet.get('FaceValue', ''),
            'colnet_tiraje': datos_colnet.get('Tiraje', ''),
            'colnet_parent_item': datos_colnet.get('Parent Item', ''),
            'colnet_variantes': datos_colnet.get('Variantes', ''),
            'colnet_overprint_variant': datos_colnet.get('Overprint Variant', ''),
            'colnet_puntuacion': datos_colnet.get('Puntuación', ''),
            'colnet_precision': datos_colnet.get('Precisión', ''),
            'colnet_colores': datos_colnet.get('Colores', ''),
            'colnet_disenador': datos_colnet.get('ZstStampDesigner', ''),
            'colnet_impresor': datos_colnet.get('ZstStampPrinter', ''),
            'colnet_temas': datos_colnet.get('Temas', ''),
            'colnet_descripcion_colnet': datos_colnet.get('Descripción', ''),
            'colnet_enlace': datos_colnet.get('Enlace', ''),
            'colnet_listado': datos_colnet.get('Listado', ''),
            'colnet_cantidad_colnet': datos_colnet.get('Cantidad', ''),
            'colnet_estado_colnet': datos_colnet.get('Estado', ''),
            'colnet_nota_publica': datos_colnet.get('Public Note', ''),
            'colnet_nota_privada': datos_colnet.get('Private Note', ''),
            'colnet_edifil_colnet': datos_colnet.get('Edifil', '')
        }
        
        # Limpiar valores NaN
        for key, value in mapeo.items():
            if pd.isna(value):
                mapeo[key] = ''
        
        return mapeo
    
    def actualizar_sello_con_colnet(self, db_manager, sello_id, datos_colnet_mapeados):
        """Actualizar un sello con datos de Colnet"""
        try:
            # Agregar fecha de importación
            datos_colnet_mapeados['colnet_fecha_importacion'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Actualizar en la base de datos
            return db_manager.actualizar_sello(sello_id, datos_colnet_mapeados)
        except Exception as e:
            print(f"Error actualizando sello con datos de Colnet: {e}")
            return False
    
    def importar_todos_por_edifil(self, db_manager):
        """Importar datos de Colnet para todos los sellos que tengan número Edifil"""
        try:
            sellos = db_manager.obtener_todos_sellos()
            importados = 0
            errores = 0
            
            for sello in sellos:
                edifil = sello.get('Edifil')
                if edifil and str(edifil).strip():
                    datos_colnet = self.buscar_por_edifil(edifil)
                    if datos_colnet:
                        datos_mapeados = self.mapear_datos_colnet(datos_colnet)
                        if self.actualizar_sello_con_colnet(db_manager, sello['ID'], datos_mapeados):
                            importados += 1
                        else:
                            errores += 1
            
            return importados, errores
        except Exception as e:
            print(f"Error en importación masiva: {e}")
            return 0, 0