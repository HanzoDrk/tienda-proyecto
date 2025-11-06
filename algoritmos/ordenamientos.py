

def bubble_sort(lista: list, clave, ascendente: bool = True):
    """
    Implementación del Bubble Sort.
    Compara pares adyacentes y los intercambia si están en el orden incorrecto.
    """
    n = len(lista)
    if n <= 1:
        return lista


    for i in range(n):

        intercambiado = False
        for j in range(0, n - i - 1):
            valor_j = clave(lista[j])
            valor_j1 = clave(lista[j + 1])
            condicion = (valor_j > valor_j1) if ascendente else (valor_j < valor_j1)
            
            if condicion:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                intercambiado = True

        if not intercambiado:
            break
            
    return lista

def selection_sort(lista: list, clave, ascendente: bool = True):

    n = len(lista)
    if n <= 1:
        return lista
    for i in range(n):
        idx_extremo = i

        for j in range(i + 1, n):
            
            valor_j = clave(lista[j])
            valor_extremo = clave(lista[idx_extremo])
            
            condicion = (valor_j < valor_extremo) if ascendente else (valor_j > valor_extremo)
            
            if condicion:
                idx_extremo = j

        if idx_extremo != i:
            lista[i], lista[idx_extremo] = lista[idx_extremo], lista[i]
            
    return lista

def quick_sort(lista: list, clave, ascendente: bool = True):

    n = len(lista)
    if n <= 1:
        return lista
    lista_copia = list(lista) 

    _quick_sort_recursivo(lista_copia, 0, n - 1, clave, ascendente)
    return lista_copia


def _quick_sort_recursivo(lista, bajo, alto, clave, ascendente):
    """Función recursiva interna de Quick Sort."""
    if bajo < alto:
        # 'pi' es el índice de particionamiento, lista[pi] está en su lugar correcto
        pi = _particionar(lista, bajo, alto, clave, ascendente)
        
        # Ordenamos recursivamente los elementos antes y después de la partición
        _quick_sort_recursivo(lista, bajo, pi - 1, clave, ascendente)
        _quick_sort_recursivo(lista, pi + 1, alto, clave, ascendente)

def _particionar(lista, bajo, alto, clave, ascendente):
    pivote = clave(lista[alto])
    i = bajo - 1 
    
    for j in range(bajo, alto):
        valor_j = clave(lista[j])
        condicion = (valor_j <= pivote) if ascendente else (valor_j >= pivote)
        
        if condicion:
            i += 1
            lista[i], lista[j] = lista[j], lista[i]
    lista[i + 1], lista[alto] = lista[alto], lista[i + 1]
    return i + 1