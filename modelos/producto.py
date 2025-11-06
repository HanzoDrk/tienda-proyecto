from utilidades.constantes import UMBRAL_STOCK_BAJO

class Producto:


    def __init__(self, sku, nombre, precio_compra, precio_venta, stock, descripcion="", id_producto=None):
    
        self.id_producto = id_producto
        self.sku = sku
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio_compra = float(precio_compra)
        self.precio_venta = float(precio_venta)
        self.stock = int(stock)

    def esta_bajo_stock(self):
        # Comprueba si el stock está por debajo del umbral definido.
        return self.stock < UMBRAL_STOCK_BAJO
    
    def __str__(self):
        """Representación en texto del objeto"""
        return f"Producto(SKU: {self.sku}, Nombre: {self.nombre}, Stock: {self.stock})"
  
