# models/usuario.py
import hashlib
from utilidades.constantes import ROL_ADMIN, ROL_EMPLEADO

class Usuario:
    """
    Clase base para todos los usuarios del sistema.
    """
    
    def __init__(self, nombre_usuario, rol, password=None, password_hash_directo=None, id_usuario=None):
        """
        Constructor modificado.
        - 'password' se usa para crear un usuario nuevo (y se hashea).
        - 'password_hash_directo' se usa para cargar un usuario desde la BD.
        """
        self.id_usuario = id_usuario
        self.nombre_usuario = nombre_usuario
        self.rol = rol
        
        if password_hash_directo:
            self.password_hash = password_hash_directo
        elif password:
            self.password_hash = self._hash_password(password)
        else:
            raise ValueError("Se debe proveer 'password' o 'password_hash_directo'")

    def _hash_password(self, password):
        """
        Genera un hash SHA-256 para la contraseña.
        """
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def verificar_password(self, password_ingresada):
        """
        Comprueba si la contraseña ingresada coincide con el hash almacenado.
        """
        hash_ingresado = self._hash_password(password_ingresada)
        return self.password_hash == hash_ingresado

    def __str__(self):
        """Representación en texto del objeto"""
        return f"Usuario(ID: {self.id_usuario}, User: {self.nombre_usuario}, Rol: {self.rol})"


class Admin(Usuario):
    """
    Clase Administrador. Hereda de Usuario.
    """
    def __init__(self, nombre_usuario, password=None, password_hash_directo=None, id_usuario=None):
        super().__init__(
            nombre_usuario, 
            rol=ROL_ADMIN, 
            password=password, 
            password_hash_directo=password_hash_directo, 
            id_usuario=id_usuario
        )

    def __str__(self):
        return f"Admin(ID: {self.id_usuario}, User: {self.nombre_usuario})"


class Empleado(Usuario):
    """
    Clase Empleado. Hereda de Usuario.
    """
    def __init__(self, nombre_usuario, password=None, password_hash_directo=None, id_usuario=None):
        super().__init__(
            nombre_usuario, 
            rol=ROL_EMPLEADO, 
            password=password, 
            password_hash_directo=password_hash_directo, 
            id_usuario=id_usuario
        )

    def __str__(self):
        return f"Empleado(ID: {self.id_usuario}, User: {self.nombre_usuario})"