import sqlite3
from sqlite3 import Error
from .conexion import crear_conexion # Usamos .conexion para importar del mismo dir

def crear_tablas_iniciales():
    """
    Crea todas las tablas necesarias para el sistema si no existen.
    """
    
    # Definición de Tablas SQL
    
    # 1. Tabla de Usuarios
    sql_tabla_usuarios = """
    CREATE TABLE IF NOT EXISTS Usuarios (
        id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_usuario TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        rol TEXT NOT NULL CHECK(rol IN ('Admin', 'Empleado'))
    );
    """

    # 2. Tabla de Productos
    sql_tabla_productos = """
    CREATE TABLE IF NOT EXISTS Productos (
        id_producto INTEGER PRIMARY KEY AUTOINCREMENT,
        sku TEXT NOT NULL UNIQUE,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        precio_compra REAL NOT NULL,
        precio_venta REAL NOT NULL,
        stock INTEGER NOT NULL DEFAULT 0
    );
    """
    
    # 3. Tabla de Ventas (Cabecera)
    sql_tabla_ventas = """
    CREATE TABLE IF NOT EXISTS Ventas (
        id_venta INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario INTEGER NOT NULL,
        fecha TEXT NOT NULL,
        total REAL NOT NULL,
        FOREIGN KEY (id_usuario) REFERENCES Usuarios (id_usuario)
    );
    """
    
    # 4. Detalle de Ventas (Relaciona Ventas y Productos)
    sql_tabla_ventas_detalle = """
    CREATE TABLE IF NOT EXISTS VentasDetalle (
        id_detalle INTEGER PRIMARY KEY AUTOINCREMENT,
        id_venta INTEGER NOT NULL,
        id_producto INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        precio_unitario REAL NOT NULL,
        FOREIGN KEY (id_venta) REFERENCES Ventas (id_venta),
        FOREIGN KEY (id_producto) REFERENCES Productos (id_producto)
    );
    """
    
    # 5. Tabla de Compras (Cabecera)
    sql_tabla_compras = """
    CREATE TABLE IF NOT EXISTS Compras (
        id_compra INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario INTEGER NOT NULL, -- El admin que registra
        proveedor TEXT,
        fecha TEXT NOT NULL,
        total REAL NOT NULL,
        FOREIGN KEY (id_usuario) REFERENCES Usuarios (id_usuario)
    );
    """

    # 6. Detalle de Compras
    sql_tabla_compras_detalle = """
    CREATE TABLE IF NOT EXISTS ComprasDetalle (
        id_detalle INTEGER PRIMARY KEY AUTOINCREMENT,
        id_compra INTEGER NOT NULL,
        id_producto INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        precio_unitario REAL NOT NULL,
        FOREIGN KEY (id_compra) REFERENCES Compras (id_compra),
        FOREIGN KEY (id_producto) REFERENCES Productos (id_producto)
    );
    """

    #  Ejecución de Comandos 
    
    conn = crear_conexion()
    
    if conn is not None:
        try:
            cursor = conn.cursor()
            
            # Ejecutamos la creación de cada tabla
            print("Creando/Verificando tablas...")
            cursor.execute(sql_tabla_usuarios)
            cursor.execute(sql_tabla_productos)
            cursor.execute(sql_tabla_ventas)
            cursor.execute(sql_tabla_ventas_detalle)
            cursor.execute(sql_tabla_compras)
            cursor.execute(sql_tabla_compras_detalle)
            
            conn.commit()
            print("Tablas listas.")
            
        except Error as e:
            print(f"Error al crear las tablas: {e}")
        finally:
            if conn:
                conn.close()
    else:
        print("Error: No se pudo crear la conexión a la base de datos.")