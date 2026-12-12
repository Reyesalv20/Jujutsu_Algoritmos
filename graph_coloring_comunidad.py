"""DSATUR Exacto con Branch-and-Bound (Brown, 1972; Brélaz, 1979).

Fuente: https://doi.org/10.1145/359094.359101
Algoritmo exacto basado en búsqueda en árbol (backtracking) optimizado con:
1. Cota superior inicial mediante heurística DSATUR.
2. Cota inferior y pre-coloreado mediante clique maximal.
3. Selección dinámica por grado de saturación (vértice más restringido).
4. Poda Branch-and-Bound y ruptura de simetrías.
"""
from graph_coloring import validar_grafo


def _dsatur_heuristico(ady, grados):
    """Genera una solución válida rápida para usarla como cota superior inicial."""
    colores = {}
    sat = {u: set() for u in ady}
    pendientes = set(ady.keys())

    while pendientes:
        u = max(pendientes, key=lambda x: (len(sat[x]), grados[x]))
        pendientes.remove(u)

        color = 1
        while color in sat[u]:
            color += 1
        colores[u] = color

        for v in ady[u]:
            if v in pendientes:
                sat[v].add(color)

    return colores, len(set(colores.values()))


def _encontrar_clique(ady, grados):
    """Encuentra un clique maximal voraz para establecer una cota inferior."""
    orden = sorted(ady.keys(), key=lambda x: grados[x], reverse=True)
    clique = []
    for u in orden:
        if all(u in ady[v] for v in clique):
            clique.append(u)
    return clique


def resolver_coloreado_comunidad(grafo):
    validar_grafo(grafo)
    if not grafo:
        return {}, 0

    ady = {u: set(vecinos) for u, vecinos in grafo.items()}
    grados = {u: len(vecinos) for u, vecinos in ady.items()}
    n = len(ady)

    # 1. Cota superior inicial (mejor solución conocida hasta ahora)
    mejor_coloreado, mejor_k = _dsatur_heuristico(ady, grados)

    # 2. Cota inferior mediante clique
    clique = _encontrar_clique(ady, grados)
    cota_inferior = len(clique)

    # Si la heurística ya alcanzó la cota inferior, es óptimo garantizado
    if mejor_k == cota_inferior:
        return mejor_coloreado, mejor_k

    # 3. Pre-colorear el clique (rompe simetrías y reduce el árbol inicial)
    colores_actuales = {}
    # sat_conteo[u][c] = cuántos vecinos de u tienen actualmente el color c
    sat_conteo = {u: {} for u in ady}
    no_coloreados = set(ady.keys())

    for idx, nodo in enumerate(clique, start=1):
        colores_actuales[nodo] = idx
        no_coloreados.remove(nodo)
        for v in ady[nodo]:
            if v in no_coloreados:
                sat_conteo[v][idx] = sat_conteo[v].get(idx, 0) + 1

    # 4. Backtracking exacto con poda Branch-and-Bound
    def backtrack(coloreados_count, max_color):
        nonlocal mejor_k, mejor_coloreado

        # Parada temprana si ya alcanzamos la cota inferior teórica
        if mejor_k == cota_inferior:
            return

        if coloreados_count == n:
            mejor_k = max_color
            mejor_coloreado = colores_actuales.copy()
            return

        # Elegir el nodo no coloreado con mayor saturación (desempate por grado)
        u = max(no_coloreados, key=lambda x: (len(sat_conteo[x]), grados[x]))
        no_coloreados.remove(u)

        # Límite superior de colores a probar:
        # - max_color + 1 evita simetrías (no usar color 4 si el 3 no se ha usado)
        # - mejor_k - 1 poda ramas que no pueden mejorar la mejor solución
        limite_color = min(max_color + 1, mejor_k - 1)

        for c in range(1, limite_color + 1):
            if c not in sat_conteo[u]:
                colores_actuales[u] = c
                for v in ady[u]:
                    if v in no_coloreados:
                        sat_conteo[v][c] = sat_conteo[v].get(c, 0) + 1

                backtrack(coloreados_count + 1, max(max_color, c))

                # Deshacer cambios (backtrack)
                for v in ady[u]:
                    if v in no_coloreados:
                        if sat_conteo[v][c] == 1:
                            del sat_conteo[v][c]
                        else:
                            sat_conteo[v][c] -= 1
                del colores_actuales[u]

                if mejor_k == cota_inferior:
                    break

        no_coloreados.add(u)

    backtrack(len(clique), cota_inferior)
    return mejor_coloreado, mejor_k