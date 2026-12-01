"""Propagación del ataque por grupos de zonas sin interferencia."""
from juego.coloreado import escenario
from graph_coloring import resolver_coloreado

REFUERZO_PORCENTAJE = 25
SEGUNDOS_POR_GRUPO = .38


class DominioCombate:
    def __init__(self, villano):
        self.grafo = escenario(('Camino', 'Triángulo', 'Ciclo')[villano])
        self.colores = {}
        self.fases = 0
        self.activo = False

    def organizar(self):
        if not self.colores:
            self.colores, self.fases = resolver_coloreado(self.grafo)

    def activar(self):
        self.organizar()
        self.activo = True

    @property
    def propagacion(self):
        return self.fases * SEGUNDOS_POR_GRUPO if self.activo else 0

    def reforzar(self, danio):
        # Regla provisional de balance; el número de colores no multiplica el daño.
        return danio + danio * REFUERZO_PORCENTAJE // 100 if self.activo else danio
