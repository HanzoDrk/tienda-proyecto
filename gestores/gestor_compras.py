from modelos.compra import Compra
from modelos.usuario import Usuario, Admin
from .gestor_inventario import GestorInventario
from utilidades.validaciones import es_entero_positivo, es_numero_positivo, es_texto_valido
from utilidades.constantes import ROL_ADMIN

class GestorCompras:

    def __init__(self, gestor_inventario: GestorInventario):
        self.gestor_inventario = gestor_inventario
        
        # Esta lista actuará como nuestra tabla de compras en la BD
        self.compras_completadas = []
        
        # Esta variable guardará la compra que está "en progreso"
        self.compra_actual = None

    def iniciar_nueva_compra(self, admin: Admin, proveedor: str) -> tuple[bool, str]:
        # 1. Verificación de Permisos
        if not isinstance(admin, Admin): # O se puede chequear con admin.rol == ROL_ADMIN
            return (False, "Permiso denegado: Solo los Administradores pueden registrar compras.")
            
        if self.compra_actual:
            return (False, "Ya hay una compra en progreso. Finalice o cancele la actual.")
            
        # 2. Validación de Datos
        if not es_texto_valido(proveedor, longitud_min=3):
            return (False, "Error: El nombre del proveedor debe tener al menos 3 caracteres.")
            
        self.compra_actual = Compra(admin=admin, proveedor=proveedor)
        return (True, f"Nueva compra iniciada con el proveedor {proveedor}.")

    def cancelar_compra_actual(self) -> tuple[bool, str]:
        """
        Cancela la compra en progreso.
        """
        if not self.compra_actual:
            return (False, "No hay ninguna compra en progreso para cancelar.")
            
        # Al cancelar, revertimos el stock que se había sumado lógicamente
        for producto, cantidad, _ in self.compra_actual.detalles:
            # El modelo 'Compra' sumó el stock, aquí lo revertimos
            producto.stock -= cantidad
            
        self.compra_actual = None
        return (True, "Compra cancelada. Stock revertido.")

    def agregar_producto_a_compra(self, sku: str, cantidad: int, precio_costo: float) -> tuple[bool, str]:
        """
        Agrega un producto a la compra "en progreso".
        """
        if not self.compra_actual:
            return (False, "Error: No hay una compra iniciada.")
            
        # 1. Validar datos
        if not es_entero_positivo(cantidad):
            return (False, "Error: La cantidad debe ser un número entero positivo.")
        if not es_numero_positivo(precio_costo):
            return (False, "Error: El precio de costo debe ser un número positivo.")

        # 2. Buscar el producto en el inventario
        producto = self.gestor_inventario.consultar_producto_por_sku(sku)
        
        if not producto:
            return (False, f"Error: Producto con SKU '{sku}' no encontrado.")
            
        # 3. Llamar al método del modelo 'Compra'
        # Este método ya actualiza el stock lógico del modelo y el precio
        exito = self.compra_actual.agregar_producto(
            producto, 
            cantidad, 
            precio_costo
        )
        
        if exito:
            return (True, f"Agregado: {cantidad}x {producto.nombre} a Q{precio_costo:.2f} c/u.")
        else:
            return (False, f"No se pudo agregar {producto.nombre}.")

    def finalizar_compra(self) -> tuple[bool, str]:
        """
        Confirma la compra actual, la guarda en el historial y 
        actualiza permanentemente el inventario.
        """
        if not self.compra_actual:
            return (False, "Error: No hay una compra iniciada para finalizar.")
            
        if not self.compra_actual.detalles:
            return (False, "Error: No se puede finalizar una compra vacía.")
            
        # --- Este es el paso clave ---
        # Hacemos los cambios de stock "permanentes" en el GestorInventario
        try:
            for producto, cantidad_comprada, nuevo_precio_costo in self.compra_actual.detalles:
                
                # 1. Actualizamos el stock "real" (cantidad positiva)
                self.gestor_inventario.actualizar_stock_producto(
                    producto.sku, 
                    cantidad_comprada
                )
                
                # 2. Actualizamos el precio de compra en el modelo "real"
                #    (Esto es opcional pero bueno para la consistencia)
                producto_real = self.gestor_inventario.consultar_producto_por_sku(producto.sku)
                if producto_real:
                    producto_real.precio_compra = nuevo_precio_costo

            # Si todo salió bien, guardamos la compra en el historial
            self.compras_completadas.append(self.compra_actual)
            
            # Limpiamos la compra actual para poder iniciar una nueva
            self.compra_actual = None
            
            return (True, "Compra finalizada exitosamente. Inventario actualizado.")

        except Exception as e:
            return (False, f"Error crítico al finalizar la compra: {e}. Compra no completada.")

    def obtener_todas_las_compras(self) -> list[Compra]:
        """
        Devuelve el historial de compras completadas.
        Será usado por el 'gestor_reportes'.
        """
        return self.compras_completadas