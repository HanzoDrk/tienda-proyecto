# tests/test_gestor_usuarios.py

import unittest
from gestores.gestor_usuario import GestorUsuarios
from modelos.usuario import Admin, Empleado
from utilidades.constantes import ROL_EMPLEADO

class TestGestorUsuarios(unittest.TestCase):
    """
    Suite de pruebas para la clase GestorUsuarios.
    """

    def setUp(self):
        """
        Este método se ejecuta ANTES de cada prueba.
        Crea un gestor de usuarios nuevo cada vez.
        """
        self.gestor_usuarios = GestorUsuarios()
        # El gestor ya crea un usuario 'admin'/'admin123' por defecto.
        
        # Guardamos el admin por defecto para usarlo en las pruebas
        self.admin_user = self.gestor_usuarios.login("admin", "admin123")
        self.assertIsNotNone(self.admin_user, "El login del admin por defecto falló en setUp.")


    def test_login_exitoso_admin(self):
        """Prueba un login correcto con el usuario admin por defecto."""
        usuario_logueado = self.gestor_usuarios.login("admin", "admin123")
        
        self.assertIsNotNone(usuario_logueado, "El login debería ser exitoso.")
        self.assertIsInstance(usuario_logueado, Admin, "El usuario logueado debería ser de tipo Admin.")
        self.assertEqual(usuario_logueado.nombre_usuario, "admin")

    def test_login_password_incorrecta(self):
        """Prueba un login con contraseña incorrecta."""
        usuario_logueado = self.gestor_usuarios.login("admin", "password_malo")
        
        self.assertIsNone(usuario_logueado, "El login debería fallar (devolver None).")

    def test_login_usuario_inexistente(self):
        """Prueba un login con un usuario que no existe."""
        usuario_logueado = self.gestor_usuarios.login("usuario_falso", "1234")
        
        self.assertIsNone(usuario_logueado, "El login debería fallar (devolver None).")

    def test_crear_usuario_exitoso_admin(self):
        """Prueba que un Admin PUEDE crear un nuevo Empleado."""
        nombre_nuevo = "nuevo_empleado"
        pass_nuevo = "empleado123"
        
        # 1. Acción
        exito, msg = self.gestor_usuarios.crear_usuario(
            nombre_usuario=nombre_nuevo,
            password=pass_nuevo,
            rol=ROL_EMPLEADO,
            actor_actual=self.admin_user  # El Admin realiza la acción
        )
        
        # 2. Verificación
        self.assertTrue(exito, "La creación debería ser exitosa.")
        self.assertIn("Éxito", msg)
        
        # Verificamos que el usuario exista logueándonos con él
        usuario_creado = self.gestor_usuarios.login(nombre_nuevo, pass_nuevo)
        self.assertIsNotNone(usuario_creado, "El nuevo usuario debería poder loguearse.")
        self.assertIsInstance(usuario_creado, Empleado, "El nuevo usuario debería ser de tipo Empleado.")

    def test_crear_usuario_sin_permiso_empleado(self):
        """Prueba que un Empleado NO PUEDE crear otro usuario."""
        # Creamos un empleado para la prueba
        self.gestor_usuarios.crear_usuario("emp1", "emp1pass", ROL_EMPLEADO, self.admin_user)
        empleado_actor = self.gestor_usuarios.login("emp1", "emp1pass")
        self.assertIsInstance(empleado_actor, Empleado) # Verificación de que es empleado
        
        # 1. Acción (Un Empleado intenta crear un usuario)
        exito, msg = self.gestor_usuarios.crear_usuario(
            nombre_usuario="usuario_ilegal",
            password="password123",
            rol=ROL_EMPLEADO,
            actor_actual=empleado_actor # El Empleado realiza la acción
        )
        
        # 2. Verificación
        self.assertFalse(exito, "La creación debería fallar.")
        self.assertIn("Permiso denegado", msg)
        
        # Verificamos que el usuario NO se creó
        usuario_no_creado = self.gestor_usuarios.login("usuario_ilegal", "password123")
        self.assertIsNone(usuario_no_creado, "El usuario no debería existir.")

    def test_crear_usuario_duplicado(self):
        """Prueba que no se puede crear un usuario con un nombre existente."""
        # El usuario 'admin' ya existe
        exito, msg = self.gestor_usuarios.crear_usuario(
            nombre_usuario="admin",
            password="otrapassword",
            rol=ROL_EMPLEADO,
            actor_actual=self.admin_user
        )
        
        self.assertFalse(exito, "La creación debería fallar.")
        self.assertIn("ya existe", msg)

    def test_crear_usuario_password_corta(self):
        """Prueba que la validación de contraseña corta funcione."""
        # Asumimos que PASSWORD_MIN_LEN es 8 (de constantes.py)
        exito, msg = self.gestor_usuarios.crear_usuario(
            nombre_usuario="user_pass_corta",
            password="123", # Contraseña muy corta
            rol=ROL_EMPLEADO,
            actor_actual=self.admin_user
        )
        
        self.assertFalse(exito, "La creación debería fallar.")
        self.assertIn("La contraseña debe tener al menos", msg)