"""ModifiedGreedy: densidad + mejor elemento individual (Chekuri/Fox).

Fuente: https://courses.grainger.illinois.edu/cs598csc/sp2011/Lectures/lecture_6.pdf
Sección 1.2, teorema 1. Adaptación propia a la interfaz del videojuego.
Tiempo O(n log n), espacio O(n); al menos OPT/2 con valores no negativos.
"""
from fractions import Fraction


def resolver_knapsack_comunidad(tecnicas, energia_maxima):
    """Devuelve (nombres, daño, energía); cada posición se usa a lo sumo una vez."""
    if energia_maxima < 0:
        raise ValueError('La energía máxima no puede ser negativa.')
    for t in tecnicas:
        if t['energia'] < 0 or t['danio'] < 0:
            raise ValueError('La energía y el daño deben ser no negativos.')
    gratis = [t for t in tecnicas if t['energia'] == 0 and t['danio'] > 0]
    utiles = [t for t in tecnicas if 0 < t['energia'] <= energia_maxima and t['danio'] > 0]
    # Fracciones exactas: no se alteran las prioridades por redondeo float.
    orden = sorted(utiles, key=lambda t: Fraction(t['danio']) / Fraction(t['energia']), reverse=True)
    elegidas = []
    energia = 0
    for t in orden:
        if energia + t['energia'] <= energia_maxima:
            elegidas.append(t)
            energia += t['energia']
    mejor = max(utiles, key=lambda t: t['danio'], default=None)
    if mejor is not None and mejor['danio'] > sum(t['danio'] for t in elegidas):
        elegidas = [mejor]
    elegidas = gratis + elegidas
    return ([t['nombre'] for t in elegidas], sum(t['danio'] for t in elegidas),
            sum(t['energia'] for t in elegidas))
