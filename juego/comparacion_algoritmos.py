"""Dos mediciones sobre copias independientes de la misma entrada."""
from copy import deepcopy
from time import perf_counter_ns
from set_cover import resolver_set_cover
from set_cover_comunidad import resolver_set_cover_comunidad
from graph_coloring import resolver_coloreado
from graph_coloring_comunidad import resolver_coloreado_comunidad


def comparar(tipo, entrada, invertir=False):
    if tipo not in ('Set Cover', 'Graph Coloring'):
        raise ValueError('Comparación desconocida.')
    funciones = ((resolver_set_cover, resolver_set_cover_comunidad) if tipo == 'Set Cover'
                 else (resolver_coloreado, resolver_coloreado_comunidad))
    resultados = {}
    metodos = list(zip(('propio', 'comunidad'), funciones))
    if invertir:
        metodos.reverse()
    for metodo, funcion in metodos:
        argumentos = deepcopy(entrada)
        inicio = perf_counter_ns()
        salida = funcion(*argumentos)
        tiempo = (perf_counter_ns()-inicio)/1_000_000
        resultados[metodo] = dict(salida=salida, tiempo_ms=tiempo)
    return resultados
