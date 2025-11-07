import sys
import tkinter as tk
from database.crear_tablas import crear_tablas_iniciales
from modelos.usuario import Admin, Empleado
from utilidades.constantes import ROL_ADMIN
from gestores.gestor_usuario import GestorUsuarios
from gestores.gestor_inventario import GestorInventario
from gestores.gestor_ventas import GestorVentas
from gestores.gestor_compras import GestorCompras
from gestores.gestor_reportes import GestorReportes
from gestores.gestor_recordatorio import GestorRecordatorios
from interfaz.login import VentanaLogin
from interfaz.menu_admin import VentanaAdminMenu
from interfaz.menu_empleado import VentanaEmpleadoMenu

def insertar_admin_por_defecto():
    print("Verificando usuario admin...")
    gestor_temp = GestorUsuarios() 
    admin = gestor_temp.login("admin", "admin123")
    if admin is None:
        print("Admin no encontrado, creando admin por defecto...")
        actor_temporal_admin = Admin(nombre_usuario="sistema", password="dummy_password")
        exito, msg = gestor_temp.crear_usuario(
            "admin", "admin123", ROL_ADMIN, actor_temporal_admin
        )
        if not exito: print(f"Error crítico al crear admin: {msg}"); sys.exit(1)
        print("Usuario 'admin' / 'admin123' creado exitosamente.")
    else: print("Usuario admin ya existe.")

def insertar_productos_por_defecto(): # Productos de prueba
    print("Verificando productos de ejemplo...")
    gestor_inv = GestorInventario()
    if gestor_inv.consultar_producto_por_sku("G-001") is None:
        print("Productos no encontrados, insertando datos de ejemplo...")
        actor_admin = Admin("sistema", password="dummy_password")
        gestor_inv.agregar_producto(
            "G-001", "Gorra NY Yankees Azul", 120, 250, 30, actor_admin, "Gorra clásica"
        )
        gestor_inv.agregar_producto(
            "G-002", "Gorra LA Dodgers Negra", 110, 240, 8, actor_admin, "Logo LA en blanco"
        )
        gestor_inv.agregar_producto(
            "G-003", "Gorra Bulls Roja/Negra", 130, 275, 15, actor_admin, "Clásica Basketball"
        )
        print("Productos de ejemplo insertados en la BD.")
    else: print("Productos de ejemplo ya existen.")


class App:
    """
    Clase principal que controla el flujo de la aplicación.
    """
    def __init__(self, root):
        self.root = root
        self.root.withdraw()
        self.usuario_logueado = None
        
        # Inicializar todos los gestores
        print("Inicializando gestores...")
        self.gestor_usuarios = GestorUsuarios()
        self.gestor_inventario = GestorInventario()
        # dependencias
        self.gestor_ventas = GestorVentas(self.gestor_inventario)
        self.gestor_compras = GestorCompras(self.gestor_inventario)
        self.gestor_recordatorios = GestorRecordatorios(self.gestor_inventario)
        self.gestor_reportes = GestorReportes(self.gestor_ventas, self.gestor_compras)
        
        # Agrupamos los gestores en un dict para pasarlos fácilmente
        self.gestores = {
            "usuarios": self.gestor_usuarios,
            "inventario": self.gestor_inventario,
            "ventas": self.gestor_ventas,
            "compras": self.gestor_compras,
            "recordatorios": self.gestor_recordatorios,
            "reportes": self.gestor_reportes
        }

        # Iniciar el flujo
        self.mostrar_login()

    def mostrar_login(self):
        login_window = VentanaLogin(self.gestor_usuarios)
        login_window.wait_window() 

        # Cuando 'wait_window' termina, verificamos si el login fue exitoso
        self.usuario_logueado = login_window.usuario_logueado
        
        if self.usuario_logueado:
            # Si hay un usuario, abrimos el menú correspondiente
            self.abrir_menu_principal()
        else:
            # Si no hay usuario (se cerró la ventana), terminamos la app
            print("Login cancelado. Saliendo de la aplicación.")
            self.root.destroy()

    def abrir_menu_principal(self):
        # Verificamos el rol del usuario y abrimos la ventana correcta
        if isinstance(self.usuario_logueado, Admin):
            VentanaAdminMenu(self.root, self.usuario_logueado, self.gestores)
        elif isinstance(self.usuario_logueado, Empleado):
            VentanaEmpleadoMenu(self.root, self.usuario_logueado, self.gestores)


def main():
    """
    Función principal que prepara la BD e inicia la App Tkinter.
    """
    # Base de datos
    print("Iniciando sistema...")
    crear_tablas_iniciales()
    insertar_admin_por_defecto()
    insertar_productos_por_defecto()
    
    print("\n--- Sistema de Inventario de Gorras ---")
    print("Lanzando la interfaz de usuario...")
    
    # Iniciar la aplicación | Interfaz
    root = tk.Tk()
    app = App(root)
    root.mainloop()

if __name__ == "__main__":
    main()