# treeview_manager.py
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os

class TreeviewManager:
    def __init__(self, tree_widget, db_manager, image_manager):
        self.tree = tree_widget
        self.db = db_manager
        self.image_manager = image_manager
        self.image_cache = {}
        
        # Configurar el treeview
        self.tree.configure(columns=('ID', 'Título', 'País', 'Número', 'Imagen'))
        
        # Definir encabezados
        self.tree.heading('#0', text='Sello')
        self.tree.heading('ID', text='ID')
        self.tree.heading('Título', text='Título')
        self.tree.heading('País', text='País')
        self.tree.heading('Número', text='Número')
        
        # Configurar columnas
        self.tree.column('#0', width=200)
        self.tree.column('ID', width=50)
        self.tree.column('Título', width=250)
        self.tree.column('País', width=100)
        self.tree.column('Número', width=80)
    
    def cargar_estructura_epocas(self):
        """Cargar estructura organizada por época -> año -> sellos"""
        try:
            # Limpiar treeview
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Obtener estructura
            estructura = self.db.obtener_estructura_epocas()
            
            for epoca in sorted(estructura.keys()):
                # Nodo de época
                epoca_id = self.tree.insert('', 'end', text=f"📁 {epoca}", 
                                          values=('', '', '', '', ''), 
                                          open=False, tags=('epoca',))
                
                for año in estructura[epoca]:
                    # Nodo de año
                    año_id = self.tree.insert(epoca_id, 'end', text=f"📅 {año}", 
                                            values=('', '', '', '', ''),
                                            open=False, tags=('año',))
                    
                    # Sellos en este año
                    for sello in estructura[epoca][año]:
                        sello_id = sello.get('ID', '')
                        titulo = sello.get('Título', 'Sin título')
                        pais = sello.get('País', '')
                        numero = sello.get('Número_sello', '')
                        imagen = sello.get('Imagen', '')
                        
                        # Crear texto para el nodo (con emoji según estado si está en colección)
                        emoji = self._obtener_emoji_estado(sello_id)
                        
                        self.tree.insert(año_id, 'end', 
                                       text=f"{emoji} {titulo[:30]}{'...' if len(titulo) > 30 else ''}",
                                       values=(sello_id, titulo, pais, numero, imagen),
                                       tags=('sello',))
            
        except Exception as e:
            print(f"Error cargando estructura de épocas: {e}")
 
   
    def _obtener_emoji_estado(self, sello_id):
        """Obtener emoji según el estado en la colección"""
        try:
            # Usar el collection_manager para obtener estadísticas
            # Verificar si tiene ejemplares en colección
            from collection_manager import CollectionManager
            cm = CollectionManager(self.db)
            resumen = cm.obtener_resumen_sello(sello_id)
        
            if resumen and resumen['total_ejemplares'] > 0:
                # Verificar el estado más común
                estados = resumen.get('estados', {})
                if estados:
                    estado_principal = max(estados, key=estados.get)
                    if 'Nuevo' in estado_principal:
                        return '🆕'
                    elif 'Usado' in estado_principal:
                        return '✅'
                    elif 'Sobre' in estado_principal:
                        return '✉️'
                    elif 'Bloque' in estado_principal:
                        return '🧱'
                return '📦'  # Tiene ejemplares pero sin estado específico
            return '📄'  # Sin ejemplares en colección
        except:
            return '📄'

    
    def obtener_sello_seleccionado(self):
        """Obtener el sello seleccionado en el treeview"""
        seleccion = self.tree.selection()
        if seleccion:
            item = seleccion[0]
            tags = self.tree.item(item, 'tags')
            if 'sello' in tags:
                valores = self.tree.item(item, 'values')
                if len(valores) >= 1:
                    return int(valores[0])  # Devuelve el ID
        return None
    
    def obtener_imagen_miniatura(self, sello_id, size=(50, 50)):
        """Obtener imagen en miniatura para un sello"""
        if sello_id in self.image_cache:
            return self.image_cache[sello_id]
        
        try:
            # Obtener datos del sello
            sello = self.db.obtener_sello(sello_id)
            if not sello:
                return None
            
            nombre_imagen = sello.get('Imagen', '')
            pais = sello.get('País', '')
            año = sello.get('Año_Emisión', '')
            
            if nombre_imagen:
                ruta = self.image_manager.obtener_ruta_imagen(pais, año, str(nombre_imagen))
                if ruta and os.path.exists(ruta):
                    # Crear miniatura
                    img = Image.open(ruta)
                    img.thumbnail(size, Image.Resampling.LANCZOS)
                    
                    # Convertir para tkinter
                    photo = ImageTk.PhotoImage(img)
                    
                    # Cachear
                    self.image_cache[sello_id] = photo
                    return photo
        
        except Exception as e:
            print(f"Error creando miniatura: {e}")
        
        return None
    
    def expandir_todo(self):
        """Expandir todos los nodos del treeview"""
        def expandir_recursivo(item):
            self.tree.item(item, open=True)
            for child in self.tree.get_children(item):
                expandir_recursivo(child)
        
        for item in self.tree.get_children():
            expandir_recursivo(item)
    
    def colapsar_todo(self):
        """Colapsar todos los nodos del treeview"""
        def colapsar_recursivo(item):
            self.tree.item(item, open=False)
            for child in self.tree.get_children(item):
                colapsar_recursivo(child)
        
        for item in self.tree.get_children():
            colapsar_recursivo(item)
    
    def filtrar_por_texto(self, texto):
        """Filtrar sellos por texto"""
        texto = texto.lower().strip()
        if not texto:
            # Mostrar todo si no hay filtro
            for item in self.tree.get_children(''):
                self.tree.item(item, open=True)
                for child in self.tree.get_children(item):
                    self.tree.item(child, open=True)
            return
        
        # Ocultar todo primero
        for item in self.tree.get_children(''):
            self.tree.item(item, open=False)
        
        # Buscar coincidencias
        coincidencias = set()
        
        for item in self.tree.get_children(''):
            for año_item in self.tree.get_children(item):
                for sello_item in self.tree.get_children(año_item):
                    valores = self.tree.item(sello_item, 'values')
                    texto_item = self.tree.item(sello_item, 'text').lower()
                    
                    # Verificar coincidencia
                    if (texto in texto_item or 
                        texto in str(valores[1]).lower() or  # Título
                        texto in str(valores[2]).lower()):   # País
                        
                        # Marcar para mostrar
                        coincidencias.add(item)  # Época
                        coincidencias.add(año_item)  # Año
                        self.tree.item(sello_item, open=True)
                    else:
                        # Ocultar sello no coincidente
                        self.tree.detach(sello_item)
        
        # Expandir épocas y años con coincidencias
        for item in coincidencias:
            self.tree.item(item, open=True)