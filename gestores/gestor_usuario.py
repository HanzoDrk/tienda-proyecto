from modelos.usuario import Usuario, Admin, Empleado
from algoritmos.busqueda import busqueda_secuencial
from utilidades.validaciones import es_texto_valido
from utilidades.constantes import ROL_ADMIN, ROL_EMPLEADO, PASSWORD_MIN_LEN

class GestorUsuarios:

    def __init__(self):
        """
        Inicializa el gestor.
        Por ahora, 'self.usuarios' actúa como nuestra base de datos en memoria.
        """
        self.usuarios = []
        # Creamos un usuario administrador por defecto para poder iniciar
        self._inicializar_admin_por_defecto()

    def _inicializar_admin_por_defecto(self):
        """
        Método privado para crear un usuario 'admin' la primera vez.
        Esto es crucial para que el sistema tenga un primer usuario.
        """
        # (la BD ya tendrá este usuario)
        admin_default = Admin(
            nombre_usuario="admin",
            password="admin123" # La contraseña se hashea dentro del modelo
        )
        self.usuarios.append(admin_default)
        print(f"Usuario Admin por defecto creado: admin / admin123")

    def login(self, nombre_usuario: str, password_ingresada: str) -> Usuario | None:
        """
        Intenta autenticar a un usuario.

        Args:
            nombre_usuario (str): El nombre de usuario.
            password_ingresada (str): La contraseña en texto plano.

        Returns:
            Usuario: El objeto Usuario (Admin o Empleado) si el login es exitoso.
            None: Si el usuario no existe o la contraseña es incorrecta.
        """
        print(f"Intentando login para: {nombre_usuario}")

        # 1. Buscar al usuario por su nombre
        # Usamos el algoritmo de búsqueda secuencial
        usuario_encontrado = busqueda_secuencial(
            lista=self.usuarios,
            valor_buscado=nombre_usuario,
            clave=lambda u: u.nombre_usuario
        )
        
        # 2. Verificar si el usuario existe
        if not usuario_encontrado:
            print("Error: Usuario no encontrado.")
            return None
            
        # 3. Verificar la contraseña
        # El modelo Usuario (y sus hijos) tiene el método 'verificar_password'
        if usuario_encontrado.verificar_password(password_ingresada):
            print("Login exitoso.")
            return usuario_encontrado
        else:
            print("Error: Contraseña incorrecta.")
            return None

    def crear_usuario(self, nombre_usuario: str, password: str, rol: str, actor_actual: Usuario) -> tuple[bool, str]:
        """
        Crea un nuevo usuario (Admin o Empleado).

        Args:
            nombre_usuario (str): Nombre del nuevo usuario.
            password (str): Contraseña del nuevo usuario.
            rol (str): ROL_ADMIN o ROL_EMPLEADO.
            actor_actual (Usuario): El usuario (logueado) que intenta
                                   realizar esta acción.

        Returns:
            tuple (bool, str): (Éxito, Mensaje)
        """
        
        # 1. Verificación de Permisos (Requisito del Proyecto)
        # Solo un Admin puede crear otros usuarios.
        if actor_actual.rol != ROL_ADMIN:
            return (False, "Permiso denegado: Solo los administradores pueden crear usuarios.")

        # 2. Validación de Datos (Usando 'utils/validaciones')
        if not es_texto_valido(nombre_usuario, longitud_min=3):
            return (False, "Error: El nombre de usuario debe tener al menos 3 caracteres.")
            
        if not es_texto_valido(password, longitud_min=PASSWORD_MIN_LEN):
            return (False, f"Error: La contraseña debe tener al menos {PASSWORD_MIN_LEN} caracteres.")
            
        if rol not in [ROL_ADMIN, ROL_EMPLEADO]:
            return (False, "Error: Rol no válido.")

        # 3. Verificar duplicados (Usando 'algoritmos/busquedas')
        if busqueda_secuencial(self.usuarios, nombre_usuario, lambda u: u.nombre_usuario):
            return (False, "Error: El nombre de usuario ya existe.")
            
        # 4. Creación del Modelo
        try:
            if rol == ROL_ADMIN:
                nuevo_usuario = Admin(nombre_usuario, password)
            else:
                nuevo_usuario = Empleado(nombre_usuario, password)
                
            # 5. Guardar en nuestra "base de datos" en memoria
            self.usuarios.append(nuevo_usuario)
            
            return (True, f"Éxito: Usuario '{nombre_usuario}' creado como {rol}.")
            
        except Exception as e:
            # Captura de errores generales (Manejo de Excepciones - Proyecto 1)
            return (False, f"Error inesperado al crear usuario: {e}")

    def obtener_todos_los_usuarios(self) -> list:
        """Devuelve la lista completa de usuarios."""
        return self.usuarios