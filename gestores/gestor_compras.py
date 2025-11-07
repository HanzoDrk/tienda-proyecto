import sqlite3
from sqlite3 import Error
from datetime import datetime
from database.conexion import crear_conexion
from modelos.compra import Compra
from modelos.usuario import Usuario, Admin
from .gestor_inventario import GestorInventario
from utilidades.validaciones import es_entero_positivo, es_numero_positivo, es_texto_valido
from utilidades.constantes import ROL_ADMIN

class GestorCompras:

    def __init__(self, gestor_inventario: GestorInventario):
        self.gestor_inventario = gestor_inventario
        self.compras_completadas = []
        self.compra_actual = None

    def iniciar_nueva_compra(self, admin: Admin, proveedor: str) -> tuple[bool, str]:
        if not isinstance(admin, Admin): # O se puede chequear con admin.rol == ROL_ADMIN
            return (False, "Permiso denegado: Solo los Administradores pueden registrar compras.")
            
        if self.compra_actual:
            return (False, "Ya hay una compra en progreso. Finalice o cancele la actual.")
            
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
            

        for producto, cantidad, _ in self.compra_actual.detalles:
            # El modelo 'Compra' sumó el stock, aquí lo revertimos
            producto.stock -= cantidad
            
        self.compra_actual = None
        return (True, "Compra cancelada. Stock revertido.")

    def agregar_producto_a_compra(self, sku: str, cantidad: int, precio_costo: float) -> tuple[bool, str]:
        if not self.compra_actual:
            return (False, "Error: No hay una compra iniciada.")

        if not es_entero_positivo(cantidad):
            return (False, "Error: La cantidad debe ser un número entero positivo.")
        if not es_numero_positivo(precio_costo):
            return (False, "Error: El precio de costo debe ser un número positivo.")

        producto = self.gestor_inventario.consultar_producto_por_sku(sku)
        
        if not producto:
            return (False, f"Error: Producto con SKU '{sku}' no encontrado.")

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
        Confirma la compra actual, la guarda en la BD y
        actualiza permanentemente el inventario.
        USA UNA ÚNICA TRANSACCIÓN.
        """
        if not self.compra_actual:
            return (False, "Error: No hay una compra iniciada para finalizar.")
            
        if not self.compra_actual.detalles:
            return (False, "Error: No se puede finalizar una compra vacía.")
            
        conn = crear_conexion()
        if not conn:
            return (False, "Error: No se pudo conectar a la BD.")
            
        try:
            cursor = conn.cursor()
            

            sql_compra = """
            INSERT INTO Compras (id_usuario, proveedor, fecha, total)
            VALUES (?, ?, ?, ?)
            """
            fecha_str = self.compra_actual.fecha.isoformat()
            
            cursor.execute(sql_compra, (
                self.compra_actual.admin.id_usuario,
                self.compra_actual.proveedor,
                fecha_str,
                self.compra_actual.total
            ))
            
            id_compra_insertada = cursor.lastrowid
            

            sql_detalle = """
            INSERT INTO ComprasDetalle (id_compra, id_producto, cantidad, precio_unitario)
            VALUES (?, ?, ?, ?)
            """
            detalles_para_insertar = []
            for producto, cantidad, precio_costo in self.compra_actual.detalles:
                detalles_para_insertar.append((
                    id_compra_insertada,
                    producto.id_producto,
                    cantidad,
                    precio_costo
                ))
            
            cursor.executemany(sql_detalle, detalles_para_insertar)
            

            for producto, cantidad_comprada, nuevo_precio_costo in self.compra_actual.detalles:
                

                exito_stock = self.gestor_inventario._actualizar_stock_con_cursor(
                    cursor, # Pasamos el cursor existente
                    producto.sku, 
                    cantidad_comprada
                )
                
                if not exito_stock:
                    raise Error(f"Fallo al actualizar stock para {producto.sku}.")
                
                sql_update_precio = "UPDATE Productos SET precio_compra = ? WHERE sku = ?"
                cursor.execute(sql_update_precio, (nuevo_precio_costo, producto.sku))

            conn.commit()
            
            self.compra_actual = None
            return (True, f"Compra ID {id_compra_insertada} finalizada exitosamente.")

        except Error as e:
            if conn:
                conn.rollback() 
            return (False, f"Error crítico al finalizar la compra: {e}. Compra revertida.")
        finally:
            if conn:
                conn.close()

    def obtener_todas_las_compras(self) -> list:
        """
        Devuelve el historial de compras completadas desde la BD.
        (NOTA: Esto solo trae las cabeceras)
        """
        compras_completadas = []
        sql = "SELECT id_compra, id_usuario, proveedor, fecha, total FROM Compras ORDER BY fecha DESC"
        conn = crear_conexion()
        
        if not conn:
            return compras_completadas
            
        try:
            conn.row_factory = sqlite3.Row 
            cursor = conn.cursor()
            cursor.execute(sql)
            filas = cursor.fetchall()
            
            for fila in filas:
                compras_completadas.append({
                    "id_compra": fila["id_compra"],
                    "id_usuario": fila["id_usuario"],
                    "proveedor": fila["proveedor"],
                    "fecha": datetime.fromisoformat(fila["fecha"]),
                    "total": fila["total"]
                })
                
        except Error as e:
            print(f"Error de SQL al obtener todas las compras: {e}")
        finally:
            if conn:
                conn.close()
                
        return compras_completadas