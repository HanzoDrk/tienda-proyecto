from modelos.venta import Venta
from modelos.usuario import Usuario
from .gestor_inventario import GestorInventario
from utilidades.validaciones import es_entero_positivo

class GestorVentas:
    
    def __init__(self, gestor_inventario: GestorInventario):
        self.gestor_inventario = gestor_inventario
        self.ventas_completadas = []
        self.venta_actual = None

    def iniciar_nueva_venta(self, usuario: Usuario) -> tuple[bool, str]:
        if self.venta_actual:
            return (False, "Ya hay una venta en progreso. Finalice o cancele la actual.")
            
        self.venta_actual = Venta(usuario=usuario)
        return (True, f"Nueva venta iniciada para {usuario.nombre_usuario}.")

    def cancelar_venta_actual(self) -> tuple[bool, str]:
        """
        Cancela la venta en progreso.
        """
        if not self.venta_actual:
            return (False, "No hay ninguna venta en progreso para cancelar.")
            
        self.venta_actual = None
        return (True, "Venta cancelada. Stock revertido.")

    def agregar_producto_a_venta(self, sku: str, cantidad: int) -> tuple[bool, str]:
        """
        Agrega un producto a la venta "en progreso".
        """
        if not self.venta_actual:
            return (False, "Error: No hay una venta iniciada.")
            
        # 1. Validar la cantidad
        if not es_entero_positivo(cantidad):
            return (False, "Error: La cantidad debe ser un número entero positivo.")

        # 2. Buscar el producto en el inventario (usando el otro gestor)
        producto = self.gestor_inventario.consultar_producto_por_sku(sku)
        
        if not producto:
            return (False, f"Error: Producto con SKU '{sku}' no encontrado.")
            
        # 3. Llamar al método del modelo 'Venta'
        # Este método ya valida el stock (producto.stock)
        exito, msg_modelo = self.venta_actual.agregar_producto(producto, cantidad)
        if exito:
        # Si es exitoso, devolvemos un mensaje limpio
            return (True, f"Agregado: {cantidad}x {producto.nombre}.")
        else:
        # Si falla, reenviamos el mensaje de error EXACTO del modelo
            return (False, msg_modelo)
        

    def finalizar_venta(self) -> tuple[bool, str]:
        """
        Confirma la venta actual, la guarda en el historial y 
        actualiza permanentemente el inventario.
        """
        if not self.venta_actual:
            return (False, "Error: No hay una venta iniciada para finalizar.")
            
        if not self.venta_actual.detalles:
            return (False, "Error: No se puede finalizar una venta vacía.")
            
        # Hacemos los cambios de stock "permanentes" en el GestorInventario
        try:
            for producto, cantidad_vendida in self.venta_actual.detalles:
                # Usamos el gestor de inventario para actualizar el stock "real"
                # Enviamos una cantidad negativa porque es una VENTA
                self.gestor_inventario.actualizar_stock_producto(
                    producto.sku, 
                    -cantidad_vendida
                )
            
            # Si todo salió bien, guardamos la venta en el historial
            self.ventas_completadas.append(self.venta_actual)
            
            # Limpiamos la venta actual para poder iniciar una nueva
            self.venta_actual = None
            
            return (True, "Venta finalizada exitosamente.")

        except Exception as e:
            # Si algo falla (ej. stock negativo), revertimos los cambios
            # (En este punto, la lógica de 'actualizar_stock_producto' 
            # ya debería prevenirlo, pero es una buena práctica)
            return (False, f"Error crítico al finalizar la venta: {e}. Venta no completada.")

    def obtener_todas_las_ventas(self) -> list:
        """
        Devuelve el historial de ventas completadas.
        Será usado por el 'gestor_reportes'.
        """
        return self.ventas_completadas