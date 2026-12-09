"""Propagación del ataque por grupos de zonas sin interferencia."""

from graph_coloring_comunidad import resolver_coloreado_comunidad
from graph_coloring import resolver_coloreado
from time import perf_counter_ns

REFUERZO_PORCENTAJE = 25
SEGUNDOS_POR_GRUPO = .38


def mapa_rival(villano):
    """Mapas de 6, 7 y 8 zonas, con mínimos de 2, 3 y 4 grupos."""
    cantidades = (6, 7, 8)
    grafo = {chr(65+i): set() for i in range(cantidades[villano])}
    if villano == 0:
        parejas = [('A','B'),('B','C'),('D','E'),('E','F'),('A','D'),('B','E'),('C','F')]
    elif villano == 1:
        anillo = list('ABCDEF')
        parejas = list(zip(anillo, anillo[1:]+anillo[:1]))
        parejas += [(n, 'G') for n in anillo]
    else:
        parejas = [(a,b) for i,a in enumerate('ABCD') for b in 'ABCD'[i+1:]]
        parejas += [('A','E'),('B','F'),('C','G'),('D','H'),('E','F'),('G','H')]
    for a,b in parejas:
        grafo[a].add(b); grafo[b].add(a)
    return grafo


class DominioCombate:
    def __init__(self, villano):
        self.grafo = mapa_rival(villano)
        self.colores = {}
        self.fases = 0
        self.tiempo_ms = None
        self.activo = False
        self.metodo = 'propio'

    def organizar(self):
        if not self.colores:
            inicio = perf_counter_ns()
            resolver = resolver_coloreado if self.metodo == 'propio' else resolver_coloreado_comunidad
            self.colores, self.fases = resolver(self.grafo)
            self.tiempo_ms = (perf_counter_ns()-inicio)/1_000_000

    def activar(self):
        self.organizar()
        self.activo = True

    @property
    def propagacion(self):
        return self.fases * SEGUNDOS_POR_GRUPO if self.activo else 0

    def reforzar(self, danio):
        # Regla provisional de balance; el número de colores no multiplica el daño.
        return danio + danio * REFUERZO_PORCENTAJE // 100 if self.activo else danio
