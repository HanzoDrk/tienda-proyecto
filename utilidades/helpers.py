from datetime import datetime

def formatear_moneda(valor: float) -> str:
    """
    Convierte un número float a un string de moneda (Quetzales).
    Ej: 1200.5 -> "Q1,200.50"
    """
    try:
        # :_> , agrega comas como separadores de miles
        # :.2f asegura que tenga 2 decimales
        return f"Q{float(valor):,.2f}"
    except (ValueError, TypeError):
        return "Q0.00"

def formatear_fecha(fecha: datetime) -> str:
    """
    Convierte un objeto datetime a un string legible (YYYY-MM-DD HH:MM).
    """
    if not isinstance(fecha, datetime):
        return "Fecha inválida"
    
    return fecha.strftime("%Y-%m-%d %H:%M")