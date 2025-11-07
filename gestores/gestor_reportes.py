import sqlite3
from sqlite3 import Error
from .gestor_ventas import GestorVentas
from .gestor_compras import GestorCompras
from database.conexion import crear_conexion
from utilidades.helpers import formatear_moneda

class GestorReportes:
    """
    Se encarga de analizar los historiales de ventas y compras
    para generar reportes simples.
    """

    def __init__(self, gestor_ventas: GestorVentas, gestor_compras: GestorCompras):
        self.gestor_ventas = gestor_ventas
        self.gestor_compras = gestor_compras

    def generar_reporte_ventas_simple(self) -> tuple[int, float, str]:
        """
        Calcula el número total de ventas y el ingreso total.
        """
        # 1. Obtenemos la lista de diccionarios de ventas
        historial_ventas = self.gestor_ventas.obtener_todas_las_ventas()
        
        total_ventas = len(historial_ventas)
        ingreso_total = 0.0
        
        # --- ¡AQUÍ ESTÁ LA CORRECCIÓN! ---
        # Usamos venta['total'] (diccionario) en lugar de venta.total (objeto)
        for venta in historial_ventas:
            ingreso_total += venta['total']
            
        reporte_str = (
            f"--- Reporte de Ventas ---\n"
            f"Número total de ventas: {total_ventas}\n"
            f"Ingresos totales: {formatear_moneda(ingreso_total)}\n"
            f"--------------------------"
        )
        
        return total_ventas, ingreso_total, reporte_str

    def generar_reporte_compras_simple(self) -> tuple[int, float, str]:
        """
        Calcula el número total de compras y el gasto total en inventario.
        """
        historial_compras = self.gestor_compras.obtener_todas_las_compras()
        
        total_compras = len(historial_compras)
        gasto_total = 0.0
        
        # --- ¡AQUÍ ESTÁ LA CORRECCIÓN! ---
        # Usamos compra['total'] (diccionario)
        for compra in historial_compras:
            gasto_total += compra['total']
            
        reporte_str = (
            f"--- Reporte de Compras ---\n"
            f"Número total de compras: {total_compras}\n"
            f"Gastos totales en inventario: {formatear_moneda(gasto_total)}\n"
            f"--------------------------"
        )
        
        return total_compras, gasto_total, reporte_str

    def obtener_producto_mas_vendido(self) -> tuple[str, str, int] | None:
        """
        Busca el producto más vendido consultando la BD directamente.
        Esto es mucho más eficiente y corrige el bug anterior.
        
        Devuelve: (SKU, Nombre, Cantidad Vendida)
        """
        # Este SQL agrupa por producto, suma las cantidades y ordena
        sql = """
        SELECT
            P.sku,
            P.nombre,
            SUM(VD.cantidad) AS TotalVendido
        FROM
            VentasDetalle AS VD
        JOIN
            Productos AS P ON VD.id_producto = P.id_producto
        GROUP BY
            P.id_producto
        ORDER BY
            TotalVendido DESC
        LIMIT 1;
        """
        
        conn = crear_conexion()
        if not conn:
            print("Error: No se pudo conectar a la BD para reporte.")
            return None
            
        try:
            conn.row_factory = sqlite3.Row # Para acceder por nombre
            cursor = conn.cursor()
            cursor.execute(sql)
            
            # fetchone() trae el primer resultado (el más vendido)
            fila = cursor.fetchone() 
            
            if fila:
                # Devolvemos (sku, nombre, cantidad)
                return (fila["sku"], fila["nombre"], fila["TotalVendido"])
            else:
                return None # No se ha vendido nada
                
        except Error as e:
            print(f"Error de SQL al obtener producto más vendido: {e}")
            return None
        finally:
            if conn:
                conn.close()

    # --- Aplicación de *args y **kwargs (Este no cambia) ---
    def generar_reporte_personalizado(self, *args, **kwargs) -> str:
        reporte = "--- Reporte Personalizado ---\n"
        reporte += "Secciones solicitadas (*args):\n"
        if args:
            for seccion in args:
                reporte += f"  - {seccion}\n"
        else:
            reporte += "  - Ninguna\n"
        reporte += "\nFiltros aplicados (**kwargs):\n"
        if kwargs:
            for clave, valor in kwargs.items():
                reporte += f"  - {clave.capitalize()}: {valor}\n"
        else:
            reporte += "  - Ninguno\n"
        reporte += "-------------------------------"
        return reporte