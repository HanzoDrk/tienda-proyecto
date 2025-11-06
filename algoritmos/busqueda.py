def busqueda_secuencial(lista: list, valor_buscado, clave):

    for i, objeto in enumerate(lista):
        # Obtenemos el valor del atributo usando la clave
        valor_actual = clave(objeto)
        
        
        if valor_actual == valor_buscado:
            return objeto
            
   
    return None


# --- 2. Búsqueda Binaria (Implementación Recursiva) ---

def busqueda_binaria(lista_ordenada: list, valor_buscado, clave):

    return _busqueda_binaria_recursiva(
        lista_ordenada, 
        valor_buscado, 
        clave, 
        bajo=0, 
        alto=len(lista_ordenada) - 1
    )

def _busqueda_binaria_recursiva(lista, valor_buscado, clave, bajo, alto):
    """Función recursiva interna de Búsqueda Binaria."""
    
    # Caso base 1: El rango de búsqueda no es válido (no se encontró)
    if bajo > alto:
        return None
    # Calculamos el índice medio
    medio = (alto + bajo) // 2
    valor_medio = clave(lista[medio])
    
    # Caso base 2: ¡Encontrado!
    if valor_medio == valor_buscado:
        return lista[medio]

    # Caso recursivo 1: El valor buscado es menor que el valor medio
    # Buscamos en la mitad izquierda
    elif valor_buscado < valor_medio:
        return _busqueda_binaria_recursiva(
            lista, 
            valor_buscado, 
            clave, 
            bajo, 
            medio - 1
        )

    # Caso recursivo 2: El valor buscado es mayor que el valor medio
    # Buscamos en la mitad derecha
    else:
        return _busqueda_binaria_recursiva(
            lista, 
            valor_buscado, 
            clave, 
            medio + 1, 
            alto
        )

def construir_tabla_hash(lista: list, clave_hash):
    tabla_hash = {}
    for objeto in lista:
        clave = clave_hash(objeto)
        if clave in tabla_hash:
            # Advertencia: Claves duplicadas. Esto no debería pasar con SKU o ID.
            print(f"Advertencia: Clave hash duplicada detectada: {clave}")
        
        tabla_hash[clave] = objeto
    
    return tabla_hash

def busqueda_hashing(tabla_hash: dict, clave_buscada):
    # .get() es la forma segura de buscar en un diccionario.
    # Devuelve el valor si la clave existe, o None si no.
    return tabla_hash.get(clave_buscada)