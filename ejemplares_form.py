# ejemplares_form.py - VERSIÓN COMPLETA CON PESTAÑA DE IMÁGENES
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import pandas as pd
from datetime import datetime
import os
import shutil
from PIL import Image, ImageTk
import sys

# Añadir la ruta para importar zoom_window
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from zoom_window import ZoomWindow
except ImportError:
    print("Advertencia: zoom_window.py no encontrado, funcionalidad de zoom no disponible")
    ZoomWindow = None

class EjemplaresForm(ttk.Frame):
    def __init__(self, parent, db_manager, collection_manager, image_manager, sello_id=None, ubicacion_manager=None):
        super().__init__(parent)
        self.db = db_manager
        self.collection_manager = collection_manager
        self.image_manager = image_manager
        self.ubicacion_manager = ubicacion_manager  # <-- Agregar esto
        self.sello_id = sello_id
        self.ejemplar_actual = None
        self.ejemplares_data = []
        
        # Variables para imágenes
        self.ruta_imagen_principal_actual = None
        self.photo_imagen_principal = None
        self.imagenes_adicionales = []
        
        self.crear_widgets()
        if sello_id:
            self.cargar_ejemplares()
    
    def crear_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Panel izquierdo: Lista de ejemplares
        left_frame = ttk.LabelFrame(main_frame, text="Ejemplares del Sello")
        left_frame.pack(side='left', fill='y', padx=(0, 10))
        
        # Treeview para ejemplares
        columns = ('ID', 'Estado', 'Ubicación', 'Valor', 'Fecha')
        self.tree_ejemplares = ttk.Treeview(left_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tree_ejemplares.heading(col, text=col)
            self.tree_ejemplares.column(col, width=80)
        
        self.tree_ejemplares.column('Estado', width=120)
        self.tree_ejemplares.column('Ubicación', width=150)
        self.tree_ejemplares.column('Valor', width=80)
        self.tree_ejemplares.column('Fecha', width=100)
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(left_frame, orient='vertical', command=self.tree_ejemplares.yview)
        self.tree_ejemplares.configure(yscrollcommand=scrollbar_y.set)
        
        self.tree_ejemplares.pack(side='left', fill='both', expand=True)
        scrollbar_y.pack(side='right', fill='y')
        
        # Evento de selección
        self.tree_ejemplares.bind('<<TreeviewSelect>>', self.on_ejemplar_selected)
        
        # Panel derecho: Formulario de ejemplar
        right_frame = ttk.LabelFrame(main_frame, text="Datos del Ejemplar")
        right_frame.pack(side='left', fill='both', expand=True)
        
        # Notebook para pestañas
        notebook = ttk.Notebook(right_frame)
        notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Pestaña Estado
        tab_estado = ttk.Frame(notebook)
        notebook.add(tab_estado, text="Estado")
        self.crear_pestana_estado(tab_estado)
        
        # Pestaña Ubicación
        tab_ubicacion = ttk.Frame(notebook)
        notebook.add(tab_ubicacion, text="Ubicación")
        self.crear_pestana_ubicacion(tab_ubicacion)
        
        # Pestaña Valoración
        tab_valoracion = ttk.Frame(notebook)
        notebook.add(tab_valoracion, text="Valoración")
        self.crear_pestana_valoracion(tab_valoracion)
        
        # Pestaña Imágenes (NUEVA)
        tab_imagenes = ttk.Frame(notebook)
        notebook.add(tab_imagenes, text="🖼️ Imágenes")
        self.crear_pestana_imagenes(tab_imagenes)
        
        # Pestaña Notas
        tab_notas = ttk.Frame(notebook)
        notebook.add(tab_notas, text="Notas")
        self.crear_pestana_notas(tab_notas)
        
        # Botones
        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill='x', padx=5, pady=10)
        
        ttk.Button(btn_frame, text="➕ Nuevo Ejemplar", command=self.nuevo_ejemplar).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="💾 Guardar", command=self.guardar_ejemplar).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🗑️ Eliminar", command=self.eliminar_ejemplar).pack(side='left', padx=5)
        
        # Resumen del sello
        self.resumen_label = ttk.Label(right_frame, text="", font=('Arial', 10, 'bold'))
        self.resumen_label.pack(pady=5)
    
    def crear_pestana_estado(self, parent):
        # Estado
        estados = ["Nuevo", "Usado", "Sobre primer día", "Hoja bloque", "Carnet", 
                  "Matasellado especial", "Prueba de color", "Variante"]
        
        ttk.Label(parent, text="Estado:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.estado = ttk.Combobox(parent, values=estados, width=25)
        self.estado.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Conservación
        conservaciones = ["Perfecto", "Excelente", "Muy bueno", "Bueno", 
                         "Regular", "Mal estado", "Restaurado"]
        
        ttk.Label(parent, text="Conservación:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.conservacion = ttk.Combobox(parent, values=conservaciones, width=25)
        self.conservacion.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Tipo específico
        tipos = ["Suelto", "Pareja", "Tira", "Pliego", "Bloque de 4", 
                "Sobre", "Carta", "Entero postal", "Carnet completo"]
        
        ttk.Label(parent, text="Tipo específico:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.tipo = ttk.Combobox(parent, values=tipos, width=25)
        self.tipo.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Procedencia
        ttk.Label(parent, text="Procedencia:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.procedencia = ttk.Entry(parent, width=30)
        self.procedencia.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Observaciones específicas
        ttk.Label(parent, text="Observaciones:").grid(row=4, column=0, padx=5, pady=5, sticky='ne')
        self.observaciones = tk.Text(parent, width=30, height=4)
        self.observaciones.grid(row=4, column=1, padx=5, pady=5, sticky='w')
    
    def crear_pestana_ubicacion(self, parent):
        # NUEVA UBICACIÓN JERÁRQUICA
        ttk.Label(parent, text="Sistema de Ubicación Jerárquica", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=0, columnspan=4, pady=(5, 10))
        
        # Nivel 1: Habitación/Cuarto
        ttk.Label(parent, text="Habitación/Cuarto:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.ubicacion_hb = ttk.Combobox(parent, width=20)
        self.ubicacion_hb.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Nivel 2: Mueble/Estantería
        ttk.Label(parent, text="Mueble/Estantería:").grid(row=1, column=2, padx=5, pady=5, sticky='e')
        self.ubicacion_mu = ttk.Combobox(parent, width=20)
        self.ubicacion_mu.grid(row=1, column=3, padx=5, pady=5, sticky='w')
        
        # Nivel 3: Cajón/Nicho
        ttk.Label(parent, text="Cajón/Nicho:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.ubicacion_cj = ttk.Combobox(parent, width=20)
        self.ubicacion_cj.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Nivel 4: Caja/Contenedor
        ttk.Label(parent, text="Caja/Contenedor:").grid(row=2, column=2, padx=5, pady=5, sticky='e')
        self.ubicacion_ca = ttk.Combobox(parent, width=20)
        self.ubicacion_ca.grid(row=2, column=3, padx=5, pady=5, sticky='w')
        
        # Nivel 5: Álbum/Carpeta
        ttk.Label(parent, text="Álbum/Carpeta:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.ubicacion_al = ttk.Combobox(parent, width=20)
        self.ubicacion_al.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Nivel 6: Página/Posición
        ttk.Label(parent, text="Página/Posición:").grid(row=3, column=2, padx=5, pady=5, sticky='e')
        self.ubicacion_pg = ttk.Combobox(parent, width=20)
        self.ubicacion_pg.grid(row=3, column=3, padx=5, pady=5, sticky='w')
        
        # Nivel 7: Subposición
        ttk.Label(parent, text="Subposición:").grid(row=4, column=0, padx=5, pady=5, sticky='e')
        self.ubicacion_sp = ttk.Combobox(parent, width=20)
        self.ubicacion_sp.grid(row=4, column=1, padx=5, pady=5, sticky='w')
        
        # Botón para gestionar valores predefinidos
        ttk.Button(parent, text="⚙️ Gestionar ubicaciones", 
                  command=self.gestionar_ubicaciones_predefinidas).grid(row=4, column=2, columnspan=2, pady=10)
        
        # Separador
        ttk.Separator(parent, orient='horizontal').grid(row=5, column=0, columnspan=4, sticky='ew', pady=10)
        
        # UBICACIÓN LEGACY (para compatibilidad)
        ttk.Label(parent, text="Ubicación (formato antiguo):").grid(row=6, column=0, padx=5, pady=5, sticky='e')
        self.ubicacion_legacy = ttk.Entry(parent, width=50)
        self.ubicacion_legacy.grid(row=6, column=1, columnspan=3, padx=5, pady=5, sticky='w')
        
        # Notas de ubicación
        ttk.Label(parent, text="Notas de ubicación:").grid(row=7, column=0, padx=5, pady=5, sticky='ne')
        self.notas_ubicacion = tk.Text(parent, width=40, height=4)
        self.notas_ubicacion.grid(row=7, column=1, columnspan=3, padx=5, pady=5, sticky='w')
        
        # Código de ubicación generado
        ttk.Label(parent, text="Código ubicación:").grid(row=8, column=0, padx=5, pady=5, sticky='e')
        self.codigo_ubicacion = ttk.Entry(parent, width=30, state='readonly')
        self.codigo_ubicacion.grid(row=8, column=1, padx=5, pady=5, sticky='w')
        
        # Botón para generar código
        ttk.Button(parent, text="🔤 Generar código", 
                  command=self.generar_codigo_ubicacion).grid(row=8, column=2, padx=5, pady=5)

    def generar_codigo_ubicacion(self):
        """Generar código de ubicación basado en los niveles seleccionados"""
        if not hasattr(self, 'ubicacion_manager') or not self.ubicacion_manager:
            messagebox.showwarning("Error", "Gestor de ubicaciones no disponible")
            return
    
        valores_niveles = {
            'ubicacion_HB': self.ubicacion_hb.get(),
            'ubicacion_MU': self.ubicacion_mu.get(),
            'ubicacion_CJ': self.ubicacion_cj.get(),
            'ubicacion_CA': self.ubicacion_ca.get(),
            'ubicacion_AL': self.ubicacion_al.get(),
            'ubicacion_PG': self.ubicacion_pg.get(),
            'ubicacion_SP': self.ubicacion_sp.get(),
        }
    
        # Filtrar valores vacíos
        valores_niveles = {k: v for k, v in valores_niveles.items() if v and str(v).strip()}
    
        if not valores_niveles:
            messagebox.showwarning("Advertencia", "No hay valores de ubicación para generar código")
            return
    
        try:
            codigo = self.ubicacion_manager.generar_codigo_ubicacion(valores_niveles)
            self.codigo_ubicacion.config(state='normal')
            self.codigo_ubicacion.delete(0, tk.END)
            self.codigo_ubicacion.insert(0, codigo)
            self.codigo_ubicacion.config(state='readonly')
            messagebox.showinfo("Código generado", f"Código de ubicación: {codigo}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el código: {e}")

    
    def crear_pestana_valoracion(self, parent):
        # Precio de compra
        ttk.Label(parent, text="Precio compra (€):").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.precio_compra = ttk.Entry(parent, width=15)
        self.precio_compra.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(parent, text="Fecha compra:").grid(row=0, column=2, padx=5, pady=5, sticky='e')
        self.fecha_compra = ttk.Entry(parent, width=12)
        self.fecha_compra.grid(row=0, column=3, padx=5, pady=5, sticky='w')
        
        # Valoración actual
        ttk.Label(parent, text="Valor actual (€):").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.valor_actual = ttk.Entry(parent, width=15)
        self.valor_actual.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(parent, text="Fecha valoración:").grid(row=1, column=2, padx=5, pady=5, sticky='e')
        self.fecha_valoracion = ttk.Entry(parent, width=12)
        self.fecha_valoracion.grid(row=1, column=3, padx=5, pady=5, sticky='w')
        
        # Fuentes
        ttk.Label(parent, text="Fuente valoración:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.fuente_valoracion = ttk.Combobox(parent, width=20)
        self.fuente_valoracion['values'] = ["Catálogo Edifil", "Subasta", "Mercado actual", 
                                           "Expertos", "Otros"]
        self.fuente_valoracion.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Comentarios valoración
        ttk.Label(parent, text="Comentarios valoración:").grid(row=3, column=0, padx=5, pady=5, sticky='ne')
        self.comentarios_valoracion = tk.Text(parent, width=30, height=4)
        self.comentarios_valoracion.grid(row=3, column=1, columnspan=3, padx=5, pady=5, sticky='w')
    
    def crear_pestana_imagenes(self, parent):
        """Crear pestaña para imágenes del ejemplar"""
        # Frame principal con scroll
        scroll_frame = ttk.Frame(parent)
        scroll_frame.pack(fill='both', expand=True)
        
        # Canvas para scroll
        canvas = tk.Canvas(scroll_frame)
        scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame_imagenes = ttk.Frame(canvas)
        
        self.scrollable_frame_imagenes.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame_imagenes, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Frame para imagen principal
        img_frame = ttk.LabelFrame(self.scrollable_frame_imagenes, text="Imagen Principal del Ejemplar")
        img_frame.pack(fill='x', padx=10, pady=10)
        
        # Canvas para imagen principal
        self.canvas_imagen_principal = tk.Canvas(img_frame, width=400, height=300, bg='lightgray')
        self.canvas_imagen_principal.pack(padx=10, pady=10)
        
        # Botones para imagen principal
        btn_frame = ttk.Frame(img_frame)
        btn_frame.pack(pady=5)
        
        ttk.Button(btn_frame, text="📷 Cargar imagen", 
                  command=self.cargar_imagen_principal).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🔍 Ampliar", 
                  command=self.ampliar_imagen_principal).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🗑️ Eliminar", 
                  command=self.eliminar_imagen_principal).pack(side='left', padx=5)
        
        # Frame para imágenes adicionales
        img_extra_frame = ttk.LabelFrame(self.scrollable_frame_imagenes, text="Imágenes Adicionales")
        img_extra_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame para miniaturas (se creará dinámicamente)
        self.miniaturas_frame = ttk.Frame(img_extra_frame)
        self.miniaturas_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Botón para agregar más imágenes
        ttk.Button(img_extra_frame, text="➕ Agregar más imágenes", 
                  command=self.agregar_imagen_adicional).pack(pady=10)
        
        # Campos de datos
        datos_frame = ttk.Frame(self.scrollable_frame_imagenes)
        datos_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(datos_frame, text="Notas sobre las imágenes:").pack(anchor='w')
        self.notas_imagenes = tk.Text(datos_frame, width=50, height=4)
        self.notas_imagenes.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(datos_frame, text="Calidad de imagen:").pack(anchor='w', pady=(10, 0))
        self.calidad_imagen = ttk.Combobox(datos_frame, values=["Excelente", "Buena", "Regular", "Mala", "Muy mala"])
        self.calidad_imagen.pack(fill='x', padx=5, pady=5)
        
        # Lista para almacenar miniaturas
        self.miniaturas_widgets = []
    
    def crear_pestana_notas(self, parent):
        # Notas generales
        self.notas_generales = tk.Text(parent, width=50, height=15)
        self.notas_generales.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Estado de conservación detallado
        ttk.Label(parent, text="Estado detallado:").pack(anchor='w', padx=5, pady=(10, 0))
        self.estado_detallado = tk.Text(parent, width=50, height=4)
        self.estado_detallado.pack(fill='x', padx=5, pady=5)
    
    def cargar_ejemplares(self):
        """Cargar todos los ejemplares del sello actual"""
        if not self.sello_id:
            return
        
        # Limpiar treeview
        for item in self.tree_ejemplares.get_children():
            self.tree_ejemplares.delete(item)
        
        # Obtener ejemplares
        self.ejemplares_data = self.collection_manager.obtener_ejemplares_sello(self.sello_id)
        
        # Agregar al treeview
        for ejemplar in self.ejemplares_data:
            self.tree_ejemplares.insert('', 'end', values=(
                ejemplar.get('ID_Ejemplar', ''),
                ejemplar.get('Estado', ''),
                f"{ejemplar.get('Clasificador', '')}/{ejemplar.get('Caja', '')}",
                f"{float(ejemplar.get('Valor_actual', 0) or 0):.2f}€",
                ejemplar.get('Fecha_registro', '')[:10]
            ))
        
        # Actualizar resumen
        self.actualizar_resumen()
    
    def on_ejemplar_selected(self, event):
        """Cuando se selecciona un ejemplar del treeview"""
        selection = self.tree_ejemplares.selection()
        if selection:
            values = self.tree_ejemplares.item(selection[0], 'values')
            
            # DEBUG: Imprimir valores para diagnóstico
            print(f"DEBUG on_ejemplar_selected: Valores = {values}")
            
            if values and values[0] and str(values[0]).strip():  # Verifica que no esté vacío
                try:
                    ejemplar_id = int(values[0])
                    print(f"DEBUG: ID convertido = {ejemplar_id}")
                except (ValueError, TypeError) as e:
                    print(f"ERROR convirtiendo ID: {e}")
                    ejemplar_id = None
            else:
                print(f"DEBUG: Valor vacío o inválido: '{values[0] if values else 'No values'}'")
                ejemplar_id = None
            
            # Buscar ejemplar en los datos
            if ejemplar_id is not None:
                for ejemplar in self.ejemplares_data:
                    if ejemplar.get('ID_Ejemplar') == ejemplar_id:
                        self.ejemplar_actual = ejemplar
                        self.mostrar_datos_ejemplar()
                        break
                else:
                    print(f"DEBUG: Ejemplar ID {ejemplar_id} no encontrado en ejemplares_data")
            else:
                print("DEBUG: No hay ID de ejemplar válido")
    
    def mostrar_datos_ejemplar(self):
        """Mostrar datos del ejemplar actual en el formulario"""
        if not self.ejemplar_actual:
            print("DEBUG: No hay ejemplar actual para mostrar")
            return
        
        # Estado
        self.estado.set(self.ejemplar_actual.get('Estado', ''))
        self.conservacion.set(self.ejemplar_actual.get('Conservacion', ''))
        self.tipo.set(self.ejemplar_actual.get('Tipo', ''))
        self.procedencia.delete(0, tk.END)
        self.procedencia.insert(0, self.ejemplar_actual.get('Procedencia', ''))
        
        # Observaciones
        self.observaciones.delete(1.0, tk.END)
        self.observaciones.insert(1.0, self.ejemplar_actual.get('Observaciones', ''))
        
        # Ubicación (nueva estructura)
        self.ubicacion_hb.set(self.ejemplar_actual.get('ubicacion_HB', ''))
        self.ubicacion_mu.set(self.ejemplar_actual.get('ubicacion_MU', ''))
        self.ubicacion_cj.set(self.ejemplar_actual.get('ubicacion_CJ', ''))
        self.ubicacion_ca.set(self.ejemplar_actual.get('ubicacion_CA', ''))
        self.ubicacion_al.set(self.ejemplar_actual.get('ubicacion_AL', ''))
        self.ubicacion_pg.set(self.ejemplar_actual.get('ubicacion_PG', ''))
        self.ubicacion_sp.set(self.ejemplar_actual.get('ubicacion_SP', ''))
        
        # Ubicación legacy
        self.ubicacion_legacy.delete(0, tk.END)
        self.ubicacion_legacy.insert(0, self.ejemplar_actual.get('Ubicacion', ''))
        
        # Notas de ubicación
        self.notas_ubicacion.delete(1.0, tk.END)
        self.notas_ubicacion.insert(1.0, self.ejemplar_actual.get('ubicacion_notas', ''))
        
        # Código de ubicación
        self.codigo_ubicacion.config(state='normal')
        self.codigo_ubicacion.delete(0, tk.END)
        self.codigo_ubicacion.insert(0, self.ejemplar_actual.get('ubicacion_codigo', ''))
        self.codigo_ubicacion.config(state='readonly')

        
        self.ubicacion_exacta.delete(1.0, tk.END)
        self.ubicacion_exacta.insert(1.0, self.ejemplar_actual.get('Ubicacion_exacta', ''))
        
        # Valoración
        self.precio_compra.delete(0, tk.END)
        self.precio_compra.insert(0, self.ejemplar_actual.get('Precio_compra', ''))
        self.fecha_compra.delete(0, tk.END)
        self.fecha_compra.insert(0, self.ejemplar_actual.get('Fecha_compra', ''))
        self.valor_actual.delete(0, tk.END)
        self.valor_actual.insert(0, self.ejemplar_actual.get('Valor_actual', ''))
        self.fecha_valoracion.delete(0, tk.END)
        self.fecha_valoracion.insert(0, self.ejemplar_actual.get('Fecha_valoracion', ''))
        self.fuente_valoracion.set(self.ejemplar_actual.get('Fuente_valoracion', ''))
        
        self.comentarios_valoracion.delete(1.0, tk.END)
        self.comentarios_valoracion.insert(1.0, self.ejemplar_actual.get('Comentarios_valoracion', ''))
        
        # Notas
        self.notas_generales.delete(1.0, tk.END)
        self.notas_generales.insert(1.0, self.ejemplar_actual.get('Notas', ''))
        self.estado_detallado.delete(1.0, tk.END)
        self.estado_detallado.insert(1.0, self.ejemplar_actual.get('Estado_detallado', ''))
        
        # Imágenes
        self.cargar_imagenes_ejemplar()
        
        # Notas de imágenes
        self.notas_imagenes.delete(1.0, tk.END)
        self.notas_imagenes.insert(1.0, self.ejemplar_actual.get('Notas_imagenes', ''))
        
        # Calidad de imagen
        self.calidad_imagen.set(self.ejemplar_actual.get('Calidad_imagen', ''))
    
    def cargar_imagenes_ejemplar(self):
        """Cargar imágenes del ejemplar actual"""
        if not self.ejemplar_actual:
            return
        
        # Limpiar miniaturas existentes
        self.limpiar_miniaturas()
        
        # Cargar imagen principal si existe
        imagen_principal = self.ejemplar_actual.get('imagen_principal', '')
        if imagen_principal:
            # Obtener datos del sello para construir ruta
            sello = self.db.obtener_sello(self.sello_id)
            if sello:
                pais = sello.get('País', '')
                año = sello.get('Año_Emisión', '')
                
                # Buscar la imagen
                ruta_imagen = self.buscar_imagen_ejemplar(imagen_principal, pais, año)
                if ruta_imagen and os.path.exists(ruta_imagen):
                    self.ruta_imagen_principal_actual = ruta_imagen
                    self.mostrar_imagen_principal(ruta_imagen)
        
        # Cargar imágenes adicionales si existen
        imagenes_adicionales = self.ejemplar_actual.get('imagenes_adicionales', '')
        if imagenes_adicionales:
            # Suponemos que es una lista separada por comas
            lista_imagenes = [img.strip() for img in imagenes_adicionales.split(',') if img.strip()]
            for imagen_nombre in lista_imagenes:
                sello = self.db.obtener_sello(self.sello_id)
                if sello:
                    pais = sello.get('País', '')
                    año = sello.get('Año_Emisión', '')
                    
                    ruta_imagen = self.buscar_imagen_ejemplar(imagen_nombre, pais, año)
                    if ruta_imagen:
                        self.agregar_miniatura(ruta_imagen, imagen_nombre)
    
    def buscar_imagen_ejemplar(self, nombre_imagen, pais, año):
        """Buscar una imagen de ejemplar en la estructura de carpetas"""
        if not nombre_imagen:
            return None
        
        # Buscar en la estructura de ejemplares
        pais_limpio = self.limpiar_nombre_archivo(pais)
        año_limpio = str(año).strip() if año else "Sin_año"
        
        # Buscar en diferentes ubicaciones posibles
        ubicaciones = [
            os.path.join("imagenes", "ejemplares", pais_limpio, año_limpio, nombre_imagen),
            os.path.join("imagenes", "ejemplares", "Sin_clasificar", nombre_imagen),
            os.path.join("imagenes", "Por_clasificar", nombre_imagen),
        ]
        
        for ubicacion in ubicaciones:
            if os.path.exists(ubicacion):
                return ubicacion
        
        return None
    
    def limpiar_nombre_archivo(self, nombre):
        """Limpiar nombre para uso en sistema de archivos"""
        if not nombre or pd.isna(nombre):
            return "Sin_clasificar"
        
        caracteres_invalidos = '<>:"/\\|?*'
        nombre_str = str(nombre)
        for char in caracteres_invalidos:
            nombre_str = nombre_str.replace(char, '_')
        
        return nombre_str.strip()
    
    def mostrar_imagen_principal(self, ruta_imagen):
        """Mostrar imagen principal en el canvas"""
        try:
            if os.path.exists(ruta_imagen):
                # Cargar imagen
                imagen = Image.open(ruta_imagen)
                
                # Calcular tamaño para ajustar al canvas
                img_width, img_height = imagen.size
                canvas_width = 380
                canvas_height = 280
                
                # Calcular ratio de escalado
                ratio = min(canvas_width / img_width, canvas_height / img_height)
                new_width = int(img_width * ratio)
                new_height = int(img_height * ratio)
                
                # Redimensionar
                imagen_redim = imagen.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Convertir para tkinter
                self.photo_imagen_principal = ImageTk.PhotoImage(imagen_redim)
                
                # Limpiar canvas y mostrar imagen
                self.canvas_imagen_principal.delete("all")
                self.canvas_imagen_principal.create_image(200, 150, 
                                                         anchor='center', 
                                                         image=self.photo_imagen_principal)
                
                # Guardar ruta para ampliar
                self.ruta_imagen_principal_actual = ruta_imagen
                
        except Exception as e:
            print(f"Error mostrando imagen: {e}")
            self.canvas_imagen_principal.delete("all")
            self.canvas_imagen_principal.create_text(200, 150, text="Error cargando imagen", 
                                                    fill="red", font=("Arial", 12))
            self.ruta_imagen_principal_actual = None
    
    def cargar_imagen_principal(self):
        """Cargar imagen principal del ejemplar"""
        if not self.sello_id:
            messagebox.showwarning("Advertencia", "Primero seleccione un sello")
            return
        
        archivo = filedialog.askopenfilename(
            title="Seleccionar imagen del ejemplar",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.gif *.bmp *.tiff *.webp"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            try:
                # Obtener datos del sello para organizar las imágenes
                sello = self.db.obtener_sello(self.sello_id)
                if sello:
                    pais = sello.get('País', '')
                    año = sello.get('Año_Emisión', '')
                    
                    # Crear nombre único para la imagen
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    if self.ejemplar_actual:
                        nombre_base = f"ejemplar_{self.ejemplar_actual['ID_Ejemplar']}_{timestamp}"
                    else:
                        nombre_base = f"ejemplar_nuevo_{timestamp}"
                    
                    extension = os.path.splitext(archivo)[1]
                    nombre_archivo = f"{nombre_base}{extension}"
                    
                    # Organizar en estructura de carpetas
                    pais_limpio = self.limpiar_nombre_archivo(pais)
                    año_limpio = str(año).strip() if año else "Sin_año"
                    
                    # Crear carpeta específica para ejemplares
                    ruta_ejemplares = os.path.join("imagenes", "ejemplares", pais_limpio, año_limpio)
                    os.makedirs(ruta_ejemplares, exist_ok=True)
                    
                    ruta_destino = os.path.join(ruta_ejemplares, nombre_archivo)
                    
                    # Copiar imagen
                    shutil.copy2(archivo, ruta_destino)
                    
                    # Mostrar en canvas
                    self.mostrar_imagen_principal(ruta_destino)
                    
                    # Guardar en datos del ejemplar
                    if self.ejemplar_actual:
                        self.ejemplar_actual['imagen_principal'] = nombre_archivo
                        self.ejemplar_actual['ruta_imagen_principal'] = ruta_destino
                    
                    messagebox.showinfo("Éxito", f"Imagen guardada:\n{ruta_destino}")
                    
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen:\n{e}")
    
    def ampliar_imagen_principal(self):
        """Ampliar imagen principal"""
        if self.ruta_imagen_principal_actual and os.path.exists(self.ruta_imagen_principal_actual):
            try:
                if ZoomWindow:
                    titulo = f"Ejemplar {self.ejemplar_actual['ID_Ejemplar'] if self.ejemplar_actual else 'Nuevo'}"
                    ZoomWindow(self, self.ruta_imagen_principal_actual, titulo)
                else:
                    messagebox.showinfo("Zoom", "La funcionalidad de zoom no está disponible")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir la imagen:\n{e}")
        else:
            messagebox.showwarning("Advertencia", "No hay imagen para ampliar")
    
    def eliminar_imagen_principal(self):
        """Eliminar imagen principal"""
        if self.ruta_imagen_principal_actual and os.path.exists(self.ruta_imagen_principal_actual):
            respuesta = messagebox.askyesno("Confirmar", "¿Eliminar imagen principal?")
            if respuesta:
                try:
                    os.remove(self.ruta_imagen_principal_actual)
                    self.canvas_imagen_principal.delete("all")
                    self.canvas_imagen_principal.create_text(200, 150, text="Sin imagen", 
                                                           fill="gray", font=("Arial", 12))
                    self.ruta_imagen_principal_actual = None
                    
                    if self.ejemplar_actual:
                        self.ejemplar_actual['imagen_principal'] = ''
                        self.ejemplar_actual['ruta_imagen_principal'] = ''
                    
                    messagebox.showinfo("Éxito", "Imagen eliminada")
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo eliminar la imagen:\n{e}")
        else:
            messagebox.showwarning("Advertencia", "No hay imagen para eliminar")
    
    def agregar_imagen_adicional(self):
        """Agregar imagen adicional al ejemplar"""
        if not self.sello_id:
            messagebox.showwarning("Advertencia", "Primero seleccione un sello")
            return
        
        archivo = filedialog.askopenfilename(
            title="Seleccionar imagen adicional",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.gif *.bmp *.tiff *.webp"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            try:
                # Obtener datos del sello
                sello = self.db.obtener_sello(self.sello_id)
                if sello:
                    pais = sello.get('País', '')
                    año = sello.get('Año_Emisión', '')
                    
                    # Crear nombre único
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    if self.ejemplar_actual:
                        nombre_base = f"adicional_{self.ejemplar_actual['ID_Ejemplar']}_{timestamp}"
                    else:
                        nombre_base = f"adicional_nuevo_{timestamp}"
                    
                    extension = os.path.splitext(archivo)[1]
                    nombre_archivo = f"{nombre_base}{extension}"
                    
                    # Organizar en estructura de carpetas
                    pais_limpio = self.limpiar_nombre_archivo(pais)
                    año_limpio = str(año).strip() if año else "Sin_año"
                    
                    ruta_ejemplares = os.path.join("imagenes", "ejemplares", pais_limpio, año_limpio)
                    os.makedirs(ruta_ejemplares, exist_ok=True)
                    
                    ruta_destino = os.path.join(ruta_ejemplares, nombre_archivo)
                    
                    # Copiar imagen
                    shutil.copy2(archivo, ruta_destino)
                    
                    # Agregar miniatura
                    self.agregar_miniatura(ruta_destino, nombre_archivo)
                    
                    # Actualizar lista de imágenes adicionales en datos del ejemplar
                    if self.ejemplar_actual:
                        imagenes_actuales = self.ejemplar_actual.get('imagenes_adicionales', '')
                        if imagenes_actuales:
                            imagenes_actuales += f",{nombre_archivo}"
                        else:
                            imagenes_actuales = nombre_archivo
                        self.ejemplar_actual['imagenes_adicionales'] = imagenes_actuales
                    
                    messagebox.showinfo("Éxito", f"Imagen adicional guardada:\n{ruta_destino}")
                    
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen:\n{e}")
    
    def agregar_miniatura(self, ruta_imagen, nombre_archivo):
        """Agregar una miniatura al frame de miniaturas"""
        try:
            # Calcular posición
            num_miniaturas = len(self.miniaturas_widgets)
            fila = num_miniaturas // 3
            columna = num_miniaturas % 3
            
            # Frame para la miniatura
            frame_miniatura = ttk.Frame(self.miniaturas_frame)
            frame_miniatura.grid(row=fila, column=columna, padx=5, pady=5)
            
            # Cargar imagen y crear miniatura
            imagen = Image.open(ruta_imagen)
            imagen.thumbnail((100, 100), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(imagen)
            
            # Label para la imagen
            label_img = ttk.Label(frame_miniatura, image=photo)
            label_img.image = photo  # Mantener referencia
            label_img.pack()
            
            # Label para el nombre (recortado)
            nombre_corto = nombre_archivo[:15] + "..." if len(nombre_archivo) > 15 else nombre_archivo
            label_nombre = ttk.Label(frame_miniatura, text=nombre_corto, font=("Arial", 8))
            label_nombre.pack()
            
            # Botones para la miniatura
            btn_frame = ttk.Frame(frame_miniatura)
            btn_frame.pack()
            
            ttk.Button(btn_frame, text="👁️", width=3, 
                      command=lambda r=ruta_imagen: self.ver_imagen_adicional(r)).pack(side='left', padx=1)
            ttk.Button(btn_frame, text="🗑️", width=3,
                      command=lambda r=ruta_imagen, f=frame_miniatura, n=nombre_archivo: 
                      self.eliminar_imagen_adicional(r, f, n)).pack(side='left', padx=1)
            
            # Guardar referencia
            self.miniaturas_widgets.append({
                'frame': frame_miniatura,
                'ruta': ruta_imagen,
                'nombre': nombre_archivo,
                'photo': photo
            })
            
        except Exception as e:
            print(f"Error creando miniatura: {e}")
    
    def ver_imagen_adicional(self, ruta_imagen):
        """Ver imagen adicional en tamaño completo"""
        if ruta_imagen and os.path.exists(ruta_imagen):
            try:
                if ZoomWindow:
                    titulo = f"Imagen adicional - Ejemplar {self.ejemplar_actual['ID_Ejemplar'] if self.ejemplar_actual else 'Nuevo'}"
                    ZoomWindow(self, ruta_imagen, titulo)
                else:
                    messagebox.showinfo("Zoom", "La funcionalidad de zoom no está disponible")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir la imagen:\n{e}")
        else:
            messagebox.showwarning("Advertencia", "La imagen no existe")
    
    def eliminar_imagen_adicional(self, ruta_imagen, frame_miniatura, nombre_archivo):
        """Eliminar una imagen adicional"""
        respuesta = messagebox.askyesno("Confirmar", f"¿Eliminar imagen '{nombre_archivo}'?")
        if respuesta:
            try:
                # Eliminar archivo
                if os.path.exists(ruta_imagen):
                    os.remove(ruta_imagen)
                
                # Eliminar widget del frame
                frame_miniatura.destroy()
                
                # Eliminar de la lista
                self.miniaturas_widgets = [m for m in self.miniaturas_widgets if m['ruta'] != ruta_imagen]
                
                # Actualizar datos del ejemplar
                if self.ejemplar_actual and 'imagenes_adicionales' in self.ejemplar_actual:
                    imagenes = self.ejemplar_actual['imagenes_adicionales']
                    lista_imagenes = [img.strip() for img in imagenes.split(',') if img.strip()]
                    lista_imagenes = [img for img in lista_imagenes if img != nombre_archivo]
                    self.ejemplar_actual['imagenes_adicionales'] = ','.join(lista_imagenes)
                
                messagebox.showinfo("Éxito", "Imagen eliminada")
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar la imagen:\n{e}")
    
    def limpiar_miniaturas(self):
        """Limpiar todas las miniaturas"""
        for widget in self.miniaturas_widgets:
            try:
                widget['frame'].destroy()
            except:
                pass
        
        self.miniaturas_widgets = []
    
    def nuevo_ejemplar(self):
        """Preparar formulario para nuevo ejemplar"""
        self.ejemplar_actual = None
        self.limpiar_formulario()
        messagebox.showinfo("Nuevo ejemplar", "Complete los datos del nuevo ejemplar")
    
    def guardar_ejemplar(self):
        """Guardar ejemplar actual"""
        if not self.sello_id:
            messagebox.showerror("Error", "No hay sello seleccionado")
            return
        
        try:
            # Recoger datos del formulario
            datos = {
                'ID_Sello': self.sello_id,
                'Estado': self.estado.get(),
                'Conservacion': self.conservacion.get(),
                'Tipo': self.tipo.get(),
                'Procedencia': self.procedencia.get(),
                'Observaciones': self.observaciones.get(1.0, tk.END).strip(),
                
                'Clasificador': self.clasificador.get(),
                'Numero_clasificador': self.numero_clasificador.get(),
                'Caja': self.caja.get(),
                'Pagina': self.pagina.get(),
                'Posicion': self.posicion.get(),
                'ubicacion_HB': self.ubicacion_hb.get(),
                'ubicacion_MU': self.ubicacion_mu.get(),
                'ubicacion_CJ': self.ubicacion_cj.get(),
                'ubicacion_CA': self.ubicacion_ca.get(),
                'ubicacion_AL': self.ubicacion_al.get(),
                'ubicacion_PG': self.ubicacion_pg.get(),
                'ubicacion_SP': self.ubicacion_sp.get(),
                'Ubicacion': self.ubicacion_legacy.get(),
                'ubicacion_notas': self.notas_ubicacion.get(1.0, tk.END).strip(),
                'ubicacion_codigo': self.codigo_ubicacion.get(), 
               
                'Precio_compra': self.precio_compra.get(),
                'Fecha_compra': self.fecha_compra.get(),
                'Valor_actual': self.valor_actual.get(),
                'Fecha_valoracion': self.fecha_valoracion.get(),
                'Fuente_valoracion': self.fuente_valoracion.get(),
                'Comentarios_valoracion': self.comentarios_valoracion.get(1.0, tk.END).strip(),
                
                'Notas': self.notas_generales.get(1.0, tk.END).strip(),
                'Estado_detallado': self.estado_detallado.get(1.0, tk.END).strip(),
                
                # Datos de imágenes
                'imagen_principal': self.ejemplar_actual.get('imagen_principal', '') if self.ejemplar_actual else '',
                'Notas_imagenes': self.notas_imagenes.get(1.0, tk.END).strip(),
                'Calidad_imagen': self.calidad_imagen.get()
            }
            
            # Recoger imágenes adicionales
            if self.ejemplar_actual and 'imagenes_adicionales' in self.ejemplar_actual:
                datos['imagenes_adicionales'] = self.ejemplar_actual['imagenes_adicionales']
            
            if self.ejemplar_actual:
                # Actualizar ejemplar existente
                if self.collection_manager.actualizar_ejemplar(
                    self.ejemplar_actual['ID_Ejemplar'], datos
                ):
                    messagebox.showinfo("Éxito", "Ejemplar actualizado correctamente")
                    self.cargar_ejemplares()
                else:
                    messagebox.showerror("Error", "Error al actualizar el ejemplar")
            else:
                # Nuevo ejemplar
                if self.collection_manager.agregar_ejemplar(self.sello_id, datos):
                    messagebox.showinfo("Éxito", "Ejemplar agregado correctamente")
                    self.cargar_ejemplares()
                else:
                    messagebox.showerror("Error", "Error al agregar el ejemplar")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}")
    
    def eliminar_ejemplar(self):
        """Eliminar ejemplar actual"""
        if not self.ejemplar_actual:
            messagebox.showwarning("Advertencia", "Seleccione un ejemplar para eliminar")
            return
        
        respuesta = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar este ejemplar?\n\n"
            f"Estado: {self.ejemplar_actual.get('Estado', '')}\n"
            f"Ubicación: {self.ejemplar_actual.get('Clasificador', '')}/{self.ejemplar_actual.get('Caja', '')}"
        )
        
        if respuesta:
            if self.collection_manager.eliminar_ejemplar(self.ejemplar_actual['ID_Ejemplar']):
                messagebox.showinfo("Éxito", "Ejemplar eliminado")
                self.ejemplar_actual = None
                self.limpiar_formulario()
                self.cargar_ejemplares()
            else:
                messagebox.showerror("Error", "Error al eliminar el ejemplar")
    
    def limpiar_formulario(self):
        """Limpiar todos los campos del formulario"""
        # Estado
        self.estado.set('')
        self.conservacion.set('')
        self.tipo.set('')
        self.procedencia.delete(0, tk.END)
        self.observaciones.delete(1.0, tk.END)
        
        # Ubicación
        self.ubicacion_hb.set('')
        self.ubicacion_mu.set('')
        self.ubicacion_cj.set('')
        self.ubicacion_ca.set('')
        self.ubicacion_al.set('')
        self.ubicacion_pg.set('')
        self.ubicacion_sp.set('')
        self.ubicacion_legacy.delete(0, tk.END)
        self.notas_ubicacion.delete(1.0, tk.END)
        self.codigo_ubicacion.config(state='normal')
        self.codigo_ubicacion.delete(0, tk.END)
        self.codigo_ubicacion.config(state='readonly')
        
        # Valoración
        self.precio_compra.delete(0, tk.END)
        self.fecha_compra.delete(0, tk.END)
        self.valor_actual.delete(0, tk.END)
        self.fecha_valoracion.delete(0, tk.END)
        self.fuente_valoracion.set('')
        self.comentarios_valoracion.delete(1.0, tk.END)
        
        # Notas
        self.notas_generales.delete(1.0, tk.END)
        self.estado_detallado.delete(1.0, tk.END)
        
        # Imágenes
        self.canvas_imagen_principal.delete("all")
        self.canvas_imagen_principal.create_text(200, 150, text="Sin imagen", 
                                               fill="gray", font=("Arial", 12))
        self.ruta_imagen_principal_actual = None
        
        self.limpiar_miniaturas()
        
        self.notas_imagenes.delete(1.0, tk.END)
        self.calidad_imagen.set('')
    
    def actualizar_resumen(self):
        """Actualizar el resumen del sello"""
        if not self.sello_id:
            return
        
        resumen = self.collection_manager.obtener_resumen_sello(self.sello_id)
        
        if resumen:
            texto = f"📊 Resumen del Sello:\n"
            texto += f"   • Total ejemplares: {resumen['total_ejemplares']}\n"
            texto += f"   • Valor total: {resumen['valor_total']:.2f}€\n"
            
            # Agregar distribución por estado
            if resumen['estados']:
                texto += f"   • Distribución por estado:\n"
                for estado, cantidad in resumen['estados'].items():
                    if estado:
                        texto += f"     - {estado}: {cantidad}\n"
            
            self.resumen_label.config(text=texto)
        else:
            self.resumen_label.config(text="Este sello no tiene ejemplares en la colección")