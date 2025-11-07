import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
from gestores.gestor_usuario import GestorUsuarios
from gestores.gestor_inventario import GestorInventario
from gestores.gestor_ventas import GestorVentas
from gestores.gestor_compras import GestorCompras
from gestores.gestor_reportes import GestorReportes
from gestores.gestor_recordatorio import GestorRecordatorios
from algoritmos.ordenamientos import quick_sort
from modelos.usuario import Admin
from utilidades.constantes import ROL_ADMIN, ROL_EMPLEADO

class VentanaAdminMenu(tk.Toplevel):
    
    def __init__(self, master, usuario: Admin, gestores: dict):
        super().__init__(master)
        self.usuario = usuario
        self.gestores = gestores
        self.inventario_orden_columna = "sku"
        self.inventario_orden_ascendente = True       
        self.title(f"Menú de Administrador - ¡Bienvenido, {self.usuario.nombre_usuario}!")
        self.geometry("900x650")        
        self.notebook = ttk.Notebook(self)
        
        # --- Pestañas ---
        self.tab_dashboard = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_dashboard, text="Dashboard")
        self.crear_widgets_dashboard()
        
        self.tab_inventario = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_inventario, text="Inventario")
        self.crear_widgets_inventario()
        
        self.tab_usuarios = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_usuarios, text="Usuarios")
        self.crear_widgets_usuarios()

        self.tab_reportes = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_reportes, text="Reportes")
        self.crear_widgets_reportes()
        
        self.notebook.pack(expand=True, fill="both")
        self.protocol("WM_DELETE_WINDOW", self.master.destroy)
        
        self._actualizar_dashboard()

    
    # PESTAÑA 1: DASHBOARD 
    def crear_widgets_dashboard(self):
        frame_dash = ttk.Frame(self.tab_dashboard); frame_dash.pack(fill="both", expand=True)
        lbl_titulo = ttk.Label(frame_dash, text="Panel de Control", font=("Arial", 16, "bold")); lbl_titulo.pack(pady=10)
        btn_actualizar_dash = ttk.Button(frame_dash, text="Actualizar Recordatorios", command=self._actualizar_dashboard); btn_actualizar_dash.pack(pady=5)
        frame_alertas = ttk.LabelFrame(frame_dash, text="Alertas y Recordatorios (Stock Bajo)", padding="10"); frame_alertas.pack(fill="both", expand=True, padx=10, pady=10)
        self.listbox_alertas = tk.Listbox(frame_alertas, height=20, font=("Arial", 10))
        scrollbar_alertas = ttk.Scrollbar(frame_alertas, orient="vertical", command=self.listbox_alertas.yview); self.listbox_alertas.configure(yscrollcommand=scrollbar_alertas.set)
        scrollbar_alertas.pack(side="right", fill="y"); self.listbox_alertas.pack(side="left", fill="both", expand=True)

    def _actualizar_dashboard(self):
        self.listbox_alertas.delete(0, tk.END)
        try:
            self.gestores["recordatorios"].generar_recordatorios_stock_bajo()
            while self.gestores["recordatorios"].hay_recordatorios_pendientes():
                recordatorio = self.gestores["recordatorios"].obtener_siguiente_recordatorio()
                self.listbox_alertas.insert(tk.END, str(recordatorio))
                if recordatorio.tipo == "Alerta Stock": self.listbox_alertas.itemconfig(tk.END, {'bg':'#fff0f0'})
            if self.listbox_alertas.size() == 0: self.listbox_alertas.insert(tk.END, "¡Todo en orden! No hay alertas de stock bajo.")
        except Exception as e: messagebox.showerror("Error de Dashboard", f"No se pudieron cargar las alertas: {e}")

        
    # PESTAÑA 2: INVENTARIO 
    def crear_widgets_inventario(self):
        frame_superior = ttk.Frame(self.tab_inventario); frame_superior.pack(fill="x", pady=10)
        form_nuevo = ttk.LabelFrame(frame_superior, text="Agregar Producto Nuevo", padding="10"); form_nuevo.pack(side="left", fill="x", expand=True, padx=5)
        ttk.Label(form_nuevo, text="SKU:").grid(row=0, column=0, sticky="w", padx=5, pady=2); self.entry_inv_sku = ttk.Entry(form_nuevo); self.entry_inv_sku.grid(row=0, column=1, sticky="we", padx=5, pady=2)
        ttk.Label(form_nuevo, text="Nombre:").grid(row=1, column=0, sticky="w", padx=5, pady=2); self.entry_inv_nombre = ttk.Entry(form_nuevo); self.entry_inv_nombre.grid(row=1, column=1, sticky="we", padx=5, pady=2)
        ttk.Label(form_nuevo, text="P. Compra:").grid(row=2, column=0, sticky="w", padx=5, pady=2); self.entry_inv_compra = ttk.Entry(form_nuevo); self.entry_inv_compra.grid(row=2, column=1, sticky="we", padx=5, pady=2)
        ttk.Label(form_nuevo, text="P. Venta:").grid(row=3, column=0, sticky="w", padx=5, pady=2); self.entry_inv_venta = ttk.Entry(form_nuevo); self.entry_inv_venta.grid(row=3, column=1, sticky="we", padx=5, pady=2)
        ttk.Label(form_nuevo, text="Stock Inicial:").grid(row=4, column=0, sticky="w", padx=5, pady=2); self.entry_inv_stock = ttk.Entry(form_nuevo); self.entry_inv_stock.grid(row=4, column=1, sticky="we", padx=5, pady=2)
        btn_agregar = ttk.Button(form_nuevo, text="Agregar Producto", command=self._agregar_producto); btn_agregar.grid(row=5, column=0, columnspan=2, pady=10)
        form_stock = ttk.LabelFrame(frame_superior, text="Registrar Compra (Añadir Stock)", padding="10"); form_stock.pack(side="left", fill="x", expand=True, padx=5)
        ttk.Label(form_stock, text="SKU del Producto:").grid(row=0, column=0, sticky="w", padx=5, pady=2); self.entry_stock_sku = ttk.Entry(form_stock); self.entry_stock_sku.grid(row=0, column=1, sticky="we", padx=5, pady=2)
        ttk.Label(form_stock, text="Cantidad a Añadir:").grid(row=1, column=0, sticky="w", padx=5, pady=2); self.entry_stock_cantidad = ttk.Entry(form_stock); self.entry_stock_cantidad.grid(row=1, column=1, sticky="we", padx=5, pady=2)
        btn_add_stock = ttk.Button(form_stock, text="Añadir Stock", command=self._anadir_stock); btn_add_stock.grid(row=2, column=0, columnspan=2, pady=10)

        # --- Frame Inferior (Lista de Productos) ---
        frame_inferior = ttk.LabelFrame(self.tab_inventario, text="Inventario Actual (Haz clic en la cabecera para ordenar)", padding="10")
        frame_inferior.pack(fill="both", expand=True, pady=10)
        
        self.tree_productos = ttk.Treeview(frame_inferior, columns=("sku", "nombre", "p_compra", "p_venta", "stock"), show="headings")
        
        # Guardamos los nombres base de las cabeceras
        self.headers_inventario = {
            "sku": "SKU", "nombre": "Nombre", "p_compra": "P. Compra",
            "p_venta": "P. Venta", "stock": "Stock"
        }
        
        for col, text in self.headers_inventario.items():
            self.tree_productos.heading(col, text=text, 
                command=lambda c=col: self._ordenar_productos_por_columna(c))
            
        self.tree_productos.column("sku", width=100); self.tree_productos.column("nombre", width=300); self.tree_productos.column("p_compra", width=100, anchor="center"); self.tree_productos.column("p_venta", width=100, anchor="center"); self.tree_productos.column("stock", width=80, anchor="center")
        
        scrollbar = ttk.Scrollbar(frame_inferior, orient="vertical", command=self.tree_productos.yview); self.tree_productos.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y"); self.tree_productos.pack(side="left", fill="both", expand=True)
        
        self._ordenar_productos_por_columna(columna_a_ordenar="sku", forzar_carga=True)


    def _cargar_productos_treeview(self, lista_productos):

        for item in self.tree_productos.get_children(): self.tree_productos.delete(item)
        try:
            for prod in lista_productos:
                self.tree_productos.insert("", "end", iid=prod.sku, values=(prod.sku, prod.nombre, f"Q{prod.precio_compra:.2f}", f"Q{prod.precio_venta:.2f}", prod.stock))
        except Exception as e: messagebox.showerror("Error al Cargar", f"No se pudieron cargar los productos: {e}")

    def _reset_headers_inventario(self):
        """Resetea todas las cabeceras de inventario a su texto original."""
        for col, text in self.headers_inventario.items():
            self.tree_productos.heading(col, text=text)

    def _ordenar_productos_por_columna(self, columna_a_ordenar, forzar_carga=False):

        if not forzar_carga and self.inventario_orden_columna == columna_a_ordenar:
            self.inventario_orden_ascendente = not self.inventario_orden_ascendente
        else:
            self.inventario_orden_ascendente = True
        self.inventario_orden_columna = columna_a_ordenar

        clave_orden = None
        if columna_a_ordenar == "sku": clave_orden = lambda p: p.sku
        elif columna_a_ordenar == "nombre": clave_orden = lambda p: p.nombre.lower()
        elif columna_a_ordenar == "p_compra": clave_orden = lambda p: p.precio_compra
        elif columna_a_ordenar == "p_venta": clave_orden = lambda p: p.precio_venta
        elif columna_a_ordenar == "stock": clave_orden = lambda p: p.stock
        if not clave_orden: return

        try:
            productos = self.gestores["inventario"].obtener_todos_los_productos()
            lista_ordenada = quick_sort(lista=productos, clave=clave_orden, ascendente=self.inventario_orden_ascendente)
            
            self._cargar_productos_treeview(lista_ordenada)
            self._reset_headers_inventario()
            
            icono = "▲" if self.inventario_orden_ascendente else "▼"
            texto_original = self.headers_inventario[columna_a_ordenar]
            self.tree_productos.heading(columna_a_ordenar, text=f"{texto_original} {icono}")
            
        except Exception as e:
            messagebox.showerror("Error al Ordenar", f"No se pudo ordenar la lista: {e}")

    def _agregar_producto(self):
        sku = self.entry_inv_sku.get(); nombre = self.entry_inv_nombre.get(); p_compra = self.entry_inv_compra.get(); p_venta = self.entry_inv_venta.get(); stock = self.entry_inv_stock.get()
        try:
            exito, msg = self.gestores["inventario"].agregar_producto(sku, nombre, p_compra, p_venta, stock, actor_actual=self.usuario)
            if exito: messagebox.showinfo("Éxito", msg); self._ordenar_productos_por_columna(self.inventario_orden_columna, forzar_carga=True); self._limpiar_formulario_producto()
            else: messagebox.showerror("Error al Agregar", msg)
        except Exception as e: messagebox.showerror("Error de Validación", f"Revise los datos ingresados: {e}")

    def _anadir_stock(self):
        sku = self.entry_stock_sku.get(); cantidad_str = self.entry_stock_cantidad.get()
        if not sku or not cantidad_str: messagebox.showwarning("Campos Vacíos", "Debe ingresar SKU y Cantidad."); return
        try: cantidad = int(cantidad_str);
        except ValueError as e: messagebox.showerror("Dato Inválido", f"Cantidad no válida: {e}"); return
        exito = self.gestores["inventario"].actualizar_stock_producto(sku, cantidad)
        if exito: messagebox.showinfo("Éxito", f"Stock para {sku} actualizado exitosamente."); self._ordenar_productos_por_columna(self.inventario_orden_columna, forzar_carga=True); self.entry_stock_sku.delete(0, tk.END); self.entry_stock_cantidad.delete(0, tk.END)
        else: messagebox.showerror("Error", f"No se pudo actualizar el stock para {sku}. Verifique el SKU.")

    # PESTAÑA 3: USUARIOS 
    def crear_widgets_usuarios(self):
        form_usuario = ttk.LabelFrame(self.tab_usuarios, text="Crear Nuevo Usuario", padding="10"); form_usuario.pack(side="left", fill="y", padx=10, pady=10, anchor="n")
        ttk.Label(form_usuario, text="Nombre de Usuario:").grid(row=0, column=0, sticky="w", padx=5, pady=3); self.entry_user_nombre = ttk.Entry(form_usuario, width=30); self.entry_user_nombre.grid(row=1, column=0, sticky="we", padx=5, pady=3)
        ttk.Label(form_usuario, text="Contraseña:").grid(row=2, column=0, sticky="w", padx=5, pady=3); self.entry_user_pass = ttk.Entry(form_usuario, width=30, show="*"); self.entry_user_pass.grid(row=3, column=0, sticky="we", padx=5, pady=3)
        ttk.Label(form_usuario, text="Rol:").grid(row=4, column=0, sticky="w", padx=5, pady=3); self.combo_user_rol = ttk.Combobox(form_usuario, values=[ROL_EMPLEADO, ROL_ADMIN], state="readonly"); self.combo_user_rol.current(0); self.combo_user_rol.grid(row=5, column=0, sticky="we", padx=5, pady=3)
        btn_crear_usuario = ttk.Button(form_usuario, text="Crear Usuario", command=self._agregar_usuario); btn_crear_usuario.grid(row=6, column=0, pady=15)
        frame_lista_usuarios = ttk.LabelFrame(self.tab_usuarios, text="Usuarios Registrados", padding="10"); frame_lista_usuarios.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        self.tree_usuarios = ttk.Treeview(frame_lista_usuarios, columns=("id", "nombre", "rol"), show="headings"); self.tree_usuarios.heading("id", text="ID"); self.tree_usuarios.heading("nombre", text="Nombre de Usuario"); self.tree_usuarios.heading("rol", text="Rol")
        self.tree_usuarios.column("id", width=50, anchor="center"); self.tree_usuarios.column("nombre", width=200); self.tree_usuarios.column("rol", width=100, anchor="center")
        scrollbar_user = ttk.Scrollbar(frame_lista_usuarios, orient="vertical", command=self.tree_usuarios.yview); self.tree_usuarios.configure(yscrollcommand=scrollbar_user.set)
        scrollbar_user.pack(side="right", fill="y"); self.tree_usuarios.pack(side="left", fill="both", expand=True)
        self._cargar_usuarios_treeview()

    def _cargar_usuarios_treeview(self):
        for item in self.tree_usuarios.get_children(): self.tree_usuarios.delete(item)
        try:
            usuarios = self.gestores["usuarios"].obtener_todos_los_usuarios()
            for user in usuarios: self.tree_usuarios.insert("", "end", iid=user.id_usuario, values=(user.id_usuario, user.nombre_usuario, user.rol))
        except Exception as e: messagebox.showerror("Error al Cargar", f"No se pudieron cargar los usuarios: {e}")

    def _limpiar_formulario_usuario(self):
        self.entry_user_nombre.delete(0, tk.END); self.entry_user_pass.delete(0, tk.END); self.combo_user_rol.current(0)

    def _agregar_usuario(self):
        nombre = self.entry_user_nombre.get(); password = self.entry_user_pass.get(); rol = self.combo_user_rol.get()
        try:
            exito, msg = self.gestores["usuarios"].crear_usuario(nombre, password, rol, actor_actual=self.usuario)
            if exito: messagebox.showinfo("Éxito", msg); self._cargar_usuarios_treeview(); self._limpiar_formulario_usuario()
            else: messagebox.showerror("Error al Crear", msg)
        except Exception as e: messagebox.showerror("Error", f"Ocurrió un error inesperado: {e}")


    # PESTAÑA 4: REPORTES
    def crear_widgets_reportes(self):

        frame_reportes = ttk.Frame(self.tab_reportes, padding="10"); frame_reportes.pack(fill="both", expand=True)
        frame_botones = ttk.Frame(frame_reportes); frame_botones.pack(fill="x", pady=5)
        btn_reporte_ventas = ttk.Button(frame_botones, text="Generar Reporte de Ventas Simple", command=self._generar_reporte_ventas); btn_reporte_ventas.pack(side="left", padx=5)
        btn_reporte_mas_vendido = ttk.Button(frame_botones, text="Ver Producto Más Vendido", command=self._generar_reporte_mas_vendido); btn_reporte_mas_vendido.pack(side="left", padx=5)
        self.txt_reportes = scrolledtext.ScrolledText(frame_reportes, wrap=tk.WORD, font=("Courier New", 10), height=25); self.txt_reportes.pack(fill="both", expand=True, pady=10); self.txt_reportes.insert(tk.END, "Presione un botón para generar un reporte..."); self.txt_reportes.config(state="disabled")

    def _limpiar_texto_reporte(self):
        self.txt_reportes.config(state="normal"); self.txt_reportes.delete("1.0", tk.END)

    def _escribir_en_reporte(self, texto: str):
        self.txt_reportes.insert(tk.END, texto); self.txt_reportes.config(state="disabled")

    def _generar_reporte_ventas(self):
        self._limpiar_texto_reporte()
        try:
            num_ventas, ingreso, reporte_str = self.gestores["reportes"].generar_reporte_ventas_simple()
            if num_ventas == 0: self._escribir_en_reporte("Aún no se han registrado ventas.")
            else: self._escribir_en_reporte(reporte_str)
        except Exception as e: self._escribir_en_reporte(f"Error al generar reporte de ventas: {e}"); messagebox.showerror("Error de Reporte", f"No se pudo generar el reporte: {e}")

    def _generar_reporte_mas_vendido(self):
        self._limpiar_texto_reporte()
        try:
            resultado = self.gestores["reportes"].obtener_producto_mas_vendido()
            reporte_str = "--- Reporte: Producto Más Vendido ---\n\n"
            if resultado is None: reporte_str += "Aún no se han vendido productos."
            else: sku, nombre, cantidad = resultado; reporte_str += f"Producto Estrella: {nombre} (SKU: {sku})\n"; reporte_str += f"Unidades vendidas: {cantidad}\n"
            self._escribir_en_reporte(reporte_str)
        except Exception as e: self._escribir_en_reporte(f"Error al generar reporte: {e}"); messagebox.showerror("Error de Reporte", f"No se pudo generar el reporte: {e}")