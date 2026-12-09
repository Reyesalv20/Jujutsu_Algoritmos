"""Voraz clásico de cobertura unitaria: máxima cobertura adicional.

Adaptación del algoritmo descrito en https://www.cs.cmu.edu/~15850/notes/lec24.pdf
Garantía H(|U alcanzable|); no garantiza el mínimo.
"""


def resolver_set_cover_comunidad(zonas_requeridas, ataques):
    pendientes = set(zonas_requeridas)
    coberturas = {n: set(zonas) & pendientes for n, zonas in ataques.items()}
    alcanzables = set().union(*coberturas.values())
    inalcanzables = pendientes - alcanzables
    pendientes &= alcanzables
    elegidos = []
    while pendientes:
        nombre = max(coberturas, key=lambda n: len(coberturas[n] & pendientes))
        elegidos.append(nombre)
        pendientes -= coberturas[nombre]
    return elegidos, inalcanzables
