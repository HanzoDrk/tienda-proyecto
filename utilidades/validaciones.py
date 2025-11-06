def es_texto_valido(texto: str, longitud_min=1) -> bool:
    """
    Comprueba si un texto no es None, no está vacío y cumple una longitud mínima.
    .strip() elimina espacios en blanco al inicio y al final.
    """
    if not isinstance(texto, str):
        return False
    
    texto_limpio = texto.strip()
    
    if not texto_limpio:
        return False
    
    if len(texto_limpio) < longitud_min:
        return False
        
    return True

def es_numero_positivo(valor) -> bool:
    """
    Comprueba si un valor es un número (int o float) y es mayor que cero.
    Útil para PRECIOS.
    """
    try:
        numero = float(valor)
        return numero > 0
    except (ValueError, TypeError):
        return False

def es_numero_no_negativo(valor) -> bool:
    """
    Comprueba si un valor es un número (int o float) y es >= 0.
    Útil para STOCK (el stock puede ser 0).
    """
    try:
        numero = float(valor)
        return numero >= 0
    except (ValueError, TypeError):
        return False

def es_entero_positivo(valor) -> bool:
    """
    Comprueba si un valor es un entero y es > 0.
    Útil para CANTIDADES en ventas/compras.
    """
    try:
        numero = int(valor)
        # Esto previene que un booleano (True=1, False=0) pase como entero
        if isinstance(valor, bool):
             return False
        return numero > 0
    except (ValueError, TypeError):
        return False