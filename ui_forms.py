import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
from PIL import Image, ImageTk
import os
import sys
import webbrowser
import pandas as pd
from datetime import datetime

# Añadir la ruta actual para importar zoom_window
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
try:
    from zoom_window import ZoomWindow
except ImportError:
    # Si no existe, definimos una clase dummy
    class ZoomWindow:
        def __init__(self, *args, **kwargs):
            messagebox.showinfo("Zoom", "La funcionalidad de zoom no está disponible")

class SelloForm(ttk.Frame):
    def __init__(self, parent, db_manager, image_manager, colnet_importer=None):
        super().__init__(parent)
        self.db = db_manager
        self.image_manager = image_manager
        self.colnet_importer = colnet_importer
        self.sello_actual = None
        self.current_index = 0
        self.imagen_actual = None
        self.photo_image = None
        self.ruta_imagen_actual = None
        
        self.crear_widgets()
    
    def crear_widgets(self):
        # Frame principal con notebook
        main_frame = ttk.Frame(self)
        main_frame.pack(fill='both', expand=True)
        
        # Crear notebook para pestañas
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña 1: Información básica
        self.tab_basica = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_basica, text="Información Básica")
        self.crear_pestana_basica(self.tab_basica)
        
        # Pestaña 2: Datos Colnet
        self.tab_colnet = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_colnet, text="Datos Colnet")
        self.crear_pestana_colnet(self.tab_colnet)

        # Pestaña 3: Imágenes del Sello
        self.tab_imagenes = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_imagenes, text="Imágenes")
        self.crear_pestana_imagenes(self.tab_imagenes)
        
        # Botones de navegación y acciones (fuera del notebook)
        self.crear_botones_navegacion(main_frame)
    
    def crear_pestana_basica(self, parent):
        """Crear pestaña de información básica"""
        # Frame con scroll para la pestaña básica
        scroll_frame = ttk.Frame(parent)
        scroll_frame.pack(fill='both', expand=True)
        
        # Crear canvas y scrollbar
        canvas = tk.Canvas(scroll_frame)
        scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas y scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Contenido del formulario básico
        self.crear_formulario_basico(self.scrollable_frame)
 
    def crear_pestana_imagenes(self, parent):
        """Crear pestaña para gestionar imágenes del sello"""
        # Frame principal
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
    
        # Panel de controles superior
        control_frame = ttk.LabelFrame(main_frame, text="Agregar Imágenes")
        control_frame.pack(fill='x', pady=(0, 10))
    
        # Botones para agregar imágenes
        btn_frame = ttk.Frame(control_frame)
        btn_frame.pack(pady=5)
    
        ttk.Button(btn_frame, text="📷 Desde archivo", 
                  command=self.agregar_imagen_archivo).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🌐 Desde URL", 
                  command=self.agregar_imagen_url).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🔄 Actualizar miniaturas", 
                  command=self.actualizar_miniaturas).pack(side='left', padx=5)
    
        # Área de miniaturas con scroll
        imagenes_frame = ttk.LabelFrame(main_frame, text="Imágenes del Sello")
        imagenes_frame.pack(fill='both', expand=True)
    
        # Canvas con scrollbar
        canvas = tk.Canvas(imagenes_frame, bg='white')
        scrollbar = ttk.Scrollbar(imagenes_frame, orient="vertical", command=canvas.yview)
        self.scrollable_imagenes = ttk.Frame(canvas)
    
        self.scrollable_imagenes.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
    
        canvas.create_window((0, 0), window=self.scrollable_imagenes, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
    
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
        # Frame para organizar miniaturas en grid
        self.miniaturas_frame = ttk.Frame(self.scrollable_imagenes)
        self.miniaturas_frame.pack(fill='both', expand=True, padx=5, pady=5)
    
        # Información
        self.lbl_info_imagenes = ttk.Label(main_frame, text="0 imágenes", foreground="gray")
        self.lbl_info_imagenes.pack(pady=5)
   
    def crear_formulario_basico(self, parent):
        """Contenido del formulario básico"""
        # Sección 1: Información básica
        info_frame = ttk.LabelFrame(parent, text="Información del Sello")
        info_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky='ew')
        
        # Países comunes
        paises_comunes = ["España", "Portugal", "Francia", "Alemania", "Italia", 
                         "Reino Unido", "EE.UU.", "Argentina", "México", "Chile"]
        
        ttk.Label(info_frame, text="País:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.pais = ttk.Combobox(info_frame, values=paises_comunes, width=30)
        self.pais.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(info_frame, text="Título:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.titulo = ttk.Entry(info_frame, width=50)
        self.titulo.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(info_frame, text="Número de sello:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.numero_sello = ttk.Entry(info_frame, width=20)
        self.numero_sello.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(info_frame, text="Año de Emisión:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.ano_emision = ttk.Entry(info_frame, width=10)
        self.ano_emision.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(info_frame, text="Época/Grupo:").grid(row=4, column=0, padx=5, pady=5, sticky='e')
        self.epoca_grupo = ttk.Entry(info_frame, width=30)
        self.epoca_grupo.grid(row=4, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(info_frame, text="Edifil:").grid(row=5, column=0, padx=5, pady=5, sticky='e')
        self.edifil = ttk.Entry(info_frame, width=20)
        self.edifil.grid(row=5, column=1, padx=5, pady=5, sticky='w')
        
        # Sección 2: Descripción
        desc_frame = ttk.LabelFrame(parent, text="Descripción")
        desc_frame.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky='ew')
        
        self.descripcion = scrolledtext.ScrolledText(desc_frame, width=70, height=8)
        self.descripcion.pack(padx=5, pady=5, fill='both', expand=True)
        
        # Sección 3: Ficha técnica
        ficha_frame = ttk.LabelFrame(parent, text="Ficha Técnica")
        ficha_frame.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky='ew')
        
        self.ficha_tecnica = scrolledtext.ScrolledText(ficha_frame, width=70, height=6)
        self.ficha_tecnica.pack(padx=5, pady=5, fill='both', expand=True)
        
        # Sección 4: Imagen y URLs
        img_frame = ttk.LabelFrame(parent, text="Imagen y Enlaces")
        img_frame.grid(row=0, column=2, rowspan=4, padx=10, pady=10, sticky='nsew')
        
        # Frame para imagen
        self.img_container = ttk.LabelFrame(img_frame, text="Vista previa")
        self.img_container.pack(padx=10, pady=10, fill='both', expand=True)
        
        # Canvas para imagen
        self.canvas_imagen = tk.Canvas(self.img_container, width=300, height=400, bg='lightgray')
        self.canvas_imagen.pack(padx=5, pady=5)
        
        # Botones para imagen
        btn_frame = ttk.Frame(img_frame)
        btn_frame.pack(pady=5)
        
        ttk.Button(btn_frame, text="Cargar imagen", 
                  command=self.cargar_imagen_archivo).pack(side='left', padx=2)
        ttk.Button(btn_frame, text="Desde URL", 
                  command=self.cargar_imagen_url).pack(side='left', padx=2)
        
        # Botón para ampliar (lupa)
        ttk.Button(img_frame, text="🔍 Ampliar (Lupa)", 
                  command=self.abrir_zoom).pack(pady=5)
        
        # Frame para URLs
        urls_frame = ttk.LabelFrame(img_frame, text="Enlaces")
        urls_frame.pack(fill='x', padx=5, pady=10)
        
        # URL del producto (clickeable)
        url_producto_frame = ttk.Frame(urls_frame)
        url_producto_frame.pack(fill='x', padx=5, pady=2)
        
        ttk.Label(url_producto_frame, text="URL Producto:").pack(side='left')
        self.url_producto = ttk.Entry(url_producto_frame, width=35)
        self.url_producto.pack(side='left', padx=5)
        
        self.btn_url_producto = ttk.Button(url_producto_frame, text="🔗", 
                                          width=3, command=self.abrir_url_producto)
        self.btn_url_producto.pack(side='left')
        
        # URL Colnet (clickeable) - AHORA EN INFORMACIÓN BÁSICA
        url_colnet_frame = ttk.Frame(urls_frame)
        url_colnet_frame.pack(fill='x', padx=5, pady=2)
        
        ttk.Label(url_colnet_frame, text="URL Colnet:").pack(side='left')
        self.url_colnet = ttk.Entry(url_colnet_frame, width=35)
        self.url_colnet.pack(side='left', padx=5)
        
        self.btn_url_colnet = ttk.Button(url_colnet_frame, text="🔗", 
                                        width=3, command=self.abrir_url_colnet)
        self.btn_url_colnet.pack(side='left')
        
        # Configurar grid weights
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)
        parent.columnconfigure(2, weight=0)
    
    def crear_pestana_colnet(self, parent):
        """Crear pestaña para datos de Colnet"""
        # Frame principal con scroll
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True)
        
        # Crear canvas y scrollbar
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas y scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Contenido de datos Colnet
        row = 0
        
        # Botón para importar datos de Colnet
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=10, sticky='ew')
        row += 1
        
        self.btn_importar_colnet = ttk.Button(btn_frame, text="📥 Importar datos de Colnet", 
                                             command=self.importar_datos_colnet)
        self.btn_importar_colnet.pack(side='left', padx=5)
        
        self.btn_buscar_colnet = ttk.Button(btn_frame, text="🔍 Buscar en Colnet", 
                                           command=self.buscar_en_colnet)
        self.btn_buscar_colnet.pack(side='left', padx=5)
        
        # Campos de datos Colnet organizados en grupos
        
        # Grupo 1: Información básica Colnet
        grupo1 = ttk.LabelFrame(scrollable_frame, text="Información Básica Colnet")
        grupo1.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        ttk.Label(grupo1, text="Nombre Colnet:").grid(row=0, column=0, padx=5, pady=2, sticky='e')
        self.colnet_nombre = ttk.Entry(grupo1, width=40)
        self.colnet_nombre.grid(row=0, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo1, text="Serie:").grid(row=1, column=0, padx=5, pady=2, sticky='e')
        self.colnet_serie = ttk.Entry(grupo1, width=40)
        self.colnet_serie.grid(row=1, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo1, text="Código catálogo:").grid(row=2, column=0, padx=5, pady=2, sticky='e')
        self.colnet_codigo_catalogo = ttk.Entry(grupo1, width=40)
        self.colnet_codigo_catalogo.grid(row=2, column=1, padx=5, pady=2, sticky='w')
        
        # Grupo 2: Fechas y valores
        grupo2 = ttk.LabelFrame(scrollable_frame, text="Fechas y Valores")
        grupo2.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        ttk.Label(grupo2, text="Fecha emisión:").grid(row=0, column=0, padx=5, pady=2, sticky='e')
        self.colnet_fecha_emision = ttk.Entry(grupo2, width=20)
        self.colnet_fecha_emision.grid(row=0, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo2, text="Fecha caducidad:").grid(row=0, column=2, padx=5, pady=2, sticky='e')
        self.colnet_fecha_caducidad = ttk.Entry(grupo2, width=20)
        self.colnet_fecha_caducidad.grid(row=0, column=3, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo2, text="Valor facial:").grid(row=1, column=0, padx=5, pady=2, sticky='e')
        self.colnet_valor_facial = ttk.Entry(grupo2, width=15)
        self.colnet_valor_facial.grid(row=1, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo2, text="Moneda:").grid(row=1, column=2, padx=5, pady=2, sticky='e')
        self.colnet_moneda = ttk.Entry(grupo2, width=15)
        self.colnet_moneda.grid(row=1, column=3, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo2, text="Tiraje:").grid(row=2, column=0, padx=5, pady=2, sticky='e')
        self.colnet_tiraje = ttk.Entry(grupo2, width=15)
        self.colnet_tiraje.grid(row=2, column=1, padx=5, pady=2, sticky='w')
        
        # Grupo 3: Características técnicas
        grupo3 = ttk.LabelFrame(scrollable_frame, text="Características Técnicas")
        grupo3.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        ttk.Label(grupo3, text="Espesor:").grid(row=0, column=0, padx=5, pady=2, sticky='e')
        self.colnet_espesor = ttk.Entry(grupo3, width=10)
        self.colnet_espesor.grid(row=0, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo3, text="Altura:").grid(row=0, column=2, padx=5, pady=2, sticky='e')
        self.colnet_altura = ttk.Entry(grupo3, width=10)
        self.colnet_altura.grid(row=0, column=3, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo3, text="Formato:").grid(row=1, column=0, padx=5, pady=2, sticky='e')
        self.colnet_formato = ttk.Entry(grupo3, width=15)
        self.colnet_formato.grid(row=1, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo3, text="Perforación:").grid(row=1, column=2, padx=5, pady=2, sticky='e')
        self.colnet_perforacion = ttk.Entry(grupo3, width=15)
        self.colnet_perforacion.grid(row=1, column=3, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo3, text="Impresión:").grid(row=2, column=0, padx=5, pady=2, sticky='e')
        self.colnet_impresion = ttk.Entry(grupo3, width=15)
        self.colnet_impresion.grid(row=2, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo3, text="Papel:").grid(row=2, column=2, padx=5, pady=2, sticky='e')
        self.colnet_papel = ttk.Entry(grupo3, width=15)
        self.colnet_papel.grid(row=2, column=3, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo3, text="Marca agua:").grid(row=3, column=0, padx=5, pady=2, sticky='e')
        self.colnet_marca_agua = ttk.Entry(grupo3, width=15)
        self.colnet_marca_agua.grid(row=3, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo3, text="Goma:").grid(row=3, column=2, padx=5, pady=2, sticky='e')
        self.colnet_goma = ttk.Entry(grupo3, width=15)
        self.colnet_goma.grid(row=3, column=3, padx=5, pady=2, sticky='w')
        
        # Grupo 4: Diseño y colores
        grupo4 = ttk.LabelFrame(scrollable_frame, text="Diseño y Colores")
        grupo4.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        ttk.Label(grupo4, text="Colores:").grid(row=0, column=0, padx=5, pady=2, sticky='e')
        self.colnet_colores = ttk.Entry(grupo4, width=30)
        self.colnet_colores.grid(row=0, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo4, text="Diseñador:").grid(row=1, column=0, padx=5, pady=2, sticky='e')
        self.colnet_disenador = ttk.Entry(grupo4, width=30)
        self.colnet_disenador.grid(row=1, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo4, text="Impresor:").grid(row=2, column=0, padx=5, pady=2, sticky='e')
        self.colnet_impresor = ttk.Entry(grupo4, width=30)
        self.colnet_impresor.grid(row=2, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo4, text="Temas:").grid(row=3, column=0, padx=5, pady=2, sticky='e')
        self.colnet_temas = ttk.Entry(grupo4, width=30)
        self.colnet_temas.grid(row=3, column=1, padx=5, pady=2, sticky='w')
        
        # Grupo 5: Códigos de catálogo
        grupo5 = ttk.LabelFrame(scrollable_frame, text="Códigos de Catálogo")
        grupo5.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        ttk.Label(grupo5, text="Ord Mi:").grid(row=0, column=0, padx=5, pady=2, sticky='e')
        self.colnet_ord_mi = ttk.Entry(grupo5, width=15)
        self.colnet_ord_mi.grid(row=0, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo5, text="Ord Sn:").grid(row=0, column=2, padx=5, pady=2, sticky='e')
        self.colnet_ord_sn = ttk.Entry(grupo5, width=15)
        self.colnet_ord_sn.grid(row=0, column=3, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo5, text="Ord Yt:").grid(row=1, column=0, padx=5, pady=2, sticky='e')
        self.colnet_ord_yt = ttk.Entry(grupo5, width=15)
        self.colnet_ord_yt.grid(row=1, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo5, text="Ord Sg:").grid(row=1, column=2, padx=5, pady=2, sticky='e')
        self.colnet_ord_sg = ttk.Entry(grupo5, width=15)
        self.colnet_ord_sg.grid(row=1, column=3, padx=5, pady=2, sticky='w')
        
        # Grupo 6: Notas y enlaces
        grupo6 = ttk.LabelFrame(scrollable_frame, text="Notas y Enlaces")
        grupo6.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        ttk.Label(grupo6, text="Enlace Colnet:").grid(row=0, column=0, padx=5, pady=2, sticky='e')
        self.colnet_enlace = ttk.Entry(grupo6, width=40)
        self.colnet_enlace.grid(row=0, column=1, padx=5, pady=2, sticky='w')
        
        ttk.Label(grupo6, text="Nota pública:").grid(row=1, column=0, padx=5, pady=2, sticky='e')
        self.colnet_nota_publica = ttk.Entry(grupo6, width=40)
        self.colnet_nota_publica.grid(row=1, column=1, padx=5, pady=2, sticky='w')
        
        # Grupo 7: Descripción Colnet
        grupo7 = ttk.LabelFrame(scrollable_frame, text="Descripción Colnet")
        grupo7.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        self.colnet_descripcion = scrolledtext.ScrolledText(grupo7, width=80, height=6)
        self.colnet_descripcion.pack(padx=5, pady=5, fill='both', expand=True)
        
        # Fecha de importación
        fecha_frame = ttk.Frame(scrollable_frame)
        fecha_frame.grid(row=row, column=0, columnspan=2, pady=10, sticky='ew')
        
        ttk.Label(fecha_frame, text="Fecha importación:").pack(side='left', padx=5)
        self.colnet_fecha_importacion = ttk.Label(fecha_frame, text="No importado", foreground="gray")
        self.colnet_fecha_importacion.pack(side='left', padx=5)
    
    def crear_botones_navegacion(self, parent):
        """Crear barra de botones de navegación - VACÍA, botones creados desde main.py"""
        nav_frame = ttk.Frame(parent)
        nav_frame.pack(fill='x', padx=10, pady=5)
    
        # Los botones se crearán desde main.py para evitar duplicación
        # Este frame solo sirve como contenedor
        return nav_frame        

    def ir_a_gestionar_ejemplares(self):
        """Ir a la pestaña de colección para gestionar ejemplares"""
        if self.sello_actual:
            # Cambiar a pestaña de colección
            app = self.winfo_toplevel()
            if hasattr(app, 'notebook'):
                app.notebook.select(1)  # Índice de la pestaña "Mi Colección"
                
                # Seleccionar este sello en el combobox
                if hasattr(app, 'combo_sellos_coleccion'):
                    sellos = self.db.obtener_todos_sellos()
                    for i, sello in enumerate(sellos):
                        if sello['ID'] == self.sello_actual['ID']:
                            app.combo_sellos_coleccion.current(i)
                            app.on_sello_coleccion_selected(None)
                            break

    def agregar_imagen_archivo(self):
        """Agregar imagen desde archivo"""
        if not self.sello_actual:
            messagebox.showwarning("Advertencia", "Primero guarde los datos del sello")
            return
    
        # Verificar si el gestor de imágenes está disponible
        if not hasattr(self, 'imagenes_sello_manager') or self.imagenes_sello_manager is None:
            messagebox.showwarning("Funcionalidad no disponible", 
                                  "El gestor de imágenes de sellos no está disponible.")
            return
    
        id_imagen = self.imagenes_sello_manager.agregar_imagen_desde_archivo(self.sello_actual['ID'])
        if id_imagen:
            self.actualizar_miniaturas()
            messagebox.showinfo("Éxito", "Imagen agregada correctamente")

    def agregar_imagen_url(self):
        """Agregar imagen desde URL"""
        if not self.sello_actual:
            messagebox.showwarning("Advertencia", "Primero guarde los datos del sello")
            return
    
        from imagenes_sello_manager import ImagenesSelloManager
        imagenes_manager = ImagenesSelloManager(self.db, self.image_manager)
    
        id_imagen = imagenes_manager.agregar_imagen_desde_url(self.sello_actual['ID'])
        if id_imagen:
            self.actualizar_miniaturas()
            messagebox.showinfo("Éxito", "Imagen agregada correctamente")

    def actualizar_miniaturas(self):
        """Actualizar la visualización de miniaturas"""
        if not self.sello_actual:
            return
    
        # Verificar si el gestor de imágenes está disponible
        if self.imagenes_sello_manager is None:
            # Intentar importar nuevamente
            try:
                from imagenes_sello_manager import ImagenesSelloManager
                self.imagenes_sello_manager = ImagenesSelloManager(self.db, self.image_manager)
            except ImportError:
                # Mostrar mensaje de que la funcionalidad no está disponible
                for widget in self.miniaturas_frame.winfo_children():
                    widget.destroy()
            
                ttk.Label(self.miniaturas_frame, 
                         text="Gestor de imágenes no disponible.\n\n"
                              "Asegúrese de que el archivo 'imagenes_sello_manager.py'\n"
                              "esté en la misma carpeta.",
                         foreground="gray", justify="center").pack(expand=True)
                self.lbl_info_imagenes.config(text="Gestor no disponible")
                return
    
        # Limpiar frame de miniaturas
        for widget in self.miniaturas_frame.winfo_children():
            widget.destroy()
    
        # Obtener imágenes del sello
        imagenes = self.imagenes_sello_manager.obtener_imagenes_sello(self.sello_actual['ID'])
    
        # Si no hay imágenes, mostrar mensaje
        if not imagenes:
            ttk.Label(self.miniaturas_frame, 
                     text="No hay imágenes para este sello.\n\n"
                          "Use los botones 'Desde archivo' o 'Desde URL'\n"
                          "para agregar imágenes.",
                     foreground="gray", justify="center").pack(expand=True)
            self.lbl_info_imagenes.config(text="0 imágenes")
            return
    
        # Organizar en grid
        row, col = 0, 0
        max_cols = 4
    
        for i, imagen in enumerate(imagenes):
            # Crear frame para cada miniatura
            miniatura_frame = ttk.LabelFrame(self.miniaturas_frame, padding=5)
            miniatura_frame.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
        
            # Cargar miniatura
            ruta_imagen = imagen.get('Ruta_imagen', '')
            nombre_archivo = imagen.get('Nombre_archivo', '')
            descripcion = imagen.get('Descripcion_imagen', '')
            es_principal = imagen.get('Es_principal', False)
        
            # Crear miniatura
            try:
                photo = self.imagenes_sello_manager.obtener_miniatura(ruta_imagen, size=(120, 120))
            
                if photo:
                    # Etiqueta con la imagen
                    lbl_imagen = ttk.Label(miniatura_frame, image=photo)
                    lbl_imagen.image = photo  # Mantener referencia
                    lbl_imagen.pack()
            
                    # Hacer clicable para ampliar
                    lbl_imagen.bind('<Button-1>', 
                        lambda e, r=ruta_imagen, t=nombre_archivo: 
                        self.imagenes_sello_manager.abrir_imagen_ampliada(self, r, t))
                else:
                    lbl_imagen = ttk.Label(miniatura_frame, text="Imagen\nno disponible", 
                                          foreground="gray", justify="center")
                    lbl_imagen.pack()
            
            except Exception as e:
                print(f"Error cargando miniatura: {e}")
                # Mostrar placeholder
                lbl_imagen = ttk.Label(miniatura_frame, text="Imagen\nno disponible", 
                                      foreground="gray", justify="center")
                lbl_imagen.pack()
        
            # Información
            info_text = nombre_archivo[:15] + ('...' if len(nombre_archivo) > 15 else '')
            if descripcion:
                info_text += f"\n{descripcion[:20]}..."
            if es_principal:
                info_text += "\n⭐ PRINCIPAL"
        
            lbl_info = ttk.Label(miniatura_frame, text=info_text, wraplength=100)
            lbl_info.pack()
        
            # Botones de acción
            btn_frame = ttk.Frame(miniatura_frame)
            btn_frame.pack(pady=2)
        
            # Botón para establecer como principal
            if not es_principal:
                ttk.Button(btn_frame, text="⭐", width=3,
                          command=lambda img_id=imagen['ID_Imagen']: 
                          self.establecer_imagen_principal(img_id)).pack(side='left', padx=1)
        
            # Botón para eliminar
            ttk.Button(btn_frame, text="🗑️", width=3,
                      command=lambda img_id=imagen['ID_Imagen']: 
                      self.eliminar_imagen(img_id)).pack(side='left', padx=1)
        
            # Botón para ver detalles
            ttk.Button(btn_frame, text="👁️", width=3,
                      command=lambda r=ruta_imagen, n=nombre_archivo: 
                      self.ver_imagen(r, n)).pack(side='left', padx=1)
        
            # Actualizar columnas
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
    
        # Actualizar información
        self.lbl_info_imagenes.config(text=f"{len(imagenes)} imágenes")
    
        # Configurar grid weights
        for i in range(max_cols):
            self.miniaturas_frame.columnconfigure(i, weight=1)

    def establecer_imagen_principal(self, id_imagen):
        """Establecer una imagen como principal"""
        if not self.sello_actual:
            return
    
        from imagenes_sello_manager import ImagenesSelloManager
        imagenes_manager = ImagenesSelloManager(self.db, self.image_manager)
    
        if imagenes_manager.establecer_imagen_principal(id_imagen, self.sello_actual['ID']):
            self.actualizar_miniaturas()
            messagebox.showinfo("Éxito", "Imagen establecida como principal")
            # Actualizar imagen principal en la pestaña básica
            self.mostrar_imagen()

    def eliminar_imagen(self, id_imagen):
        """Eliminar una imagen"""
        if not self.sello_actual:
            return
    
        from imagenes_sello_manager import ImagenesSelloManager
        imagenes_manager = ImagenesSelloManager(self.db, self.image_manager)
    
        if imagenes_manager.eliminar_imagen(id_imagen, self.sello_actual['ID']):
            self.actualizar_miniaturas()
            messagebox.showinfo("Éxito", "Imagen eliminada")


    # ================ MÉTODOS NUEVOS AGREGADOS ================
    
    def cargar_sello(self, index):
        """Cargar un sello por índice"""
        try:
            print(f"\n=== DEBUG cargar_sello({index}) ===")
            
            # Obtener todos los sellos
            sellos = self.db.obtener_todos_sellos()
            print(f"Total de sellos obtenidos: {len(sellos)}")
            
            if len(sellos) == 0:
                print("ERROR: No hay sellos en la base de datos")
                self.limpiar_formulario()
                return
                
            if index < 0 or index >= len(sellos):
                print(f"ERROR: Índice {index} fuera de rango (0-{len(sellos)-1})")
                index = 0  # Corregir a índice 0
                
            self.current_index = index
            self.sello_actual = sellos[index]
            
            print(f"Sello cargado - ID: {self.sello_actual.get('ID')}")
            print(f"Título: {self.sello_actual.get('Título')}")
            print(f"País: {self.sello_actual.get('País')}")
            
            # Mostrar datos en formulario
            self.mostrar_datos()
            
            # Mostrar imagen
            self.mostrar_imagen()
            
            print("=== FIN DEBUG ===\n")
            
        except Exception as e:
            print(f"ERROR en cargar_sello: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"No se pudo cargar el sello: {e}")
    
    def mostrar_datos(self):
        """Mostrar datos del sello actual en el formulario"""
        if not self.sello_actual:
            print("DEBUG: No hay sello actual para mostrar")
            return
        
        # DEBUG: Mostrar todas las claves disponibles
        print(f"DEBUG: Claves en sello_actual: {list(self.sello_actual.keys())}")
        
        # Mapeo de campos - usar exactamente los mismos nombres que en database.py
        campos = {
            'Título': self.titulo,
            'Número_sello': self.numero_sello,
            'Año_Emisión': self.ano_emision,
            'País': self.pais,
            'Época_Grupo': self.epoca_grupo,
            'Edifil': self.edifil,
            'URL_producto': self.url_producto,
            'URL_colnet': self.url_colnet,
        }
        
        print("DEBUG: Estableciendo valores en formulario:")
        
        # Limpiar y llenar campos
        for campo, widget in campos.items():
            if campo in self.sello_actual:
                valor = self.sello_actual.get(campo, '')
                if pd.isna(valor):
                    valor = ''
                
                print(f"  {campo}: '{valor}'")
                
                if isinstance(widget, ttk.Entry):
                    widget.delete(0, tk.END)
                    widget.insert(0, str(valor))
                elif isinstance(widget, ttk.Combobox):
                    widget.set(str(valor))
            else:
                print(f"  ADVERTENCIA: Campo '{campo}' no encontrado en sello_actual")
        
        # Campos de texto multilínea
        descripcion = str(self.sello_actual.get('Descripción', ''))
        if pd.isna(descripcion):
            descripcion = ''
        self.descripcion.delete(1.0, tk.END)
        self.descripcion.insert(1.0, descripcion)
        
        ficha = str(self.sello_actual.get('Ficha_técnica', ''))
        if pd.isna(ficha):
            ficha = ''
        self.ficha_tecnica.delete(1.0, tk.END)
        self.ficha_tecnica.insert(1.0, ficha)
        
        # Mostrar datos Colnet
        self.mostrar_datos_colnet()
    
    def mostrar_imagen(self):
        """Mostrar imagen del sello actual"""
        if not self.sello_actual:
            self.canvas_imagen.delete("all")
            self.canvas_imagen.create_text(150, 200, text="Sin imagen", 
                                          fill="black", font=("Arial", 12))
            return
        
        nombre_imagen = self.sello_actual.get('Imagen', '')
        pais = self.sello_actual.get('País', '')
        año = self.sello_actual.get('Año_Emisión', '')
        
        print(f"DEBUG: Buscando imagen: '{nombre_imagen}', País: '{pais}', Año: '{año}'")
        
        if nombre_imagen and str(nombre_imagen).strip() != '':
            ruta = self.image_manager.obtener_ruta_imagen(pais, año, str(nombre_imagen))
            if ruta and os.path.exists(ruta):
                try:
                    # Cargar imagen
                    self.imagen_actual = Image.open(ruta)
                    
                    # Calcular tamaño para ajustar al canvas
                    img_width, img_height = self.imagen_actual.size
                    canvas_width = 290
                    canvas_height = 390
                    
                    # Calcular ratio de escalado
                    ratio = min(canvas_width / img_width, canvas_height / img_height)
                    new_width = int(img_width * ratio)
                    new_height = int(img_height * ratio)
                    
                    # Redimensionar manteniendo aspect ratio
                    imagen_redim = self.imagen_actual.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    
                    # Convertir para tkinter
                    self.photo_image = ImageTk.PhotoImage(imagen_redim)
                    
                    # Limpiar canvas y mostrar imagen
                    self.canvas_imagen.delete("all")
                    x_center = 150
                    y_center = 200
                    self.canvas_imagen.create_image(x_center, y_center, 
                                                   anchor='center', 
                                                   image=self.photo_image)
                    
                    # Guardar ruta para zoom
                    self.ruta_imagen_actual = ruta
                    
                    print(f"DEBUG: Imagen cargada: {ruta}")
                    
                except Exception as e:
                    print(f"Error cargando imagen: {e}")
                    self.canvas_imagen.delete("all")
                    self.canvas_imagen.create_text(150, 200, text="Error cargando imagen", 
                                                  fill="red", font=("Arial", 12))
            else:
                print(f"DEBUG: Imagen no encontrada: {nombre_imagen}")
                self.canvas_imagen.delete("all")
                self.canvas_imagen.create_text(150, 200, text="Imagen no encontrada", 
                                              fill="orange", font=("Arial", 12))
                self.ruta_imagen_actual = None
        else:
            print("DEBUG: No hay nombre de imagen en el registro")
            self.canvas_imagen.delete("all")
            self.canvas_imagen.create_text(150, 200, text="Sin imagen", 
                                          fill="gray", font=("Arial", 12))
            self.ruta_imagen_actual = None

    def ver_imagen(self, ruta_imagen, titulo):
        """Ver imagen en ventana de zoom"""
        if not ruta_imagen or not os.path.exists(ruta_imagen):
            messagebox.showwarning("Advertencia", "La imagen no existe")
            return
        
        try:
            if ZoomWindow:
                ZoomWindow(self, ruta_imagen, titulo)
            else:
                messagebox.showinfo("Zoom", "La funcionalidad de zoom no está disponible")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la imagen: {e}")
    
    def mostrar_datos_colnet(self):
        """Mostrar datos de Colnet del sello actual"""
        if not self.sello_actual:
            return
        
        sello = self.sello_actual
        
        # Mapeo de campos Colnet
        campos_colnet = {
            'colnet_nombre': self.colnet_nombre,
            'colnet_serie': self.colnet_serie,
            'colnet_codigo_catalogo': self.colnet_codigo_catalogo,
            'colnet_fecha_emision': self.colnet_fecha_emision,
            'colnet_fecha_caducidad': self.colnet_fecha_caducidad,
            'colnet_espesor': self.colnet_espesor,
            'colnet_altura': self.colnet_altura,
            'colnet_marca_agua': self.colnet_marca_agua,
            'colnet_formato': self.colnet_formato,
            'colnet_perforacion': self.colnet_perforacion,
            'colnet_impresion': self.colnet_impresion,
            'colnet_papel': self.colnet_papel,
            'colnet_goma': self.colnet_goma,
            'colnet_ord_mi': self.colnet_ord_mi,
            'colnet_ord_sn': self.colnet_ord_sn,
            'colnet_ord_yt': self.colnet_ord_yt,
            'colnet_ord_sg': self.colnet_ord_sg,
            'colnet_moneda': self.colnet_moneda,
            'colnet_valor_facial': self.colnet_valor_facial,
            'colnet_tiraje': self.colnet_tiraje,
            'colnet_colores': self.colnet_colores,
            'colnet_disenador': self.colnet_disenador,
            'colnet_impresor': self.colnet_impresor,
            'colnet_temas': self.colnet_temas,
            'colnet_enlace': self.colnet_enlace,
            'colnet_nota_publica': self.colnet_nota_publica,
        }
        
        # Llenar campos de Colnet
        for campo_db, widget in campos_colnet.items():
            if campo_db in sello and widget is not None:
                valor = sello.get(campo_db, '')
                if pd.isna(valor):
                    valor = ''
                
                if isinstance(widget, ttk.Entry):
                    widget.delete(0, tk.END)
                    widget.insert(0, str(valor))
        
        # Descripción Colnet
        if 'colnet_descripcion_colnet' in sello and hasattr(self, 'colnet_descripcion'):
            valor = sello.get('colnet_descripcion_colnet', '')
            if pd.isna(valor):
                valor = ''
            self.colnet_descripcion.delete(1.0, tk.END)
            self.colnet_descripcion.insert(1.0, str(valor))
        
        # Fecha de importación
        if 'colnet_fecha_importacion' in sello:
            valor = sello.get('colnet_fecha_importacion', '')
            if pd.isna(valor):
                valor = 'No importado'
            self.colnet_fecha_importacion.config(text=str(valor), foreground="black")
        else:
            self.colnet_fecha_importacion.config(text="No importado", foreground="gray")
    
    def limpiar_campos_colnet(self):
        """Limpiar todos los campos de Colnet"""
        campos_colnet = [
            self.colnet_nombre, self.colnet_serie, self.colnet_codigo_catalogo,
            self.colnet_fecha_emision, self.colnet_fecha_caducidad, self.colnet_espesor,
            self.colnet_altura, self.colnet_marca_agua, self.colnet_formato,
            self.colnet_perforacion, self.colnet_impresion, self.colnet_papel,
            self.colnet_goma, self.colnet_ord_mi, self.colnet_ord_sn,
            self.colnet_ord_yt, self.colnet_ord_sg, self.colnet_moneda,
            self.colnet_valor_facial, self.colnet_tiraje, self.colnet_colores,
            self.colnet_disenador, self.colnet_impresor, self.colnet_temas,
            self.colnet_enlace, self.colnet_nota_publica
        ]
        
        for campo in campos_colnet:
            if isinstance(campo, ttk.Entry):
                campo.delete(0, tk.END)
        
        if hasattr(self, 'colnet_descripcion'):
            self.colnet_descripcion.delete(1.0, tk.END)
        
        self.colnet_fecha_importacion.config(text="No importado", foreground="gray")
    
    def importar_datos_colnet(self):
        """Importar datos de Colnet para el sello actual"""
        if not self.sello_actual:
            messagebox.showwarning("Advertencia", "Primero guarde los datos del sello")
            return
        
        if not self.colnet_importer:
            messagebox.showerror("Error", "Importador de Colnet no configurado")
            return
        
        # Buscar por Edifil
        edifil = self.edifil.get().strip()
        datos_colnet = None
        
        if edifil:
            datos_colnet = self.colnet_importer.buscar_por_edifil(edifil)
        
        # Si no se encuentra por Edifil, buscar por título, país y año
        if not datos_colnet:
            titulo = self.titulo.get().strip()
            pais = self.pais.get().strip()
            año = self.ano_emision.get().strip()
            
            if titulo and pais:
                datos_colnet = self.colnet_importer.buscar_por_titulo_pais_año(titulo, pais, año)
        
        if datos_colnet:
            # Mapear datos
            datos_mapeados = self.colnet_importer.mapear_datos_colnet(datos_colnet)
            
            # Actualizar en base de datos
            try:
                sello_id = self.sello_actual.get('ID')
                if sello_id:
                    if self.colnet_importer.actualizar_sello_con_colnet(self.db, sello_id, datos_mapeados):
                        # Actualizar sello actual
                        self.sello_actual.update(datos_mapeados)
                        
                        # Mostrar datos en el formulario
                        self.mostrar_datos_colnet()
                        
                        # Actualizar URL de Colnet en información básica si existe
                        if 'colnet_enlace' in datos_mapeados and datos_mapeados['colnet_enlace']:
                            self.url_colnet.delete(0, tk.END)
                            self.url_colnet.insert(0, datos_mapeados['colnet_enlace'])
                        
                        messagebox.showinfo("Éxito", "Datos de Colnet importados correctamente")
                    else:
                        messagebox.showerror("Error", "Error al guardar datos de Colnet en la base de datos")
                else:
                    messagebox.showwarning("Advertencia", "Primero guarde el sello para tener un ID")
            except Exception as e:
                messagebox.showerror("Error", f"Error al actualizar: {e}")
        else:
            messagebox.showwarning("No encontrado", 
                f"No se encontraron datos de Colnet para:\n"
                f"Edifil: {edifil if edifil else 'No proporcionado'}\n"
                f"Título: {self.titulo.get()}\n"
                f"País: {self.pais.get()}")
    
    def buscar_en_colnet(self):
        """Buscar datos en Colnet sin importar automáticamente"""
        if not self.colnet_importer:
            messagebox.showerror("Error", "Importador de Colnet no configurado")
            return
        
        # Crear ventana de búsqueda
        self.ventana_busqueda = tk.Toplevel(self)
        self.ventana_busqueda.title("Buscar en Colnet")
        self.ventana_busqueda.geometry("600x400")
        
        # Frame principal
        main_frame = ttk.Frame(self.ventana_busqueda)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Criterios de búsqueda
        ttk.Label(main_frame, text="Buscar por:").grid(row=0, column=0, columnspan=2, pady=5, sticky='w')
        
        ttk.Label(main_frame, text="Edifil:").grid(row=1, column=0, padx=5, pady=2, sticky='e')
        busqueda_edifil = ttk.Entry(main_frame, width=20)
        busqueda_edifil.grid(row=1, column=1, padx=5, pady=2, sticky='w')
        busqueda_edifil.insert(0, self.edifil.get())
        
        ttk.Label(main_frame, text="Título:").grid(row=2, column=0, padx=5, pady=2, sticky='e')
        busqueda_titulo = ttk.Entry(main_frame, width=30)
        busqueda_titulo.grid(row=2, column=1, padx=5, pady=2, sticky='w')
        busqueda_titulo.insert(0, self.titulo.get())
        
        ttk.Label(main_frame, text="País:").grid(row=3, column=0, padx=5, pady=2, sticky='e')
        busqueda_pais = ttk.Entry(main_frame, width=20)
        busqueda_pais.grid(row=3, column=1, padx=5, pady=2, sticky='w')
        busqueda_pais.insert(0, self.pais.get())
        
        # Resultados
        resultado_frame = ttk.LabelFrame(main_frame, text="Resultados")
        resultado_frame.grid(row=4, column=0, columnspan=2, padx=5, pady=10, sticky='nsew')
        
        resultado_text = scrolledtext.ScrolledText(resultado_frame, width=70, height=10)
        resultado_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        def realizar_busqueda():
            resultado_text.delete(1.0, tk.END)
            
            # Buscar por Edifil
            edifil_busqueda = busqueda_edifil.get().strip()
            datos = None
            
            if edifil_busqueda:
                datos = self.colnet_importer.buscar_por_edifil(edifil_busqueda)
            
            # Si no, buscar por otros criterios
            if not datos:
                titulo_busqueda = busqueda_titulo.get().strip()
                pais_busqueda = busqueda_pais.get().strip()
                
                if titulo_busqueda or pais_busqueda:
                    datos = self.colnet_importer.buscar_por_titulo_pais_año(
                        titulo_busqueda, pais_busqueda, None
                    )
            
            if datos:
                # Mostrar datos encontrados
                resultado_text.insert(1.0, "DATOS ENCONTRADOS:\n\n")
                for key, value in datos.items():
                    if not pd.isna(value) and str(value).strip():
                        resultado_text.insert(tk.END, f"{key}: {value}\n")
                
                # Botón para importar estos datos
                ttk.Button(main_frame, text="Importar estos datos", 
                          command=lambda: self.importar_datos_especificos(datos)).grid(
                          row=5, column=0, columnspan=2, pady=10)
            else:
                resultado_text.insert(1.0, "No se encontraron datos con los criterios proporcionados.")
        
        # Botones
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="🔍 Buscar", command=realizar_busqueda).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Cerrar", command=self.ventana_busqueda.destroy).pack(side='left', padx=5)
    
    def importar_datos_especificos(self, datos_colnet):
        """Importar datos específicos de Colnet"""
        if datos_colnet and self.sello_actual:
            datos_mapeados = self.colnet_importer.mapear_datos_colnet(datos_colnet)
            
            try:
                sello_id = self.sello_actual.get('ID')
                if sello_id:
                    if self.colnet_importer.actualizar_sello_con_colnet(self.db, sello_id, datos_mapeados):
                        self.sello_actual.update(datos_mapeados)
                        self.mostrar_datos_colnet()
                        
                        # Actualizar URL de Colnet en información básica si existe
                        if 'colnet_enlace' in datos_mapeados and datos_mapeados['colnet_enlace']:
                            self.url_colnet.delete(0, tk.END)
                            self.url_colnet.insert(0, datos_mapeados['colnet_enlace'])
                        
                        self.ventana_busqueda.destroy()
                        messagebox.showinfo("Éxito", "Datos de Colnet importados correctamente")
                    else:
                        messagebox.showerror("Error", "Error al guardar datos de Colnet")
                else:
                    messagebox.showwarning("Advertencia", "Primero guarde el sello para tener un ID")
            except Exception as e:
                messagebox.showerror("Error", f"Error al importar: {e}")
    
    def guardar(self):
        """Guardar datos del formulario (incluyendo datos Colnet editados manualmente)"""
        try:
            # Recoger URL de Colnet (puede venir de información básica o pestaña Colnet)
            url_colnet_valor = self.url_colnet.get()
            if not url_colnet_valor and hasattr(self, 'colnet_enlace'):
                url_colnet_valor = self.colnet_enlace.get()
            
            # Recoger datos básicos
            datos_basicos = {
                'Título': self.titulo.get(),
                'Número_sello': self.numero_sello.get(),
                'Año_Emisión': self.ano_emision.get(),
                'País': self.pais.get(),
                'Época_Grupo': self.epoca_grupo.get(),
                'Edifil': self.edifil.get(),
                'Descripción': self.descripcion.get(1.0, tk.END).strip(),
                'Ficha_técnica': self.ficha_tecnica.get(1.0, tk.END).strip(),
                'URL_producto': self.url_producto.get(),
                'URL_colnet': url_colnet_valor,
                'colnet_enlace': url_colnet_valor  # También guardar en campo específico
            }
            
            # Recoger datos Colnet editados manualmente
            datos_colnet_editados = {
                'colnet_nombre': self.colnet_nombre.get(),
                'colnet_serie': self.colnet_serie.get(),
                'colnet_codigo_catalogo': self.colnet_codigo_catalogo.get(),
                'colnet_fecha_emision': self.colnet_fecha_emision.get(),
                'colnet_fecha_caducidad': self.colnet_fecha_caducidad.get(),
                'colnet_espesor': self.colnet_espesor.get(),
                'colnet_altura': self.colnet_altura.get(),
                'colnet_marca_agua': self.colnet_marca_agua.get(),
                'colnet_formato': self.colnet_formato.get(),
                'colnet_perforacion': self.colnet_perforacion.get(),
                'colnet_impresion': self.colnet_impresion.get(),
                'colnet_papel': self.colnet_papel.get(),
                'colnet_goma': self.colnet_goma.get(),
                'colnet_ord_mi': self.colnet_ord_mi.get(),
                'colnet_ord_sn': self.colnet_ord_sn.get(),
                'colnet_ord_yt': self.colnet_ord_yt.get(),
                'colnet_ord_sg': self.colnet_ord_sg.get(),
                'colnet_moneda': self.colnet_moneda.get(),
                'colnet_valor_facial': self.colnet_valor_facial.get(),
                'colnet_tiraje': self.colnet_tiraje.get(),
                'colnet_colores': self.colnet_colores.get(),
                'colnet_disenador': self.colnet_disenador.get(),
                'colnet_impresor': self.colnet_impresor.get(),
                'colnet_temas': self.colnet_temas.get(),
                'colnet_enlace': url_colnet_valor,  # Usar el valor ya obtenido
                'colnet_nota_publica': self.colnet_nota_publica.get(),
                'colnet_descripcion_colnet': self.colnet_descripcion.get(1.0, tk.END).strip() if hasattr(self, 'colnet_descripcion') else ''
            }
            
            # Combinar datos
            datos_completos = {**datos_basicos, **datos_colnet_editados}
            
            # Validar campos obligatorios
            if not datos_completos['Título']:
                messagebox.showwarning("Advertencia", "El título es obligatorio")
                return False
            if not datos_completos['País']:
                messagebox.showwarning("Advertencia", "El país es obligatorio")
                return False
            
            if self.sello_actual:
                # Actualizar sello existente
                datos_completos['Ultima_actualizacion'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                if self.db.actualizar_sello(self.sello_actual['ID'], datos_completos):
                    self.sello_actual.update(datos_completos)
                    return True
                else:
                    messagebox.showerror("Error", "No se pudo guardar en la base de datos")
                    return False
            else:
                # Nuevo sello
                datos_completos['Fecha_ingreso'] = datetime.now().strftime("%Y-%m-%d")
                datos_completos['Ultima_actualizacion'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                nuevo_id = self.db.agregar_sello(datos_completos)
                if nuevo_id:
                    self.sello_actual = {'ID': nuevo_id}
                    self.sello_actual.update(datos_completos)
                    return True
                else:
                    messagebox.showerror("Error", "No se pudo crear el sello en la base de datos")
                    return False
            
            return False
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}")
            return False
    
    def abrir_url_producto(self):
        """Abrir URL del producto en el navegador"""
        url = self.url_producto.get()
        if url:
            try:
                webbrowser.open(url.strip())
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir la URL:\n{e}")
    
    def abrir_url_colnet(self):
        """Abrir URL de Colnet en el navegador"""
        # Intentar primero desde información básica, luego desde pestaña Colnet
        url = self.url_colnet.get()
        if not url and hasattr(self, 'colnet_enlace'):
            url = self.colnet_enlace.get()
        
        if url:
            try:
                webbrowser.open(url.strip())
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir la URL:\n{e}")
    
    def abrir_zoom(self):
        """Abrir ventana de zoom/lupa"""
        if hasattr(self, 'ruta_imagen_actual') and self.ruta_imagen_actual and os.path.exists(self.ruta_imagen_actual):
            try:
                titulo = self.titulo.get() or f"Sello {self.numero_sello.get()}"
                ZoomWindow(self, self.ruta_imagen_actual, titulo)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir la ventana de zoom:\n{e}")
        else:
            messagebox.showwarning("Advertencia", "No hay imagen para ampliar")
    
    def cargar_imagen_archivo(self):
        """Cargar imagen desde archivo"""
        if not self.sello_actual:
            messagebox.showwarning("Advertencia", "Primero guarde los datos del sello")
            return
        
        pais = self.pais.get()
        año = self.ano_emision.get()
        
        if not pais:
            messagebox.showwarning("Advertencia", "Complete el país primero")
            return
        if not año:
            messagebox.showwarning("Advertencia", "Complete el año de emisión primero")
            return
        
        nombre_imagen = self.image_manager.cargar_desde_archivo(pais, año)
        
        if nombre_imagen:
            # Actualizar en base de datos
            datos = {'Imagen': nombre_imagen}
            if self.db.actualizar_sello(self.sello_actual['ID'], datos):
                # Actualizar sello actual y mostrar
                self.sello_actual['Imagen'] = nombre_imagen
                self.mostrar_imagen()
            else:
                messagebox.showerror("Error", "No se pudo guardar la imagen en la base de datos")
    
    def cargar_imagen_url(self):
        """Cargar imagen desde URL"""
        if not self.sello_actual:
            messagebox.showwarning("Advertencia", "Primero guarde los datos del sello")
            return
        
        # Pedir URL
        url = simpledialog.askstring("URL de imagen", "Ingrese la URL completa de la imagen:")
        
        if url:
            pais = self.pais.get()
            año = self.ano_emision.get()
            
            nombre_imagen = self.image_manager.cargar_desde_url(url, pais, año)
            
            if nombre_imagen:
                datos = {'Imagen': nombre_imagen}
                if self.db.actualizar_sello(self.sello_actual['ID'], datos):
                    self.sello_actual['Imagen'] = nombre_imagen
                    self.mostrar_imagen()
                else:
                    messagebox.showerror("Error", "No se pudo guardar la imagen en la base de datos")
    
    def eliminar(self):
        """Eliminar sello actual"""
        if self.sello_actual:
            respuesta = messagebox.askyesno("Confirmar eliminación", 
                f"¿Está seguro de eliminar el sello:\n{self.sello_actual.get('Título', '')}?\n\n"
                f"Esta acción no se puede deshacer.")
            
            if respuesta:
                if self.db.eliminar_sello(self.sello_actual['ID']):
                    return True
                else:
                    messagebox.showerror("Error", "No se pudo eliminar el sello")
                    return False
        return False
    
    def anterior(self):
        """Navegar al sello anterior"""
        if self.current_index > 0:
            self.cargar_sello(self.current_index - 1)
    
    def siguiente(self):
        """Navegar al siguiente sello"""
        sellos = self.db.obtener_todos_sellos()
        if self.current_index < len(sellos) - 1:
            self.cargar_sello(self.current_index + 1)
    
    def limpiar_formulario(self):
        """Limpiar formulario para nuevo sello"""
        self.sello_actual = None
        self.current_index = -1
        self.ruta_imagen_actual = None
        
        self.titulo.delete(0, tk.END)
        self.numero_sello.delete(0, tk.END)
        self.ano_emision.delete(0, tk.END)
        self.pais.set('')
        self.epoca_grupo.delete(0, tk.END)
        self.edifil.delete(0, tk.END)
        self.descripcion.delete(1.0, tk.END)
        self.ficha_tecnica.delete(1.0, tk.END)
        self.url_producto.delete(0, tk.END)
        self.url_colnet.delete(0, tk.END)
        
        self.limpiar_campos_colnet()
        
        self.canvas_imagen.delete("all")
        self.canvas_imagen.create_text(150, 200, text="Sin imagen", 
                                      fill="gray", font=("Arial", 12))


class ColeccionForm(ttk.Frame):
    def __init__(self, parent, db_manager, image_manager, colnet_importer=None):
        super().__init__(parent)
        self.db = db_manager
        self.image_manager = image_manager
        self.colnet_importer = colnet_importer
        self.sello_actual = None
        self.current_index = 0
        self.imagen_actual = None
        self.photo_image = None
        self.ruta_imagen_actual = None
        
        # Inicializar gestor de imágenes de sellos
        self.imagenes_sello_manager = None
        try:
            from imagenes_sello_manager import ImagenesSelloManager
            self.imagenes_sello_manager = ImagenesSelloManager(db_manager, image_manager)
        except ImportError as e:
            print(f"Advertencia: ImagenesSelloManager no disponible: {e}")
        
        self.crear_widgets()
    
    def crear_widgets(self):
        # Frame para seleccionar sello
        seleccion_frame = ttk.LabelFrame(self, text="Seleccionar Sello")
        seleccion_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(seleccion_frame, text="Sello:").pack(side='left', padx=5)
        
        # Combobox para seleccionar sello
        self.combo_sellos = ttk.Combobox(seleccion_frame, width=50)
        self.combo_sellos.pack(side='left', padx=5)
        self.combo_sellos.bind('<<ComboboxSelected>>', self.on_sello_selected)
        
        # Frame para datos de colección
        datos_frame = ttk.LabelFrame(self, text="Datos de la Colección")
        datos_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Crear notebook para diferentes aspectos
        notebook = ttk.Notebook(datos_frame)
        notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Pestaña 1: Estado y conservación
        tab1 = ttk.Frame(notebook)
        notebook.add(tab1, text="Estado")
        self.crear_pestana_estado(tab1)
        
        # Pestaña 2: Ubicación
        tab2 = ttk.Frame(notebook)
        notebook.add(tab2, text="Ubicación")
        self.crear_pestana_ubicacion(tab2)
        
        # Pestaña 3: Valoración
        tab3 = ttk.Frame(notebook)
        notebook.add(tab3, text="Valoración")
        self.crear_pestana_valoracion(tab3)
        
        # Pestaña 4: Notas
        tab4 = ttk.Frame(notebook)
        notebook.add(tab4, text="Notas")
        self.crear_pestana_notas(tab4)
        
        # Botones
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(btn_frame, text="Guardar", command=self.guardar).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Nuevo Ejemplar", command=self.nuevo_ejemplar).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Eliminar", command=self.eliminar).pack(side='left', padx=5)
        
    def crear_pestana_estado(self, parent):
        # Estado del sello
        estados = ["Nuevo", "Usado", "Sobre primer día", "Hoja bloque", 
                  "Matasellado especial", "Prueba de color"]
        
        ttk.Label(parent, text="Estado:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.estado = ttk.Combobox(parent, values=estados, width=30)
        self.estado.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Conservación
        conservaciones = ["Perfecto", "Con charnela", "Sin charnela", "Doblado", 
                         "Restaurado", "Manchado", "Dentado recortado"]
        
        ttk.Label(parent, text="Conservación:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.conservacion = ttk.Combobox(parent, values=conservaciones, width=30)
        self.conservacion.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Tipo
        tipos = ["Suelto", "Pareja", "Tira", "Pliego", "Bloque de 4", 
                "Sobre", "Carta", "Entero postal"]
        
        ttk.Label(parent, text="Tipo:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.tipo = ttk.Combobox(parent, values=tipos, width=30)
        self.tipo.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Procedencia
        ttk.Label(parent, text="Procedencia:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.procedencia = ttk.Entry(parent, width=40)
        self.procedencia.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Cantidad
        ttk.Label(parent, text="Cantidad:").grid(row=4, column=0, padx=5, pady=5, sticky='e')
        self.cantidad = ttk.Spinbox(parent, from_=1, to=100, width=10)
        self.cantidad.grid(row=4, column=1, padx=5, pady=5, sticky='w')
        self.cantidad.set(1)
    
    def crear_pestana_ubicacion(self, parent):
        # Clasificador
        ttk.Label(parent, text="Clasificador:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.clasificador = ttk.Entry(parent, width=20)
        self.clasificador.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Caja
        ttk.Label(parent, text="Caja:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.caja = ttk.Entry(parent, width=20)
        self.caja.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Página
        ttk.Label(parent, text="Página:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.pagina = ttk.Entry(parent, width=10)
        self.pagina.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Ubicación personalizada
        ttk.Label(parent, text="Ubicación:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.ubicacion = ttk.Entry(parent, width=40)
        self.ubicacion.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Fecha de ingreso
        ttk.Label(parent, text="Fecha ingreso:").grid(row=4, column=0, padx=5, pady=5, sticky='e')
        self.fecha_ingreso = ttk.Entry(parent, width=15)
        self.fecha_ingreso.grid(row=4, column=1, padx=5, pady=5, sticky='w')
    
    def crear_pestana_valoracion(self, parent):
        # Precio de compra
        ttk.Label(parent, text="Precio compra (€):").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.precio_compra = ttk.Entry(parent, width=15)
        self.precio_compra.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Fecha de compra
        ttk.Label(parent, text="Fecha compra:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.fecha_compra = ttk.Entry(parent, width=15)
        self.fecha_compra.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Valor actual
        ttk.Label(parent, text="Valor actual (€):").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.valor_actual = ttk.Entry(parent, width=15)
        self.valor_actual.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Última actualización valor
        ttk.Label(parent, text="Última valoración:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.fecha_valoracion = ttk.Entry(parent, width=15)
        self.fecha_valoracion.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Fuente del valor
        ttk.Label(parent, text="Fuente valor:").grid(row=4, column=0, padx=5, pady=5, sticky='e')
        self.fuente_valor = ttk.Entry(parent, width=30)
        self.fuente_valor.grid(row=4, column=1, padx=5, pady=5, sticky='w')
    
    def crear_pestana_notas(self, parent):
        self.notas = scrolledtext.ScrolledText(parent, width=60, height=15)
        self.notas.pack(fill='both', expand=True, padx=5, pady=5)
    
    def actualizar_datos(self):
        """Actualizar lista de sellos"""
        sellos = self.db.obtener_todos_sellos()
        print(f"DEBUG ColeccionForm: {len(sellos)} sellos encontrados")
        
        opciones = []
        
        for i, sello in enumerate(sellos):
            titulo = sello.get('Título', f'Sin título {i}')
            numero = sello.get('Número_sello', '')
            año = sello.get('Año_Emisión', '')
            texto = f"{numero} - {titulo} ({año})"
            opciones.append(texto)
            print(f"  Opción {i}: {texto}")
        
        self.combo_sellos['values'] = opciones
        
        if opciones:
            self.combo_sellos.current(0)
            self.on_sello_selected(None)
        else:
            print("DEBUG ColeccionForm: No hay opciones para mostrar")
    
    def on_sello_selected(self, event):
        """Cuando se selecciona un sello del combobox"""
        index = self.combo_sellos.current()
        if index >= 0:
            sellos = self.db.obtener_todos_sellos()
            if index < len(sellos):
                sello_id = sellos[index]['ID']
                self.cargar_datos_coleccion(sello_id)
    
    def cargar_datos_coleccion(self, sello_id):
        """Cargar datos de colección para un sello"""
        datos = self.collection_manager.obtener_datos_coleccion(sello_id)
        
        if datos:
            print(f"DEBUG: Cargando datos de colección para sello ID {sello_id}")
            # Llenar campos
            self.estado.set(datos.get('Estado', ''))
            self.conservacion.set(datos.get('Conservacion', ''))
            self.tipo.set(datos.get('Tipo', ''))
            self.procedencia.delete(0, tk.END)
            self.procedencia.insert(0, datos.get('Procedencia', ''))
            
            self.cantidad.delete(0, tk.END)
            self.cantidad.insert(0, str(datos.get('Cantidad', 1)))
            
            self.clasificador.delete(0, tk.END)
            self.clasificador.insert(0, datos.get('Clasificador', ''))
            
            self.caja.delete(0, tk.END)
            self.caja.insert(0, datos.get('Caja', ''))
            
            self.pagina.delete(0, tk.END)
            self.pagina.insert(0, datos.get('Pagina', ''))
            
            self.ubicacion.delete(0, tk.END)
            self.ubicacion.insert(0, datos.get('Ubicacion', ''))
            
            self.fecha_ingreso.delete(0, tk.END)
            self.fecha_ingreso.insert(0, datos.get('Fecha_ingreso', ''))
            
            self.precio_compra.delete(0, tk.END)
            self.precio_compra.insert(0, datos.get('Precio_compra', ''))
            
            self.fecha_compra.delete(0, tk.END)
            self.fecha_compra.insert(0, datos.get('Fecha_compra', ''))
            
            self.valor_actual.delete(0, tk.END)
            self.valor_actual.insert(0, datos.get('Valor_actual', ''))
            
            self.fecha_valoracion.delete(0, tk.END)
            self.fecha_valoracion.insert(0, datos.get('Fecha_valoracion', ''))
            
            self.fuente_valor.delete(0, tk.END)
            self.fuente_valor.insert(0, datos.get('Fuente_valor', ''))
            
            self.notas.delete(1.0, tk.END)
            self.notas.insert(1.0, datos.get('Notas', ''))
        else:
            print(f"DEBUG: No hay datos de colección para sello ID {sello_id}")
            # Limpiar campos si no hay datos
            self.limpiar_campos()
    
    def guardar(self):
        """Guardar datos de colección"""
        try:
            # Obtener ID del sello seleccionado
            index = self.combo_sellos.current()
            if index < 0:
                messagebox.showwarning("Advertencia", "Seleccione un sello")
                return False
            
            sellos = self.db.obtener_todos_sellos()
            if index >= len(sellos):
                return False
            
            sello_id = sellos[index]['ID']
            
            # Recoger datos
            datos = {
                'Estado': self.estado.get(),
                'Conservacion': self.conservacion.get(),
                'Tipo': self.tipo.get(),
                'Procedencia': self.procedencia.get(),
                'Cantidad': int(self.cantidad.get() or 1),
                'Clasificador': self.clasificador.get(),
                'Caja': self.caja.get(),
                'Pagina': self.pagina.get(),
                'Ubicacion': self.ubicacion.get(),
                'Fecha_ingreso': self.fecha_ingreso.get(),
                'Precio_compra': self.precio_compra.get(),
                'Fecha_compra': self.fecha_compra.get(),
                'Valor_actual': self.valor_actual.get(),
                'Fecha_valoracion': self.fecha_valoracion.get(),
                'Fuente_valor': self.fuente_valor.get(),
                'Notas': self.notas.get(1.0, tk.END).strip()
            }
            
            # Guardar
            if self.collection_manager.guardar_datos_coleccion(sello_id, datos):
                messagebox.showinfo("Éxito", "Datos guardados correctamente")
                return True
            else:
                messagebox.showerror("Error", "Error al guardar datos")
                return False
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}")
            return False
    
    def nuevo_ejemplar(self):
        """Preparar formulario para nuevo ejemplar"""
        self.limpiar_campos()
        messagebox.showinfo("Nuevo ejemplar", "Complete los datos del nuevo ejemplar")
    
    def eliminar(self):
        """Eliminar datos de colección del sello actual"""
        index = self.combo_sellos.current()
        if index >= 0:
            sellos = self.db.obtener_todos_sellos()
            if index < len(sellos):
                sello_id = sellos[index]['ID']
                
                respuesta = messagebox.askyesno("Confirmar", 
                                               "¿Eliminar datos de colección para este sello?")
                if respuesta:
                    if self.collection_manager.eliminar_datos_coleccion(sello_id):
                        self.limpiar_campos()
                        messagebox.showinfo("Éxito", "Datos eliminados")
    
    def limpiar_campos(self):
        """Limpiar todos los campos"""
        self.estado.set('')
        self.conservacion.set('')
        self.tipo.set('')
        self.procedencia.delete(0, tk.END)
        self.cantidad.delete(0, tk.END)
        self.cantidad.set(1)
        
        self.clasificador.delete(0, tk.END)
        self.caja.delete(0, tk.END)
        self.pagina.delete(0, tk.END)
        self.ubicacion.delete(0, tk.END)
        self.fecha_ingreso.delete(0, tk.END)
        
        self.precio_compra.delete(0, tk.END)
        self.fecha_compra.delete(0, tk.END)
        self.valor_actual.delete(0, tk.END)
        self.fecha_valoracion.delete(0, tk.END)
        self.fuente_valor.delete(0, tk.END)
        
        self.notas.delete(1.0, tk.END)