# imagenes_sello_manager.py - VERSIÓN CORREGIDA Y COMPLETA
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from PIL import Image, ImageTk, ImageDraw
import shutil
from datetime import datetime
from zoom_window import ZoomWindow

class ImagenesSelloManager:
    def __init__(self, db_manager, image_manager):
        self.db = db_manager
        self.image_manager = image_manager
        self.imagenes_cache = {}
        
    def obtener_imagenes_sello(self, id_sello):
        """Obtener todas las imágenes de un sello"""
        return self.db.obtener_imagenes_sello(id_sello)
    
    def agregar_imagen(self, id_sello, ruta_imagen, tipo_imagen='general', descripcion='', es_principal=False):
        """Agregar una imagen a un sello"""
        try:
            # Obtener información del sello
            sello = self.db.obtener_sello(id_sello)
            if not sello:
                messagebox.showwarning("Advertencia", "No se encontró el sello.")
                return None
            
            pais = sello.get('País', '')
            año = sello.get('Año_Emisión', '')
            
            # Copiar imagen a la estructura organizada
            nombre_archivo = os.path.basename(ruta_imagen)
            ruta_destino, nombre_final = self.image_manager.organizar_ruta_sello(pais, año, nombre_archivo)
            
            if not os.path.exists(ruta_imagen):
                messagebox.showerror("Error", f"La imagen no existe: {ruta_imagen}")
                return None
            
            # Crear directorio si no existe
            os.makedirs(os.path.dirname(ruta_destino), exist_ok=True)
            
            # Copiar archivo
            shutil.copy2(ruta_imagen, ruta_destino)
            
            # Agregar a la base de datos
            id_imagen = self.db.agregar_imagen_sello(
                id_sello, 
                nombre_final, 
                ruta_destino,
                tipo_imagen,
                descripcion,
                len(self.obtener_imagenes_sello(id_sello)),  # Orden
                es_principal
            )
            
            if id_imagen:
                messagebox.showinfo("Éxito", f"Imagen agregada correctamente (ID: {id_imagen})")
                return id_imagen
            else:
                messagebox.showerror("Error", "No se pudo agregar la imagen a la base de datos")
                return None
            
        except Exception as e:
            messagebox.showerror("Error", f"Error agregando imagen: {e}")
            return None
    
    def agregar_imagen_desde_archivo(self, id_sello):
        """Agregar imagen desde archivo local"""
        if not id_sello:
            messagebox.showerror("Error", "No hay un sello seleccionado")
            return None
            
        archivo = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.gif *.bmp *.tiff *.webp"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            # Pedir tipo y descripción
            tipo = simpledialog.askstring("Tipo de imagen", 
                "Tipo de imagen (frontal, reverso, detalle, etc.):", 
                initialvalue="frontal")
            
            descripcion = simpledialog.askstring("Descripción", 
                "Descripción de la imagen (opcional):")
            
            # Preguntar si es principal
            es_principal = messagebox.askyesno("Imagen principal", 
                "¿Es esta la imagen principal del sello?")
            
            return self.agregar_imagen(id_sello, archivo, tipo or 'general', descripcion or '', es_principal)
        return None
    
    def agregar_imagen_desde_url(self, id_sello):
        """Agregar imagen desde URL"""
        if not id_sello:
            messagebox.showerror("Error", "No hay un sello seleccionado")
            return None
            
        url = simpledialog.askstring("URL de imagen", "Ingrese la URL completa de la imagen:")
        
        if url:
            try:
                # Obtener información del sello
                sello = self.db.obtener_sello(id_sello)
                if not sello:
                    messagebox.showerror("Error", "No se encontró el sello")
                    return None
                
                pais = sello.get('País', '')
                año = sello.get('Año_Emisión', '')
                
                # Descargar imagen
                nombre_imagen = self.image_manager.cargar_desde_url(url, pais, año)
                if nombre_imagen:
                    # Obtener ruta completa
                    ruta_imagen = self.image_manager.obtener_ruta_imagen(pais, año, nombre_imagen)
                    
                    # Pedir tipo y descripción
                    tipo = simpledialog.askstring("Tipo de imagen", 
                        "Tipo de imagen (frontal, reverso, detalle, etc.):", 
                        initialvalue="frontal")
                    
                    descripcion = simpledialog.askstring("Descripción", 
                        "Descripción de la imagen (opcional):")
                    
                    # Preguntar si es principal
                    es_principal = messagebox.askyesno("Imagen principal", 
                        "¿Es esta la imagen principal del sello?")
                    
                    # Agregar a base de datos
                    return self.agregar_imagen(id_sello, ruta_imagen, tipo or 'general', descripcion or '', es_principal)
                else:
                    messagebox.showerror("Error", "No se pudo descargar la imagen desde la URL")
            
            except Exception as e:
                messagebox.showerror("Error", f"Error descargando imagen: {e}")
        
        return None
    
    def eliminar_imagen(self, id_imagen, id_sello=None):
        """Eliminar una imagen"""
        try:
            # Obtener información de la imagen
            imagenes = self.db.obtener_imagenes_sello(id_sello) if id_sello else []
            imagen_info = None
            
            for img in imagenes:
                if img.get('ID_Imagen') == id_imagen:
                    imagen_info = img
                    break
            
            # Confirmar eliminación
            if imagen_info:
                respuesta = messagebox.askyesno("Confirmar", 
                    f"¿Eliminar imagen '{imagen_info.get('Nombre_archivo', '')}'?\n\n"
                    f"Descripción: {imagen_info.get('Descripcion_imagen', 'Sin descripción')}")
                
                if respuesta:
                    # Eliminar archivo
                    ruta_imagen = imagen_info.get('Ruta_imagen', '')
                    if ruta_imagen and os.path.exists(ruta_imagen):
                        os.remove(ruta_imagen)
                    
                    # Eliminar de la base de datos
                    resultado = self.db.eliminar_imagen_sello(id_imagen)
                    if resultado:
                        messagebox.showinfo("Éxito", "Imagen eliminada correctamente")
                    return resultado
            
            messagebox.showwarning("Advertencia", "No se encontró la imagen a eliminar")
            return False
            
        except Exception as e:
            messagebox.showerror("Error", f"Error eliminando imagen: {e}")
            return False
    
    def establecer_imagen_principal(self, id_imagen, id_sello):
        """Establecer una imagen como principal"""
        try:
            # Primero, establecer todas las imágenes del sello como no principales
            imagenes = self.db.obtener_imagenes_sello(id_sello)
            for img in imagenes:
                if img.get('Es_principal'):
                    self.db.actualizar_imagen_sello(img.get('ID_Imagen'), {'Es_principal': False})
            
            # Luego establecer la nueva imagen como principal
            datos = {'Es_principal': True}
            resultado = self.db.actualizar_imagen_sello(id_imagen, datos)
            
            if resultado:
                # Actualizar el campo 'Imagen' en la tabla Sellos
                imagen_info = None
                for img in imagenes:
                    if img.get('ID_Imagen') == id_imagen:
                        imagen_info = img
                        break
                
                if imagen_info:
                    nombre_archivo = imagen_info.get('Nombre_archivo', '')
                    self.db.actualizar_sello(id_sello, {'Imagen': nombre_archivo})
                
                messagebox.showinfo("Éxito", "Imagen principal establecida correctamente")
            
            return resultado
        except Exception as e:
            messagebox.showerror("Error", f"Error estableciendo imagen principal: {e}")
            return False
    
    def obtener_miniatura(self, ruta_imagen, size=(100, 100)):
        """Obtener una miniatura de la imagen"""
        try:
            if ruta_imagen in self.imagenes_cache:
                return self.imagenes_cache[ruta_imagen]
            
            if os.path.exists(ruta_imagen):
                # Cargar imagen
                imagen = Image.open(ruta_imagen)
                
                # Crear miniatura manteniendo aspect ratio
                imagen.thumbnail(size, Image.Resampling.LANCZOS)
                
                # Convertir para tkinter
                photo = ImageTk.PhotoImage(imagen)
                
                # Cachear
                self.imagenes_cache[ruta_imagen] = photo
                return photo
            else:
                # Crear imagen por defecto
                img_default = Image.new('RGB', size, (200, 200, 200))
                draw = ImageDraw.Draw(img_default)
                draw.text((size[0]//2-10, size[1]//2-10), "Sin\nimg", fill=(100, 100, 100))
                photo = ImageTk.PhotoImage(img_default)
                return photo
        except Exception as e:
            print(f"Error creando miniatura: {e}")
            # Imagen por defecto en caso de error
            img_default = Image.new('RGB', size, (230, 230, 230))
            photo = ImageTk.PhotoImage(img_default)
            return photo
    
    def abrir_imagen_ampliada(self, parent, ruta_imagen, titulo=""):
        """Abrir imagen en ventana de zoom"""
        try:
            if os.path.exists(ruta_imagen):
                if ZoomWindow:
                    ZoomWindow(parent, ruta_imagen, titulo)
                else:
                    # Ventana simple si ZoomWindow no está disponible
                    self.abrir_imagen_simple(parent, ruta_imagen, titulo)
            else:
                messagebox.showwarning("Advertencia", f"La imagen no existe: {ruta_imagen}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la imagen: {e}")
    
    def abrir_imagen_simple(self, parent, ruta_imagen, titulo):
        """Abrir imagen en ventana simple"""
        try:
            ventana = tk.Toplevel(parent)
            ventana.title(f"Imagen: {titulo}")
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
            
        except Exception as e:
                messagebox.showwarning("Advertencia", f"La imagen no existe: {ruta_imagen}")
                return None