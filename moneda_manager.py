# [file name]: moneda_manager.py - VERSIÓN CORREGIDA
import pandas as pd
from datetime import datetime

class MonedaManager:
    def __init__(self, db_manager):
        self.db = db_manager

    def obtener_monedas_disponibles(self):
        """Obtener lista de monedas disponibles para conversión"""
        monedas = [
            "Reales",
            "Escudos", 
            "Pesetas",
            "Pesetas (Primera República)",
            "Pesetas (Alfonso XIII)",
            "Pesetas (Segunda República)",
            "Pesetas (Franco)",
            "Pesetas (Democracia)",
            "Euros",
            "Reales portugueses",
            "Escudos portugueses",
            "Libras",
            "Francos",
            "Táleros",
            "Marcos oro",
            "Reichsmarks",
            "Marcos alemanes",
            "Peniques/Libras",
            "Liras (pre-unificación)",
            "Liras",
            "Moneda local"
        ]
        return monedas
        
    def determinar_unidad_monetaria(self, pais, año):
        """Determinar la unidad monetaria basada en el país y el año de emisión"""
        if not año or pd.isna(año):
            return "Desconocida"
        
        try:
            año_int = int(año)
        except:
            return "Desconocida"
        
        # Para España - evolución histórica
        if pais == "España":
            # Reales (hasta 1850 aproximadamente)
            if año_int < 1850:
                return "Reales"
            # Escudos (1847-1868)
            elif 1847 <= año_int <= 1868:
                return "Escudos"
            # Pesetas (1868-2001)
            elif 1869 <= año_int <= 2001:
                # Detalles específicos de la peseta
                if 1869 <= año_int <= 1874:
                    return "Pesetas (Primera República)"
                elif 1875 <= año_int <= 1931:
                    return "Pesetas (Alfonso XIII)"
                elif 1931 <= año_int <= 1939:
                    return "Pesetas (Segunda República)"
                elif 1939 <= año_int <= 1975:
                    return "Pesetas (Franco)"
                elif 1976 <= año_int <= 2001:
                    return "Pesetas (Democracia)"
            # Euros (2002-actualidad)
            elif año_int >= 2002:
                return "Euros"
        
        # Portugal
        elif pais == "Portugal":
            if año_int < 1911:
                return "Reales portugueses"
            elif 1911 <= año_int <= 2001:
                return "Escudos portugueses"
            elif año_int >= 2002:
                return "Euros"
        
        # Francia
        elif pais == "Francia":
            if año_int < 1795:
                return "Libras"
            elif 1795 <= año_int <= 1999:
                return "Francos"
            elif año_int >= 2002:
                return "Euros"
        
        # Alemania
        elif pais == "Alemania":
            if año_int < 1873:
                return "Táleros"
            elif 1873 <= año_int <= 1923:
                return "Marcos oro"
            elif 1924 <= año_int <= 1948:
                return "Reichsmarks"
            elif 1948 <= año_int <= 2001:
                return "Marcos alemanes"
            elif año_int >= 2002:
                return "Euros"
        
        # Reino Unido
        elif pais in ["Reino Unido", "Inglaterra", "Gran Bretaña"]:
            return "Peniques/Libras"
        
        # Italia
        elif pais == "Italia":
            if año_int < 1861:
                return "Liras (pre-unificación)"
            elif 1861 <= año_int <= 2001:
                return "Liras"
            elif año_int >= 2002:
                return "Euros"
        
        # Para otros países, intentar determinar por zona monetaria
        elif año_int >= 2002:
            # Países de la zona euro
            paises_euro = ["Austria", "Bélgica", "Finlandia", "Francia", "Alemania", "Grecia", 
                          "Irlanda", "Italia", "Luxemburgo", "Países Bajos", "Portugal", "España",
                          "Eslovenia", "Chipre", "Malta", "Eslovaquia", "Estonia", "Letonia", 
                          "Lituania"]
            if pais in paises_euro:
                return "Euros"
        
        return "Moneda local"
    
    def convertir_valor_historico(self, valor, moneda_original, año, moneda_destino='EUR'):
        """Convertir valor histórico entre monedas"""
        # Por ahora solo soportamos conversión a euros
        if moneda_destino != 'EUR':
            # Podemos mostrar un mensaje en consola
            print(f"Advertencia: Solo se soporta conversión a Euros. Convirtiendo {moneda_original} a EUR...")
        
        # Usar el método existente de conversión a euros
        return self.convertir_a_euros(valor, moneda_original, año)
    
    def convertir_a_euros(self, valor, moneda_original, año):
        """Convertir valor histórico a euros usando tasas de conversión aproximadas"""
        if not valor or pd.isna(valor):
            return 0
        
        try:
            valor_num = float(valor)
        except:
            return 0
        
        try:
            año_int = int(año)
        except:
            año_int = 0
        
        # Tasas de conversión aproximadas para España
        if moneda_original == "Reales":
            # 1 real ≈ 0.025 euros (aproximadamente)
            return valor_num * 0.025
        
        elif moneda_original == "Escudos":
            # 1 escudo = 10 reales ≈ 0.25 euros
            return valor_num * 0.25
        
        elif "Pesetas" in moneda_original:
            # 1 peseta = 0.00601012 euros (tasa oficial)
            # Pero podemos ajustar por inflación histórica
            tasa_base = 0.00601012
            
            # Ajuste por inflación aproximada (simplificado)
            if año_int < 1900:
                # Pesetas antiguas - ajuste por inflación
                factor = 20.0  # Aproximado
            elif año_int < 1950:
                factor = 15.0
            elif año_int < 1975:
                factor = 8.0
            elif año_int < 1990:
                factor = 3.0
            elif año_int <= 2001:
                factor = 1.5
            else:
                factor = 1.0
            
            return valor_num * tasa_base * factor
        
        elif moneda_original == "Euros":
            return valor_num
        
        elif moneda_original == "Francos":
            # 1 franco francés ≈ 0.1524 euros
            return valor_num * 0.1524
        
        elif moneda_original == "Marcos alemanes":
            # 1 marco alemán ≈ 0.51129 euros
            return valor_num * 0.51129
        
        elif moneda_original == "Liras":
            # 1 lira italiana ≈ 0.000516 euros
            return valor_num * 0.000516
        
        elif moneda_original == "Escudos portugueses":
            # 1 escudo portugués ≈ 0.004988 euros
            return valor_num * 0.004988
        
        # Para otras monedas, devolver el valor sin conversión
        return valor_num
    
    def obtener_tasas_cambio_historicas(self):
        """Obtener tasas de cambio históricas importantes"""
        tasas = {
            "Peseta a Euro": 166.386,  # 1 euro = 166.386 pesetas
            "Marco alemán a Euro": 1.95583,
            "Franco francés a Euro": 6.55957,
            "Lira italiana a Euro": 1936.27,
            "Escudo portugués a Euro": 200.482,
            "Florín neerlandés a Euro": 2.20371,
            "Franco belga a Euro": 40.3399,
            "Peseta andorrana a Euro": 166.386,
            "Chelín austríaco a Euro": 13.7603,
            "Marco finlandés a Euro": 5.94573,
            "Dracma griego a Euro": 340.750,
            "Libra irlandesa a Euro": 0.787564,
            "Franco luxemburgués a Euro": 40.3399,
            "Lira maltesa a Euro": 0.4293,
            "Tólar esloveno a Euro": 239.64,
            "Corona eslovaca a Euro": 30.126,
            "Corona estonia a Euro": 15.6466,
            "Lats letón a Euro": 0.702804,
            "Litas lituana a Euro": 3.4528,
            "Libra chipriota a Euro": 0.585274,
        }
        return tasas
    
    def crear_informe_valoracion(self, sello_id):
        """Crear informe detallado de valoración para un sello"""
        sello = self.db.obtener_sello(sello_id)
        if not sello:
            return None
        
        pais = sello.get('País', '')
        año = sello.get('Año_Emisión', '')
        valor_colnet = sello.get('colnet_valor_facial', '')
        
        # Determinar unidad monetaria
        moneda = self.determinar_unidad_monetaria(pais, año)
        
        # Convertir a euros si es posible
        valor_euros = 0
        if valor_colnet and pd.notna(valor_colnet):
            try:
                valor_num = float(valor_colnet)
                valor_euros = self.convertir_a_euros(valor_num, moneda, año)
            except:
                valor_euros = 0
        
        # Obtener ejemplares de la colección
        try:
            from collection_manager import CollectionManager
            cm = CollectionManager(self.db)
            ejemplares = cm.obtener_ejemplares_sello(sello_id)
        except:
            ejemplares = []
        
        informe = {
            'sello': sello.get('Título', ''),
            'pais': pais,
            'año': año,
            'valor_facial_original': valor_colnet,
            'moneda_original': moneda,
            'valor_en_euros': valor_euros,
            'numero_ejemplares': len(ejemplares),
            'ejemplares': []
        }
        
        # Información de cada ejemplar
        for ejemplar in ejemplares:
            valor_actual = ejemplar.get('Valor_actual', 0)
            precio_compra = ejemplar.get('Precio_compra', 0)
            
            # Calcular rentabilidad si hay datos
            rentabilidad = 0
            try:
                if float(precio_compra) > 0:
                    rentabilidad = ((float(valor_actual) - float(precio_compra)) / float(precio_compra)) * 100
            except:
                pass
            
            informe['ejemplares'].append({
                'id': ejemplar.get('ID_Ejemplar', ''),
                'estado': ejemplar.get('Estado', ''),
                'valor_actual': valor_actual,
                'precio_compra': precio_compra,
                'rentabilidad': rentabilidad
            })
        
        return informe
    
    def generar_informe_monetario_completo(self):
        """Generar informe monetario completo de la colección"""
        try:
            # Obtener todos los sellos
            sellos = self.db.obtener_todos_sellos()
            
            informe = {
                'fecha': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'total_sellos': len(sellos),
                'valor_total_euros': 0,
                'monedas_utilizadas': {},
                'sellos_por_moneda': []
            }
            
            for sello in sellos:
                pais = sello.get('País', '')
                año = sello.get('Año_Emisión', '')
                valor_facial = sello.get('colnet_valor_facial', 0)
                
                # Determinar moneda
                moneda = self.determinar_unidad_monetaria(pais, año)
                
                # Convertir a euros
                valor_euros = self.convertir_a_euros(valor_facial, moneda, año)
                
                # Acumular estadísticas
                informe['valor_total_euros'] += valor_euros
                
                if moneda in informe['monedas_utilizadas']:
                    informe['monedas_utilizadas'][moneda] += 1
                else:
                    informe['monedas_utilizadas'][moneda] = 1
                
                informe['sellos_por_moneda'].append({
                    'id': sello.get('ID', ''),
                    'titulo': sello.get('Título', ''),
                    'pais': pais,
                    'año': año,
                    'moneda': moneda,
                    'valor_facial': valor_facial,
                    'valor_euros': valor_euros
                })
            
            return informe
            
        except Exception as e:
            print(f"Error generando informe monetario: {e}")
            return None