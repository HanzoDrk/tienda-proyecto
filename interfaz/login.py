import tkinter as tk
from tkinter import ttk, messagebox
from gestores.gestor_usuario import GestorUsuarios
from modelos.usuario import Admin, Empleado

class VentanaLogin(tk.Tk):
    """
    Ventana principal de inicio de sesión.
    """
    def __init__(self, gestor_usuarios: GestorUsuarios):
        super().__init__()
        self.gestor_usuarios = gestor_usuarios
        self.usuario_logueado = None # Aquí guardaremos el usuario si el login es exitoso

        # Configuración de la Ventana
        self.title("Inicio de Sesión - Sistema de Inventario")
        self.geometry("350x180")
        self.resizable(False, False)
        self.config(padx=20, pady=20)

        # Creación de Widgets
        self.lbl_titulo = ttk.Label(self, text="Bienvenido", font=("Arial", 16, "bold"))
        self.lbl_usuario = ttk.Label(self, text="Usuario:")
        self.entry_usuario = ttk.Entry(self, width=30)
        self.lbl_pass = ttk.Label(self, text="Contraseña:")
        self.entry_pass = ttk.Entry(self, width=30, show="*") # show="*" oculta la contraseña
        self.btn_login = ttk.Button(
            self, 
            text="Iniciar Sesión", 
            command=self._intentar_login
        )

        # Posicionamiento (Layout)
        self.lbl_titulo.grid(row=0, column=0, columnspan=2, pady=10)
        self.lbl_usuario.grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.entry_usuario.grid(row=1, column=1, padx=5, pady=5)
        self.lbl_pass.grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.entry_pass.grid(row=2, column=1, padx=5, pady=5)
        self.btn_login.grid(row=3, column=0, columnspan=2, pady=15)
        
        # Hacemos que la columna 1 (de los Entry) se expanda
        self.grid_columnconfigure(1, weight=1)
        
        # Hacemos que se pueda presionar "Enter" para iniciar sesión
        self.bind("<Return>", self._intentar_login)


    def _intentar_login(self, event=None):
        """
        Se llama al presionar el botón o "Enter".
        Valida las credenciales usando el gestor.
        """
        usuario = self.entry_usuario.get()
        password = self.entry_pass.get()
        
        if not usuario or not password:
            messagebox.showwarning("Campos Vacíos", "Debe ingresar usuario y contraseña.")
            return
        usuario_obj = self.gestor_usuarios.login(usuario, password)
        
        if usuario_obj:
            self.usuario_logueado = usuario_obj
            self.destroy() # Cierra la ventana
            
        else:
            messagebox.showerror("Error de Login", "Usuario o contraseña incorrectos.")
            self.entry_pass.delete(0, tk.END) # Limpia el campo de contraseña


    def _abrir_menu_principal(self):

        if not self.usuario_logueado:
            return # No hacer nada si se cerró sin login

        # Aquí decidimos qué ventana abrir
        if isinstance(self.usuario_logueado, Admin):
            print(f"Abriendo menú de Administrador para: {self.usuario_logueado.nombre_usuario}")
            
        elif isinstance(self.usuario_logueado, Empleado):
            print(f"Abriendo menú de Empleado para: {self.usuario_logueado.nombre_usuario}")
