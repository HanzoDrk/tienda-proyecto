from datetime import datetime

class Recordatorio:
    """
    Representa una notificación o alerta simple para el dashboard.
    (Ej. "Poco stock de Gorra X")
    """
    
    def __init__(self, mensaje: str, tipo: str = "Alerta"):

        self.fecha = datetime.now()
        self.mensaje = mensaje
        self.tipo = tipo
        self.visto = False # Para saber si el usuario ya lo leyó

    def marcar_como_visto(self):
        # Marca el recordatorio como leído.
        self.visto = True

    def __str__(self):
        estado = "Visto" if self.visto else "Nuevo"
        fecha_hora = self.fecha.strftime('%Y-%m-%d %H:%M')
        return f"[{self.tipo.upper()} - {estado} - {fecha_hora}] {self.mensaje}"