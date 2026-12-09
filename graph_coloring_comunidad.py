"""Primer color disponible, orden de entrada fijo, sin recoloración.

Adaptación independiente de la regla greedy_color de NetworkX, usando el
orden de entrada como estrategia (no largest_first, el valor por defecto).
https://networkx.org/documentation/stable/_modules/networkx/algorithms/coloring/greedy_coloring.html
"""
from graph_coloring import validar_grafo


def resolver_coloreado_comunidad(grafo):
    validar_grafo(grafo)
    colores = {}
    for nodo, vecinos in grafo.items():
        usados = {colores[v] for v in vecinos if v in colores}
        color = 1
        while color in usados:
            color += 1
        colores[nodo] = color
    return colores, len(set(colores.values()))
