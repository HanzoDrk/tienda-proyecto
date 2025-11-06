from .gestor_ventas import GestorVentas
from .gestor_compras import GestorCompras
from utilidades.helpers import formatear_moneda

class GestorReportes:

    def __init__(self, gestor_ventas: GestorVentas, gestor_compras: GestorCompras):
        """
        Inicializa el gestor con acceso a los historiales.
        """
        self.gestor_ventas = gestor_ventas
        self.gestor_compras = gestor_compras

    def generar_reporte_ventas_simple(self) -> tuple[int, float, str]:
        # Obtenemos el historial de ventas
        historial_ventas = self.gestor_ventas.obtener_todas_las_ventas()
        
        total_ventas = len(historial_ventas)
        ingreso_total = 0.0
        
        # --- Aplicación de Iteración (Proyecto 2) ---
        for venta in historial_ventas:
            ingreso_total += venta.total
            
        # Formateamos los resultados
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
        
        for compra in historial_compras:
            gasto_total += compra.total
            
        reporte_str = (
            f"--- Reporte de Compras ---\n"
            f"Número total de compras: {total_compras}\n"
            f"Gastos totales en inventario: {formatear_moneda(gasto_total)}\n"
            f"--------------------------"
        )
        
        return total_compras, gasto_total, reporte_str

    def obtener_producto_mas_vendido(self) -> tuple[str, int] | None:
        """
        Analiza todas las ventas para encontrar el producto (por SKU)
        más vendido en unidades.
        """
        historial_ventas = self.gestor_ventas.obtener_todas_las_ventas()
        conteo_productos = {} # Usamos un diccionario (Hash) para contar

        # Iteramos por cada venta
        for venta in historial_ventas:
            # Iteramos por cada detalle (producto, cantidad) en esa venta
            for producto, cantidad in venta.detalles:
                sku = producto.sku
                # .get(sku, 0) obtiene el valor actual o 0 si no existe
                conteo_productos[sku] = conteo_productos.get(sku, 0) + cantidad
        
        if not conteo_productos:
            return None # No se ha vendido nada
            
        # Encontramos la clave (sku) con el valor (cantidad) más alto
        sku_mas_vendido = max(
            conteo_productos, 
            key=lambda sku: conteo_productos[sku]
        )
        cantidad_vendida = conteo_productos[sku_mas_vendido]
        
        return (sku_mas_vendido, cantidad_vendida)

    
    def generar_reporte_personalizado(self, *args, **kwargs) -> str:
        """
        Genera un reporte flexible usando argumentos variables.
        (Cumple con requisito de *args y **kwargs - Proyecto 1 )
        
        Ejemplo de uso:
        generar_reporte_personalizado("Ventas", "Ganancias", 
                                     usuario="admin", fecha_inicio="2025-01-01")
        """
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