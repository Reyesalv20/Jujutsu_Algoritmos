"""Coloreado de grafos: backtracking exacto y greedy heurístico.

El grafo es un diccionario de vecinos no dirigido: {zona: [vecinos]}.
Los colores son enteros 1..k. Sin efectos al importar: los ejemplos van bajo __main__.
"""


def validar_grafo(grafo):
    """Lanza ValueError si el grafo no es un grafo no dirigido válido."""
    if not isinstance(grafo, dict):
        raise ValueError("El grafo debe ser un diccionario de vecinos.")
    for nodo, vecinos in grafo.items():
        for vecino in vecinos:
            if vecino not in grafo:
                raise ValueError(f"El vecino {vecino!r} de {nodo!r} no es un vértice del grafo.")
            if vecino == nodo:
                raise ValueError(f"El vértice {nodo!r} no puede conectarse consigo mismo.")
            if nodo not in grafo[vecino]:
                raise ValueError(f"La conexión {nodo!r}-{vecino!r} no es simétrica.")


def _validar_k(k):
    if not isinstance(k, int) or k < 0:
        raise ValueError("El número de colores debe ser un entero no negativo.")


def verificar(grafo, coloracion, k):
    """True si la coloración usa colores 1..k para todos los vértices y no repite color en aristas."""
    if coloracion is None:
        return False
    for nodo in grafo:
        color = coloracion.get(nodo)
        if not isinstance(color, int) or not 1 <= color <= k:
            return False
    for nodo, vecinos in grafo.items():
        for vecino in vecinos:
            if coloracion[nodo] == coloracion[vecino]:
                return False
    return True


def greedy(grafo, k):
    """Heurística: colorea en orden de visita con el primer color libre.

    Puede devolver None aunque el grafo sea coloreable con k colores.
    """
    validar_grafo(grafo)
    _validar_k(k)
    coloracion = {}
    for nodo, vecinos in grafo.items():
        usados = {coloracion[vecino] for vecino in vecinos if vecino in coloracion}
        disponibles = [color for color in range(1, k + 1) if color not in usados]
        if not disponibles:
            return None
        coloracion[nodo] = disponibles[0]
    return coloracion


def backtracking(grafo, k):
    """Búsqueda exacta: devuelve una coloración con k colores o None si no existe.

    La profundidad de recursión es el número de vértices.
    """
    validar_grafo(grafo)
    _validar_k(k)
    nodos = list(grafo.keys())
    coloracion = {}

    def seguro(nodo, color):
        return all(coloracion.get(vecino) != color for vecino in grafo[nodo])

    def resolver(i):
        if i == len(nodos):
            return True
        nodo = nodos[i]
        for color in range(1, k + 1):
            if seguro(nodo, color):
                coloracion[nodo] = color
                if resolver(i + 1):
                    return True
                del coloracion[nodo]
        return False

    if resolver(0):
        return coloracion
    return None


def resolver_coloreado(grafo):
    """Devuelve (color_por_zona, cantidad_colores) con el mínimo número de colores.

    Prueba k = 1, 2, ... con backtracking. Exacto, pero exponencial en el peor caso.
    """
    validar_grafo(grafo)
    if not grafo:
        return {}, 0
    for k in range(1, len(grafo) + 1):
        coloracion = backtracking(grafo, k)
        if coloracion is not None:
            return coloracion, len(set(coloracion.values()))
    # Con k = número de vértices siempre hay solución, así que no se llega aquí.
    raise RuntimeError("No se encontró coloración.")


if __name__ == "__main__":
    # Triángulo: necesita 3 colores.
    grafo = {
        "A": ["B", "C"],
        "B": ["A", "C"],
        "C": ["A", "B"],
    }
    coloracion, cantidad = resolver_coloreado(grafo)
    print(coloracion, cantidad)
    print(verificar(grafo, coloracion, cantidad))
    print("Greedy con 2 colores:", greedy(grafo, 2))
