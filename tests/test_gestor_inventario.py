# tests/test_gestor_inventario.py

import unittest

# --- Importamos las clases que vamos a probar y las que necesitamos ---
# (Ajusta las rutas de importación si es necesario)
from gestores.gestor_inventario import GestorInventario
from modelos.usuario import Admin, Empleado

class TestGestorInventario(unittest.TestCase):
    """
    Suite de pruebas para la clase GestorInventario.
    """

    def setUp(self):
        """
        Este método se ejecuta ANTES de cada prueba ('test_...').
        Crea un entorno limpio para cada test.
        """
        # Creamos un gestor nuevo para cada prueba
        self.gestor_inventario = GestorInventario()
        
        # Creamos usuarios de prueba
        self.admin_user = Admin("test_admin", "adminpass")
        self.empleado_user = Empleado("test_empleado", "empleadopass")

        # NOTA: El gestor_inventario ya se inicializa con 3 productos
        # (G-001, G-002, G-003)
        # G-002 tiene stock=8 (bajo stock)

    def test_agregar_producto_exitoso_admin(self):
        """Prueba que un Admin PUEDE agregar un producto."""
        sku = "G-999"
        
        # 1. Acción
        exito, msg = self.gestor_inventario.agregar_producto(
            sku=sku, nombre="Gorra de Prueba", precio_compra=100,
            precio_venta=200, stock=10, actor_actual=self.admin_user
        )
        
        # 2. Verificación
        self.assertTrue(exito, "La operación debería ser exitosa.")
        self.assertIn("Éxito", msg)
        
        # Verificamos que se haya agregado (usando Hashing)
        producto_agregado = self.gestor_inventario.consultar_producto_por_sku(sku)
        self.assertIsNotNone(producto_agregado, "El producto debería existir en el gestor.")
        self.assertEqual(producto_agregado.nombre, "Gorra de Prueba")

    def test_agregar_producto_sin_permiso_empleado(self):
        """Prueba que un Empleado NO PUEDE agregar un producto."""
        sku = "G-888"
        
        # 1. Acción
        exito, msg = self.gestor_inventario.agregar_producto(
            sku=sku, nombre="Gorra Ilegal", precio_compra=100,
            precio_venta=200, stock=10, actor_actual=self.empleado_user
        )
        
        # 2. Verificación
        self.assertFalse(exito, "La operación debería fallar.")
        self.assertIn("Permiso denegado", msg)
        
        # Verificamos que NO se haya agregado
        producto_no_agregado = self.gestor_inventario.consultar_producto_por_sku(sku)
        self.assertIsNone(producto_no_agregado, "El producto NO debería existir.")

    def test_agregar_producto_sku_duplicado(self):
        """Prueba que no se puede agregar un producto con SKU repetido."""
        sku_existente = "G-001" # Este SKU ya existe por el 'setUp'
        
        exito, msg = self.gestor_inventario.agregar_producto(
            sku=sku_existente, nombre="Gorra Duplicada", precio_compra=50,
            precio_venta=150, stock=5, actor_actual=self.admin_user
        )
        
        self.assertFalse(exito)
        self.assertIn("ya existe", msg)

    def test_consultar_producto_por_sku_hashing(self):
        """Prueba que la búsqueda por Hashing (SKU) funcione."""
        sku_existente = "G-002"
        sku_inexistente = "SKU-FALSO-123"
        
        # Búsqueda exitosa
        producto_encontrado = self.gestor_inventario.consultar_producto_por_sku(sku_existente)
        self.assertIsNotNone(producto_encontrado)
        self.assertEqual(producto_encontrado.sku, sku_existente)
        
        # Búsqueda fallida
        producto_no_encontrado = self.gestor_inventario.consultar_producto_por_sku(sku_inexistente)
        self.assertIsNone(producto_no_encontrado)

    def test_obtener_productos_bajo_stock(self):
        """Prueba que el reporte de stock bajo sea correcto."""
        # En 'setUp', G-002 tiene stock=8 (Umbral es 10)
        productos_bajos = self.gestor_inventario.obtener_productos_bajo_stock()
        
        self.assertEqual(len(productos_bajos), 1, "Debería haber 1 producto con stock bajo.")
        self.assertEqual(productos_bajos[0].sku, "G-002")

