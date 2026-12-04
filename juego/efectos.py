"""Presentación temática: no altera costes, daño ni la heurística de Knapsack."""
from juego.tecnicas import tecnicas_personaje

PERFILES = [
    {'id': 'gojo', 'etiquetas': ['Azul', 'Rojo', 'Golpe reforzado', 'Púrpura']},
    {'id': 'sukuna', 'etiquetas': ['Corte maldito', 'Corte doble', 'Golpe reforzado', 'Dominio carmesí']},
    {'id': 'megumi', 'etiquetas': ['Sombra', 'Invocación', 'Golpe reforzado', 'Dominio de sombras']},
]


def perfil(indice):
    return dict(PERFILES[indice], etiquetas=[t['nombre'] for t in tecnicas_personaje(indice)])
