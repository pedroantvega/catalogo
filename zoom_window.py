import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw
import math

class ZoomWindow:
    def __init__(self, parent, image_path, titulo_sello):
        self.parent = parent
        self.image_path = image_path
        self.titulo_sello = titulo_sello
        
        # Crear ventana de zoom
        self.zoom_window = tk.Toplevel(parent)
        self.zoom_window.title(f"Zoom: {titulo_sello}")
        self.zoom_window.geometry("1000x700")
        
        # Cargar imagen
        self.original_image = Image.open(image_path)
        self.current_zoom = 1.0
        self.zoom_factor = 1.2
        
        # Variables para pan
        self.pan_start_x = 0
        self.pan_start_y = 0
        self.canvas_x = 0
        self.canvas_y = 0
        
        # Crear interfaz
        self.crear_interfaz()
        
        # Mostrar imagen inicial
        self.actualizar_imagen()
        
    def crear_interfaz(self):
        """Crear la interfaz de la ventana de zoom"""
        # Frame principal
        main_frame = ttk.Frame(self.zoom_window)
        main_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Panel de controles superior
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill='x', pady=(0, 5))
        
        # Botones de zoom
        ttk.Button(control_frame, text="Zoom +", command=self.zoom_in).pack(side='left', padx=2)
        ttk.Button(control_frame, text="Zoom -", command=self.zoom_out).pack(side='left', padx=2)
        ttk.Button(control_frame, text="Zoom 100%", command=self.zoom_reset).pack(side='left', padx=2)
        ttk.Button(control_frame, text="Zoom 200%", command=lambda: self.set_zoom(2.0)).pack(side='left', padx=2)
        ttk.Button(control_frame, text="Zoom 400%", command=lambda: self.set_zoom(4.0)).pack(side='left', padx=2)
        
        # Separador
        ttk.Separator(control_frame, orient='vertical').pack(side='left', padx=10, fill='y')
        
        # Modo de visualización
        self.modo_var = tk.StringVar(value="Completo")
        ttk.Label(control_frame, text="Modo:").pack(side='left', padx=(10, 2))
        ttk.Combobox(control_frame, textvariable=self.modo_var, 
                    values=["Completo", "Cuadrícula", "Zonas"], 
                    width=15, state="readonly").pack(side='left', padx=2)
        self.modo_var.trace('w', self.cambiar_modo)
        
        # Separador
        ttk.Separator(control_frame, orient='vertical').pack(side='left', padx=10, fill='y')
        
        # Información
        info_label = ttk.Label(control_frame, text=f"Tamaño original: {self.original_image.width} x {self.original_image.height}")
        info_label.pack(side='left', padx=10)
        
        # Canvas para la imagen con scrollbars
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(fill='both', expand=True)
        
        # Crear canvas con scrollbars
        self.canvas = tk.Canvas(canvas_frame, bg='gray', cursor='cross')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient='vertical', command=self.canvas.yview)
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient='horizontal', command=self.canvas.xview)
        
        self.canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.canvas.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)
        
        # Bind events para zoom con rueda del ratón
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)  # Windows
        self.canvas.bind("<Button-4>", self.on_mousewheel)    # Linux scroll up
        self.canvas.bind("<Button-5>", self.on_mousewheel)    # Linux scroll down
        
        # Bind events para pan (arrastrar)
        self.canvas.bind("<ButtonPress-1>", self.on_pan_start)
        self.canvas.bind("<B1-Motion>", self.on_pan_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_pan_end)
        
        # Bind para doble click para centrar
        self.canvas.bind("<Double-Button-1>", self.centrar_imagen)
        
        # Frame inferior con controles adicionales
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill='x', pady=(5, 0))
        
        # Ajuste de brillo/contraste
        ttk.Label(bottom_frame, text="Brillo:").pack(side='left', padx=(10, 2))
        self.brillo_var = tk.DoubleVar(value=1.0)
        brillo_scale = ttk.Scale(bottom_frame, from_=0.1, to=3.0, variable=self.brillo_var, 
                                length=150, command=self.ajustar_brillo_contraste)
        brillo_scale.pack(side='left', padx=2)
        
        ttk.Label(bottom_frame, text="Contraste:").pack(side='left', padx=(10, 2))
        self.contraste_var = tk.DoubleVar(value=1.0)
        contraste_scale = ttk.Scale(bottom_frame, from_=0.1, to=3.0, variable=self.contraste_var, 
                                   length=150, command=self.ajustar_brillo_contraste)
        contraste_scale.pack(side='left', padx=2)
        
        # Botón para resetear ajustes
        ttk.Button(bottom_frame, text="Resetear ajustes", command=self.resetear_ajustes).pack(side='left', padx=10)
        
        # Botón cerrar
        ttk.Button(bottom_frame, text="Cerrar", command=self.zoom_window.destroy).pack(side='right', padx=10)
        
    def actualizar_imagen(self):
        """Actualizar la imagen mostrada en el canvas"""
        # Calcular nuevo tamaño basado en zoom
        nuevo_ancho = int(self.original_image.width * self.current_zoom)
        nuevo_alto = int(self.original_image.height * self.current_zoom)
        
        # Redimensionar imagen
        resized_image = self.original_image.resize((nuevo_ancho, nuevo_alto), Image.Resampling.LANCZOS)
        
        # Aplicar ajustes de brillo/contraste si es necesario
        if self.brillo_var.get() != 1.0 or self.contraste_var.get() != 1.0:
            resized_image = self.aplicar_ajustes(resized_image)
        
        # Convertir a PhotoImage
        self.photo_image = ImageTk.PhotoImage(resized_image)
        
        # Actualizar canvas
        self.canvas.delete("all")
        self.canvas.create_image(self.canvas_x, self.canvas_y, anchor="nw", image=self.photo_image, tags="imagen")
        
        # Actualizar región de scroll
        self.canvas.config(scrollregion=(0, 0, nuevo_ancho, nuevo_alto))
        
        # Si estamos en modo cuadrícula, dibujarla
        if self.modo_var.get() == "Cuadrícula":
            self.dibujar_cuadricula()
        elif self.modo_var.get() == "Zonas":
            self.dibujar_zonas()
        
        # Actualizar título con nivel de zoom
        self.zoom_window.title(f"Zoom: {self.titulo_sello} ({self.current_zoom*100:.0f}%)")
    
    def aplicar_ajustes(self, imagen):
        """Aplicar ajustes de brillo y contraste a la imagen"""
        from PIL import ImageEnhance
        
        img = imagen.copy()
        
        # Aplicar brillo
        if self.brillo_var.get() != 1.0:
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(self.brillo_var.get())
        
        # Aplicar contraste
        if self.contraste_var.get() != 1.0:
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(self.contraste_var.get())
        
        return img
    
    def dibujar_cuadricula(self):
        """Dibujar cuadrícula sobre la imagen"""
        ancho = int(self.original_image.width * self.current_zoom)
        alto = int(self.original_image.height * self.current_zoom)
        
        # Tamaño de celda (10mm a 300dpi ≈ 118 píxeles)
        cell_size = 118 * self.current_zoom
        
        # Dibujar líneas verticales
        x = cell_size
        while x < ancho:
            self.canvas.create_line(x, 0, x, alto, fill="red", width=1, tags="grid")
            x += cell_size
        
        # Dibujar líneas horizontales
        y = cell_size
        while y < alto:
            self.canvas.create_line(0, y, ancho, y, fill="red", width=1, tags="grid")
            y += cell_size
        
        # Añadir etiquetas de coordenadas
        for i in range(int(ancho / cell_size) + 1):
            x = i * cell_size
            self.canvas.create_text(x + 5, 5, text=f"V{i+1}", fill="blue", anchor="nw", font=("Arial", 8), tags="grid")
        
        for j in range(int(alto / cell_size) + 1):
            y = j * cell_size
            self.canvas.create_text(5, y + 5, text=f"H{j+1}", fill="blue", anchor="nw", font=("Arial", 8), tags="grid")
    
    def dibujar_zonas(self):
        """Dibujar zonas de interés en el sello"""
        ancho = int(self.original_image.width * self.current_zoom)
        alto = int(self.original_image.height * self.current_zoom)
        
        # Zonas comunes en sellos
        zonas = [
            ("Margen", 0.02, 0.02, 0.98, 0.05, "yellow"),
            ("Texto superior", 0.1, 0.1, 0.9, 0.2, "cyan"),
            ("Imagen central", 0.2, 0.25, 0.8, 0.75, "green"),
            ("Valor facial", 0.7, 0.8, 0.95, 0.95, "orange"),
            ("País", 0.05, 0.8, 0.3, 0.95, "pink"),
        ]
        
        for nombre, x1_pct, y1_pct, x2_pct, y2_pct, color in zonas:
            x1 = x1_pct * ancho
            y1 = y1_pct * alto
            x2 = x2_pct * ancho
            y2 = y2_pct * alto
            
            # Dibujar rectángulo
            self.canvas.create_rectangle(x1, y1, x2, y2, outline=color, width=2, tags="zones")
            
            # Añadir etiqueta
            self.canvas.create_text(x1 + 5, y1 + 5, text=nombre, fill=color, 
                                   anchor="nw", font=("Arial", 10, "bold"), tags="zones")
    
    def zoom_in(self):
        """Aumentar zoom"""
        self.current_zoom *= self.zoom_factor
        self.actualizar_imagen()
    
    def zoom_out(self):
        """Disminuir zoom"""
        self.current_zoom /= self.zoom_factor
        if self.current_zoom < 0.1:
            self.current_zoom = 0.1
        self.actualizar_imagen()
    
    def zoom_reset(self):
        """Resetear zoom al 100%"""
        self.current_zoom = 1.0
        self.canvas_x = 0
        self.canvas_y = 0
        self.actualizar_imagen()
    
    def set_zoom(self, factor):
        """Establecer un nivel de zoom específico"""
        self.current_zoom = factor
        self.actualizar_imagen()
    
    def on_mousewheel(self, event):
        """Manejar zoom con rueda del ratón"""
        if event.delta > 0 or event.num == 4:  # Scroll up
            self.zoom_in()
        else:  # Scroll down
            self.zoom_out()
    
    def on_pan_start(self, event):
        """Iniciar pan (arrastre)"""
        self.pan_start_x = event.x
        self.pan_start_y = event.y
        self.canvas.config(cursor="fleur")
    
    def on_pan_move(self, event):
        """Mover durante pan"""
        delta_x = event.x - self.pan_start_x
        delta_y = event.y - self.pan_start_y
        self.canvas_x -= delta_x
        self.canvas_y -= delta_y
        self.pan_start_x = event.x
        self.pan_start_y = event.y
        self.actualizar_imagen()
    
    def on_pan_end(self, event):
        """Finalizar pan"""
        self.canvas.config(cursor="cross")
    
    def centrar_imagen(self, event):
        """Centrar la imagen en el punto del doble click"""
        # Obtener posición del canvas
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        # Centrar en esa posición
        ancho_canvas = self.canvas.winfo_width()
        alto_canvas = self.canvas.winfo_height()
        
        self.canvas_x = canvas_x - ancho_canvas / 2
        self.canvas_y = canvas_y - alto_canvas / 2
        
        self.actualizar_imagen()
    
    def cambiar_modo(self, *args):
        """Cambiar modo de visualización"""
        self.actualizar_imagen()
    
    def ajustar_brillo_contraste(self, *args):
        """Ajustar brillo y contraste"""
        self.actualizar_imagen()
    
    def resetear_ajustes(self):
        """Resetear todos los ajustes"""
        self.brillo_var.set(1.0)
        self.contraste_var.set(1.0)
        self.actualizar_imagen()