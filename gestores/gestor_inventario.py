from modelos.producto import Producto
from modelos.usuario import Usuario
from algoritmos.busqueda import busqueda_hashing, construir_tabla_hash


from utilidades.validaciones import (
    es_texto_valido, 
    es_numero_positivo, 
    es_numero_no_negativo
)
from utilidades.constantes import ROL_ADMIN, UMBRAL_STOCK_BAJO

class GestorInventario:

    def __init__(self):
        self.productos = []
        # Este diccionario actuará como nuestra tabla hash.
        # Llave: sku, Valor: objeto Producto
        self.productos_hash_sku = {}
        
        # Añadimos datos de ejemplo para probar
        self._inicializar_datos_ejemplo()

    def _inicializar_datos_ejemplo(self):
        """Método privado para cargar productos de demostración."""
        # Creamos un 'Admin' falso solo para poder llamar a las funciones
        admin_demo = Usuario("admin_demo", "pass", ROL_ADMIN)
        
        self.agregar_producto(
            sku="G-001", nombre="Gorra NY Yankees Azul",
            precio_compra=120, precio_venta=250, stock=30,
            actor_actual=admin_demo
        )
        self.agregar_producto(
            sku="G-002", nombre="Gorra LA Dodgers Negra",
            precio_compra=110, precio_venta=240, stock=8, # Stock bajo
            actor_actual=admin_demo
        )
        self.agregar_producto(
            sku="G-003", nombre="Gorra Bulls Roja/Negra",
            precio_compra=130, precio_venta=275, stock=15,
            actor_actual=admin_demo
        )
        print("Gestor de Inventario inicializado con 3 productos de ejemplo.")

    def _reconstruir_hash_sku(self):
        """
        Actualiza la tabla hash. Debe llamarse cada vez que
        'self.productos' cambia (al agregar o eliminar).
        """
        print("Reconstruyendo tabla hash de SKUs...")
        self.productos_hash_sku = construir_tabla_hash(
            self.productos, 
            clave_hash=lambda p: p.sku
        )

    def consultar_producto_por_sku(self, sku: str) -> Producto | None:
        """
        Busca un producto por su SKU usando la tabla hash (O(1)).
        """

        return busqueda_hashing(self.productos_hash_sku, sku)

    def agregar_producto(self, sku: str, nombre: str, precio_compra: float, 
                         precio_venta: float, stock: int, actor_actual: Usuario) -> tuple[bool, str]:
        """
        Agrega un nuevo producto al inventario.
        """
        
        # 1. Verificación de Permisos
        if actor_actual.rol != ROL_ADMIN:
            return (False, "Permiso denegado: Solo los Administradores pueden agregar productos.")

        # 2. Validación de Datos (Usando 'utils/validaciones')
        if not es_texto_valido(sku, longitud_min=3):
            return (False, "Error: El SKU debe tener al menos 3 caracteres.")
        if not es_texto_valido(nombre, longitud_min=5):
            return (False, "Error: El Nombre debe tener al menos 5 caracteres.")
        if not es_numero_positivo(precio_compra) or not es_numero_positivo(precio_venta):
            return (False, "Error: Los precios deben ser números positivos.")
        if not es_numero_no_negativo(stock):
            return (False, "Error: El stock debe ser un número (0 o más).")
            
        # 3. Verificar duplicados (Usando Hashing)
        if self.consultar_producto_por_sku(sku):
            return (False, f"Error: El SKU '{sku}' ya existe.")
            
        # 4. Creación del Modelo
        try:
            nuevo_producto = Producto(
                sku=sku,
                nombre=nombre,
                precio_compra=float(precio_compra),
                precio_venta=float(precio_venta),
                stock=int(stock)
            )
            
            # 5. Guardar en nuestra "base de datos" en memoria
            self.productos.append(nuevo_producto)
            
            # 6. Actualizar la tabla hash
            self._reconstruir_hash_sku()
            
            return (True, f"Éxito: Producto '{nombre}' agregado.")
            
        except Exception as e:
            return (False, f"Error inesperado al agregar producto: {e}")

    def actualizar_stock_producto(self, sku: str, cantidad_cambio: int) -> bool:
        """
        Actualiza el stock de un producto.
        Esta función será llamada por 'gestor_ventas' y 'gestor_compras'.
        
        Args:
            sku (str): El SKU del producto a modificar.
            cantidad_cambio (int): Número positivo (compra) o negativo (venta).
        """
        producto = self.consultar_producto_por_sku(sku)
        
        if not producto:
            print(f"Error interno: Se intentó actualizar stock de SKU {sku} no existente.")
            return False
            
        nuevo_stock = producto.stock + cantidad_cambio
        
        if nuevo_stock < 0:
            print(f"Error: La operación resultaría en stock negativo para {sku}.")
            return False
            
        # Actualizamos el stock en el objeto
        producto.stock = nuevo_stock
        print(f"Stock actualizado para {sku}: {producto.stock}")
        return True

    def obtener_todos_los_productos(self) -> list:
        """
        Devuelve la lista completa de productos.
        La UI usará esta lista para mostrar y ordenar.
        """
        return self.productos

    def obtener_productos_bajo_stock(self) -> list:
        """
        Devuelve una lista de productos que están por debajo
        del umbral de stock bajo.
        """
        # (Esto también podría usar 'algoritmos/busquedas' si fuera más complejo)
        productos_bajos = []
        for producto in self.productos:
            # El modelo 'Producto' ya tiene esta lógica
            if producto.esta_bajo_stock(): 
                productos_bajos.append(producto)
        
        return productos_bajos