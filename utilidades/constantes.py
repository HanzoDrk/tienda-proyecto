# --- Configuración de la Base de Datos ---
# (La usaremos al final, pero la definimos ahora)
DATABASE_NAME = "inventario_gorras.db"

# --- Roles del Sistema ---
# Usar constantes evita errores de tipeo como "Admin" vs "admin"
ROL_ADMIN = "Admin"
ROL_EMPLEADO = "Empleado"

# --- Lógica de Negocio ---
# Umbral para considerar que un producto tiene "poco stock"
UMBRAL_STOCK_BAJO = 10

# Mínima longitud de contraseña
PASSWORD_MIN_LEN = 6