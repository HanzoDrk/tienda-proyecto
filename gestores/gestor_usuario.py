import sqlite3
from sqlite3 import Error
from modelos.usuario import Usuario, Admin, Empleado
from database.conexion import crear_conexion
from utilidades.validaciones import es_texto_valido
from utilidades.constantes import ROL_ADMIN, ROL_EMPLEADO, PASSWORD_MIN_LEN

class GestorUsuarios: #Maneja la lógica de usuarios conectándose directamente a la base de datos SQLite.
    def __init__(self):
        pass

    def login(self, nombre_usuario: str, password_ingresada: str) -> Usuario | None:
        """
        Autentica a un usuario contra la base de datos.
        """
        print(f"Intentando login para (BD): {nombre_usuario}")
        
        sql = "SELECT id_usuario, password_hash, rol FROM Usuarios WHERE nombre_usuario = ?"
        conn = crear_conexion()
        
        if not conn:
            print("Error: No se pudo conectar a la BD.")
            return None
            
        try:
            cursor = conn.cursor()
            cursor.execute(sql, (nombre_usuario,))
            
            # fetchone() devuelve una tupla (id, hash, rol) o None
            fila = cursor.fetchone()
            
            if fila is None:
                print("Error: Usuario no encontrado.")
                return None
                
            # Desempaquetamos la fila de la BD
            id_usuario_db, password_hash_db, rol_db = fila
            
            # Creamos la instancia del usuario usando el hash de la BD
            if rol_db == ROL_ADMIN:
                usuario = Admin(
                    nombre_usuario=nombre_usuario, 
                    password_hash_directo=password_hash_db, 
                    id_usuario=id_usuario_db
                )
            else:
                usuario = Empleado(
                    nombre_usuario=nombre_usuario, 
                    password_hash_directo=password_hash_db, 
                    id_usuario=id_usuario_db
                )
            
            # Ahora usamos el método del objeto para verificar
            if usuario.verificar_password(password_ingresada):
                print("Login exitoso.")
                return usuario
            else:
                print("Error: Contraseña incorrecta.")
                return None
                
        except Error as e:
            print(f"Error de SQL al intentar login: {e}")
            return None
        finally:
            if conn:
                conn.close()

    def crear_usuario(self, nombre_usuario: str, password: str, rol: str, actor_actual: Usuario) -> tuple[bool, str]:
        """
        Crea un nuevo usuario y lo inserta en la base de datos.
        """
        
        # Verificación de Permisos 
        if actor_actual.rol != ROL_ADMIN:
            return (False, "Permiso denegado: Solo los administradores pueden crear usuarios.")

        # Validación de Datos 
        if not es_texto_valido(nombre_usuario, longitud_min=3):
            return (False, "Error: El nombre de usuario debe tener al menos 3 caracteres.")
        if not es_texto_valido(password, longitud_min=PASSWORD_MIN_LEN):
            return (False, f"Error: La contraseña debe tener al menos {PASSWORD_MIN_LEN} caracteres.")
        if rol not in [ROL_ADMIN, ROL_EMPLEADO]:
            return (False, "Error: Rol no válido.")

        # Verificar duplicados 
        if self.buscar_por_nombre(nombre_usuario) is not None:
            return (False, "Error: El nombre de usuario ya existe.")
            
        # Creación del Modelo (para obtener el hash)
        try:
            if rol == ROL_ADMIN:
                nuevo_usuario = Admin(nombre_usuario, password=password) # <-- ¡Usando el ajuste!
            else:
                nuevo_usuario = Empleado(nombre_usuario, password=password) # <-- ¡Usando el ajuste!
            
            # Guardar en la base de datos
            sql = """
            INSERT INTO Usuarios (nombre_usuario, password_hash, rol)
            VALUES (?, ?, ?)
            """
            conn = crear_conexion()
            if not conn:
                return (False, "Error: No se pudo conectar a la BD.")
                
            cursor = conn.cursor()
            cursor.execute(sql, (
                nuevo_usuario.nombre_usuario, 
                nuevo_usuario.password_hash, 
                nuevo_usuario.rol
            ))
            conn.commit()
            
            return (True, f"Éxito: Usuario '{nombre_usuario}' creado como {rol}.")
            
        except Error as e:
            if "UNIQUE" in str(e):
                return (False, "Error: El nombre de usuario ya existe (BD).")
            return (False, f"Error de SQL al crear usuario: {e}")
        except Exception as e:
            return (False, f"Error inesperado al crear usuario: {e}")
        finally:
            if conn:
                conn.close()

    def buscar_por_nombre(self, nombre_usuario: str) -> Usuario | None:
        """
        Busca un usuario por nombre en la BD.
        Devuelve un objeto Usuario si lo encuentra, si no None.
        """
        sql = "SELECT id_usuario, password_hash, rol FROM Usuarios WHERE nombre_usuario = ?"
        conn = crear_conexion()
        
        if not conn:
            return None
            
        try:
            cursor = conn.cursor()
            cursor.execute(sql, (nombre_usuario,))
            fila = cursor.fetchone()
            
            if fila:
                id_usuario_db, password_hash_db, rol_db = fila
                if rol_db == ROL_ADMIN:
                    return Admin(
                        nombre_usuario, 
                        password_hash_directo=password_hash_db, 
                        id_usuario=id_usuario_db
                    )
                else:
                    return Empleado(
                        nombre_usuario, 
                        password_hash_directo=password_hash_db, 
                        id_usuario=id_usuario_db
                    )
            return None
        except Error as e:
            print(f"Error de SQL al buscar por nombre: {e}")
            return None
        finally:
            if conn:
                conn.close()

    def obtener_todos_los_usuarios(self) -> list[Usuario]:
        """Devuelve una lista de TODOS los usuarios desde la BD."""
        lista_usuarios = []
        sql = "SELECT id_usuario, nombre_usuario, password_hash, rol FROM Usuarios"
        conn = crear_conexion()
        
        if not conn:
            return lista_usuarios # Devuelve lista vacía
            
        try:
            cursor = conn.cursor()
            cursor.execute(sql)
            filas = cursor.fetchall()
            
            for fila in filas:
                id_usuario_db, nombre_usuario_db, password_hash_db, rol_db = fila
                if rol_db == ROL_ADMIN:
                    usuario = Admin(
                        nombre_usuario_db, 
                        password_hash_directo=password_hash_db, 
                        id_usuario=id_usuario_db
                    )
                else:
                    usuario = Empleado(
                        nombre_usuario_db, 
                        password_hash_directo=password_hash_db, 
                        id_usuario=id_usuario_db
                    )
                lista_usuarios.append(usuario)
                
        except Error as e:
            print(f"Error de SQL al obtener todos los usuarios: {e}")
        finally:
            if conn:
                conn.close()
                
        return lista_usuarios