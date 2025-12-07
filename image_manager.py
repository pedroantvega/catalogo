# image_manager.py - VERSIÓN COMPLETA CON SOPORTE PARA IMÁGENES DE EJEMPLARES
import os
import requests
from PIL import Image, ImageTk
import shutil
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import webbrowser
from pathlib import Path
import re

class ImageManager:
    def __init__(self, base_path="imagenes", imagenes_sellos_path="imagenes_sellos", db_manager=None):
        self.base_path = base_path
        self.imagenes_sellos_path = imagenes_sellos_path
        self.db_manager = db_manager
        
        # Crear estructura de carpetas
        self.crear_estructura_carpetas()
        
        # Cache de imágenes
        self.image_cache = {}
    
    def crear_estructura_carpetas(self):
        """Crear la estructura completa de carpetas"""
        # Carpeta base
        os.makedirs(self.base_path, exist_ok=True)
        
        # Estructura principal
        carpetas_estructura = [
            "Por_clasificar",
            "Sin_clasificar", 
            "Duplicadas",
            "Procesadas",
            "ejemplares"  # Nueva carpeta para imágenes de ejemplares
        ]
        
        for carpeta in carpetas_estructura:
            os.makedirs(os.path.join(self.base_path, carpeta), exist_ok=True)
    
    # ============ MÉTODOS PARA SELLOS ============
    
    def reorganizar_imagenes(self):
        """Reorganizar todas las imágenes según la estructura País/Año usando datos de la BD"""
        try:
            if not self.db_manager:
                messagebox.showerror("Error", "No hay conexión a la base de datos")
                return False
            
            sellos = self.db_manager.obtener_todos_sellos()
            if not sellos:
                messagebox.showinfo("Información", "No hay sellos en la base de datos")
                return False
            
            total_procesadas = 0
            total_movidas = 0
            total_no_encontradas = 0
            errores = 0
            
            # Crear carpeta para registro
            registro_path = os.path.join(self.base_path, "registro_reorganizacion.txt")
            with open(registro_path, 'w', encoding='utf-8') as registro:
                registro.write(f"REGISTRO DE REORGANIZACIÓN DE IMÁGENES\n")
                registro.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                registro.write("="*80 + "\n\n")
            
            for sello in sellos:
                try:
                    nombre_imagen = sello.get('Imagen', '')
                    if not nombre_imagen or pd.isna(nombre_imagen) or str(nombre_imagen).strip() == '':
                        continue
                    
                    pais = sello.get('País', '')
                    año = sello.get('Año_Emisión', '')
                    sello_id = sello.get('ID', '')
                    titulo = sello.get('Título', '')
                    
                    # Buscar la imagen en todas las ubicaciones posibles
                    ruta_imagen = self.buscar_imagen_por_nombre(str(nombre_imagen))
                    
                    if ruta_imagen and os.path.exists(ruta_imagen):
                        # Determinar nueva ubicación
                        if pais and año:
                            # Limpiar nombres
                            pais_limpio = self.limpiar_nombre(pais)
                            año_limpio = str(año).strip()
                            
                            # Crear estructura de carpetas
                            ruta_pais = os.path.join(self.base_path, pais_limpio)
                            ruta_año = os.path.join(ruta_pais, año_limpio)
                            os.makedirs(ruta_año, exist_ok=True)
                            
                            # Verificar si ya existe en la nueva ubicación
                            nueva_ruta = os.path.join(ruta_año, os.path.basename(ruta_imagen))
                            
                            if not os.path.exists(nueva_ruta):
                                shutil.move(ruta_imagen, nueva_ruta)
                                total_movidas += 1
                                
                                # Registrar en archivo
                                with open(registro_path, 'a', encoding='utf-8') as registro:
                                    registro.write(f"Sello ID {sello_id}: '{titulo}'\n")
                                    registro.write(f"  Imagen: {nombre_imagen}\n")
                                    registro.write(f"  De: {ruta_imagen}\n")
                                    registro.write(f"  A: {nueva_ruta}\n")
                                    registro.write(f"  País: {pais}, Año: {año}\n")
                                    registro.write("-"*80 + "\n")
                            else:
                                # La imagen ya está en la ubicación correcta
                                pass
                        else:
                            # Mover a "Sin_clasificar" si falta país o año
                            sin_clasificar = os.path.join(self.base_path, "Sin_clasificar")
                            os.makedirs(sin_clasificar, exist_ok=True)
                            
                            # Generar nombre único
                            nombre_base, extension = os.path.splitext(os.path.basename(ruta_imagen))
                            contador = 1
                            nuevo_nombre = f"{nombre_imagen}"
                            
                            while os.path.exists(os.path.join(sin_clasificar, nuevo_nombre)):
                                nuevo_nombre = f"{nombre_base}_{contador}{extension}"
                                contador += 1
                            
                            nueva_ruta = os.path.join(sin_clasificar, nuevo_nombre)
                            shutil.move(ruta_imagen, nueva_ruta)
                            
                            with open(registro_path, 'a', encoding='utf-8') as registro:
                                registro.write(f"Sello ID {sello_id}: '{titulo}' (FALTA DATOS)\n")
                                registro.write(f"  Imagen: {nombre_imagen}\n")
                                registro.write(f"  Movido a: {nueva_ruta}\n")
                                registro.write(f"  Razón: País='{pais}', Año='{año}'\n")
                                registro.write("-"*80 + "\n")
                        
                        total_procesadas += 1
                    else:
                        total_no_encontradas += 1
                        with open(registro_path, 'a', encoding='utf-8') as registro:
                            registro.write(f"Sello ID {sello_id}: '{titulo}' (NO ENCONTRADA)\n")
                            registro.write(f"  Imagen buscada: {nombre_imagen}\n")
                            registro.write("-"*80 + "\n")
                
                except Exception as e:
                    errores += 1
                    with open(registro_path, 'a', encoding='utf-8') as registro:
                        registro.write(f"ERROR en Sello ID {sello.get('ID', '')}: {str(e)}\n")
                        registro.write("-"*80 + "\n")
            
            # Resumen
            with open(registro_path, 'a', encoding='utf-8') as registro:
                registro.write(f"\nRESUMEN:\n")
                registro.write(f"Total sellos procesados: {len(sellos)}\n")
                registro.write(f"Imágenes procesadas: {total_procesadas}\n")
                registro.write(f"Imágenes movidas: {total_movidas}\n")
                registro.write(f"Imágenes no encontradas: {total_no_encontradas}\n")
                registro.write(f"Errores: {errores}\n")
            
            # Mostrar mensaje de éxito
            mensaje = f"""Reorganización completada:

Total sellos procesados: {len(sellos)}
Imágenes procesadas: {total_procesadas}
Imágenes movidas a estructura organizada: {total_movidas}
Imágenes no encontradas: {total_no_encontradas}
Errores: {errores}

Se ha creado un registro detallado en:
{registro_path}

Reinicie la aplicación para ver los cambios."""
            
            messagebox.showinfo("Reorganización completada", mensaje)
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Error durante la reorganización:\n{str(e)}")
            return False
    
    def procesar_imagenes_existentes(self):
        """Procesar imágenes existentes en la estructura antigua"""
        try:
            if not os.path.exists(self.imagenes_sellos_path):
                messagebox.showinfo("Información", f"No se encontró la carpeta '{self.imagenes_sellos_path}'")
                return False
            
            total_procesadas = 0
            total_errores = 0
            
            # Crear carpeta Por_clasificar
            por_clasificar = os.path.join(self.base_path, "Por_clasificar")
            os.makedirs(por_clasificar, exist_ok=True)
            
            # Recorrer todas las imágenes en la estructura antigua
            extensiones = ('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp')
            
            for root, dirs, files in os.walk(self.imagenes_sellos_path):
                for file in files:
                    if file.lower().endswith(extensiones):
                        ruta_original = os.path.join(root, file)
                        
                        try:
                            # Generar nombre único para evitar colisiones
                            nombre_base, extension = os.path.splitext(file)
                            contador = 1
                            nuevo_nombre = file
                            
                            while os.path.exists(os.path.join(por_clasificar, nuevo_nombre)):
                                nuevo_nombre = f"{nombre_base}_{contador}{extension}"
                                contador += 1
                            
                            destino = os.path.join(por_clasificar, nuevo_nombre)
                            
                            # Copiar imagen
                            shutil.copy2(ruta_original, destino)
                            total_procesadas += 1
                            
                            print(f"Procesada: {file} -> {destino}")
                            
                        except Exception as e:
                            print(f"Error copiando {file}: {e}")
                            total_errores += 1
            
            mensaje = f"""Procesamiento completado:

Imágenes encontradas en '{self.imagenes_sellos_path}': {total_procesadas + total_errores}
Imágenes copiadas a 'Por_clasificar': {total_procesadas}
Errores: {total_errores}

Las imágenes están listas para ser organizadas manualmente
o mediante la función 'Reorganizar imágenes'."""
            
            messagebox.showinfo("Procesamiento completado", mensaje)
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Error procesando imágenes existentes:\n{str(e)}")
            return False
    
    def organizar_ruta_sello(self, pais, año, nombre_archivo):
        """Crear estructura de carpetas para sellos y devolver ruta completa"""
        # Limpiar nombres
        pais_limpio = self.limpiar_nombre(pais)
        año_limpio = str(año).strip() if año else "Sin_año"
        
        # Si no hay país o año, usar carpetas especiales
        if not pais_limpio or pais_limpio == "Desconocido":
            pais_limpio = "Sin_clasificar"
        if not año_limpio or año_limpio == "nan" or año_limpio == "None":
            año_limpio = "Sin_año"
        
        # Crear estructura de carpetas
        ruta_pais = os.path.join(self.base_path, pais_limpio)
        ruta_año = os.path.join(ruta_pais, año_limpio)
        
        os.makedirs(ruta_año, exist_ok=True)
        
        # Generar nombre único si existe
        nombre_base, extension = os.path.splitext(nombre_archivo)
        contador = 1
        nombre_final = nombre_archivo
        
        while os.path.exists(os.path.join(ruta_año, nombre_final)):
            nombre_final = f"{nombre_base}_{contador}{extension}"
            contador += 1
        
        return os.path.join(ruta_año, nombre_final), nombre_final
    
    def buscar_imagen_por_nombre(self, nombre_imagen):
        """Buscar imagen por nombre en todas las carpetas"""
        if not nombre_imagen:
            return None
        
        # Buscar en la estructura organizada de sellos
        for root, dirs, files in os.walk(self.base_path):
            # Saltar la carpeta de ejemplares en esta búsqueda
            if "ejemplares" in root:
                continue
                
            for file in files:
                if file.lower() == nombre_imagen.lower():
                    return os.path.join(root, file)
        
        # Buscar en la estructura antigua
        if os.path.exists(self.imagenes_sellos_path):
            for root, dirs, files in os.walk(self.imagenes_sellos_path):
                for file in files:
                    if file.lower() == nombre_imagen.lower():
                        return os.path.join(root, file)
        
        return None
    
    def buscar_imagen_por_sello(self, sello_id):
        """Buscar imagen de un sello específico"""
        if not self.db_manager:
            return None
        
        sello = self.db_manager.obtener_sello(sello_id)
        if not sello:
            return None
        
        nombre_imagen = sello.get('Imagen', '')
        if not nombre_imagen or pd.isna(nombre_imagen):
            return None
        
        return self.buscar_imagen_por_nombre(str(nombre_imagen))
    
    def copiar_imagen_a_estructura_sello(self, ruta_origen, pais, año, nuevo_nombre=None):
        """Copiar una imagen de sello a la estructura organizada"""
        try:
            nombre_archivo = nuevo_nombre or os.path.basename(ruta_origen)
            ruta_destino, nombre_final = self.organizar_ruta_sello(pais, año, nombre_archivo)
            
            # Copiar archivo
            shutil.copy2(ruta_origen, ruta_destino)
            
            return nombre_final, ruta_destino
        except Exception as e:
            print(f"Error copiando imagen de sello: {e}")
            return None, None
    
    # ============ MÉTODOS PARA EJEMPLARES ============
    
    def organizar_ruta_ejemplar(self, pais, año, nombre_archivo, ejemplar_id=None):
        """Crear estructura de carpetas para ejemplares y devolver ruta completa"""
        # Limpiar nombres
        pais_limpio = self.limpiar_nombre(pais)
        año_limpio = str(año).strip() if año else "Sin_año"
        
        # Si no hay país o año, usar carpetas especiales
        if not pais_limpio or pais_limpio == "Desconocido":
            pais_limpio = "Sin_clasificar"
        if not año_limpio or año_limpio == "nan" or año_limpio == "None":
            año_limpio = "Sin_año"
        
        # Crear estructura de carpetas para ejemplares
        ruta_ejemplares = os.path.join(self.base_path, "ejemplares")
        ruta_pais = os.path.join(ruta_ejemplares, pais_limpio)
        ruta_año = os.path.join(ruta_pais, año_limpio)
        
        os.makedirs(ruta_año, exist_ok=True)
        
        # Generar nombre único si existe
        nombre_base, extension = os.path.splitext(nombre_archivo)
        contador = 1
        nombre_final = nombre_archivo
        
        while os.path.exists(os.path.join(ruta_año, nombre_final)):
            nombre_final = f"{nombre_base}_{contador}{extension}"
            contador += 1
        
        return os.path.join(ruta_año, nombre_final), nombre_final
    
    def copiar_imagen_a_estructura_ejemplar(self, ruta_origen, pais, año, ejemplar_id=None, nuevo_nombre=None):
        """Copiar una imagen de ejemplar a la estructura organizada"""
        try:
            nombre_archivo = nuevo_nombre or os.path.basename(ruta_origen)
            ruta_destino, nombre_final = self.organizar_ruta_ejemplar(pais, año, nombre_archivo, ejemplar_id)
            
            # Copiar archivo
            shutil.copy2(ruta_origen, ruta_destino)
            
            return nombre_final, ruta_destino
        except Exception as e:
            print(f"Error copiando imagen de ejemplar: {e}")
            return None, None
    
    def buscar_imagen_ejemplar(self, nombre_imagen, pais, año, ejemplar_id=None):
        """Buscar imagen de ejemplar por nombre"""
        if not nombre_imagen:
            return None
        
        # Construir rutas posibles
        pais_limpio = self.limpiar_nombre(pais)
        año_limpio = str(año).strip() if año else "Sin_año"
        
        if not pais_limpio or pais_limpio == "Desconocido":
            pais_limpio = "Sin_clasificar"
        if not año_limpio or año_limpio == "nan" or año_limpio == "None":
            año_limpio = "Sin_año"
        
        # Rutas a buscar
        rutas_posibles = [
            os.path.join(self.base_path, "ejemplares", pais_limpio, año_limpio, nombre_imagen),
            os.path.join(self.base_path, "ejemplares", "Sin_clasificar", nombre_imagen),
            os.path.join(self.base_path, "ejemplares", pais_limpio, "Sin_año", nombre_imagen),
            os.path.join(self.base_path, "Por_clasificar", nombre_imagen),
            os.path.join(self.base_path, "Sin_clasificar", nombre_imagen),
        ]
        
        # Buscar en rutas posibles
        for ruta in rutas_posibles:
            if os.path.exists(ruta):
                return ruta
        
        # Buscar recursivamente en la carpeta de ejemplares
        ruta_ejemplares = os.path.join(self.base_path, "ejemplares")
        if os.path.exists(ruta_ejemplares):
            for root, dirs, files in os.walk(ruta_ejemplares):
                for file in files:
                    if file.lower() == nombre_imagen.lower():
                        return os.path.join(root, file)
        
        return None
    
    def obtener_imagenes_ejemplar(self, ejemplar_id, sello_id=None):
        """Obtener todas las imágenes de un ejemplar"""
        try:
            if not self.db_manager and sello_id is None:
                return []
            
            if sello_id is None:
                # Intentar obtener sello_id del ejemplar
                pass
            
            # Buscar en la estructura de ejemplares
            imagenes = []
            ruta_ejemplares = os.path.join(self.base_path, "ejemplares")
            
            if os.path.exists(ruta_ejemplares):
                for root, dirs, files in os.walk(ruta_ejemplares):
                    for file in files:
                        # Buscar archivos que contengan el ID del ejemplar
                        if f"ejemplar_{ejemplar_id}" in file:
                            imagenes.append({
                                'nombre': file,
                                'ruta': os.path.join(root, file),
                                'tipo': self.determinar_tipo_imagen(file)
                            })
            
            return imagenes
            
        except Exception as e:
            print(f"Error obteniendo imágenes del ejemplar: {e}")
            return []
    
    def determinar_tipo_imagen(self, nombre_archivo):
        """Determinar el tipo de imagen basado en el nombre"""
        nombre = nombre_archivo.lower()
        
        if 'principal' in nombre:
            return 'principal'
        elif 'frente' in nombre:
            return 'frente'
        elif 'reverso' in nombre:
            return 'reverso'
        elif 'detalle' in nombre:
            return 'detalle'
        elif 'certificado' in nombre:
            return 'certificado'
        elif 'sobre' in nombre:
            return 'sobre'
        else:
            return 'adicional'
    
    def obtener_imagen_miniatura(self, ruta_imagen, size=(100, 100)):
        """Obtener una miniatura de una imagen"""
        try:
            if ruta_imagen in self.image_cache:
                return self.image_cache[ruta_imagen]
            
            if os.path.exists(ruta_imagen):
                # Cargar imagen
                imagen = Image.open(ruta_imagen)
                
                # Crear miniatura manteniendo aspect ratio
                imagen.thumbnail(size, Image.Resampling.LANCZOS)
                
                # Convertir para tkinter
                photo = ImageTk.PhotoImage(imagen)
                
                # Cachear
                self.image_cache[ruta_imagen] = photo
                return photo
            else:
                return None
        except Exception as e:
            print(f"Error creando miniatura: {e}")
            return None
    
    # ============ MÉTODOS GENERALES ============
    
    def limpiar_nombre(self, nombre):
        """Limpiar nombre para uso en sistema de archivos"""
        if pd.isna(nombre) or nombre is None:
            return "Desconocido"
        
        nombre_str = str(nombre)
        
        # Reemplazar caracteres inválidos
        caracteres_invalidos = '<>:"/\\|?*'
        for char in caracteres_invalidos:
            nombre_str = nombre_str.replace(char, '_')
        
        # Eliminar espacios al inicio y final
        nombre_str = nombre_str.strip()
        
        # Limitar longitud
        if len(nombre_str) > 100:
            nombre_str = nombre_str[:100]
        
        return nombre_str
    
    def cargar_desde_archivo(self, pais, año, es_ejemplar=False, ejemplar_id=None):
        """Cargar imagen desde archivo local"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.gif *.bmp *.tiff *.webp"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            try:
                # Verificar que sea una imagen válida
                with Image.open(archivo) as img:
                    img.verify()
                
                # Obtener nombre de archivo
                nombre_archivo = os.path.basename(archivo)
                
                if es_ejemplar:
                    # Organizar en estructura de ejemplares
                    ruta_destino, nombre_final = self.organizar_ruta_ejemplar(pais, año, nombre_archivo, ejemplar_id)
                else:
                    # Organizar en estructura de sellos
                    ruta_destino, nombre_final = self.organizar_ruta_sello(pais, año, nombre_archivo)
                
                # Copiar archivo
                shutil.copy2(archivo, ruta_destino)
                
                messagebox.showinfo("Éxito", f"Imagen guardada en:\n{ruta_destino}")
                return nombre_final
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen:\n{e}")
                return None
        
        return None
    
    def cargar_desde_url(self, url, pais, año, es_ejemplar=False, ejemplar_id=None):
        """Descargar imagen desde URL"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'http://' + url
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Determinar extensión
            content_type = response.headers.get('content-type', '')
            if 'jpeg' in content_type or 'jpg' in content_type:
                extension = '.jpg'
            elif 'png' in content_type:
                extension = '.png'
            elif 'gif' in content_type:
                extension = '.gif'
            elif 'webp' in content_type:
                extension = '.webp'
            else:
                # Intentar determinar por URL
                if url.lower().endswith(('.jpg', '.jpeg')):
                    extension = '.jpg'
                elif url.lower().endswith('.png'):
                    extension = '.png'
                elif url.lower().endswith('.gif'):
                    extension = '.gif'
                else:
                    extension = '.jpg'
            
            # Generar nombre único
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            if es_ejemplar and ejemplar_id:
                nombre_base = f"ejemplar_{ejemplar_id}_{timestamp}"
            else:
                nombre_base = f"sello_{timestamp}"
            
            nombre_archivo = f"{nombre_base}{extension}"
            
            if es_ejemplar:
                # Organizar en estructura de ejemplares
                ruta_destino, nombre_final = self.organizar_ruta_ejemplar(pais, año, nombre_archivo, ejemplar_id)
            else:
                # Organizar en estructura de sellos
                ruta_destino, nombre_final = self.organizar_ruta_sello(pais, año, nombre_archivo)
            
            # Guardar imagen
            with open(ruta_destino, 'wb') as f:
                f.write(response.content)
            
            # Verificar que la imagen sea válida
            with Image.open(ruta_destino) as img:
                img.verify()
            
            messagebox.showinfo("Éxito", f"Imagen descargada y guardada en:\n{ruta_destino}")
            return nombre_final
        except Exception as e:
            messagebox.showerror("Error", f"Error descargando imagen:\n{e}")
            return None
    
    def obtener_ruta_imagen(self, pais, año, nombre_imagen, es_ejemplar=False):
        """Obtener ruta completa de una imagen"""
        if not nombre_imagen or pd.isna(nombre_imagen) or str(nombre_imagen).strip() == '':
            return None
        
        if es_ejemplar:
            # Buscar imagen de ejemplar
            return self.buscar_imagen_ejemplar(str(nombre_imagen), pais, año)
        else:
            # Buscar imagen de sello
            pais_limpio = self.limpiar_nombre(pais)
            año_limpio = str(año).strip() if año else "Sin_año"
            
            # Buscar en la ruta específica
            if pais_limpio and año_limpio and pais_limpio != "Desconocido" and año_limpio != "Sin_año":
                ruta_exacta = os.path.join(self.base_path, pais_limpio, año_limpio, str(nombre_imagen))
                if os.path.exists(ruta_exacta):
                    return ruta_exacta
            
            # Buscar en toda la estructura
            return self.buscar_imagen_por_nombre(str(nombre_imagen))
    
    def obtener_estadisticas_imagenes(self):
        """Obtener estadísticas de las imágenes organizadas"""
        try:
            total_imagenes_sellos = 0
            total_imagenes_ejemplares = 0
            imagenes_por_pais = {}
            imagenes_por_año = {}
            
            # Contar imágenes en estructura organizada de sellos
            for root, dirs, files in os.walk(self.base_path):
                # Ignorar carpetas especiales en el conteo por país
                carpeta_actual = os.path.basename(root)
                
                if carpeta_actual in ["Por_clasificar", "Sin_clasificar", "Duplicadas", "Procesadas", "ejemplares"]:
                    continue
                
                for file in files:
                    if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp')):
                        total_imagenes_sellos += 1
                        
                        # Obtener país y año de la ruta
                        rel_path = os.path.relpath(root, self.base_path)
                        partes = rel_path.split(os.sep)
                        
                        if len(partes) >= 2:
                            pais = partes[0]
                            año = partes[1] if len(partes) > 1 else "Sin_año"
                            
                            # Contar por país
                            if pais not in imagenes_por_pais:
                                imagenes_por_pais[pais] = 0
                            imagenes_por_pais[pais] += 1
            
            # Contar imágenes de ejemplares
            ruta_ejemplares = os.path.join(self.base_path, "ejemplares")
            if os.path.exists(ruta_ejemplares):
                for root, dirs, files in os.walk(ruta_ejemplares):
                    for file in files:
                        if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp')):
                            total_imagenes_ejemplares += 1
            
            total_imagenes = total_imagenes_sellos + total_imagenes_ejemplares
            
            return {
                'total_imagenes': total_imagenes,
                'total_imagenes_sellos': total_imagenes_sellos,
                'total_imagenes_ejemplares': total_imagenes_ejemplares,
                'imagenes_por_pais': imagenes_por_pais,
                'paises_con_imagenes': len(imagenes_por_pais),
                'estructura_ejemplares': os.path.exists(ruta_ejemplares)
            }
        except Exception as e:
            print(f"Error obteniendo estadísticas de imágenes: {e}")
            return {}
    
    def abrir_url(self, url):
        """Abrir URL en el navegador"""
        if url and url.strip():
            try:
                webbrowser.open(url.strip())
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir la URL:\n{e}")
    
    # ============ MÉTODOS PARA PROCESAMIENTO DE IMÁGENES ============
    
    def procesar_todas_imagenes(self):
        """Procesar todas las imágenes (sellos y ejemplares)"""
        try:
            # Procesar imágenes de sellos
            resultado_sellos = self.procesar_imagenes_existentes()
            
            # Procesar imágenes de ejemplares si existe la carpeta
            resultado_ejemplares = self.procesar_imagenes_ejemplares()
            
            mensaje = "Procesamiento completado:\n\n"
            
            if resultado_sellos:
                mensaje += "✓ Imágenes de sellos procesadas\n"
            else:
                mensaje += "✗ No se procesaron imágenes de sellos\n"
            
            if resultado_ejemplares:
                mensaje += "✓ Imágenes de ejemplares procesadas\n"
            else:
                mensaje += "✗ No se procesaron imágenes de ejemplares\n"
            
            messagebox.showinfo("Procesamiento completado", mensaje)
            return resultado_sellos or resultado_ejemplares
            
        except Exception as e:
            messagebox.showerror("Error", f"Error en procesamiento general:\n{e}")
            return False
    
    def procesar_imagenes_ejemplares(self):
        """Procesar imágenes existentes en la carpeta de ejemplares"""
        try:
            # Esta función busca imágenes de ejemplares en cualquier lugar
            # y las mueve a la estructura organizada
            
            # Primero, buscar imágenes que puedan ser de ejemplares
            extensiones = ('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp')
            imagenes_procesadas = 0
            
            # Buscar en la carpeta base
            for root, dirs, files in os.walk(self.base_path):
                # Evitar procesar la carpeta de ejemplares organizada
                if "ejemplares" in root and root != os.path.join(self.base_path, "ejemplares"):
                    continue
                    
                for file in files:
                    if file.lower().endswith(extensiones):
                        # Verificar si parece ser una imagen de ejemplar
                        if self.es_imagen_ejemplar(file):
                            ruta_original = os.path.join(root, file)
                            
                            # Mover a carpeta de ejemplares sin clasificar
                            destino = os.path.join(self.base_path, "ejemplares", "Sin_clasificar", file)
                            os.makedirs(os.path.dirname(destino), exist_ok=True)
                            
                            # Generar nombre único si existe
                            if os.path.exists(destino):
                                nombre_base, extension = os.path.splitext(file)
                                contador = 1
                                nuevo_nombre = f"{nombre_base}_{contador}{extension}"
                                destino = os.path.join(self.base_path, "ejemplares", "Sin_clasificar", nuevo_nombre)
                            
                            shutil.move(ruta_original, destino)
                            imagenes_procesadas += 1
            
            if imagenes_procesadas > 0:
                messagebox.showinfo("Procesamiento de ejemplares", 
                                  f"Se procesaron {imagenes_procesadas} imágenes de ejemplares.")
                return True
            else:
                return False
                
        except Exception as e:
            print(f"Error procesando imágenes de ejemplares: {e}")
            return False
    
    def es_imagen_ejemplar(self, nombre_archivo):
        """Determinar si un archivo parece ser una imagen de ejemplar"""
        nombre = nombre_archivo.lower()
        
        # Patrones que indican que es una imagen de ejemplar
        patrones = [
            r'ejemplar',
            r'frente',
            r'reverso', 
            r'detalle',
            r'certificado',
            r'sobre',
            r'bloque',
            r'hoja'
        ]
        
        for patron in patrones:
            if re.search(patron, nombre):
                return True
        
        return False
    
    # ============ MÉTODOS PARA VENTANA DE ZOOM ============
    
    def crear_ventana_zoom(self, parent, ruta_imagen, titulo):
        """Crear una ventana de zoom para una imagen"""
        try:
            # Verificar que el archivo existe
            if not os.path.exists(ruta_imagen):
                messagebox.showerror("Error", f"La imagen no existe:\n{ruta_imagen}")
                return None
            
            # Importar ZoomWindow dinámicamente
            try:
                from zoom_window import ZoomWindow
                return ZoomWindow(parent, ruta_imagen, titulo)
            except ImportError:
                # Si no está disponible, mostrar la imagen en una ventana simple
                return self.crear_ventana_zoom_simple(parent, ruta_imagen, titulo)
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear la ventana de zoom:\n{e}")
            return None
    
    def crear_ventana_zoom_simple(self, parent, ruta_imagen, titulo):
        """Crear una ventana de zoom simple si el módulo no está disponible"""
        try:
            ventana = tk.Toplevel(parent)
            ventana.title(f"Zoom: {titulo}")
            ventana.geometry("800x600")
            
            # Cargar imagen
            imagen = Image.open(ruta_imagen)
            
            # Ajustar tamaño para ventana
            img_width, img_height = imagen.size
            max_width = 780
            max_height = 550
            
            ratio = min(max_width / img_width, max_height / img_height)
            new_width = int(img_width * ratio)
            new_height = int(img_height * ratio)
            
            imagen_redim = imagen.resize((new_width, new_height), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(imagen_redim)
            
            # Mostrar imagen
            label = tk.Label(ventana, image=photo)
            label.image = photo  # Mantener referencia
            label.pack(padx=10, pady=10)
            
            # Botón para cerrar
            ttk.Button(ventana, text="Cerrar", command=ventana.destroy).pack(pady=10)
            
            return ventana
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo mostrar la imagen:\n{e}")
            return None