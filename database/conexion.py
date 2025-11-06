import sqlite3
from sqlite3 import Error
from utilidades.constantes import DATABASE_NAME

def crear_conexion():
    """
    Crea una conexión a la base de datos SQLite.
    El archivo .db se creará en la raíz del proyecto.
    """
    conn = None
    try:
        # sqlite3.connect() crea el archivo .db si no existe
        conn = sqlite3.connect(DATABASE_NAME)
    except Error as e:
        print(f"Error al conectar con la base de datos '{DATABASE_NAME}': {e}")
        return None
    
    return conn