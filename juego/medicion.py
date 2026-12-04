"""Presentación del tiempo real medido alrededor de cada llamada al algoritmo."""


def formatear_tiempo(tiempo_ms):
    return 'Sin ejecutar' if tiempo_ms is None else f'{tiempo_ms:.6f} ms'
