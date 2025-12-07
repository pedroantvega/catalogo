# main.py - VERSIÓN CORREGIDA DE IMPORTS
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, Menu
import sys
import os
import pandas as pd
from datetime import datetime

# Asegurar que Python busque en el directorio actual
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Asegurar que el directorio de trabajo sea el correcto
if not os.path.exists('data'):
    os.makedirs('data')

print("=" * 50)
print("INICIANDO APLICACIÓN...")
print("=" * 50)

# 1. IMPORTAR MÓDULOS OBLIGATORIOS PRIMERO
try:
    from database import DatabaseManager
    print("✓ database.py importado")
except ImportError as e:
    print(f"❌ ERROR CRÍTICO: No se pudo importar database.py: {e}")
    input("Presiona Enter para salir...")
    sys.exit(1)

# 2. IMPORTAR EL RESTO DE MÓDULOS OBLIGATORIOS
try:
    from ui_forms import SelloForm, ColeccionForm
    from image_manager import ImageManager
    from collection_manager import CollectionManager
    print("✓ ui_forms.py, image_manager.py, collection_manager.py importados")
except ImportError as e:
    print(f"⚠️  Advertencia: {e}")

# 3. IMPORTAR MÓDULOS OPCIONALES CON GESTIÓN ADECUADA
# Definir variables globales primero
MonedaManager = None
UbicacionManager = None

# Intentar importar MonedaManager
try:
    from moneda_manager import MonedaManager as MM
    MonedaManager = MM
    print("✓ moneda_manager.py importado correctamente")
except ImportError as e:
    print(f"⚠️  moneda_manager.py no disponible: {e}")
    # Crear clase dummy
    class DummyMonedaManager:
        def __init__(self, db_manager):
            self.db = db_manager
        def convertir_a_euros(self, *args, **kwargs):
            return 0
        def obtener_monedas_disponibles(self):
            return []
    MonedaManager = DummyMonedaManager

# Intentar importar UbicacionManager
try:
    from ubicacion_manager import UbicacionManager as UM
    UbicacionManager = UM
    print("✓ ubicacion_manager.py importado correctamente")
except ImportError as e:
    print(f"⚠️  ubicacion_manager.py no disponible: {e}")
    # Crear clase dummy
    class DummyUbicacionManager:
        def __init__(self, db_manager):
            self.db = db_manager
        def crear_ventana_gestion(self, parent):
            messagebox.showinfo("Info", "Gestor de ubicaciones no disponible")
    UbicacionManager = DummyUbicacionManager

# 4. IMPORTAR MÓDULOS SECUNDARIOS OPCIONALES
try:
    from colnet_importer import ColnetImporter
    COLNET_DISPONIBLE = True
    print("✓ colnet_importer.py importado")
except ImportError:
    COLNET_DISPONIBLE = False
    ColnetImporter = None
    print("⚠️  colnet_importer.py no disponible")

try:
    from treeview_manager import TreeviewManager
    print("✓ treeview_manager.py importado")
except ImportError:
    TreeviewManager = None
    print("⚠️  treeview_manager.py no disponible")

try:
    from imagenes_sello_manager import ImagenesSelloManager
    IMAGENES_SELLO_DISPONIBLE = True
    print("✓ imagenes_sello_manager.py importado")
except ImportError:
    IMAGENES_SELLO_DISPONIBLE = False
    ImagenesSelloManager = None
    print("⚠️  imagenes_sello_manager.py no disponible")

try:
    from zoom_window import ZoomWindow
    print("✓ zoom_window.py importado")
except ImportError:
    ZoomWindow = None
    print("⚠️  zoom_window.py no disponible")

print("=" * 50)
print("IMPORTACIONES COMPLETADAS")
print("=" * 50)

class FilateliaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Colección Filatélica")
        self.root.geometry("1400x850")
        
        # Intentar cargar un icono si existe
        try:
            self.root.iconbitmap("icono.ico")
        except:
            pass
        
        # Inicializar componentes
        try:
            print("\n" + "=" * 50)
            print("INICIALIZANDO COMPONENTES...")
            print("=" * 50)
            
            # 1. Inicializar DatabaseManager (OBLIGATORIO)
            print("1. Base de datos...")
            self.db = DatabaseManager()
            print(f"   ✓ Base de datos: {len(self.db.obtener_todos_sellos())} sellos")
            
            # 2. Inicializar ImageManager (OBLIGATORIO)
            print("2. Gestor de imágenes...")
            self.image_manager = ImageManager(db_manager=self.db)
            print("   ✓ ImageManager inicializado")
            
            # 3. Inicializar CollectionManager (OBLIGATORIO)
            print("3. Gestor de colección...")
            self.collection_manager = CollectionManager(self.db)
            print("   ✓ CollectionManager inicializado")
            
            # 4. Inicializar MonedaManager (OPCIONAL)
            print("4. MonedaManager...")
            if MonedaManager:
                self.moneda_manager = MonedaManager(self.db)
                print("   ✓ MonedaManager inicializado")
            else:
                self.moneda_manager = None
                print("   ✗ MonedaManager no disponible")
            
            # 5. Inicializar UbicacionManager (OPCIONAL)
            print("5. UbicacionManager...")
            if UbicacionManager:
                self.ubicacion_manager = UbicacionManager(self.db)
                print("   ✓ UbicacionManager inicializado")
            else:
                self.ubicacion_manager = None
                print("   ✗ UbicacionManager no disponible")
            
            # 6. Inicializar otros gestores opcionales
            print("6. Otros gestores...")
            
            # Gestor de imágenes de sellos
            self.imagenes_sello_manager = None
            if IMAGENES_SELLO_DISPONIBLE and ImagenesSelloManager:
                self.imagenes_sello_manager = ImagenesSelloManager(self.db, self.image_manager)
                print("   ✓ ImagenesSelloManager inicializado")
            
            # Colnet Importer
            self.colnet_importer = None
            if COLNET_DISPONIBLE and ColnetImporter:
                print("   Intentando cargar datos de Colnet...")
                archivo_colnet = None
                for archivo in ["colnet_data.xlsx", "data/colnet_data.xlsx", "colnet_datos.xlsx"]:
                    if os.path.exists(archivo):
                        archivo_colnet = archivo
                        break
                
                if archivo_colnet:
                    try:
                        self.colnet_importer = ColnetImporter(archivo_colnet)
                        print(f"   ✓ Datos de Colnet cargados desde: {archivo_colnet}")
                    except Exception as e:
                        print(f"   ✗ Error cargando Colnet: {e}")
                else:
                    print("   ✗ No se encontró archivo de datos de Colnet")
            
            print("=" * 50)
            print("INICIALIZACIÓN COMPLETADA")
            print("=" * 50)
            
        except Exception as e:
            messagebox.showerror("Error inicial", f"No se pudieron inicializar los componentes:\n{str(e)}")
            print(f"Error detallado: {e}")
            import traceback
            traceback.print_exc()
            input("Presiona Enter para salir...")
            sys.exit(1)
        
        # Configurar menú
        self.setup_menu()
        
        # Notebook para pestañas
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Crear pestañas
        self.create_catalogo_tab()
        self.create_coleccion_tab()
        self.create_busqueda_avanzada_tab()
        self.create_arbol_epocas_tab()
        
        # Cargar datos iniciales
        self.cargar_datos()
        
        # Eventos
        self.notebook.bind('<<NotebookTabChanged>>', self.on_tab_changed)
        
        print("\n✅ Aplicación inicializada correctamente")
        print("=" * 50)
    
    def setup_menu(self):
        menubar = Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menú Archivo
        file_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=file_menu)
        file_menu.add_command(label="Nuevo sello", command=self.nuevo_sello)
        file_menu.add_command(label="Importar desde Excel", command=self.importar_excel)
        file_menu.add_command(label="Exportar a Excel", command=self.exportar_excel)
        
        if COLNET_DISPONIBLE:
            file_menu.add_command(label="Cargar datos Colnet", command=self.cargar_datos_colnet)
        
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self.root.quit)
        
        # Menú Herramientas
        tools_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Herramientas", menu=tools_menu)
        tools_menu.add_command(label="Reorganizar imágenes", command=self.reorganizar_imagenes)
        tools_menu.add_command(label="Procesar imágenes existentes", command=self.procesar_imagenes_existentes)
        tools_menu.add_command(label="💰 Valoración histórica", command=self.mostrar_valoracion_historica)
        tools_menu.add_command(label="📦 Gestión de ubicaciones", command=self.gestion_ubicaciones)
        tools_menu.add_command(label="🗺️ Mapa de ubicaciones", command=self.exportar_mapa_ubicaciones)
        tools_menu.add_command(label="📊 Informe monetario", command=self.generar_informe_monetario)
        
        if COLNET_DISPONIBLE:
            tools_menu.add_command(label="Importar datos Colnet masivamente", command=self.importar_colnet_masivo)
        
        tools_menu.add_command(label="Estadísticas", command=self.mostrar_estadisticas)
        tools_menu.add_command(label="Estadísticas de imágenes", command=self.mostrar_estadisticas_imagenes)
        
        # Menú Ayuda
        help_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=help_menu)
        help_menu.add_command(label="Manual de usuario", command=self.mostrar_manual)
        help_menu.add_command(label="Acerca de", command=self.mostrar_acerca)
    
    def create_catalogo_tab(self):
        """Crear pestaña de catálogo de sellos"""
        self.catalogo_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.catalogo_frame, text="Catálogo")
        
        # Frame para el formulario
        form_frame = ttk.Frame(self.catalogo_frame)
        form_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Formulario de catálogo (sin botones)
        self.sello_form = SelloForm(form_frame, self.db, self.image_manager, self.colnet_importer)
        
        # Pasar el gestor de imágenes si está disponible
        if hasattr(self, 'imagenes_sello_manager') and self.imagenes_sello_manager:
            self.sello_form.imagenes_sello_manager = self.imagenes_sello_manager
        
        self.sello_form.pack(fill='both', expand=True)
        
        # Frame para botones personalizados (ABSOLUTAMENTE NECESARIOS)
        btn_frame = ttk.Frame(self.catalogo_frame)
        btn_frame.pack(fill='x', padx=10, pady=5)
        
        # Crear botones (incluyendo "Añadir a Mi Colección")
        ttk.Button(btn_frame, text="← Anterior", command=self.sello_form.anterior).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Siguiente →", command=self.sello_form.siguiente).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Nuevo", command=self.nuevo_sello).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Guardar", command=self.guardar_sello).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Eliminar", command=self.eliminar_sello).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="📥 Añadir a Mi Colección", 
                  command=self.copiar_sello_a_coleccion).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="📦 Gestionar Ejemplares", 
                  command=self.ir_a_gestionar_ejemplares).pack(side='left', padx=5)
    
    def create_coleccion_tab(self):
        """Crear pestaña de mi colección MEJORADA"""
        self.coleccion_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.coleccion_frame, text="Mi Colección")
        
        # Frame principal con paned window para dividir
        main_paned = ttk.PanedWindow(self.coleccion_frame, orient=tk.HORIZONTAL)
        main_paned.pack(fill='both', expand=True, padx=5, pady=5)
        
        # PANEL IZQUIERDO: Árbol de colección
        left_panel = ttk.LabelFrame(main_paned, text="📦 Mis Ejemplares (Estructura Épocas → Años → Sellos)")
        main_paned.add(left_panel, weight=1)
        
        # Controles del árbol
        control_frame = ttk.Frame(left_panel)
        control_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Button(control_frame, text="🔄 Actualizar", 
                  command=self.actualizar_arbol_coleccion).pack(side='left', padx=2)
        ttk.Button(control_frame, text="📂 Expandir", 
                  command=self.expandir_arbol_coleccion).pack(side='left', padx=2)
        ttk.Button(control_frame, text="📁 Colapsar", 
                  command=self.colapsar_arbol_coleccion).pack(side='left', padx=2)
        
        # Barra de búsqueda
        ttk.Label(control_frame, text="Buscar:").pack(side='left', padx=(10, 5))
        self.busqueda_coleccion = ttk.Entry(control_frame, width=25)
        self.busqueda_coleccion.pack(side='left', padx=2)
        self.busqueda_coleccion.bind('<KeyRelease>', self.filtrar_arbol_coleccion)
        
        # Árbol de colección
        tree_container = ttk.Frame(left_panel)
        tree_container.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Crear treeview con scrollbars
        self.arbol_coleccion = ttk.Treeview(tree_container)
        
        # Configurar columnas
        self.arbol_coleccion.configure(columns=('ID', 'Título', 'País', 'Número', 'Ejemplares', 'Valor'))
        self.arbol_coleccion.heading('#0', text='Estructura')
        self.arbol_coleccion.heading('ID', text='ID')
        self.arbol_coleccion.heading('Título', text='Título')
        self.arbol_coleccion.heading('País', text='País')
        self.arbol_coleccion.heading('Número', text='Núm.')
        self.arbol_coleccion.heading('Ejemplares', text='Ejem.')
        self.arbol_coleccion.heading('Valor', text='Valor')
        
        # Ajustar anchos
        self.arbol_coleccion.column('#0', width=250)
        self.arbol_coleccion.column('ID', width=40, anchor='center')
        self.arbol_coleccion.column('Título', width=180)
        self.arbol_coleccion.column('País', width=80, anchor='center')
        self.arbol_coleccion.column('Número', width=60, anchor='center')
        self.arbol_coleccion.column('Ejemplares', width=50, anchor='center')
        self.arbol_coleccion.column('Valor', width=70, anchor='center')
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(tree_container, orient='vertical', command=self.arbol_coleccion.yview)
        scrollbar_x = ttk.Scrollbar(tree_container, orient='horizontal', command=self.arbol_coleccion.xview)
        self.arbol_coleccion.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # Layout del árbol
        self.arbol_coleccion.pack(side='left', fill='both', expand=True)
        scrollbar_y.pack(side='right', fill='y')
        scrollbar_x.pack(side='bottom', fill='x')
        
        # Menú contextual para acciones rápidas
        self.menu_contextual_coleccion = Menu(self.arbol_coleccion, tearoff=0)
        self.menu_contextual_coleccion.add_command(label="📝 Editar Datos del Sello", 
                                                  command=self.editar_sello_desde_coleccion)
        self.menu_contextual_coleccion.add_command(label="📥 Añadir otro ejemplar", 
                                                  command=self.anadir_ejemplar_seleccionado)
        self.menu_contextual_coleccion.add_separator()
        self.menu_contextual_coleccion.add_command(label="🗑️ Eliminar ejemplares", 
                                                  command=self.eliminar_ejemplar_seleccionado)
        
        # Vincular menú contextual
        self.arbol_coleccion.bind('<Button-3>', self.mostrar_menu_contextual_coleccion)
        
        # PANEL DERECHO: Formulario de edición MEJORADO
        right_panel = ttk.LabelFrame(main_paned, text="✏️ Editar Ejemplar")
        main_paned.add(right_panel, weight=2)  # El doble de ancho que el árbol
        
        # Frame para el formulario de edición
        self.edicion_container = ttk.Frame(right_panel)
        self.edicion_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Etiqueta inicial
        self.lbl_instruccion = ttk.Label(self.edicion_container, 
                                        text="👈 Seleccione un sello del árbol para editar sus ejemplares",
                                        font=('Arial', 11))
        self.lbl_instruccion.pack(expand=True)
        
        # Eventos del árbol
        self.arbol_coleccion.bind('<<TreeviewSelect>>', self.on_arbol_coleccion_select)
        
        # Cargar datos iniciales
        self.actualizar_arbol_coleccion()
    
    def create_busqueda_avanzada_tab(self):
        """Crear pestaña de búsqueda avanzada"""
        self.busqueda_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.busqueda_frame, text="Búsqueda Avanzada")
        
        # Frame principal
        main_frame = ttk.Frame(self.busqueda_frame)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame de filtros
        filtros_frame = ttk.LabelFrame(main_frame, text="Filtros de Búsqueda")
        filtros_frame.pack(fill='x', padx=5, pady=5)
        
        # Organizar filtros en una cuadrícula
        filtros_frame.grid_columnconfigure(1, weight=1)
        filtros_frame.grid_columnconfigure(3, weight=1)
        
        # Filtro de país
        ttk.Label(filtros_frame, text="País:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.filtro_pais = ttk.Combobox(filtros_frame, width=25)
        self.filtro_pais.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Filtro de año
        ttk.Label(filtros_frame, text="Año:").grid(row=0, column=2, padx=5, pady=5, sticky='e')
        self.filtro_ano = ttk.Combobox(filtros_frame, width=10)
        self.filtro_ano.grid(row=0, column=3, padx=5, pady=5, sticky='w')
        
        # Filtro de título
        ttk.Label(filtros_frame, text="Título:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.filtro_titulo = ttk.Entry(filtros_frame, width=25)
        self.filtro_titulo.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Filtro de época
        ttk.Label(filtros_frame, text="Época/Grupo:").grid(row=1, column=2, padx=5, pady=5, sticky='e')
        self.filtro_epoca = ttk.Combobox(filtros_frame, width=25)
        self.filtro_epoca.grid(row=1, column=3, padx=5, pady=5, sticky='w')
        
        # Botones de acción
        btn_frame = ttk.Frame(filtros_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="🔍 Buscar", command=self.buscar_avanzada).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🗑️ Limpiar filtros", command=self.limpiar_filtros).pack(side='left', padx=5)
        
        # Frame para resultados
        resultados_frame = ttk.LabelFrame(main_frame, text="Resultados de la Búsqueda")
        resultados_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Configurar grid para resultados
        resultados_frame.grid_rowconfigure(0, weight=1)
        resultados_frame.grid_columnconfigure(0, weight=1)
        
        # Treeview para resultados
        columns = ('ID', 'País', 'Año', 'Título', 'Época', 'Número', 'Edifil')
        self.tree_resultados = ttk.Treeview(resultados_frame, columns=columns, show='headings', height=15)
        
        # Definir encabezados
        for col in columns:
            self.tree_resultados.heading(col, text=col)
            self.tree_resultados.column(col, width=80)
        
        # Ajustar anchos específicos
        self.tree_resultados.column('Título', width=200)
        self.tree_resultados.column('ID', width=50)
        self.tree_resultados.column('País', width=100)
        self.tree_resultados.column('Época', width=120)
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(resultados_frame, orient='vertical', command=self.tree_resultados.yview)
        scrollbar_x = ttk.Scrollbar(resultados_frame, orient='horizontal', command=self.tree_resultados.xview)
        self.tree_resultados.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # Layout
        self.tree_resultados.grid(row=0, column=0, sticky='nsew')
        scrollbar_y.grid(row=0, column=1, sticky='ns')
        scrollbar_x.grid(row=1, column=0, sticky='ew')
        
        # Doble click para ver detalles
        self.tree_resultados.bind('<Double-1>', self.mostrar_detalle_busqueda)
        
        # Frame para botones de acción
        accion_frame = ttk.Frame(resultados_frame)
        accion_frame.grid(row=2, column=0, columnspan=2, pady=5)
        
        ttk.Button(accion_frame, text="📥 Añadir a Mi Colección", 
                  command=self.anadir_busqueda_a_coleccion).pack(side='left', padx=5)
        
        # Contador de resultados
        self.contador_resultados = ttk.Label(main_frame, text="0 resultados encontrados")
        self.contador_resultados.pack(pady=5)
    
    def create_arbol_epocas_tab(self):
        """Crear pestaña con árbol jerárquico de épocas"""
        self.arbol_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.arbol_frame, text="Búsqueda por Época")
        
        # Frame principal
        main_frame = ttk.Frame(self.arbol_frame)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Panel de controles
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Button(control_frame, text="🔄 Actualizar", command=self.actualizar_arbol).pack(side='left', padx=5)
        ttk.Button(control_frame, text="📂 Expandir todo", command=self.expandir_arbol).pack(side='left', padx=5)
        ttk.Button(control_frame, text="📁 Colapsar todo", command=self.colapsar_arbol).pack(side='left', padx=5)
        
        # Barra de búsqueda
        ttk.Label(control_frame, text="Buscar:").pack(side='left', padx=(20, 5))
        self.busqueda_arbol = ttk.Entry(control_frame, width=30)
        self.busqueda_arbol.pack(side='left', padx=5)
        self.busqueda_arbol.bind('<KeyRelease>', self.filtrar_arbol)
        
        # Frame para árbol y vista previa
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill='both', expand=True)
        
        # Árbol a la izquierda
        tree_frame = ttk.LabelFrame(content_frame, text="Estructura Épocas → Años → Sellos")
        tree_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Crear treeview
        self.arbol_sellos = ttk.Treeview(tree_frame)
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(tree_frame, orient='vertical', command=self.arbol_sellos.yview)
        scrollbar_x = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.arbol_sellos.xview)
        self.arbol_sellos.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # Layout
        self.arbol_sellos.pack(side='left', fill='both', expand=True)
        scrollbar_y.pack(side='right', fill='y')
        scrollbar_x.pack(side='bottom', fill='x')
        
        # Inicializar treeview manager
        self.treeview_manager = TreeviewManager(self.arbol_sellos, self.db, self.image_manager)
        
        # Panel de vista previa a la derecha
        preview_frame = ttk.LabelFrame(content_frame, text="Vista Previa")
        preview_frame.pack(side='right', fill='y', expand=False)
        
        # Forzar un ancho fijo para el frame de vista previa
        preview_frame.pack_propagate(False)
        preview_frame.config(width=350)
        
        # Canvas para miniatura
        self.canvas_miniatura = tk.Canvas(preview_frame, width=300, height=200, bg='lightgray')
        self.canvas_miniatura.pack(padx=10, pady=10)
        
        # Información del sello seleccionado
        self.info_sello = tk.Text(preview_frame, width=40, height=10, wrap='word')
        self.info_sello.pack(fill='x', padx=10, pady=(0, 10))
        
        # Botón para ver detalles
        ttk.Button(preview_frame, text="🔍 Ver detalles completos", 
                  command=self.ver_detalles_seleccionados).pack(pady=5)
        
        # Eventos del árbol
        self.arbol_sellos.bind('<<TreeviewSelect>>', self.on_arbol_select)
        self.arbol_sellos.bind('<Double-1>', self.on_arbol_double_click)
        
        # Cargar datos iniciales
        self.actualizar_arbol()
    
    def cargar_datos(self):
        """Cargar datos iniciales"""
        try:
            sellos = self.db.obtener_todos_sellos()
            print(f"DEBUG: Total de sellos en BD: {len(sellos)}")
            
            if len(sellos) > 0:
                # Esperar un momento para que la interfaz se termine de construir
                self.root.after(100, lambda: self.cargar_primer_sello(sellos))
            else:
                print("No hay sellos en la base de datos")
        except Exception as e:
            print(f"Error cargando datos: {e}")
            import traceback
            traceback.print_exc()
    
    def cargar_primer_sello(self, sellos):
        """Cargar el primer sello después de que la interfaz esté lista"""
        try:
            if hasattr(self.sello_form, 'cargar_sello'):
                print("DEBUG: Llamando a cargar_sello(0)")
                self.sello_form.cargar_sello(0)
        except Exception as e:
            print(f"Error cargando primer sello: {e}")
    
    def on_tab_changed(self, event):
        """Evento al cambiar de pestaña"""
        try:
            tab = self.notebook.tab(self.notebook.select(), "text")
            if tab == "Mi Colección":
                self.actualizar_lista_sellos_coleccion()
            elif tab == "Búsqueda Avanzada":
                # Actualizar listas de filtros
                paises = self.db.get_paises()
                print(f"DEBUG: {len(paises)} países encontrados")
                self.filtro_pais['values'] = paises
                
                epocas = self.db.obtener_epocas()
                print(f"DEBUG: {len(epocas)} épocas encontradas: {epocas}")
                self.filtro_epoca['values'] = epocas
                
                anios = self.db.obtener_anios()
                print(f"DEBUG: {len(anios)} años encontrados")
                self.filtro_ano['values'] = anios
        except Exception as e:
            print(f"Error en cambio de pestaña: {e}")
            import traceback
            traceback.print_exc()
    
    # ============ MÉTODOS PARA EDITAR SELLOS DESDE COLECCIÓN ============
    
    def editar_sello_desde_coleccion(self):
        """Editar un sello desde la pestaña de colección"""
        seleccion = self.arbol_coleccion.selection()
        if seleccion:
            item = seleccion[0]
            tags = self.arbol_coleccion.item(item, 'tags')
            
            if 'sello' in tags:
                valores = self.arbol_coleccion.item(item, 'values')
                if len(valores) >= 1:
                    sello_id = int(valores[0])
                    
                    # Cambiar a pestaña de catálogo
                    self.notebook.select(0)
                    
                    # Buscar índice del sello
                    sellos = self.db.obtener_todos_sellos()
                    for i, sello in enumerate(sellos):
                        if sello['ID'] == sello_id:
                            self.sello_form.cargar_sello(i)
                            messagebox.showinfo("Editar Sello", 
                                f"Sello cargado para edición:\n{self.sello_form.titulo.get()}")
                            break
        else:
            messagebox.showwarning("Advertencia", "Seleccione un sello del árbol para editar")
    
    def ver_sello_en_catalogo(self):
        """Ver sello en catálogo (solo lectura)"""
        seleccion = self.arbol_coleccion.selection()
        if seleccion:
            item = seleccion[0]
            tags = self.arbol_coleccion.item(item, 'tags')
            
            if 'sello' in tags:
                valores = self.arbol_coleccion.item(item, 'values')
                if len(valores) >= 1:
                    sello_id = int(valores[0])
                    
                    # Cambiar a pestaña de catálogo
                    self.notebook.select(0)
                    
                    sellos = self.db.obtener_todos_sellos()
                    for i, sello in enumerate(sellos):
                        if sello['ID'] == sello_id:
                            self.sello_form.cargar_sello(i)
                            break
    
    # ============ MÉTODOS DEL ÁRBOL DE COLECCIÓN ============
    
    def actualizar_arbol_coleccion(self):
        """Actualizar el árbol de la colección"""
        # Limpiar treeview
        for item in self.arbol_coleccion.get_children():
            self.arbol_coleccion.delete(item)
        
        # Obtener estructura organizada
        estructura = self.db.obtener_estructura_epocas()
        
        # Filtrar solo sellos que tienen ejemplares en la colección
        for epoca in sorted(estructura.keys()):
            epoca_has_items = False
            epoca_id = None
            
            for año in estructura[epoca]:
                año_has_items = False
                año_id = None
                
                for sello in estructura[epoca][año]:
                    sello_id = sello.get('ID', '')
                    # Verificar si tiene ejemplares en colección
                    ejemplares = self.collection_manager.obtener_ejemplares_sello(sello_id)
                    
                    if ejemplares:
                        # Solo agregar sellos que tienen ejemplares
                        if not epoca_has_items:
                            # Nodo de época (solo si tiene al menos un sello con ejemplares)
                            epoca_id = self.arbol_coleccion.insert('', 'end', 
                                text=f"📁 {epoca}", 
                                values=('', '', '', '', '', ''), 
                                open=True, tags=('epoca',))
                            epoca_has_items = True
                        
                        if not año_has_items:
                            # Nodo de año (solo si tiene al menos un sello con ejemplares)
                            año_id = self.arbol_coleccion.insert(epoca_id, 'end', 
                                text=f"📅 {año}", 
                                values=('', '', '', '', '', ''),
                                open=True, tags=('año',))
                            año_has_items = True
                        
                        # Nodo del sello
                        titulo = sello.get('Título', 'Sin título')
                        pais = sello.get('País', '')
                        numero = sello.get('Número_sello', '')
                        
                        # Contar ejemplares y calcular valor total
                        num_ejemplares = len(ejemplares)
                        valor_total = 0
                        for ejemplar in ejemplares:
                            try:
                                valor = float(ejemplar.get('Valor_actual', 0) or 0)
                                valor_total += valor
                            except:
                                pass
                        
                        self.arbol_coleccion.insert(año_id, 'end', 
                            text=f"📦 {titulo[:25]}{'...' if len(titulo) > 25 else ''}",
                            values=(sello_id, titulo, pais, numero, num_ejemplares, f"{valor_total:.2f}€"),
                            tags=('sello',))
    
    def expandir_arbol_coleccion(self):
        """Expandir todos los nodos del árbol de colección"""
        def expandir_recursivo(item):
            self.arbol_coleccion.item(item, open=True)
            for child in self.arbol_coleccion.get_children(item):
                expandir_recursivo(child)
        
        for item in self.arbol_coleccion.get_children():
            expandir_recursivo(item)
    
    def colapsar_arbol_coleccion(self):
        """Colapsar todos los nodos del árbol de colección"""
        def colapsar_recursivo(item):
            self.arbol_coleccion.item(item, open=False)
            for child in self.arbol_coleccion.get_children(item):
                colapsar_recursivo(child)
        
        for item in self.arbol_coleccion.get_children():
            colapsar_recursivo(item)
    
    def filtrar_arbol_coleccion(self, event):
        """Filtrar árbol de colección por texto"""
        texto = self.busqueda_coleccion.get().lower().strip()
        if not texto:
            # Mostrar todo si no hay filtro
            for item in self.arbol_coleccion.get_children(''):
                self.arbol_coleccion.item(item, open=True)
                for child in self.arbol_coleccion.get_children(item):
                    self.arbol_coleccion.item(child, open=True)
            return
        
        # Ocultar todo primero
        for item in self.arbol_coleccion.get_children(''):
            self.arbol_coleccion.item(item, open=False)
        
        # Buscar coincidencias
        coincidencias = set()
        
        for epoca_item in self.arbol_coleccion.get_children(''):
            for año_item in self.arbol_coleccion.get_children(epoca_item):
                for sello_item in self.arbol_coleccion.get_children(año_item):
                    valores = self.arbol_coleccion.item(sello_item, 'values')
                    texto_item = self.arbol_coleccion.item(sello_item, 'text').lower()
                    
                    # Verificar coincidencia
                    if (texto in texto_item or 
                        texto in str(valores[1]).lower() or  # Título
                        texto in str(valores[2]).lower()):   # País
                        
                        # Marcar para mostrar
                        coincidencias.add(epoca_item)  # Época
                        coincidencias.add(año_item)    # Año
                        self.arbol_coleccion.item(sello_item, open=True)
                    else:
                        # Ocultar sello no coincidente
                        self.arbol_coleccion.detach(sello_item)
        
        # Expandir épocas y años con coincidencias
        for item in coincidencias:
            self.arbol_coleccion.item(item, open=True)
    
    def mostrar_menu_contextual_coleccion(self, event):
        """Mostrar menú contextual en el árbol de colección"""
        item = self.arbol_coleccion.identify_row(event.y)
        if item:
            self.arbol_coleccion.selection_set(item)
            self.menu_contextual_coleccion.post(event.x_root, event.y_root)
    
    # ============ MÉTODOS PARA SELECCIÓN EN ÁRBOL DE COLECCIÓN ============
    
    def on_arbol_coleccion_select(self, event):
        """Cuando se selecciona un elemento en el árbol de colección"""
        seleccion = self.arbol_coleccion.selection()
        if seleccion:
            item = seleccion[0]
            tags = self.arbol_coleccion.item(item, 'tags')
            
            if 'sello' in tags:
                valores = self.arbol_coleccion.item(item, 'values')
                if len(valores) >= 1:
                    sello_id = int(valores[0])
                    self.mostrar_formulario_ejemplares(sello_id)
    
    def mostrar_formulario_ejemplares(self, sello_id):
        """Mostrar formulario COMPLETO para editar ejemplares de un sello"""
        # Limpiar contenedor
        for widget in self.edicion_container.winfo_children():
            widget.destroy()
        
        # Obtener datos del sello
        sello = self.db.obtener_sello(sello_id)
        if not sello:
            ttk.Label(self.edicion_container, text="❌ Sello no encontrado").pack()
            return
        
        # Obtener ejemplares del sello
        ejemplares = self.collection_manager.obtener_ejemplares_sello(sello_id)
        
        if not ejemplares:
            # Mostrar formulario para añadir primer ejemplar
            self.mostrar_formulario_nuevo_ejemplar(sello_id, sello)
            return
        
        # Crear notebook para múltiples ejemplares
        notebook = ttk.Notebook(self.edicion_container)
        notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Información del sello
        info_frame = ttk.Frame(notebook)
        notebook.add(info_frame, text="📋 Información del Sello")
        
        ttk.Label(info_frame, text=f"📌 {sello.get('Título', '')}", 
                 font=('Arial', 12, 'bold')).pack(anchor='w', padx=10, pady=5)
        ttk.Label(info_frame, text=f"🏛️  {sello.get('País', '')} - 📅 {sello.get('Año_Emisión', '')}").pack(anchor='w', padx=10)
        ttk.Label(info_frame, text=f"🔢 Número: {sello.get('Número_sello', '')} - 📊 Edifil: {sello.get('Edifil', '')}").pack(anchor='w', padx=10, pady=5)
        
        # Mostrar cada ejemplar en una pestaña separada
        for i, ejemplar in enumerate(ejemplares):
            tab = ttk.Frame(notebook)
            notebook.add(tab, text=f"📦 Ejemplar {i+1}")
            
            # Crear formulario para este ejemplar
            self.crear_formulario_ejemplar(tab, sello, ejemplar, i)
        
        # Botón para añadir otro ejemplar
        btn_frame = ttk.Frame(self.edicion_container)
        btn_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(btn_frame, text="➕ Añadir otro ejemplar", 
                  command=lambda: self.mostrar_formulario_nuevo_ejemplar(sello_id, sello)).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="✏️ Editar Sello (Catálogo)", 
                  command=lambda: self.editar_sello_por_id(sello_id)).pack(side='left', padx=5)
    
    def crear_formulario_ejemplar(self, parent, sello, ejemplar, index):
        """Crear formulario para editar un ejemplar específico"""
        # Frame con scroll
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True)
        
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        row = 0
        
        # Estado y conservación
        grupo1 = ttk.LabelFrame(scrollable_frame, text="Estado y Conservación")
        grupo1.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        # Estado del sello
        estados = ["Nuevo (sin charnela)", "Nuevo (con charnela)", "Usado", 
                  "Usado matasellado", "Usado sin matasellar", "Sobrecargado",
                  "Restaurado", "Con defectos", "Con manchas", "Doblado"]
        
        ttk.Label(grupo1, text="Estado:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        estado_var = tk.StringVar(value=ejemplar.get('Estado', 'Nuevo (sin charnela)'))
        estado_cb = ttk.Combobox(grupo1, textvariable=estado_var, values=estados, width=25)
        estado_cb.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Conservación
        conservaciones = ["Excelente", "Muy bueno", "Bueno", "Regular", 
                         "Defectuoso", "Muy defectuoso", "Restaurado"]
        
        ttk.Label(grupo1, text="Conservación:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        conservacion_var = tk.StringVar(value=ejemplar.get('Conservacion', 'Excelente'))
        conservacion_cb = ttk.Combobox(grupo1, textvariable=conservacion_var, values=conservaciones, width=25)
        conservacion_cb.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Tipo de ejemplar
        tipos = ["Suelto", "Pareja", "Tira", "Pliego", "Bloque de 4", 
                "Minipliego", "Hoja bloque", "Sobre primer día", "Carta entera",
                "Entero postal", "Carné", "Prueba de color", "Error", "Variante"]
        
        ttk.Label(grupo1, text="Tipo:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        tipo_var = tk.StringVar(value=ejemplar.get('Tipo', 'Suelto'))
        tipo_cb = ttk.Combobox(grupo1, textvariable=tipo_var, values=tipos, width=25)
        tipo_cb.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Cantidad
        ttk.Label(grupo1, text="Cantidad:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        cantidad_var = tk.IntVar(value=ejemplar.get('Cantidad', 1))
        ttk.Spinbox(grupo1, from_=1, to=100, textvariable=cantidad_var, width=10).grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Valoración
        grupo2 = ttk.LabelFrame(scrollable_frame, text="Valoración")
        grupo2.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        # Precio de compra
        ttk.Label(grupo2, text="Precio pagado (€):").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        precio_compra_var = tk.StringVar(value=ejemplar.get('Precio_compra', ''))
        ttk.Entry(grupo2, textvariable=precio_compra_var, width=15).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Valor actual
        ttk.Label(grupo2, text="Valor actual (€):").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        valor_actual_var = tk.StringVar(value=ejemplar.get('Valor_actual', ''))
        ttk.Entry(grupo2, textvariable=valor_actual_var, width=15).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Fecha de compra
        ttk.Label(grupo2, text="Fecha compra:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        fecha_compra_var = tk.StringVar(value=ejemplar.get('Fecha_compra', ''))
        ttk.Entry(grupo2, textvariable=fecha_compra_var, width=15).grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Fuente del valor
        ttk.Label(grupo2, text="Fuente valor:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        fuente_valor_var = tk.StringVar(value=ejemplar.get('Fuente_valor', ''))
        ttk.Entry(grupo2, textvariable=fuente_valor_var, width=25).grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Ubicación
        grupo3 = ttk.LabelFrame(scrollable_frame, text="Ubicación")
        grupo3.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        # Clasificador
        ttk.Label(grupo3, text="Clasificador:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        clasificador_var = tk.StringVar(value=ejemplar.get('Clasificador', ''))
        ttk.Entry(grupo3, textvariable=clasificador_var, width=25).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Caja
        ttk.Label(grupo3, text="Caja:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        caja_var = tk.StringVar(value=ejemplar.get('Caja', ''))
        ttk.Entry(grupo3, textvariable=caja_var, width=25).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Página
        ttk.Label(grupo3, text="Página:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        pagina_var = tk.StringVar(value=ejemplar.get('Pagina', ''))
        ttk.Entry(grupo3, textvariable=pagina_var, width=25).grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Ubicación personalizada
        ttk.Label(grupo3, text="Ubicación:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        ubicacion_var = tk.StringVar(value=ejemplar.get('Ubicacion', ''))
        ttk.Entry(grupo3, textvariable=ubicacion_var, width=25).grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Procedencia
        ttk.Label(grupo3, text="Procedencia:").grid(row=4, column=0, padx=5, pady=5, sticky='e')
        procedencia_var = tk.StringVar(value=ejemplar.get('Procedencia', ''))
        ttk.Entry(grupo3, textvariable=procedencia_var, width=25).grid(row=4, column=1, padx=5, pady=5, sticky='w')
        
        # Notas
        grupo4 = ttk.LabelFrame(scrollable_frame, text="Notas")
        grupo4.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1
        
        notas_text = tk.Text(grupo4, width=50, height=6)
        notas_text.pack(padx=5, pady=5, fill='both', expand=True)
        notas_text.insert(1.0, ejemplar.get('Notas', ''))
        
        # Botones
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=10)
        row += 1

        # Sección para imágenes del ejemplar
        grupo5 = ttk.LabelFrame(scrollable_frame, text="Imágenes del Ejemplar")
        grupo5.grid(row=row, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
        row += 1

        # Frame para miniaturas
        miniaturas_frame = ttk.Frame(grupo5)
        miniaturas_frame.pack(fill='x', padx=5, pady=5)

        # Botones para gestionar imágenes
        btn_imagenes_frame = ttk.Frame(grupo5)
        btn_imagenes_frame.pack(fill='x', padx=5, pady=5)

        ttk.Button(btn_imagenes_frame, text="📷 Agregar imagen", 
                  command=lambda: self.agregar_imagen_ejemplar(ejemplar.get('ID_Ejemplar'))).pack(side='left', padx=2)
        ttk.Button(btn_imagenes_frame, text="🌐 Desde URL", 
                  command=lambda: self.agregar_imagen_ejemplar_url(ejemplar.get('ID_Ejemplar'))).pack(side='left', padx=2)
        
        def guardar_cambios():
            datos_actualizados = {
                'Estado': estado_var.get(),
                'Conservacion': conservacion_var.get(),
                'Tipo': tipo_var.get(),
                'Cantidad': cantidad_var.get(),
                'Precio_compra': precio_compra_var.get(),
                'Valor_actual': valor_actual_var.get(),
                'Fecha_compra': fecha_compra_var.get(),
                'Fuente_valor': fuente_valor_var.get(),
                'Clasificador': clasificador_var.get(),
                'Caja': caja_var.get(),
                'Pagina': pagina_var.get(),
                'Ubicacion': ubicacion_var.get(),
                'Procedencia': procedencia_var.get(),
                'Notas': notas_text.get(1.0, tk.END).strip()
            }
            
            if self.collection_manager.actualizar_ejemplar(ejemplar.get('ID_Ejemplar'), datos_actualizados):
                messagebox.showinfo("Éxito", "Cambios guardados correctamente")
                # Actualizar árbol
                self.actualizar_arbol_coleccion()
            else:
                messagebox.showerror("Error", "No se pudieron guardar los cambios")
        
        ttk.Button(btn_frame, text="💾 Guardar Cambios", command=guardar_cambios).pack(side='left', padx=5)
        
        def eliminar_ejemplar():
            respuesta = messagebox.askyesno("Confirmar", 
                f"¿Está seguro de eliminar este ejemplar?\n\n"
                f"Esta acción no se puede deshacer.")
            
            if respuesta:
                if self.collection_manager.eliminar_ejemplar(ejemplar.get('ID_Ejemplar')):
                    messagebox.showinfo("Éxito", "Ejemplar eliminado")
                    # Recargar formulario
                    self.mostrar_formulario_ejemplares(sello['ID'])
                else:
                    messagebox.showerror("Error", "No se pudo eliminar el ejemplar")
        
        ttk.Button(btn_frame, text="🗑️ Eliminar este ejemplar", command=eliminar_ejemplar).pack(side='left', padx=5)
    
    def mostrar_formulario_nuevo_ejemplar(self, sello_id, sello=None):
        """Mostrar formulario para añadir nuevo ejemplar"""
        # Limpiar contenedor
        for widget in self.edicion_container.winfo_children():
            widget.destroy()
        
        if not sello:
            sello = self.db.obtener_sello(sello_id)
        
        # Crear formulario básico
        ttk.Label(self.edicion_container, text=f"➕ Añadir nuevo ejemplar a:", 
                 font=('Arial', 12, 'bold')).pack(anchor='w', padx=10, pady=10)
        ttk.Label(self.edicion_container, text=f"📌 {sello.get('Título', '')}").pack(anchor='w', padx=10)
        ttk.Label(self.edicion_container, text=f"🏛️  {sello.get('País', '')} - 📅 {sello.get('Año_Emisión', '')}").pack(anchor='w', padx=10, pady=5)
        
        # Botón para abrir ventana completa
        ttk.Button(self.edicion_container, text="📝 Rellenar datos del nuevo ejemplar", 
                  command=lambda: self.copiar_sello_a_coleccion(sello_id)).pack(pady=20)
        
        # Botón para volver
        ttk.Button(self.edicion_container, text="← Volver al listado", 
                  command=lambda: self.mostrar_formulario_ejemplares(sello_id)).pack()
    
    def editar_sello_por_id(self, sello_id):
        """Editar sello por ID"""
        self.notebook.select(0)  # Ir al catálogo
        
        sellos = self.db.obtener_todos_sellos()
        for i, sello in enumerate(sellos):
            if sello['ID'] == sello_id:
                self.sello_form.cargar_sello(i)
                break
    
    def actualizar_lista_sellos_coleccion(self):
        """Actualizar lista de sellos en la pestaña de colección"""
        self.actualizar_arbol_coleccion()
    
    # ============ MÉTODOS PARA AÑADIR A COLECCIÓN ============
    
    def copiar_sello_a_coleccion(self, sello_id=None):
        """Copiar un sello del catálogo a la colección"""
        if not sello_id:
            # Usar sello actual del catálogo
            if hasattr(self.sello_form, 'sello_actual') and self.sello_form.sello_actual:
                sello_id = self.sello_form.sello_actual.get('ID')
        
        if not sello_id:
            messagebox.showwarning("Advertencia", "Seleccione un sello primero")
            return
        
        # Crear ventana para configurar el ejemplar
        self.mostrar_ventana_nuevo_ejemplar(sello_id)
    
    def mostrar_ventana_nuevo_ejemplar(self, sello_id):
        """Mostrar ventana para crear nuevo ejemplar"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Añadir a Mi Colección")
        ventana.geometry("700x800")
        
        # Obtener datos del sello
        sello = self.db.obtener_sello(sello_id)
        
        # Frame principal
        main_frame = ttk.Frame(ventana)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Información del sello
        info_frame = ttk.LabelFrame(main_frame, text="Sello a añadir")
        info_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(info_frame, text=f"📌 {sello.get('Título', '')}").pack(padx=5, pady=2)
        ttk.Label(info_frame, text=f"🏛️  {sello.get('País', '')} - {sello.get('Año_Emisión', '')}").pack(padx=5, pady=2)
        ttk.Label(info_frame, text=f"🔢 Número: {sello.get('Número_sello', '')} - Edifil: {sello.get('Edifil', '')}").pack(padx=5, pady=2)
        
        # Formulario para el ejemplar
        form_frame = ttk.LabelFrame(main_frame, text="Datos del Ejemplar")
        form_frame.pack(fill='both', expand=True)
        
        # Notebook para organizar
        notebook = ttk.Notebook(form_frame)
        notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Pestaña 1: Tipo y estado
        tab1 = ttk.Frame(notebook)
        notebook.add(tab1, text="Tipo y Estado")
        
        # Tipo de sello
        tipos = ["Suelto", "Pareja", "Tira", "Pliego", "Bloque de 4", 
                "Minipliego", "Hoja bloque", "Sobre primer día", "Carta entera",
                "Entero postal", "Carné", "Prueba de color", "Error", "Variante"]
        
        ttk.Label(tab1, text="Tipo de ejemplar:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        tipo_var = tk.StringVar(value="Suelto")
        ttk.Combobox(tab1, textvariable=tipo_var, values=tipos, width=25).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Estado
        estados = ["Nuevo (sin charnela)", "Nuevo (con charnela)", "Usado", 
                "Usado matasellado", "Usado sin matasellar", "Sobrecargado",
                "Restaurado", "Con defectos", "Con manchas", "Doblado"]
        
        ttk.Label(tab1, text="Estado:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        estado_var = tk.StringVar(value="Nuevo (sin charnela)")
        ttk.Combobox(tab1, textvariable=estado_var, values=estados, width=25).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Conservación
        conservaciones = ["Excelente", "Muy bueno", "Bueno", "Regular", 
                        "Defectuoso", "Muy defectuoso", "Restaurado"]
        
        ttk.Label(tab1, text="Conservación:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        conservacion_var = tk.StringVar(value="Excelente")
        ttk.Combobox(tab1, textvariable=conservacion_var, values=conservaciones, width=25).grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Cantidad
        ttk.Label(tab1, text="Cantidad:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        cantidad_var = tk.IntVar(value=1)
        ttk.Spinbox(tab1, from_=1, to=100, textvariable=cantidad_var, width=10).grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Pestaña 2: Valoración
        tab2 = ttk.Frame(notebook)
        notebook.add(tab2, text="Valoración")
        
        # Precio de compra
        ttk.Label(tab2, text="Precio pagado:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        precio_compra_var = tk.StringVar()
        ttk.Entry(tab2, textvariable=precio_compra_var, width=15).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        ttk.Label(tab2, text="€").grid(row=0, column=2, padx=5, pady=5, sticky='w')
        
        # Valor actual de catálogo
        ttk.Label(tab2, text="Valor catálogo actual:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        valor_actual_var = tk.StringVar()
        ttk.Entry(tab2, textvariable=valor_actual_var, width=15).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        ttk.Label(tab2, text="€").grid(row=1, column=2, padx=5, pady=5, sticky='w')
        
        # Fecha de compra
        ttk.Label(tab2, text="Fecha de compra:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        fecha_compra_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(tab2, textvariable=fecha_compra_var, width=15).grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Fuente del valor
        ttk.Label(tab2, text="Fuente del valor:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        fuente_valor_var = tk.StringVar(value="Catálogo Edifil")
        fuentes = ["Catálogo Edifil", "Subasta", "Mercado actual", "Estimación propia", "Otros"]
        ttk.Combobox(tab2, textvariable=fuente_valor_var, values=fuentes, width=25).grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Pestaña 3: Ubicación
        tab3 = ttk.Frame(notebook)
        notebook.add(tab3, text="Ubicación")
        
        # Clasificador/Álbum específico
        ttk.Label(tab3, text="Clasificador/Álbum:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        clasificador_var = tk.StringVar()
        ttk.Entry(tab3, textvariable=clasificador_var, width=25).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Caja/Número
        ttk.Label(tab3, text="Caja/Número:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        caja_var = tk.StringVar()
        ttk.Entry(tab3, textvariable=caja_var, width=25).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Página/Posición
        ttk.Label(tab3, text="Página/Posición:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        pagina_var = tk.StringVar()
        ttk.Entry(tab3, textvariable=pagina_var, width=25).grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Ubicación exacta
        ttk.Label(tab3, text="Ubicación exacta:").grid(row=3, column=0, padx=5, pady=5, sticky='ne')
        ubicacion_text = tk.Text(tab3, width=30, height=4)
        ubicacion_text.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Procedencia
        ttk.Label(tab3, text="Procedencia:").grid(row=4, column=0, padx=5, pady=5, sticky='e')
        procedencia_var = tk.StringVar()
        ttk.Entry(tab3, textvariable=procedencia_var, width=25).grid(row=4, column=1, padx=5, pady=5, sticky='w')
        
        # Pestaña 4: Notas
        tab4 = ttk.Frame(notebook)
        notebook.add(tab4, text="Notas")
        
        ttk.Label(tab4, text="Notas adicionales:").pack(anchor='w', padx=5, pady=5)
        notas_text = tk.Text(tab4, width=50, height=10)
        notas_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Botones
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=10)
        
        def guardar_ejemplar():
            """Guardar el nuevo ejemplar"""
            datos_ejemplar = {
                'Estado': estado_var.get(),
                'Conservacion': conservacion_var.get(),
                'Tipo': tipo_var.get(),
                'Cantidad': cantidad_var.get(),
                'Precio_compra': precio_compra_var.get(),
                'Valor_actual': valor_actual_var.get(),
                'Fecha_compra': fecha_compra_var.get(),
                'Fuente_valor': fuente_valor_var.get(),
                'Clasificador': clasificador_var.get(),
                'Caja': caja_var.get(),
                'Pagina': pagina_var.get(),
                'Ubicacion': ubicacion_text.get(1.0, tk.END).strip(),
                'Procedencia': procedencia_var.get(),
                'Notas': notas_text.get(1.0, tk.END).strip()
            }
            
            # Añadir ejemplar a la colección
            if self.collection_manager.agregar_ejemplar(sello_id, datos_ejemplar):
                messagebox.showinfo("Éxito", "Ejemplar añadido a la colección")
                ventana.destroy()
                
                # Actualizar árbol de colección
                self.actualizar_arbol_coleccion()
                
                # Cambiar a pestaña de colección
                self.notebook.select(1)
                
                # Seleccionar el sello en el árbol
                self.seleccionar_sello_en_arbol_coleccion(sello_id)
            else:
                messagebox.showerror("Error", "No se pudo añadir el ejemplar")
        
        ttk.Button(btn_frame, text="💾 Guardar Ejemplar", command=guardar_ejemplar).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="❌ Cancelar", command=ventana.destroy).pack(side='left', padx=5)
    
    def seleccionar_sello_en_arbol_coleccion(self, sello_id):
        """Seleccionar un sello específico en el árbol de colección"""
        # Buscar el sello en el árbol
        for epoca_item in self.arbol_coleccion.get_children(''):
            for año_item in self.arbol_coleccion.get_children(epoca_item):
                for sello_item in self.arbol_coleccion.get_children(año_item):
                    valores = self.arbol_coleccion.item(sello_item, 'values')
                    if len(valores) >= 1 and int(valores[0]) == sello_id:
                        # Seleccionar y expandir
                        self.arbol_coleccion.selection_set(sello_item)
                        self.arbol_coleccion.see(sello_item)
                        # Expandir los padres
                        self.arbol_coleccion.item(epoca_item, open=True)
                        self.arbol_coleccion.item(año_item, open=True)
                        # Llamar al evento de selección
                        self.on_arbol_coleccion_select(None)
                        return
    
    def anadir_ejemplar_seleccionado(self):
        """Añadir otro ejemplar del sello seleccionado"""
        seleccion = self.arbol_coleccion.selection()
        if seleccion:
            item = seleccion[0]
            tags = self.arbol_coleccion.item(item, 'tags')
            
            if 'sello' in tags:
                valores = self.arbol_coleccion.item(item, 'values')
                if len(valores) >= 1:
                    sello_id = int(valores[0])
                    self.copiar_sello_a_coleccion(sello_id)
    
    def editar_ejemplar_seleccionado(self):
        """Editar el ejemplar seleccionado"""
        seleccion = self.arbol_coleccion.selection()
        if seleccion:
            item = seleccion[0]
            tags = self.arbol_coleccion.item(item, 'tags')
            
            if 'sello' in tags:
                # La selección ya está activa, se mostrará automáticamente
                pass
    
    def eliminar_ejemplar_seleccionado(self):
        """Eliminar el ejemplar seleccionado"""
        seleccion = self.arbol_coleccion.selection()
        if seleccion:
            item = seleccion[0]
            tags = self.arbol_coleccion.item(item, 'tags')
            
            if 'sello' in tags:
                valores = self.arbol_coleccion.item(item, 'values')
                if len(valores) >= 1:
                    sello_id = int(valores[0])
                    ejemplares = self.collection_manager.obtener_ejemplares_sello(sello_id)
                    
                    if not ejemplares:
                        messagebox.showinfo("Información", "Este sello no tiene ejemplares en la colección")
                        return
                    
                    respuesta = messagebox.askyesno("Confirmar", 
                        f"¿Está seguro de eliminar TODOS los ejemplares de este sello de la colección?\n\n"
                        f"Esto eliminará {len(ejemplares)} ejemplares.\n\n"
                        f"Esta acción no se puede deshacer.")
                    
                    if respuesta:
                        if self.collection_manager.eliminar_datos_coleccion(sello_id):
                            self.actualizar_arbol_coleccion()
                            # Limpiar formulario de edición
                            for widget in self.edicion_container.winfo_children():
                                widget.destroy()
                            self.lbl_instruccion = ttk.Label(self.edicion_container, 
                                                            text="👈 Seleccione un sello del árbol para editar sus ejemplares",
                                                            font=('Arial', 11))
                            self.lbl_instruccion.pack(expand=True)
                            messagebox.showinfo("Éxito", "Ejemplares eliminados de la colección")
    
    # ============ MÉTODOS DEL ÁRBOL DE ÉPOCAS ============
    
    def actualizar_arbol(self):
        """Actualizar el árbol de épocas"""
        if self.treeview_manager:
            self.treeview_manager.cargar_estructura_epocas()
    
    def nuevo_sello(self):
        """Crear nuevo sello"""
        self.sello_form.limpiar_formulario()
        messagebox.showinfo("Nuevo sello", "Complete los datos del nuevo sello")
    
    def guardar_sello(self):
        """Guardar sello actual"""
        if self.sello_form.guardar():
            messagebox.showinfo("Éxito", "Sello guardado correctamente")
            self.cargar_datos()
    
    def eliminar_sello(self):
        """Eliminar sello actual"""
        respuesta = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este sello?")
        if respuesta:
            if self.sello_form.eliminar():
                messagebox.showinfo("Eliminado", "Sello eliminado correctamente")
                self.cargar_datos()
    
    def ir_a_gestionar_ejemplares(self):
        """Ir a la pestaña de colección para gestionar ejemplares"""
        if hasattr(self.sello_form, 'sello_actual') and self.sello_form.sello_actual:
            # Cambiar a pestaña de colección
            self.notebook.select(1)
        
            # Seleccionar este sello en el árbol
            sello_id = self.sello_form.sello_actual.get('ID')
            if sello_id:
                self.seleccionar_sello_en_arbol_coleccion(sello_id)
    
    def expandir_arbol(self):
        """Expandir todos los nodos del árbol"""
        if self.treeview_manager:
            self.treeview_manager.expandir_todo()
    
    def colapsar_arbol(self):
        """Colapsar todos los nodos del árbol"""
        if self.treeview_manager:
            self.treeview_manager.colapsar_todo()
    
    def filtrar_arbol(self, event):
        """Filtrar árbol por texto"""
        if self.treeview_manager:
            texto = self.busqueda_arbol.get()
            self.treeview_manager.filtrar_por_texto(texto)
    
    def on_arbol_select(self, event):
        """Cuando se selecciona un elemento en el árbol"""
        if self.treeview_manager:
            sello_id = self.treeview_manager.obtener_sello_seleccionado()
            
            if sello_id:
                # Obtener datos del sello
                sello = self.db.obtener_sello(sello_id)
                if sello:
                    # Mostrar información
                    info_text = f"📌 {sello.get('Título', 'Sin título')}\n"
                    info_text += f"🏛️  {sello.get('País', 'Sin país')}\n"
                    info_text += f"📅 Año: {sello.get('Año_Emisión', '')}\n"
                    info_text += f"🏷️  Época: {sello.get('Época_Grupo', '')}\n"
                    info_text += f"🔢 Número: {sello.get('Número_sello', '')}\n"
                    info_text += f"📊 Edifil: {sello.get('Edifil', '')}\n"
                    
                    # Obtener resumen de colección
                    resumen = self.collection_manager.obtener_resumen_sello(sello_id)
                    if resumen:
                        info_text += f"\n📦 En mi colección:\n"
                        info_text += f"   • Ejemplares: {resumen['total_ejemplares']}\n"
                        info_text += f"   • Valor total: {resumen['valor_total']:.2f}€\n"
                    
                    self.info_sello.delete(1.0, tk.END)
                    self.info_sello.insert(1.0, info_text)
                    
                    # Mostrar miniatura
                    self.mostrar_miniatura(sello_id)
    
    def mostrar_miniatura(self, sello_id):
        """Mostrar miniatura del sello seleccionado"""
        if self.treeview_manager:
            photo = self.treeview_manager.obtener_imagen_miniatura(sello_id, size=(280, 180))
            
            self.canvas_miniatura.delete("all")
            
            if photo:
                self.canvas_miniatura.create_image(150, 100, anchor='center', image=photo)
                # Guardar referencia para evitar garbage collection
                self.current_miniature = photo
            else:
                self.canvas_miniatura.create_text(150, 100, text="Sin imagen disponible", 
                                                 fill="gray", font=("Arial", 12))
    
    def on_arbol_double_click(self, event):
        """Doble click en el árbol para ver detalles"""
        if self.treeview_manager:
            sello_id = self.treeview_manager.obtener_sello_seleccionado()
            if sello_id:
                self.ver_detalles_sello(sello_id)
    
    def ver_detalles_seleccionados(self):
        """Ver detalles del sello seleccionado"""
        if self.treeview_manager:
            sello_id = self.treeview_manager.obtener_sello_seleccionado()
            if sello_id:
                self.ver_detalles_sello(sello_id)
    
    def ver_detalles_sello(self, sello_id):
        """Mostrar detalles completos de un sello"""
        # Cambiar a pestaña de catálogo
        self.notebook.select(0)
        
        # Buscar índice del sello
        sellos = self.db.obtener_todos_sellos()
        for i, sello in enumerate(sellos):
            if sello['ID'] == sello_id:
                self.sello_form.cargar_sello(i)
                break
    
    # ============ MÉTODOS DE BÚSQUEDA AVANZADA ============
    
    def buscar_avanzada(self):
        """Realizar búsqueda avanzada"""
        try:
            # Recoger criterios
            criterios = {}
            
            pais = self.filtro_pais.get().strip()
            if pais:
                criterios['País'] = pais
            
            ano = self.filtro_ano.get().strip()
            if ano:
                criterios['Año_Emisión'] = ano
            
            titulo = self.filtro_titulo.get().strip()
            if titulo:
                criterios['Título'] = titulo
            
            epoca = self.filtro_epoca.get().strip()
            if epoca:
                criterios['Época_Grupo'] = epoca
            
            print(f"DEBUG: Criterios de búsqueda: {criterios}")
            
            # Realizar búsqueda
            resultados = self.db.buscar_avanzada(criterios)
            print(f"DEBUG: {len(resultados)} resultados encontrados")
            
            # Limpiar treeview
            for item in self.tree_resultados.get_children():
                self.tree_resultados.delete(item)
            
            # Agregar resultados
            for sello in resultados:
                self.tree_resultados.insert('', 'end', values=(
                    sello.get('ID', ''),
                    sello.get('País', ''),
                    sello.get('Año_Emisión', ''),
                    sello.get('Título', ''),
                    sello.get('Época_Grupo', ''),
                    sello.get('Número_sello', ''),
                    sello.get('Edifil', '')
                ))
            
            # Actualizar contador
            self.contador_resultados.config(text=f"{len(resultados)} resultados encontrados")
            
        except Exception as e:
            print(f"Error en la búsqueda: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Error en la búsqueda: {e}")
    
    def limpiar_filtros(self):
        """Limpiar todos los filtros de búsqueda"""
        self.filtro_pais.set('')
        self.filtro_ano.set('')
        self.filtro_titulo.delete(0, tk.END)
        self.filtro_epoca.set('')
        
        # Limpiar resultados
        for item in self.tree_resultados.get_children():
            self.tree_resultados.delete(item)
        
        self.contador_resultados.config(text="0 resultados encontrados")
    
    def mostrar_detalle_busqueda(self, event):
        """Mostrar detalle del sello seleccionado en la búsqueda"""
        item = self.tree_resultados.selection()
        if item:
            valores = self.tree_resultados.item(item[0], 'values')
            sello_id = int(valores[0])
            
            # Cambiar a pestaña de catálogo
            self.notebook.select(0)
            
            # Buscar índice del sello
            sellos = self.db.obtener_todos_sellos()
            for i, sello in enumerate(sellos):
                if sello['ID'] == sello_id:
                    self.sello_form.cargar_sello(i)
                    break
    
    def anadir_busqueda_a_coleccion(self):
        """Añadir sello seleccionado en búsqueda a la colección"""
        item = self.tree_resultados.selection()
        if item:
            valores = self.tree_resultados.item(item[0], 'values')
            if len(valores) > 0:
                sello_id = int(valores[0])
                self.copiar_sello_a_coleccion(sello_id)
        else:
            messagebox.showwarning("Advertencia", "Seleccione un sello de la lista")
    
    # ============ MÉTODOS DEL MENÚ ============
    
    def mostrar_valoracion_historica(self):
        """Mostrar ventana de valoración histórica"""
        if hasattr(self, 'moneda_manager'):
            # Crear ventana para mostrar tasas de cambio y conversiones
            self.crear_ventana_valoracion_historica()
        else:
            messagebox.showwarning("Advertencia", "Gestor monetario no disponible")
    
    def gestion_ubicaciones(self):
        """Abrir gestor de ubicaciones"""
        if hasattr(self, 'ubicacion_manager'):
            self.ubicacion_manager.crear_ventana_gestion(self.root)
        else:
            messagebox.showwarning("Advertencia", "Gestor de ubicaciones no disponible")
    
    def exportar_mapa_ubicaciones(self):
        """Exportar mapa de ubicaciones"""
        if hasattr(self, 'ubicacion_manager'):
            self.ubicacion_manager.exportar_mapa_ubicaciones()
        else:
            messagebox.showwarning("Advertencia", "Gestor de ubicaciones no disponible")
    
    def generar_informe_monetario(self):
        """Generar informe de valoración monetaria"""
        if hasattr(self, 'moneda_manager'):
            # Crear informe general
            self.crear_informe_monetario_completo()
        else:
            messagebox.showwarning("Advertencia", "Gestor monetario no disponible")
    
    def importar_excel(self):
        """Importar datos desde Excel"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo Excel",
            filetypes=[("Excel files", "*.xlsx *.xls")]
        )
        if archivo:
            try:
                if self.db.importar_excel(archivo):
                    messagebox.showinfo("Éxito", "Datos importados correctamente")
                    self.cargar_datos()
                else:
                    messagebox.showerror("Error", "Error al importar datos")
            except Exception as e:
                messagebox.showerror("Error", f"Error al importar: {e}")
    
    def exportar_excel(self):
        """Exportar datos a Excel"""
        archivo = filedialog.asksaveasfilename(
            title="Guardar como",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")]
        )
        if archivo:
            try:
                if self.db.exportar_excel(archivo):
                    messagebox.showinfo("Éxito", "Datos exportados correctamente")
                else:
                    messagebox.showerror("Error", "Error al exportar datos")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar: {e}")
    
    def reorganizar_imagenes(self):
        """Reorganizar imágenes según datos de la base de datos"""
        try:
            respuesta = messagebox.askyesno("Reorganizar imágenes", 
                "¿Desea reorganizar todas las imágenes según la estructura País/Año?\n\n"
                "Esta operación moverá las imágenes a carpetas organizadas basándose en los datos de la base de datos.\n"
                "Se creará un registro detallado de los cambios.\n\n"
                "¿Continuar?")
            
            if respuesta:
                if self.image_manager.reorganizar_imagenes():
                    messagebox.showinfo("Éxito", 
                        "Reorganización completada.\n"
                        "Reinicie la aplicación para ver los cambios en la estructura de carpetas.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al reorganizar imágenes:\n{e}")
    
    def procesar_imagenes_existentes(self):
        """Procesar imágenes existentes"""
        respuesta = messagebox.askyesno("Procesar imágenes", 
            "¿Desea procesar las imágenes existentes en 'imagenes_sellos'?\n\n"
            "Esto copiará las imágenes a la nueva estructura organizada.")
        
        if respuesta:
            try:
                self.image_manager.procesar_imagenes_existentes()
            except Exception as e:
                messagebox.showerror("Error", f"Error procesando imágenes:\n{e}")
    
    def mostrar_estadisticas_imagenes(self):
        """Mostrar estadísticas de las imágenes organizadas"""
        try:
            stats = self.image_manager.obtener_estadisticas_imagenes()
            
            mensaje = f"""ESTADÍSTICAS DE IMÁGENES:
            
            Total de imágenes organizadas: {stats.get('total_imagenes', 0)}
            Países con imágenes: {stats.get('paises_con_imagenes', 0)}
            Años con imágenes: {stats.get('años_con_imagenes', 0)}
            """
            
            # Añadir distribución por países
            if stats.get('imagenes_por_pais'):
                mensaje += "\nDistribución por países:\n"
                for pais, cantidad in sorted(stats['imagenes_por_pais'].items(), key=lambda x: x[1], reverse=True)[:10]:
                    mensaje += f"  {pais}: {cantidad} imágenes\n"
            
            messagebox.showinfo("Estadísticas de Imágenes", mensaje)
        except Exception as e:
            messagebox.showinfo("Estadísticas de Imágenes", 
                f"No se pudieron cargar las estadísticas de imágenes.\nError: {e}")
    
    def cargar_datos_colnet(self):
        """Cargar archivo de datos de Colnet"""
        if not COLNET_DISPONIBLE:
            messagebox.showwarning("Funcionalidad no disponible", 
                "El módulo colnet_importer.py no está disponible.\n"
                "Asegúrate de tener el archivo en la misma carpeta.")
            return
        
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de datos Colnet",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("Todos los archivos", "*.*")]
        )
        
        if archivo:
            try:
                self.colnet_importer = ColnetImporter(archivo)
                if self.colnet_importer.cargar_datos():
                    # Actualizar el formulario
                    self.sello_form.colnet_importer = self.colnet_importer
                    messagebox.showinfo("Éxito", f"Datos de Colnet cargados correctamente desde:\n{archivo}")
                else:
                    messagebox.showerror("Error", "No se pudieron cargar los datos de Colnet")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar el archivo de Colnet:\n{e}")
    
    def importar_colnet_masivo(self):
        """Importar datos de Colnet masivamente"""
        if not self.colnet_importer:
            messagebox.showwarning("Advertencia", "Primero cargue un archivo de datos de Colnet")
            return
        
        respuesta = messagebox.askyesno("Importación masiva", 
            "¿Desea importar datos de Colnet para todos los sellos?\n\n"
            "Esto buscará datos por número Edifil y actualizará los registros existentes.")
        
        if respuesta:
            try:
                # Llamar al método correcto que ya existe en colnet_importer
                importados, errores = self.colnet_importer.importar_todos_por_edifil(self.db)
                messagebox.showinfo("Resultado", 
                    f"Importación masiva completada:\n\n"
                    f"Sellos actualizados: {importados}\n"
                    f"Errores: {errores}")
                
                # Recargar datos en la interfaz
                self.cargar_datos()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error en importación masiva:\n{e}")
    
    def mostrar_estadisticas(self):
        """Mostrar estadísticas"""
        try:
            stats = self.collection_manager.obtener_estadisticas()
            
            # Obtener estadísticas reales de la base de datos
            sellos = self.db.obtener_todos_sellos()
            total_sellos = len(sellos)
            
            # Contar países únicos
            paises = set()
            for sello in sellos:
                pais = sello.get('País', '')
                if pais:
                    paises.add(str(pais))
            
            mensaje = f"""ESTADÍSTICAS DE LA COLECCIÓN:
            
            Total de sellos en catálogo: {total_sellos}
            Países diferentes: {len(paises)}
            """
            
            # Añadir estadísticas de colección si existen
            if stats:
                mensaje += f"\nTotal de ejemplares en colección: {stats.get('total_ejemplares', 0)}"
                mensaje += f"\nValor total estimado: {stats.get('valor_total', 0):.2f}€"
                mensaje += f"\nInversión total: {stats.get('inversion_total', 0):.2f}€"
            
            messagebox.showinfo("Estadísticas", mensaje)
        except Exception as e:
            messagebox.showinfo("Estadísticas", f"Total de sellos: {len(self.db.obtener_todos_sellos())}")
    
    def mostrar_manual(self):
        """Mostrar manual de usuario"""
        manual = """MANUAL RÁPIDO - VERSIÓN MEJORADA:
        
        1. CATÁLOGO:
           - Navegue entre sellos con los botones Anterior/Siguiente
           - Use "📥 Añadir a Mi Colección" para agregar ejemplares a su colección
           - Todos los botones funcionan correctamente
        
        2. MI COLECCIÓN (MEJORADA):
           - 👈 Panel izquierdo: Árbol con estructura Épocas → Años → Sellos
           - 👉 Panel derecho: Formulario COMPLETO para editar ejemplares
           - Seleccione un sello en el árbol para ver/editar sus ejemplares
           - Cada ejemplar tiene su propia pestaña con formulario completo
           - Puede editar: Estado, Ubicación, Valoración, Cantidad, Notas, etc.
           - Botón "💾 Guardar Cambios" en cada ejemplar
           - Botón "➕ Añadir otro ejemplar" para agregar más
           - Botón "🗑️ Eliminar" para borrar ejemplares específicos
        
        3. BÚSQUEDA AVANZADA:
           - Busque sellos por múltiples criterios
           - Use "📥 Añadir a Mi Colección" en resultados
        
        4. BÚSQUEDA POR ÉPOCA:
           - Vea toda la colección organizada
        
        5. ACCIONES RÁPIDAS:
           - Click derecho en el árbol de "Mi Colección" para menú contextual
           - "📝 Editar Datos del Sello": Va al catálogo para editar datos básicos
           - "📥 Añadir otro ejemplar": Añade otro ejemplar del mismo sello
           - "🗑️ Eliminar ejemplares": Elimina TODOS los ejemplares del sello
        """
        messagebox.showinfo("Manual de Usuario", manual)
    
    def mostrar_acerca(self):
        """Mostrar información acerca de la aplicación"""
        messagebox.showinfo("Acerca de", 
            "Gestión de Colección Filatélica - VERSIÓN MEJORADA\n\n"
            "Sistema para catalogar y gestionar colecciones de sellos\n"
            "Incluye integración con datos de Colnet\n"
            "Versión 3.5 - Con gestión completa de múltiples ejemplares\n"
            "© 2024")
    
    # ============ MÉTODOS AUXILIARES PARA IMÁGENES DE EJEMPLARES ============
    
    def agregar_imagen_ejemplar(self, ejemplar_id):
        """Agregar imagen desde archivo para un ejemplar"""
        if hasattr(self, 'imagenes_sello_manager') and self.imagenes_sello_manager:
            self.imagenes_sello_manager.agregar_imagen_desde_archivo(ejemplar_id)
        else:
            messagebox.showwarning("Advertencia", "Gestor de imágenes no disponible")
    
    def agregar_imagen_ejemplar_url(self, ejemplar_id):
        """Agregar imagen desde URL para un ejemplar"""
        if hasattr(self, 'imagenes_sello_manager') and self.imagenes_sello_manager:
            self.imagenes_sello_manager.agregar_imagen_desde_url(ejemplar_id)
        else:
            messagebox.showwarning("Advertencia", "Gestor de imágenes no disponible")
    
    def crear_ventana_valoracion_historica(self):
        """Crear ventana para valoración histórica"""
        ventana = tk.Toplevel(self.root)
        ventana.title("💰 Valoración Histórica")
        ventana.geometry("600x400")
        
        # Frame principal
        main_frame = ttk.Frame(ventana)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        ttk.Label(main_frame, text="Conversión de valores históricos", 
                 font=('Arial', 12, 'bold')).pack(pady=10)
        
        # Frame para formulario
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill='x', pady=10)
        
        # Moneda original
        ttk.Label(form_frame, text="Moneda original:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        moneda_origen_var = tk.StringVar(value="ESP")
        monedas = self.moneda_manager.obtener_monedas_disponibles()
        ttk.Combobox(form_frame, textvariable=moneda_origen_var, values=monedas, width=10).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Año
        ttk.Label(form_frame, text="Año de la valoración:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        año_var = tk.StringVar(value="1990")
        ttk.Entry(form_frame, textvariable=año_var, width=10).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Valor original
        ttk.Label(form_frame, text="Valor original:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        valor_var = tk.StringVar(value="100")
        ttk.Entry(form_frame, textvariable=valor_var, width=15).grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Moneda destino
        ttk.Label(form_frame, text="Convertir a:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        moneda_destino_var = tk.StringVar(value="EUR")
        ttk.Combobox(form_frame, textvariable=moneda_destino_var, values=["EUR", "USD", "GBP"], width=10).grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Botón de conversión
        ttk.Button(form_frame, text="🔄 Convertir", 
                  command=lambda: self.convertir_valor_historico(
                      ventana, moneda_origen_var.get(), año_var.get(), 
                      valor_var.get(), moneda_destino_var.get())
        ).grid(row=4, column=0, columnspan=2, pady=10)
        
        # Área de resultados
        resultado_frame = ttk.LabelFrame(main_frame, text="Resultado")
        resultado_frame.pack(fill='both', expand=True, pady=10)
        
        self.resultado_conversion = tk.Text(resultado_frame, width=50, height=10, wrap='word')
        self.resultado_conversion.pack(fill='both', expand=True, padx=5, pady=5)
    
    def convertir_valor_historico(self, ventana, moneda_origen, año, valor, moneda_destino):
        """Convertir valor histórico"""
        try:
            valor_num = float(valor)
            resultado = self.moneda_manager.convertir_a_euros(
                valor_num, moneda_origen, año)
            
            self.resultado_conversion.delete(1.0, tk.END)
            self.resultado_conversion.insert(1.0, resultado)
        except Exception as e:
            messagebox.showerror("Error", f"Error en conversión: {e}")
    
    def crear_informe_monetario_completo(self):
        """Crear informe monetario completo"""
        ventana = tk.Toplevel(self.root)
        ventana.title("📊 Informe Monetario Completo")
        ventana.geometry("800x600")
        
        # Frame principal
        main_frame = ttk.Frame(ventana)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Crear informe
        informe = self.moneda_manager.generar_informe_general()
        
        # Mostrar informe
        texto_informe = tk.Text(main_frame, wrap='word')
        texto_informe.pack(fill='both', expand=True, padx=5, pady=5)
        
        texto_informe.insert(1.0, informe)
        
        # Botón para exportar
        ttk.Button(main_frame, text="💾 Exportar a PDF", 
                  command=lambda: self.exportar_informe_pdf(informe)).pack(pady=10)
    
    def exportar_informe_pdf(self, informe):
        """Exportar informe a PDF"""
        try:
            archivo = filedialog.asksaveasfilename(
                title="Guardar informe como PDF",
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")]
            )
            
            if archivo:
                self.moneda_manager.exportar_informe_pdf(informe, archivo)
                messagebox.showinfo("Éxito", f"Informe exportado a:\n{archivo}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar el PDF:\n{e}")

if __name__ == "__main__":
    try:
        print("Iniciando aplicación...")
        root = tk.Tk()
        app = FilateliaApp(root)
        print("Aplicación lista")
        root.mainloop()
    except Exception as e:
        print(f"Error fatal: {e}")
        import traceback
        traceback.print_exc()
        input("Presiona Enter para salir...")