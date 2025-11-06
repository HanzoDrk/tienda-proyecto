from modelos.recordatorio import Recordatorio
from .gestor_inventario import GestorInventario
from algoritmos.estructuras_lineales import Cola

class GestorRecordatorios:
    """
    Se encarga de generar y administrar notificaciones y alertas,
    principalmente las de stock bajo.
    """

    def __init__(self, gestor_inventario: GestorInventario):
        """
        Inicializa el gestor.
        
        """
        self.gestor_inventario = gestor_inventario
        
        # Usamos una Cola para manejar los recordatorios.
        # El dashboard mostrará primero los más antiguos.
        self.cola_recordatorios = Cola()

    def generar_recordatorios_stock_bajo(self):
        """
        Revisa todo el inventario y genera recordatorios para
        los productos con stock bajo.
        
        Esta función se llamaría al iniciar sesión o 
        después de una venta grande.
        """
        print("Generando recordatorios de stock bajo...")
        
        # 1. Pedimos la lista al gestor de inventario
        productos_bajos = self.gestor_inventario.obtener_productos_bajo_stock()
        
        if not productos_bajos:
            print("No hay productos con stock bajo.")
            return

        # 2. Creamos y 'encolamos' los recordatorios
        for producto in productos_bajos:
            mensaje = f"¡Stock bajo! Quedan {producto.stock} unidades de '{producto.nombre}' (SKU: {producto.sku})."
            nuevo_recordatorio = Recordatorio(mensaje=mensaje, tipo="Alerta Stock")
            self.cola_recordatorios.encolar(nuevo_recordatorio)
            
        print(f"Se generaron {len(productos_bajos)} recordatorios de stock.")

    def obtener_siguiente_recordatorio(self) -> Recordatorio | None:
        """
        Obtiene el siguiente recordatorio de la cola (y lo elimina de ella).
        El dashboard llamaría a esto para mostrar las alertas una por una.
        """
        if self.cola_recordatorios.esta_vacia():
            return None
            
        # 'desencolar()' saca el primer item (FIFO)
        return self.cola_recordatorios.desencolar()

    def ver_proximo_recordatorio(self) -> Recordatorio | None:
        """
        Muestra el siguiente recordatorio sin eliminarlo de la cola.
        """
        return self.cola_recordatorios.ver_frente()

    def hay_recordatorios_pendientes(self) -> bool:
        """
        Comprueba si hay recordatorios en la cola.
        """
        return not self.cola_recordatorios.esta_vacia()