from datetime import datetime
# Importamos los modelos que vamos a "anidar" o referenciar
from .usuario import Empleado, Usuario
from .producto import Producto

class Venta:

    def __init__(self, usuario: Usuario, id_venta: int = None):

        self.id_venta = id_venta

        # Usamos datetime.now() para registrar la fecha y hora exactas
        self.fecha = datetime.now()
        self.usuario = usuario
        
        # Esta lista contendrá tuplas de (Producto, cantidad_vendida)
        self.detalles = [] 
        self.total = 0.0

    def agregar_producto(self, producto: Producto, cantidad: int) -> tuple[bool, str]:
        """
        Añade un producto y su cantidad a la venta.
        Devuelve (bool, str) con el resultado.
        """
        if cantidad <= 0:
            msg = "Error: La cantidad debe ser positiva."
            print(msg)
            return (False, msg)

        # --- LÓGICA DE STOCK CORREGIDA ---
        
        # 1. Calcular cuánto de este producto YA está en el carrito
        cantidad_en_carrito = 0
        for prod_en_carrito, cant in self.detalles:
            if prod_en_carrito.sku == producto.sku:
                cantidad_en_carrito += cant
        
        # 2. Obtener el stock real del producto
        stock_real_disponible = producto.stock 

        # 3. Comprobar si la *nueva* cantidad + la del carrito supera el stock
        if (cantidad + cantidad_en_carrito) > stock_real_disponible:
            msg = (
                f"Error: Stock insuficiente para {producto.nombre}. "
                f"Stock disponible: {stock_real_disponible}, "
                f"En carrito: {cantidad_en_carrito}, "
                f"Solicitados: {cantidad}"
            )
            print(msg)
            return (False, msg)
               
        # Agregamos el producto y la cantidad a la lista de detalles
        self.detalles.append( (producto, cantidad) )
        
        self._calcular_total()
        
        msg_exito = f"Producto {producto.nombre} agregado."
        print(msg_exito)
        return (True, msg_exito)

    def _calcular_total(self):

        self.total = 0.0
        # Iteramos sobre la lista de tuplas (producto, cantidad)
        for producto, cantidad in self.detalles:
            self.total += producto.precio_venta * cantidad

    def __str__(self):
        """
        Representación en string de la venta (ideal para recibos o reportes).
        """
        # Formateamos la fecha para que sea legible
        fecha_str = self.fecha.strftime("%Y-%m-%d %H:%M")
        
        # Creamos una lista legible de productos
        detalles_str = "\n  ".join([f"- {prod.nombre} (Cant: {cant} x Q{prod.precio_venta:.2f})" for prod, cant in self.detalles])
        
        return (
            f"--- Venta (ID: {self.id_venta}) ---\n"
            f"Fecha: {fecha_str}\n"
            f"Atendido por: {self.usuario.nombre_usuario}\n"
            f"Total: Q{self.total:.2f}\n"
            f"Detalles:\n  {detalles_str}\n"
            f"--------------------------"
        )