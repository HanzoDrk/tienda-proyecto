import sqlite3
from sqlite3 import Error
from datetime import datetime
from database.conexion import crear_conexion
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

            return (False, msg_modelo)
        

    def finalizar_venta(self) -> tuple[bool, str]:
        """
        Confirma la venta actual, la guarda en la base de datos
        y actualiza permanentemente el inventario.
        USA UNA ÚNICA TRANSACCIÓN.
        """
        if not self.venta_actual:
            return (False, "Error: No hay una venta iniciada para finalizar.")
            
        if not self.venta_actual.detalles:
            return (False, "Error: No se puede finalizar una venta vacía.")
            
        conn = crear_conexion()
        if not conn:
            return (False, "Error: No se pudo conectar a la BD.")
            
        try:
            cursor = conn.cursor()
            
            # 1. Insertar la Cabecera de la Venta
            sql_venta = """
            INSERT INTO Ventas (id_usuario, fecha, total)
            VALUES (?, ?, ?)
            """
            fecha_str = self.venta_actual.fecha.isoformat()
            
            cursor.execute(sql_venta, (
                self.venta_actual.usuario.id_usuario,
                fecha_str,
                self.venta_actual.total
            ))
            
            id_venta_insertada = cursor.lastrowid
            
            # 2. Insertar los Detalles de la Venta
            sql_detalle = """
            INSERT INTO VentasDetalle (id_venta, id_producto, cantidad, precio_unitario)
            VALUES (?, ?, ?, ?)
            """
            detalles_para_insertar = []
            for producto, cantidad in self.venta_actual.detalles:
                detalles_para_insertar.append((
                    id_venta_insertada,
                    producto.id_producto,
                    cantidad,
                    producto.precio_venta
                ))
            
            cursor.executemany(sql_detalle, detalles_para_insertar)
            
            # 3. Actualizar el Stock (USANDO EL MISMO CURSOR)
            for producto, cantidad_vendida in self.venta_actual.detalles:
                # Aquí llamamos al método privado del gestor de inventario
                exito_stock = self.gestor_inventario._actualizar_stock_con_cursor(
                    cursor, # Pasamos el cursor existente
                    producto.sku, 
                    -cantidad_vendida
                )
                
                if not exito_stock:
                    raise Error(f"Fallo al actualizar stock para {producto.sku}.")

            conn.commit()
            
            self.venta_actual = None
            return (True, f"Venta ID {id_venta_insertada} finalizada exitosamente.")

        except Error as e:
            if conn:
                conn.rollback() 
            # El str(e) ahora contendrá el mensaje "Fallo al actualizar..."
            return (False, f"Error crítico al finalizar la venta: {e}. Venta revertida.")
        finally:
            if conn:
                conn.close()

    def obtener_todas_las_ventas(self) -> list:
        """
        Devuelve el historial de ventas completadas desde la BD.
        (NOTA: Esto solo trae las cabeceras, no los detalles completos)
        """
        ventas_completadas = []
        sql = "SELECT id_venta, id_usuario, fecha, total FROM Ventas ORDER BY fecha DESC"
        conn = crear_conexion()
        
        if not conn:
            return ventas_completadas
            
        try:
            conn.row_factory = sqlite3.Row 
            cursor = conn.cursor()
            cursor.execute(sql)
            filas = cursor.fetchall()
            
            
            for fila in filas:
                ventas_completadas.append({
                    "id_venta": fila["id_venta"],
                    "id_usuario": fila["id_usuario"],
                    "fecha": datetime.fromisoformat(fila["fecha"]),
                    "total": fila["total"]
                })
                
        except Error as e:
            print(f"Error de SQL al obtener todas las ventas: {e}")
        finally:
            if conn:
                conn.close()
                
        return ventas_completadas