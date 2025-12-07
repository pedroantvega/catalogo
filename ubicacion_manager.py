# [file name]: ubicacion_manager.py
import pandas as pd
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
import json
import os

class UbicacionManager:
    def __init__(self, db_manager):
        self.db = db_manager
        self.estructura_ubicaciones = self.cargar_estructura()
        
    def cargar_estructura(self):
        """Cargar estructura de ubicaciones desde archivo o crear por defecto"""
        estructura_archivo = "data/estructura_ubicaciones.json"
        
        if os.path.exists(estructura_archivo):
            try:
                with open(estructura_archivo, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        
        # Estructura por defecto
        estructura = {
            "niveles": [
                {"nombre": "Habitación/Cuarto", "abreviatura": "HB"},
                {"nombre": "Mueble/Estantería", "abreviatura": "MU"},
                {"nombre": "Cajón/Nicho", "abreviatura": "CJ"},
                {"nombre": "Caja/Contenedor", "abreviatura": "CA"},
                {"nombre": "Álbum/Carpeta", "abreviatura": "AL"},
                {"nombre": "Página/Posición", "abreviatura": "PG"},
                {"nombre": "Subposición", "abreviatura": "SP"}
            ],
            "valores_predefinidos": {
                "Habitación/Cuarto": ["Despacho", "Sala", "Dormitorio", "Trastero", "Archivo"],
                "Mueble/Estantería": ["Estantería A", "Estantería B", "Estantería C", "Armario", "Cajonera"],
                "Cajón/Nicho": ["Cajón 1", "Cajón 2", "Cajón 3", "Cajón 4", "Cajón 5"],
                "Caja/Contenedor": ["Caja Roja", "Caja Azul", "Caja Verde", "Caja Transparente", "Caja de Cartón"],
                "Álbum/Carpeta": ["Álbum España", "Álbum Europa", "Álbum Mundial", "Carpeta Temática", "Carpeta Varios"],
                "Página/Posición": ["Página 1", "Página 2", "Página 3", "Posición A", "Posición B"],
                "Subposición": ["Superior", "Inferior", "Izquierda", "Derecha", "Centro"]
            },
            "historial_cambios": {}
        }
        
        # Guardar estructura por defecto
        self.guardar_estructura(estructura)
        return estructura
    
    def guardar_estructura(self, estructura):
        """Guardar estructura de ubicaciones en archivo"""
        try:
            os.makedirs("data", exist_ok=True)
            with open("data/estructura_ubicaciones.json", 'w', encoding='utf-8') as f:
                json.dump(estructura, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error guardando estructura: {e}")
            return False
    
    def obtener_niveles(self):
        """Obtener lista de niveles de ubicación"""
        return self.estructura_ubicaciones.get("niveles", [])
    
    def obtener_valores_predefinidos(self, nivel):
        """Obtener valores predefinidos para un nivel"""
        return self.estructura_ubicaciones.get("valores_predefinidos", {}).get(nivel, [])
    
    def agregar_valor_predefinido(self, nivel, valor):
        """Agregar un valor predefinido a un nivel"""
        if nivel not in self.estructura_ubicaciones["valores_predefinidos"]:
            self.estructura_ubicaciones["valores_predefinidos"][nivel] = []
        
        if valor not in self.estructura_ubicaciones["valores_predefinidos"][nivel]:
            self.estructura_ubicaciones["valores_predefinidos"][nivel].append(valor)
            self.guardar_estructura(self.estructura_ubicaciones)
            return True
        return False
    
    def eliminar_valor_predefinido(self, nivel, valor):
        """Eliminar un valor predefinido de un nivel"""
        if nivel in self.estructura_ubicaciones["valores_predefinidos"]:
            if valor in self.estructura_ubicaciones["valores_predefinidos"][nivel]:
                self.estructura_ubicaciones["valores_predefinidos"][nivel].remove(valor)
                self.guardar_estructura(self.estructura_ubicaciones)
                return True
        return False
    
    def obtener_ubicacion_completa(self, ejemplar_id):
        """Obtener la ubicación completa de un ejemplar"""
        try:
            df = self.db.df['Coleccion']
            ejemplar = df[df['ID_Ejemplar'] == ejemplar_id]
            
            if not ejemplar.empty:
                ubicacion = []
                for nivel_info in self.obtener_niveles():
                    nivel_nombre = nivel_info["nombre"]
                    columna = f"ubicacion_{nivel_info['abreviatura']}"
                    
                    if columna in df.columns:
                        valor = ejemplar.iloc[0].get(columna, '')
                        if pd.notna(valor) and str(valor).strip():
                            ubicacion.append(f"{nivel_info['abreviatura']}: {valor}")
                
                return " | ".join(ubicacion) if ubicacion else "Sin ubicación"
            return "No encontrado"
        except Exception as e:
            print(f"Error obteniendo ubicación: {e}")
            return "Error"
    
    def actualizar_ubicacion_ejemplar(self, ejemplar_id, ubicacion_datos):
        """Actualizar la ubicación de un ejemplar con historial"""
        try:
            # Obtener ubicación actual
            ubicacion_actual = self.obtener_ubicacion_completa(ejemplar_id)
            
            # Actualizar en la base de datos
            df = self.db.df['Coleccion']
            idx = df[df['ID_Ejemplar'] == ejemplar_id].index
            
            if len(idx) > 0:
                # Registrar cambio en historial
                self.registrar_cambio_ubicacion(
                    ejemplar_id, 
                    ubicacion_actual, 
                    ubicacion_datos
                )
                
                # Actualizar campos
                for nivel_info in self.obtener_niveles():
                    columna = f"ubicacion_{nivel_info['abreviatura']}"
                    if columna in ubicacion_datos:
                        df.at[idx[0], columna] = ubicacion_datos[columna]
                
                # Guardar fecha de cambio
                df.at[idx[0], 'ubicacion_ultimo_cambio'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                return self.db.guardar_excel()
            return False
        except Exception as e:
            print(f"Error actualizando ubicación: {e}")
            return False
    
    def registrar_cambio_ubicacion(self, ejemplar_id, ubicacion_anterior, ubicacion_nueva):
        """Registrar cambio de ubicación en el historial"""
        try:
            historial_key = str(ejemplar_id)
            
            if "historial_cambios" not in self.estructura_ubicaciones:
                self.estructura_ubicaciones["historial_cambios"] = {}
            
            if historial_key not in self.estructura_ubicaciones["historial_cambios"]:
                self.estructura_ubicaciones["historial_cambios"][historial_key] = []
            
            cambio = {
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "anterior": ubicacion_anterior,
                "nuevo": ubicacion_nueva,
                "motivo": "Cambio manual"
            }
            
            self.estructura_ubicaciones["historial_cambios"][historial_key].append(cambio)
            
            # Limitar historial a los últimos 10 cambios
            if len(self.estructura_ubicaciones["historial_cambios"][historial_key]) > 10:
                self.estructura_ubicaciones["historial_cambios"][historial_key] = \
                    self.estructura_ubicaciones["historial_cambios"][historial_key][-10:]
            
            self.guardar_estructura(self.estructura_ubicaciones)
            return True
        except Exception as e:
            print(f"Error registrando cambio: {e}")
            return False
    
    def obtener_historial_ubicacion(self, ejemplar_id):
        """Obtener historial de ubicaciones de un ejemplar"""
        historial_key = str(ejemplar_id)
        return self.estructura_ubicaciones.get("historial_cambios", {}).get(historial_key, [])
    
    def generar_codigo_ubicacion(self, valores_niveles):
        """Generar un código de ubicación compacto"""
        codigo_parts = []
        
        for nivel_info in self.obtener_niveles():
            abreviatura = nivel_info["abreviatura"]
            valor = valores_niveles.get(f"ubicacion_{abreviatura}", "")
            
            if valor and pd.notna(valor) and str(valor).strip():
                # Tomar primeras letras o abreviar
                if len(valor) <= 3:
                    codigo_parts.append(f"{abreviatura}{valor}")
                else:
                    codigo_parts.append(f"{abreviatura}{valor[:3]}")
        
        return "-".join(codigo_parts) if codigo_parts else "SIN-UBIC"
    
    def buscar_por_ubicacion(self, criterios):
        """Buscar ejemplares por criterios de ubicación"""
        try:
            df = self.db.df['Coleccion']
            
            for nivel_info in self.obtener_niveles():
                columna = f"ubicacion_{nivel_info['abreviatura']}"
                if columna in criterios and criterios[columna]:
                    valor = str(criterios[columna]).strip()
                    if valor:
                        df = df[df[columna].astype(str).str.contains(valor, case=False, na=False)]
            
            return df.to_dict('records')
        except Exception as e:
            print(f"Error buscando por ubicación: {e}")
            return []

    def agregar_nivel_dialogo(self):
        """Diálogo para agregar nuevo nivel - VERSIÓN COMPLETA"""
        dialogo = tk.Toplevel()
        dialogo.title("Agregar Nivel de Ubicación")
        dialogo.geometry("400x200")
    
        ttk.Label(dialogo, text="Nombre del nivel:").pack(pady=5)
        nombre_var = tk.StringVar()
        ttk.Entry(dialogo, textvariable=nombre_var, width=30).pack(pady=5)
    
        ttk.Label(dialogo, text="Abreviatura (2-3 letras):").pack(pady=5)
        abrev_var = tk.StringVar()
        ttk.Entry(dialogo, textvariable=abrev_var, width=10).pack(pady=5)
    
        def guardar():
            nombre = nombre_var.get().strip()
            abrev = abrev_var.get().strip().upper()
        
            if not nombre or not abrev:
                messagebox.showerror("Error", "Debe completar ambos campos")
                return
        
            if len(abrev) < 2 or len(abrev) > 3:
                messagebox.showerror("Error", "La abreviatura debe tener 2-3 letras")
                return
        
            # Verificar que no exista ya
            for nivel in self.estructura_ubicaciones["niveles"]:
                if nivel["nombre"] == nombre or nivel["abreviatura"] == abrev:
                    messagebox.showerror("Error", 
                        f"Ya existe un nivel con ese nombre ({nivel['nombre']}) o abreviatura ({nivel['abreviatura']})")
                    return
        
            # Agregar nuevo nivel
            self.estructura_ubicaciones["niveles"].append({
                "nombre": nombre,
                "abreviatura": abrev
            })
            
            # Agregar entrada vacía para valores predefinidos
            if nombre not in self.estructura_ubicaciones["valores_predefinidos"]:
                self.estructura_ubicaciones["valores_predefinidos"][nombre] = []
        
            if self.guardar_estructura(self.estructura_ubicaciones):
                messagebox.showinfo("Éxito", "Nivel agregado correctamente")
                dialogo.destroy()
            else:
                messagebox.showerror("Error", "No se pudo guardar el nivel")
    
        ttk.Button(dialogo, text="Guardar", command=guardar).pack(pady=20)
        ttk.Button(dialogo, text="Cancelar", command=dialogo.destroy).pack()


    def editar_nivel_dialogo(self, tree):
        """Editar nivel seleccionado"""
        seleccion = tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un nivel para editar")
            return
        
        item = seleccion[0]
        valores = tree.item(item, 'values')
        if not valores:
            return
        
        # El índice está en la primera columna (empezando en 1)
        try:
            indice = int(valores[0]) - 1
        except:
            messagebox.showerror("Error", "No se puede determinar el nivel seleccionado")
            return
        
        if indice < 0 or indice >= len(self.estructura_ubicaciones["niveles"]):
            messagebox.showerror("Error", "Índice de nivel inválido")
            return
        
        nivel_actual = self.estructura_ubicaciones["niveles"][indice]
        
        dialogo = tk.Toplevel()
        dialogo.title("Editar Nivel de Ubicación")
        dialogo.geometry("400x200")
        
        ttk.Label(dialogo, text="Nombre del nivel:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        nombre_var = tk.StringVar(value=nivel_actual["nombre"])
        ttk.Entry(dialogo, textvariable=nombre_var, width=30).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(dialogo, text="Abreviatura (2-3 letras):").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        abrev_var = tk.StringVar(value=nivel_actual["abreviatura"])
        ttk.Entry(dialogo, textvariable=abrev_var, width=10).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        def guardar():
            nuevo_nombre = nombre_var.get().strip()
            nueva_abrev = abrev_var.get().strip().upper()
            
            if not nuevo_nombre or not nueva_abrev:
                messagebox.showerror("Error", "Debe completar ambos campos")
                return
            
            if len(nueva_abrev) > 3:
                messagebox.showerror("Error", "La abreviatura no puede tener más de 3 letras")
                return
            
            # Verificar que no exista ya (excepto el actual)
            for i, nivel in enumerate(self.estructura_ubicaciones["niveles"]):
                if i != indice and (nivel["nombre"] == nuevo_nombre or nivel["abreviatura"] == nueva_abrev):
                    messagebox.showerror("Error", "Ya existe otro nivel con ese nombre o abreviatura")
                    return
            
            # Actualizar nivel
            self.estructura_ubicaciones["niveles"][indice] = {
                "nombre": nuevo_nombre,
                "abreviatura": nueva_abrev
            }
            
            self.guardar_estructura(self.estructura_ubicaciones)
            messagebox.showinfo("Éxito", "Nivel actualizado correctamente")
            
            # Actualizar treeview
            tree.item(item, values=(indice + 1, nuevo_nombre, nueva_abrev))
            dialogo.destroy()
        
        ttk.Button(dialogo, text="Guardar", command=guardar).grid(row=2, column=0, columnspan=2, pady=20)
        ttk.Button(dialogo, text="Cancelar", command=dialogo.destroy).grid(row=3, column=0, columnspan=2)

    def eliminar_nivel_dialogo(self, tree):
        """Eliminar nivel seleccionado"""
        seleccion = tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un nivel para eliminar")
            return
        
        item = seleccion[0]
        valores = tree.item(item, 'values')
        if not valores:
            return
        
        # El índice está en la primera columna (empezando en 1)
        try:
            indice = int(valores[0]) - 1
        except:
            messagebox.showerror("Error", "No se puede determinar el nivel seleccionado")
            return
        
        if indice < 0 or indice >= len(self.estructura_ubicaciones["niveles"]):
            messagebox.showerror("Error", "Índice de nivel inválido")
            return
        
        nivel_a_eliminar = self.estructura_ubicaciones["niveles"][indice]
        
        respuesta = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar el nivel '{nivel_a_eliminar['nombre']}'?\n\n"
            "ADVERTENCIA: Esto eliminará también todos los valores predefinidos asociados a este nivel."
        )
        
        if respuesta:
            # Eliminar nivel
            del self.estructura_ubicaciones["niveles"][indice]
            
            # Eliminar valores predefinidos asociados
            nivel_nombre = nivel_a_eliminar["nombre"]
            if nivel_nombre in self.estructura_ubicaciones["valores_predefinidos"]:
                del self.estructura_ubicaciones["valores_predefinidos"][nivel_nombre]
            
            self.guardar_estructura(self.estructura_ubicaciones)
            
            # Eliminar del treeview
            tree.delete(item)
            
            # Reindexar los elementos restantes
            for i, child in enumerate(tree.get_children()):
                valores_actuales = list(tree.item(child, 'values'))
                valores_actuales[0] = i + 1
                tree.item(child, values=valores_actuales)
            
            messagebox.showinfo("Éxito", "Nivel eliminado correctamente")

    
    def obtener_estadisticas_ubicaciones(self):
        """Obtener estadísticas de ubicaciones"""
        try:
            df = self.db.df['Coleccion']
            stats = {
                'total_ejemplares': len(df),
                'sin_ubicacion': 0,
                'distribucion_niveles': {},
                'ubicaciones_mas_usadas': {}
            }
            
            if not df.empty:
                # Contar sin ubicación
                sin_ubicacion = 0
                for nivel_info in self.obtener_niveles():
                    columna = f"ubicacion_{nivel_info['abreviatura']}"
                    if columna in df.columns:
                        mask = df[columna].isna() | (df[columna].astype(str).str.strip() == '')
                        sin_ubicacion = max(sin_ubicacion, mask.sum())
                
                stats['sin_ubicacion'] = sin_ubicacion
                
                # Distribución por niveles
                for nivel_info in self.obtener_niveles():
                    columna = f"ubicacion_{nivel_info['abreviatura']}"
                    if columna in df.columns:
                        valores = df[columna].dropna().unique()
                        stats['distribucion_niveles'][nivel_info['nombre']] = len(valores)
                        
                        # Ubicaciones más usadas para este nivel
                        if len(valores) > 0:
                            conteo = df[columna].value_counts().head(5).to_dict()
                            stats['ubicaciones_mas_usadas'][nivel_info['nombre']] = conteo
            
            return stats
        except Exception as e:
            print(f"Error obteniendo estadísticas: {e}")
            return {}
    
    def crear_ventana_gestion(self, parent):
        """Crear ventana para gestionar la estructura de ubicaciones"""
        ventana = tk.Toplevel(parent)
        ventana.title("Gestión de Ubicaciones")
        ventana.geometry("800x600")
        
        # Frame principal con notebook
        notebook = ttk.Notebook(ventana)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña 1: Niveles de ubicación
        tab_niveles = ttk.Frame(notebook)
        notebook.add(tab_niveles, text="Niveles de Ubicación")
        self.crear_pestana_niveles(tab_niveles)
        
        # Pestaña 2: Valores predefinidos
        tab_valores = ttk.Frame(notebook)
        notebook.add(tab_valores, text="Valores Predefinidos")
        self.crear_pestana_valores(tab_valores)
        
        # Pestaña 3: Herramientas
        tab_herramientas = ttk.Frame(notebook)
        notebook.add(tab_herramientas, text="Herramientas")
        self.crear_pestana_herramientas(tab_herramientas)
        
        return ventana
    
    def crear_pestana_niveles(self, parent):
        """Crear pestaña para gestionar niveles"""
        # Lista de niveles
        frame_lista = ttk.LabelFrame(parent, text="Niveles definidos")
        frame_lista.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Treeview para niveles
        columns = ('Nivel', 'Nombre', 'Abreviatura')
        tree = ttk.Treeview(frame_lista, columns=columns, show='headings')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(frame_lista, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Cargar niveles
        for nivel in self.obtener_niveles():
            tree.insert('', 'end', values=(len(tree.get_children())+1, nivel['nombre'], nivel['abreviatura']))
        
        # Botones
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Button(btn_frame, text="➕ Agregar nivel", 
                  command=self.agregar_nivel_dialogo).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="✏️ Editar nivel", 
                  command=lambda: self.editar_nivel_dialogo(tree)).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🗑️ Eliminar nivel", 
                  command=lambda: self.eliminar_nivel_dialogo(tree)).pack(side='left', padx=5)
    
    def agregar_nivel_dialogo(self):
        """Diálogo para agregar nuevo nivel"""
        # Implementar diálogo para agregar nivel
        pass
    
    def crear_pestana_valores(self, parent):
        """Crear pestaña para gestionar valores predefinidos - VERSIÓN COMPLETA"""
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
    
        # Panel de selección de nivel
        seleccion_frame = ttk.LabelFrame(main_frame, text="Seleccionar Nivel")
        seleccion_frame.pack(fill='x', padx=10, pady=10)
    
        ttk.Label(seleccion_frame, text="Nivel:").pack(side='left', padx=5, pady=5)
        self.nivel_seleccionado = tk.StringVar()
        niveles_nombres = [nivel['nombre'] for nivel in self.obtener_niveles()]
        self.combo_niveles = ttk.Combobox(seleccion_frame, 
                                         textvariable=self.nivel_seleccionado,
                                         values=niveles_nombres,
                                         width=30,
                                         state='readonly')
        self.combo_niveles.pack(side='left', padx=5, pady=5)
    
        # Lista de valores
        lista_frame = ttk.LabelFrame(main_frame, text="Valores Predefinidos")
        lista_frame.pack(fill='both', expand=True, padx=10, pady=10)
    
        # Treeview para valores
        columns = ('#', 'Valor')
        self.tree_valores = ttk.Treeview(lista_frame, columns=columns, show='headings', height=10)
        self.tree_valores.heading('#', text='#')
        self.tree_valores.heading('Valor', text='Valor')
        self.tree_valores.column('#', width=50, anchor='center')
        self.tree_valores.column('Valor', width=300)
    
        scrollbar = ttk.Scrollbar(lista_frame, orient='vertical', command=self.tree_valores.yview)
        self.tree_valores.configure(yscrollcommand=scrollbar.set)
    
        self.tree_valores.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
        # Función para cargar valores
        def cargar_valores_nivel(event=None):
            # Limpiar treeview
            for item in self.tree_valores.get_children():
                self.tree_valores.delete(item)
        
            nivel = self.nivel_seleccionado.get()
            if nivel:
                valores = self.obtener_valores_predefinidos(nivel)
                for i, valor in enumerate(valores, 1):
                    self.tree_valores.insert('', 'end', values=(i, valor))
    
        self.combo_niveles.bind('<<ComboboxSelected>>', cargar_valores_nivel)
    
        # Panel para agregar/eliminar valores
        accion_frame = ttk.Frame(main_frame)
        accion_frame.pack(fill='x', padx=10, pady=10)
    
        ttk.Label(accion_frame, text="Nuevo valor:").pack(side='left', padx=5)
        self.nuevo_valor_var = tk.StringVar()
        ttk.Entry(accion_frame, textvariable=self.nuevo_valor_var, width=30).pack(side='left', padx=5)
    
        def agregar_valor():
            nivel = self.nivel_seleccionado.get()
            valor = self.nuevo_valor_var.get().strip()
        
            if not nivel:
                messagebox.showwarning("Advertencia", "Seleccione un nivel primero")
                return
        
            if not valor:
                messagebox.showwarning("Advertencia", "Ingrese un valor")
                return
        
            if self.agregar_valor_predefinido(nivel, valor):
                self.nuevo_valor_var.set('')
                cargar_valores_nivel()
                messagebox.showinfo("Éxito", f"Valor '{valor}' agregado al nivel '{nivel}'")
            else:
                messagebox.showwarning("Advertencia", f"El valor '{valor}' ya existe en el nivel '{nivel}'")
    
        def eliminar_valor():
            seleccion = self.tree_valores.selection()
            if not seleccion:
                messagebox.showwarning("Advertencia", "Seleccione un valor para eliminar")
                return
        
            item = seleccion[0]
            valores = self.tree_valores.item(item, 'values')
            if len(valores) >= 2:
                valor_a_eliminar = valores[1]
                nivel = self.nivel_seleccionado.get()
            
                respuesta = messagebox.askyesno("Confirmar", 
                                              f"¿Eliminar el valor '{valor_a_eliminar}' del nivel '{nivel}'?")
            
                if respuesta and self.eliminar_valor_predefinido(nivel, valor_a_eliminar):
                    cargar_valores_nivel()
                    messagebox.showinfo("Éxito", "Valor eliminado")
    
        ttk.Button(accion_frame, text="➕ Agregar", 
                  command=agregar_valor).pack(side='left', padx=5)
        ttk.Button(accion_frame, text="🗑️ Eliminar seleccionado", 
                  command=eliminar_valor).pack(side='left', padx=5)
    
        # Cargar primer nivel si existe
        if niveles_nombres:
            self.combo_niveles.set(niveles_nombres[0])
            cargar_valores_nivel()
    
    def crear_pestana_herramientas(self, parent):
        """Crear pestaña con herramientas de ubicación"""
        # Herramienta 1: Migrar ubicaciones antiguas
        ttk.Button(parent, text="🔄 Migrar ubicaciones antiguas",
                  command=self.migrar_ubicaciones_antiguas).pack(pady=10)
        
        # Herramienta 2: Generar códigos QR de ubicación
        ttk.Button(parent, text="📱 Generar códigos de ubicación",
                  command=self.generar_codigos_ubicacion).pack(pady=10)
        
        # Herramienta 3: Exportar mapa de ubicaciones
        ttk.Button(parent, text="🗺️ Exportar mapa de ubicaciones",
                  command=self.exportar_mapa_ubicaciones).pack(pady=10)
    
    def migrar_ubicaciones_antiguas(self):
        """Migrar ubicaciones de la estructura antigua a la nueva - VERSIÓN MEJORADA"""
        try:
            df = self.db.df['Coleccion']
            migrados = 0
            problemas = []
        
            # Verificar que existan columnas de ubicación
            columnas_ubicacion = ['Clasificador', 'Caja', 'Pagina', 'Ubicacion']
            columnas_existentes = [col for col in columnas_ubicacion if col in df.columns]
        
            if not columnas_existentes:
                messagebox.showinfo("Sin datos", "No se encontraron campos de ubicación antiguos para migrar")
                return 0
        
            for idx, row in df.iterrows():
                try:
                    ubicacion_data = {}
                
                    # Mapeo de campos antiguos a nuevos niveles
                    # Usar los primeros niveles disponibles
                    niveles = self.obtener_niveles()
                
                    if len(niveles) >= 1 and 'Clasificador' in df.columns and pd.notna(row.get('Clasificador')):
                        ubicacion_data[f"ubicacion_{niveles[0]['abreviatura']}"] = str(row['Clasificador'])
                
                    if len(niveles) >= 2 and 'Caja' in df.columns and pd.notna(row.get('Caja')):
                        ubicacion_data[f"ubicacion_{niveles[1]['abreviatura']}"] = str(row['Caja'])
                
                    if len(niveles) >= 3 and 'Pagina' in df.columns and pd.notna(row.get('Pagina')):
                        ubicacion_data[f"ubicacion_{niveles[2]['abreviatura']}"] = str(row['Pagina'])
                
                    if 'Ubicacion' in df.columns and pd.notna(row.get('Ubicacion')):
                        ubicacion_data['ubicacion_notas'] = str(row['Ubicacion'])
                
                    if ubicacion_data:
                        # Actualizar registro
                        for key, value in ubicacion_data.items():
                            if key in df.columns:
                                df.at[idx, key] = value
                    
                        # Generar código de ubicación
                        codigo = self.generar_codigo_ubicacion(ubicacion_data)
                        if 'ubicacion_codigo' in df.columns:
                            df.at[idx, 'ubicacion_codigo'] = codigo
                    
                        migrados += 1
                    
                except Exception as e:
                    problemas.append(f"Fila {idx}: {str(e)}")
        
            if migrados > 0:
                if self.db.guardar_excel():
                    mensaje = f"Se migraron {migrados} registros de ubicación."
                    if problemas:
                        mensaje += f"\n\nProblemas encontrados:\n" + "\n".join(problemas[:5])
                        if len(problemas) > 5:
                            mensaje += f"\n... y {len(problemas)-5} más"
                    messagebox.showinfo("Migración completada", mensaje)
                else:
                    messagebox.showerror("Error", "No se pudo guardar los cambios en el archivo Excel")
            else:
                messagebox.showinfo("Sin cambios", "No se encontraron ubicaciones para migrar o ya estaban migradas")
        
            return migrados
        except Exception as e:
            messagebox.showerror("Error", f"Error en migración: {e}")
            import traceback
            traceback.print_exc()
            return 0

    
    def generar_codigos_ubicacion(self):
        """Generar códigos compactos de ubicación para todos los ejemplares"""
        try:
            df = self.db.df['Coleccion']
            generados = 0
            
            for idx, row in df.iterrows():
                # Obtener valores de ubicación
                valores_niveles = {}
                for nivel_info in self.obtener_niveles():
                    columna = f"ubicacion_{nivel_info['abreviatura']}"
                    if columna in df.columns:
                        valores_niveles[columna] = row.get(columna, '')
                
                # Generar código
                codigo = self.generar_codigo_ubicacion(valores_niveles)
                
                # Guardar código
                if 'codigo_ubicacion' in df.columns:
                    df.at[idx, 'codigo_ubicacion'] = codigo
                    generados += 1
            
            if generados > 0:
                self.db.guardar_excel()
                messagebox.showinfo("Códigos generados", 
                                  f"Se generaron {generados} códigos de ubicación.")
            
            return generados
        except Exception as e:
            messagebox.showerror("Error", f"Error generando códigos: {e}")
            return 0
    
    def exportar_mapa_ubicaciones(self):
        """Exportar mapa visual de ubicaciones"""
        try:
            # Crear estructura para exportar
            mapa = {
                "fecha_exportacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_ejemplares": len(self.db.df['Coleccion']),
                "ubicaciones": []
            }
            
            # Agrupar por ubicación
            for nivel_info in self.obtener_niveles():
                columna = f"ubicacion_{nivel_info['abreviatura']}"
                if columna in self.db.df['Coleccion'].columns:
                    valores = self.db.df['Coleccion'][columna].dropna().unique()
                    
                    for valor in valores:
                        if valor:
                            # Contar ejemplares con esta ubicación
                            count = len(self.db.df['Coleccion'][self.db.df['Coleccion'][columna] == valor])
                            
                            mapa["ubicaciones"].append({
                                "nivel": nivel_info['nombre'],
                                "valor": valor,
                                "cantidad": count,
                                "codigo": f"{nivel_info['abreviatura']}:{valor[:10]}"
                            })
            
            # Guardar como JSON
            export_path = f"data/mapa_ubicaciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(mapa, f, indent=2, ensure_ascii=False)
            
            messagebox.showinfo("Exportación completada", 
                              f"Mapa de ubicaciones exportado a:\n{export_path}")
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Error exportando mapa: {e}")
            return False