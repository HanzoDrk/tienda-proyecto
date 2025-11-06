from collections import deque

class Pila:    
    def __init__(self):
        """Inicializa una pila vacía."""
        self.items = []

    def esta_vacia(self) -> bool:
        """Comprueba si la pila está vacía."""
        return len(self.items) == 0

    def apilar(self, item):
        """Añade (push) un item al tope de la pila."""
        self.items.append(item)

    def desapilar(self):
        """
        Elimina (pop) y devuelve el item del tope de la pila.
        Devuelve None si la pila está vacía.
        """
        if not self.esta_vacia():
            return self.items.pop()
        return None

    def ver_tope(self):
        """
        Devuelve el item del tope de la pila sin eliminarlo.
        Devuelve None si la pila está vacía.
        """
        if not self.esta_vacia():
            return self.items[-1]
        return None

    def tamano(self) -> int:
        """Devuelve el número de items en la pila."""
        return len(self.items)

    def __str__(self):
        """Representación en texto de la pila."""
        return f"Pila con {self.tamano()} items. Tope: {self.ver_tope()}"



class Cola:

    def __init__(self):
        """Inicializa una cola vacía."""
        # deque está optimizado para appends y pops en ambos extremos
        self.items = deque()

    def esta_vacia(self) -> bool:
        """Comprueba si la cola está vacía."""
        return len(self.items) == 0

    def encolar(self, item):
        """Añade (enqueue) un item al final de la cola."""
        self.items.append(item)

    def desencolar(self):
        """
        Elimina (dequeue) y devuelve el item del frente de la cola.
        Devuelve None si la cola está vacía.
        """
        if not self.esta_vacia():
            # popleft() es O(1), mucho más eficiente que lista.pop(0)
            return self.items.popleft()
        return None

    def ver_frente(self):
        """
        Devuelve el item del frente de la cola sin eliminarlo.
        Devuelve None si la cola está vacía.
        """
        if not self.esta_vacia():
            return self.items[0]
        return None

    def tamano(self) -> int:
        """Devuelve el número de items en la cola."""
        return len(self.items)

    def __str__(self):
        """Representación en texto de la cola."""
        return f"Cola con {self.tamano()} items. Frente: {self.ver_frente()}"