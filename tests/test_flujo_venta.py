import unittest

from gestores.gestor_usuario import GestorUsuarios
from gestores.gestor_inventario import GestorInventario
from gestores.gestor_ventas import GestorVentas
from gestores.gestor_reportes import GestorReportes
from gestores.gestor_compras import GestorCompras # Necesario para GestorReportes

from utilidades.constantes import ROL_EMPLEADO

class TestFlujoVenta(unittest.TestCase):
    """
    Test de Integración para el flujo completo de una venta.
    Verifica que todos los gestores colaboren correctamente.
    """

    def setUp(self):
        """
        Prepara un entorno completo con TODOS los gestores
        conectados entre sí.
        """
        # 1. Creamos los gestores principales
        self.gestor_usuarios = GestorUsuarios()
        self.gestor_inventario = GestorInventario() # Ya tiene productos de ejemplo

        # 2. Inyectamos las dependencias
        # Pasamos el GestorInventario al GestorVentas
        self.gestor_ventas = GestorVentas(self.gestor_inventario)
        
        # (Aunque no lo usamos mucho en este test, lo necesitamos
        # para inicializar el gestor de reportes)
        self.gestor_compras = GestorCompras(self.gestor_inventario)
        
        # Pasamos Ventas y Compras al GestorReportes
        self.gestor_reportes = GestorReportes(self.gestor_ventas, self.gestor_compras)

        # 3. Creamos un Empleado para la prueba
        admin_user = self.gestor_usuarios.login("admin", "admin123")
        exito, msg = self.gestor_usuarios.crear_usuario("empleado1", "emp12345", ROL_EMPLEADO, admin_user)

        self.assertTrue(exito, f"Fallo en setUp al crear empleado: {msg}")

    def test_flujo_completo_de_venta(self):
        """
        Simula un flujo de venta completo:
        Login -> Iniciar Venta -> Agregar Producto -> Finalizar Venta -> Verificar Stock y Reporte
        """
        
        # --- 1. Login del Empleado ---
        empleado_logueado = self.gestor_usuarios.login("empleado1", "emp12345")
        self.assertIsNotNone(empleado_logueado, "El empleado debería poder loguearse.")

        # --- 2. Iniciar Venta ---
        exito, msg = self.gestor_ventas.iniciar_nueva_venta(empleado_logueado)
        self.assertTrue(exito, "Debería poderse iniciar una nueva venta.")
        self.assertIsNotNone(self.gestor_ventas.venta_actual, "Debería existir una venta activa.")

        # --- 3. Agregar Producto (G-001, stock inicial 30) ---
        sku = "G-001"
        producto = self.gestor_inventario.consultar_producto_por_sku(sku)
        stock_inicial = producto.stock # Debería ser 30
        
        exito, msg = self.gestor_ventas.agregar_producto_a_venta(sku, 2)
        self.assertTrue(exito, "Debería poderse agregar 2 unidades.")
        
        # Verificamos que el stock LÓGICO (en el modelo) haya bajado
        self.assertEqual(producto.stock, stock_inicial, "El stock lógico NO debe cambiar al agregar al carrito.")

        # --- 4. Intentar vender más del stock disponible ---
        # (Stock lógico restante es 28)
        exito, msg = self.gestor_ventas.agregar_producto_a_venta(sku, 30)
        self.assertFalse(exito, "No debería poder agregar más stock del disponible.")
        self.assertIn("Stock insuficiente", msg)
        
        # --- 5. Finalizar Venta ---
        precio_esperado = producto.precio_venta * 2
        
        exito, msg = self.gestor_ventas.finalizar_venta()
        self.assertTrue(exito, "La venta debería finalizar exitosamente.")
        self.assertIsNone(self.gestor_ventas.venta_actual, "La venta actual debería limpiarse.")

        # --- 6. Verificar Stock PERMANENTE ---
        # Volvemos a consultar el producto del gestor "real"
        producto_actualizado = self.gestor_inventario.consultar_producto_por_sku(sku)
        self.assertEqual(
            producto_actualizado.stock, 
            stock_inicial - 2, 
            "El stock PERMANENTE en GestorInventario debe actualizarse."
        )

        # --- 7. Verificar Historial y Reporte ---
        # Verificamos que la venta esté en el historial
        historial = self.gestor_ventas.obtener_todas_las_ventas()
        self.assertEqual(len(historial), 1, "Debería haber 1 venta en el historial.")
        
        venta_guardada = historial[0]
        self.assertEqual(venta_guardada.usuario.nombre_usuario, "empleado1")
        self.assertEqual(venta_guardada.total, precio_esperado)
        
        # Verificamos el reporte simple
        num_ventas, ingreso, _ = self.gestor_reportes.generar_reporte_ventas_simple()
        self.assertEqual(num_ventas, 1)
        self.assertEqual(ingreso, precio_esperado)