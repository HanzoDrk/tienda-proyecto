import sys
from database.crear_tablas import crear_tablas_iniciales
from gestores.gestor_usuario import GestorUsuarios

def insertar_admin_por_defecto():
    """
    Verifica si el admin por defecto existe y, si no, lo crea.
    Esto reemplaza el '_inicializar_admin_por_defecto' en memoria.
    """
    print("Verificando usuario admin...")
    # Creamos un gestor temporal solo para esta tarea
    gestor_temp = GestorUsuarios()
    
    # Intentamos loguear al admin
    admin = gestor_temp.login("admin", "admin123")
    
    if admin is None:
        print("Admin no encontrado, creando admin por defecto...")
        # Usamos un (Admin falso) temporal  solo para permisos
        admin_falso = gestor_temp.Admin("temp", "temp")
        
        exito, msg = gestor_temp.crear_usuario(
            nombre_usuario="admin",
            password="admin123",
            rol="Admin",
            actor_actual=admin_falso 
            # Nota: Modificaremos 'crear_usuario' para que esto funcione
        )
        if exito:
            print("Usuario 'admin' / 'admin123' creado exitosamente.")
        else:
            print(f"Error crítico al crear admin: {msg}")
            sys.exit(1) # Salimos si no se puede crear el admin
    else:
        print("Usuario admin ya existe.")


def iniciar_aplicacion():
    """
    Función principal que arranca la aplicación.
    """
    print("Iniciando sistema...")
    crear_tablas_iniciales()
    
    # 2. Asegurar que el usuario 'admin' exista en la BD
    # insertar_admin_por_defecto() 

    
    # 3. (Próximos pasos)
    # Aquí es donde más adelante llamaremos a la ventana de Login de Tkinter
    # ui.login.mostrar_login()


if __name__ == "__main__":
    iniciar_aplicacion()