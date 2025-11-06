from datetime import datetime
from .usuario import Admin
from .producto import Producto

class Compra:
    
    # Representa una transacción de compra a un proveedor (reabastecimiento).
    def __init__(self, admin: Admin, proveedor: str, id_compra: int = None):

        self.id_compra = id_compra
        self.fecha = datetime.now()
        self.admin = admin
        self.proveedor = proveedor
        
        # Esta lista contendrá tuplas de (Producto, cantidad, precio_costo_unitario)
        self.detalles = []
        self.total = 0.0

    def agregar_producto(self, producto: Producto, cantidad: int, precio_costo_unitario: float):
        #Añade un producto que se está comprando.
        
        if cantidad <= 0:
            print("Error: La cantidad debe ser positiva.")
            return False
            
        # Agregamos los detalles de la compra
        self.detalles.append( (producto, cantidad, precio_costo_unitario) )
        
        # Actualizamos el stock del producto
        producto.stock += cantidad
        
        # Actualizamos el precio de compra del producto si es diferente
        producto.precio_compra = precio_costo_unitario
        
        # Recalculamos el total
        self._calcular_total()
        
        print(f"Producto {producto.nombre} agregado. Nuevo stock: {producto.stock}")
        return True

    def _calcular_total(self):
        # Método privado para recalcular el total de la compra.
        self.total = 0.0
        for producto, cantidad, precio_costo_unitario in self.detalles:
            self.total += precio_costo_unitario * cantidad

    def __str__(self):
        # Representación en string de la compra.
        fecha_str = self.fecha.strftime("%Y-%m-%d %H:%M")
        detalles_str = "\n  ".join([f"- {prod.nombre} (Cant: {cant} @ Q{costo:.2f} c/u)" for prod, cant, costo in self.detalles])
        
        return (
            f"--- Compra (ID: {self.id_compra}) ---\n"
            f"Fecha: {fecha_str}\n"
            f"Proveedor: {self.proveedor}\n"
            f"Registrada por: {self.admin.nombre_usuario}\n"
            f"Total Gastado: Q{self.total:.2f}\n"
            f"Detalles:\n  {detalles_str}\n"
            f"--------------------------"
        )