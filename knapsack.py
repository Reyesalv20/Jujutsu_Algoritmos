"""Knapsack 0/1 por búsqueda aleatoria: no garantiza el óptimo."""
import random


def resolver_knapsack(tecnicas, energia_maxima):
    """Devuelve (nombres elegidos, daño total, energía usada).

    Cada técnica requiere nombre, energia y danio; valores no negativos.
    Cada posición de la lista puede elegirse como máximo una vez.
    """
    if energia_maxima < 0:
        raise ValueError("La energía máxima no puede ser negativa.")
    for tecnica in tecnicas:
        if tecnica["energia"] < 0 or tecnica["danio"] < 0:
            raise ValueError("La energía y el daño deben ser no negativos.")

    combinaciones_probadas = {}
    mejores_tecnicas = []
    mejor_danio = 0
    mejor_energia = 0

    for intento in range(100):
        banderas = []
        for tecnica in tecnicas:
            banderas.append(random.randint(0, 1))
        clave = tuple(banderas)
        if clave in combinaciones_probadas:
            continue
        combinaciones_probadas[clave] = True

        energia_total = 0
        danio_total = 0
        seleccionadas = []
        for i in range(len(tecnicas)):
            if banderas[i] == 1:
                energia_total += tecnicas[i]["energia"]
                danio_total += tecnicas[i]["danio"]
                seleccionadas.append(tecnicas[i]["nombre"])

        if energia_total <= energia_maxima and danio_total > mejor_danio:
            mejores_tecnicas = seleccionadas
            mejor_danio = danio_total
            mejor_energia = energia_total

    return mejores_tecnicas, mejor_danio, mejor_energia
