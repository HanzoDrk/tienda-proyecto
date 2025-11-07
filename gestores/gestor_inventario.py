import sqlite3
from sqlite3 import Error
from modelos.producto import Producto
from modelos.usuario import Usuario
from database.conexion import crear_conexion
from utilidades.validaciones import (
    es_texto_valido, 
    es_numero_positivo, 
    es_numero_no_negativo
)
from utilidades.constantes import ROL_ADMIN, UMBRAL_STOCK_BAJO

class GestorInventario:
    def __init__(self):
        pass

    def _crear_objeto_producto(self, fila: tuple) -> Producto:
        (id_producto, sku, nombre, desc, p_compra, p_venta, stock) = fila
        return Producto(
            id_producto=id_producto,
            sku=sku,
            nombre=nombre,
            descripcion=desc,
            precio_compra=p_compra,
            precio_venta=p_venta,
            stock=stock
        )

    def consultar_producto_por_sku(self, sku: str) -> Producto | None:
        sql = "SELECT * FROM Productos WHERE sku = ?"
        conn = crear_conexion()
        
        if not conn:
            return None
            
        try:
            cursor = conn.cursor()
            cursor.execute(sql, (sku,))
            fila = cursor.fetchone()
            
            if fila:
                return self._crear_objeto_producto(fila)
            else:
                return None
        except Error as e:
            print(f"Error de SQL al consultar por SKU: {e}")
            return None
        finally:
            if conn:
                conn.close()

    def agregar_producto(self, sku: str, nombre: str, precio_compra: float, 
                         precio_venta: float, stock: int, actor_actual: Usuario, 
                         descripcion: str = "") -> tuple[bool, str]:
        
        if actor_actual.rol != ROL_ADMIN:
            return (False, "Permiso denegado: Solo los Administradores pueden agregar productos.")

        if not es_texto_valido(sku, longitud_min=3):
            return (False, "Error: El SKU debe tener al menos 3 caracteres.")


        if self.consultar_producto_por_sku(sku):
            return (False, f"Error: El SKU '{sku}' ya existe.")
            
        sql = """
        INSERT INTO Productos (sku, nombre, descripcion, precio_compra, precio_venta, stock)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        conn = crear_conexion()
        if not conn:
            return (False, "Error: No se pudo conectar a la BD.")
            
        try:
            cursor = conn.cursor()
            cursor.execute(sql, (
                sku, nombre, descripcion, 
                float(precio_compra), float(precio_venta), int(stock)
            ))
            conn.commit()
            return (True, f"Éxito: Producto '{nombre}' agregado a la BD.")
            
        except Error as e:
            if "UNIQUE" in str(e):
                return (False, f"Error: El SKU '{sku}' ya existe (BD).")
            return (False, f"Error de SQL al agregar producto: {e}")
        finally:
            if conn:
                conn.close()

    def _actualizar_stock_con_cursor(self, cursor, sku: str, cantidad_cambio: int) -> bool:
        sql = """
        UPDATE Productos 
        SET stock = stock + ? 
        WHERE sku = ? AND stock + ? >= 0
        """
        try:
            # Pasamos cantidad_cambio dos veces
            cursor.execute(sql, (cantidad_cambio, sku, cantidad_cambio))
            
            if cursor.rowcount > 0:
                return True
            else:
                # Esto significa SKU no encontrado o stock quedaría negativo
                return False
        except Error as e:
            print(f"Error de SQL (cursor) al actualizar stock: {e}")
            return False

    def actualizar_stock_producto(self, sku: str, cantidad_cambio: int) -> bool:
        conn = crear_conexion()
        if not conn:
            return False
            
        try:
            cursor = conn.cursor()
            # Llama al método interno
            exito = self._actualizar_stock_con_cursor(cursor, sku, cantidad_cambio)
            
            if exito:
                conn.commit()
                print(f"Stock actualizado para {sku}. Cambio: {cantidad_cambio}")
                return True
            else:
                conn.rollback()
                print(f"Error al actualizar stock: SKU {sku} no encontrado o stock insuficiente.")
                return False
                
        except Error as e:
            print(f"Error de SQL al actualizar stock (transacción): {e}")
            conn.rollback()
            return False
        finally:
            if conn:
                conn.close()

    def obtener_todos_los_productos(self) -> list[Producto]:
        lista_productos = []
        sql = "SELECT * FROM Productos"
        conn = crear_conexion()
        
        if not conn:
            return lista_productos # Devuelve lista vacía
            
        try:
            cursor = conn.cursor()
            cursor.execute(sql)
            filas = cursor.fetchall()
            
            for fila in filas:
                lista_productos.append(self._crear_objeto_producto(fila))
                
        except Error as e:
            print(f"Error de SQL al obtener todos los productos: {e}")
        finally:
            if conn:
                conn.close()
                
        return lista_productos

    def obtener_productos_bajo_stock(self) -> list[Producto]:
        lista_productos = []
        sql = "SELECT * FROM Productos WHERE stock < ?"
        conn = crear_conexion()
        
        if not conn:
            return lista_productos
            
        try:
            cursor = conn.cursor()
            cursor.execute(sql, (UMBRAL_STOCK_BAJO,))
            filas = cursor.fetchall()
            
            for fila in filas:
                lista_productos.append(self._crear_objeto_producto(fila))
                
        except Error as e:
            print(f"Error de SQL al obtener productos con bajo stock: {e}")
        finally:
            if conn:
                conn.close()
                
        return lista_productos
    
    def consultar_productos_por_nombre(self, busqueda: str) -> list[Producto]:
        lista_productos = []
        sql = "SELECT * FROM Productos WHERE nombre LIKE ?"
        conn = crear_conexion()
        
        if not conn:
            return lista_productos
            
        try:
            cursor = conn.cursor()
            cursor.execute(sql, (f"%{busqueda}%",))
            filas = cursor.fetchall()
            
            for fila in filas:
                lista_productos.append(self._crear_objeto_producto(fila))
                
        except Error as e:
            print(f"Error de SQL al consultar por nombre: {e}")
        finally:
            if conn:
                conn.close()
                
        return lista_productos