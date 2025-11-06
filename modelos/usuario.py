import hashlib
from utilidades.constantes import ROL_ADMIN, ROL_EMPLEADO

class Usuario:
    def __init__(self, nombre_usuario, password, rol, id_usuario=None):
        self.id_usuario = id_usuario
        self.nombre_usuario = nombre_usuario
        self.rol = rol
        
        # Hasheamos la contraseña al crear el usuario
        self.password_hash = self._hash_password(password)

    def _hash_password(self, password):
        # Método 'privado' para hashear la contraseña usando SHA-256.
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def verificar_password(self, password_ingresada):
        """
        Comprueba si una contraseña en texto plano coincide 
        con el hash almacenado.
        
        Returns:
            bool: True si la contraseña es correcta, False si no.
        """
        hash_ingresado = self._hash_password(password_ingresada)
        return self.password_hash == hash_ingresado

    def __str__(self):
        # Representación en texto del objeto
        return f"Usuario(ID: {self.id_usuario}, User: {self.nombre_usuario}, Rol: {self.rol})"


class Admin(Usuario):
    def __init__(self, nombre_usuario, password, id_usuario=None):
        # super().__init__() llama al constructor de la clase 'Usuario'
        super().__init__(nombre_usuario, password, rol=ROL_ADMIN, id_usuario=id_usuario)

    def __str__(self):
        return f"Admin(ID: {self.id_usuario}, User: {self.nombre_usuario})"


class Empleado(Usuario):
    def __init__(self, nombre_usuario, password, id_usuario=None):
        super().__init__(nombre_usuario, password, rol=ROL_EMPLEADO, id_usuario=id_usuario)

    def __str__(self):
        return f"Empleado(ID: {self.id_usuario}, User: {self.nombre_usuario})"