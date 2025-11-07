import tkinter as tk
from tkinter import ttk, messagebox
from modelos.usuario import Empleado
from utilidades.helpers import formatear_moneda
from algoritmos.ordenamientos import bubble_sort, selection_sort

class VentanaEmpleadoMenu(tk.Toplevel):
    def __init__(self, master, usuario: Empleado, gestores: dict):
        super().__init__(master)
        
        self.usuario = usuario
        self.gestores = gestores
        self.gestor_ventas = self.gestores["ventas"]
        self.gestor_inventario = self.gestores["inventario"]
        self.lista_resultados_actual = []
        self.resultados_orden_columna = "sku"
        self.resultados_orden_ascendente = True
        
        self.title(f"Menú de Empleado - ¡Bienvenido, {self.usuario.nombre_usuario}!")
        self.geometry("900x700")
        
        self.protocol("WM_DELETE_WINDOW", self.master.destroy)

        # Frame Superior (Control de Venta)
        frame_control = ttk.Frame(self, padding="10"); frame_control.pack(fill="x")
        self.btn_iniciar_venta = ttk.Button(frame_control, text="Iniciar Venta Nueva", command=self._iniciar_venta)
        self.btn_iniciar_venta.pack(side="left", padx=10, pady=10)

        # Frame de Venta Actual
        self.frame_venta_actual = ttk.LabelFrame(self, text="Venta en Progreso", padding="10")
        self.frame_venta_actual.pack(fill="both", expand=True, padx=11, pady=11)

        # Frame Izquierdo (Búsqueda y Carrito)
        frame_izquierdo = ttk.Frame(self.frame_venta_actual); frame_izquierdo.pack(side="left", fill="both", expand=True, padx=5)

        # Área de Búsqueda
        frame_busqueda = ttk.LabelFrame(frame_izquierdo, text="Buscar Producto", padding="10"); frame_busqueda.pack(fill="x")
        ttk.Label(frame_busqueda, text="Buscar por Nombre:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_busqueda_nombre = ttk.Entry(frame_busqueda, width=30); self.entry_busqueda_nombre.grid(row=0, column=1, padx=5, pady=5)
        self.btn_buscar = ttk.Button(frame_busqueda, text="Buscar", command=self._buscar_productos); self.btn_buscar.grid(row=0, column=2, padx=5, pady=5)
        self.entry_busqueda_nombre.bind("<Return>", lambda e: self._buscar_productos())

        # Resultados de Búsqueda (Treeview Modificado)
        frame_resultados = ttk.LabelFrame(frame_izquierdo, text="Resultados (Clic en cabecera para ordenar)", padding="10")
        frame_resultados.pack(fill="both", expand=True, pady=10)
        
        self.tree_resultados = ttk.Treeview(frame_resultados, columns=("sku", "nombre", "stock"), show="headings", height=6)
        self.headers_resultados = {"sku": "SKU", "nombre": "Producto", "stock": "Stock"}
        
        for col, text in self.headers_resultados.items():
            self.tree_resultados.heading(col, text=text,
                command=lambda c=col: self._ordenar_resultados_por_columna(c))

        self.tree_resultados.column("sku", width=80); self.tree_resultados.column("nombre", width=250); self.tree_resultados.column("stock", width=50, anchor="center")
        
        sb_resultados = ttk.Scrollbar(frame_resultados, orient="vertical", command=self.tree_resultados.yview); self.tree_resultados.configure(yscrollcommand=sb_resultados.set)
        sb_resultados.pack(side="right", fill="y"); self.tree_resultados.pack(side="left", fill="both", expand=True)
        self.tree_resultados.bind("<Double-1>", self._seleccionar_producto_de_lista)

        # Área de Añadir Producto
        frame_agregar = ttk.LabelFrame(frame_izquierdo, text="Añadir al Carrito", padding="10"); frame_agregar.pack(fill="x", pady=5)
        ttk.Label(frame_agregar, text="SKU (autocompletado):").grid(row=0, column=0, padx=5, pady=5); self.entry_venta_sku = ttk.Entry(frame_agregar, width=20); self.entry_venta_sku.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(frame_agregar, text="Cantidad:").grid(row=1, column=0, padx=5, pady=5); self.entry_venta_cantidad = ttk.Entry(frame_agregar, width=20); self.entry_venta_cantidad.grid(row=1, column=1, padx=5, pady=5)
        self.btn_agregar_producto = ttk.Button(frame_agregar, text="Añadir Producto", command=self._agregar_producto_a_venta); self.btn_agregar_producto.grid(row=0, column=2, rowspan=2, padx=10, ipady=10)

        # Frame Derecho (Carrito de Venta)
        frame_derecho = ttk.Frame(self.frame_venta_actual); frame_derecho.pack(side="left", fill="both", expand=True, padx=5)
        frame_carrito = ttk.LabelFrame(frame_derecho, text="Carrito Actual", padding="10"); frame_carrito.pack(fill="both", expand=True)
        self.tree_carrito = ttk.Treeview(frame_carrito, columns=("sku", "nombre", "cant", "precio", "subtotal"), show="headings")
        self.tree_carrito.heading("sku", text="SKU"); self.tree_carrito.heading("nombre", text="Producto"); self.tree_carrito.heading("cant", text="Cant."); self.tree_carrito.heading("precio", text="Precio"); self.tree_carrito.heading("subtotal", text="Subtotal")
        self.tree_carrito.column("sku", width=60); self.tree_carrito.column("nombre", width=150); self.tree_carrito.column("cant", width=40, anchor="center"); self.tree_carrito.column("precio", width=70, anchor="e"); self.tree_carrito.column("subtotal", width=70, anchor="e")
        sb_carrito = ttk.Scrollbar(frame_carrito, orient="vertical", command=self.tree_carrito.yview); self.tree_carrito.configure(yscrollcommand=sb_carrito.set)
        sb_carrito.pack(side="right", fill="y"); self.tree_carrito.pack(side="left", fill="both", expand=True)
        
        # Frame de Total y Finalización
        frame_finalizar = ttk.Frame(frame_derecho, padding="10"); frame_finalizar.pack(fill="x")
        self.lbl_total_texto = ttk.Label(frame_finalizar, text="TOTAL:", font=("Arial", 14, "bold")); self.lbl_total_texto.pack(side="left", padx=5)
        self.lbl_total_valor = ttk.Label(frame_finalizar, text="Q0.00", font=("Arial", 14, "bold")); self.lbl_total_valor.pack(side="left", padx=5)
        self.btn_cancelar_venta = ttk.Button(frame_finalizar, text="Cancelar", command=self._cancelar_venta, style="Danger.TButton"); self.btn_cancelar_venta.pack(side="right", padx=5)
        self.btn_finalizar_venta = ttk.Button(frame_finalizar, text="Finalizar Venta", command=self._finalizar_venta); self.btn_finalizar_venta.pack(side="right", padx=5)
        style = ttk.Style(); style.configure("Danger.TButton", foreground="red", font=("Arial", 10, "bold"))

        self._set_estado_venta(False)


    def _set_estado_venta(self, activa: bool):
        estado = "normal" if activa else "disabled"; widgets_a_cambiar = [self.entry_busqueda_nombre, self.btn_buscar, self.tree_resultados, self.entry_venta_sku, self.entry_venta_cantidad, self.btn_agregar_producto, self.tree_carrito, self.btn_cancelar_venta, self.btn_finalizar_venta]
        for widget in widgets_a_cambiar:
            try: widget.configure(state=estado)
            except tk.TclError: pass
        if activa: self.tree_resultados.bind("<Double-1>", self._seleccionar_producto_de_lista)
        else: self.tree_resultados.unbind("<Double-1>")
        self.btn_iniciar_venta.config(state="disabled" if activa else "normal")

    def _iniciar_venta(self):
        exito, msg = self.gestor_ventas.iniciar_nueva_venta(self.usuario);
        if exito: messagebox.showinfo("Venta Iniciada", msg); self._set_estado_venta(True); self._actualizar_carrito(); self._limpiar_busqueda(); self.entry_busqueda_nombre.focus()
        else: messagebox.showerror("Error", msg)
            
    def _limpiar_busqueda(self):
        self.entry_busqueda_nombre.delete(0, tk.END); self.entry_venta_sku.delete(0, tk.END); self.entry_venta_cantidad.delete(0, tk.END); self.lista_resultados_actual = [];
        for item in self.tree_resultados.get_children(): self.tree_resultados.delete(item)

    def _cargar_resultados_treeview(self, lista_productos):
        for item in self.tree_resultados.get_children(): self.tree_resultados.delete(item)
        if not lista_productos: self.tree_resultados.insert("", "end", values=("", "No se encontraron resultados.", ""))
        else:
            for prod in lista_productos: self.tree_resultados.insert("", "end", iid=prod.sku, values=(prod.sku, prod.nombre, prod.stock))

    def _buscar_productos(self, event=None):
        termino_busqueda = self.entry_busqueda_nombre.get()
        if not termino_busqueda: self.lista_resultados_actual = []
        else: self.lista_resultados_actual = self.gestor_inventario.consultar_productos_por_nombre(termino_busqueda)
        self.resultados_orden_columna = "sku"; self.resultados_orden_ascendente = True
        self._cargar_resultados_treeview(self.lista_resultados_actual)
        self._reset_headers_resultados() # Limpiar cabeceras

    def _reset_headers_resultados(self):
        """Resetea todas las cabeceras de resultados a su texto original."""
        for col, text in self.headers_resultados.items():
            self.tree_resultados.heading(col, text=text)

    def _ordenar_resultados_por_columna(self, columna):
        if not self.lista_resultados_actual: return
        if self.resultados_orden_columna == columna: self.resultados_orden_ascendente = not self.resultados_orden_ascendente
        else: self.resultados_orden_ascendente = True
        self.resultados_orden_columna = columna

        clave_orden = None; algoritmo_a_usar = None
        if columna == "sku": clave_orden = lambda p: p.sku; algoritmo_a_usar = selection_sort; print("Usando Selection Sort para SKU")
        elif columna == "nombre": clave_orden = lambda p: p.nombre.lower(); algoritmo_a_usar = bubble_sort; print("Usando Bubble Sort para Nombre")
        elif columna == "stock": clave_orden = lambda p: p.stock; algoritmo_a_usar = selection_sort; print("Usando Selection Sort para Stock")
        if not clave_orden: return

        lista_ordenada = algoritmo_a_usar(lista=list(self.lista_resultados_actual), clave=clave_orden, ascendente=self.resultados_orden_ascendente)

        self._cargar_resultados_treeview(lista_ordenada)
        self._reset_headers_resultados()
        
        icono = "▲" if self.resultados_orden_ascendente else "▼"
        texto_original = self.headers_resultados[columna]
        self.tree_resultados.heading(columna, text=f"{texto_original} {icono}")


    def _seleccionar_producto_de_lista(self, event=None):
        try:
            selected_item = self.tree_resultados.focus();
            if not selected_item: return
            sku = self.tree_resultados.item(selected_item)["values"][0]
            self.entry_venta_sku.delete(0, tk.END); self.entry_venta_sku.insert(0, sku)
            self.entry_venta_cantidad.focus()
        except Exception as e: print(f"Error al seleccionar: {e}")
            
    def _agregar_producto_a_venta(self):
        sku = self.entry_venta_sku.get(); cantidad_str = self.entry_venta_cantidad.get()
        if not sku or not cantidad_str: messagebox.showwarning("Campos Vacíos", "Debe seleccionar un producto (por SKU) y una Cantidad."); return
        try: cantidad = int(cantidad_str)
        except ValueError: messagebox.showerror("Dato Inválido", "La cantidad debe ser un número."); return
        exito, msg = self.gestor_ventas.agregar_producto_a_venta(sku, cantidad)
        if exito: self.entry_venta_sku.delete(0, tk.END); self.entry_venta_cantidad.delete(0, tk.END); self.entry_busqueda_nombre.focus(); self._actualizar_carrito()
        else: messagebox.showerror("Error al Agregar", msg)

    def _actualizar_carrito(self):
        for item in self.tree_carrito.get_children(): self.tree_carrito.delete(item)
        venta = self.gestor_ventas.venta_actual
        if not venta: self.lbl_total_valor.config(text="Q0.00"); return
        for producto, cantidad in venta.detalles:
            subtotal = producto.precio_venta * cantidad
            self.tree_carrito.insert("", "end", values=(producto.sku, producto.nombre, cantidad, formatear_moneda(producto.precio_venta), formatear_moneda(subtotal)))
        self.lbl_total_valor.config(text=formatear_moneda(venta.total))
        
    def _finalizar_venta(self):
        if not self.gestor_ventas.venta_actual.detalles: messagebox.showerror("Error", "No puede finalizar una venta vacía."); return
        if not messagebox.askyesno("Confirmar Venta", f"Total: {formatear_moneda(self.gestor_ventas.venta_actual.total)}\n¿Está seguro de que desea finalizar esta venta?"): return
        exito, msg = self.gestor_ventas.finalizar_venta()
        if exito: messagebox.showinfo("Venta Finalizada", msg); self._set_estado_venta(False); self._actualizar_carrito(); self._limpiar_busqueda()
        else: messagebox.showerror("Error al Finalizar", msg)

    def _cancelar_venta(self):
        if not messagebox.askyesno("Cancelar Venta", "¿Está seguro? Se perderán los productos del carrito."): return
        exito, msg = self.gestor_ventas.cancelar_venta_actual()
        if exito: messagebox.showinfo("Venta Cancelada", msg); self._set_estado_venta(False); self._actualizar_carrito(); self._limpiar_busqueda()
        else: messagebox.showerror("Error", msg)