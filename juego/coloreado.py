"""Estado del editor visual. El backtracking del compañero se importa sin cambios."""
from copy import deepcopy
from time import perf_counter_ns
from graph_coloring import resolver_coloreado


def escenario(nombre):
    nodos = list('ABC') if nombre == 'Triángulo' else list('ABCDE')
    grafo = {n: set() for n in nodos}
    parejas = list(zip(nodos, nodos[1:]))
    if nombre in ('Triángulo', 'Ciclo'):
        parejas.append((nodos[-1], nodos[0]))
    elif nombre == 'Completo':
        parejas = [(a,b) for i,a in enumerate(nodos) for b in nodos[i+1:]]
    elif nombre != 'Camino':
        raise ValueError('Escenario desconocido')
    for a,b in parejas:
        grafo[a].add(b); grafo[b].add(a)
    return grafo


class ColoreadoVisual:
    def __init__(self):
        self.cargar('Camino')

    def cargar(self, nombre):
        self.nombre = nombre
        self.grafo = escenario(nombre)
        self.seleccion = None
        self.invalidar()
        self.mensaje = 'Toca dos zonas para añadir o quitar su conexión de conflicto.'

    def invalidar(self):
        self.coloracion = {}
        self.cantidad = None
        self.tiempo_ms = None
        self.paso = 0
        self.error = None

    @property
    def aristas(self):
        return [(a,b) for a, vecinos in self.grafo.items() for b in sorted(vecinos) if a < b]

    @property
    def visibles(self):
        nodos = list(self.grafo)[:self.paso]
        return {n:self.coloracion[n] for n in nodos if n in self.coloracion}

    @property
    def conflictos(self):
        colores = self.visibles
        return [(a,b) for a,b in self.aristas if a in colores and b in colores and colores[a]==colores[b]]

    def tocar(self, nodo):
        if nodo not in self.grafo:
            raise ValueError('Zona desconocida')
        if self.seleccion is None:
            self.seleccion = nodo
            self.mensaje = f'Zona {nodo} seleccionada. Toca otra para cambiar su conexión.'
        elif self.seleccion == nodo:
            self.seleccion = None
            self.mensaje = 'Selección cancelada.'
        else:
            a = self.seleccion
            quitar = nodo in self.grafo[a]
            for x,y in [(a,nodo),(nodo,a)]:
                if quitar:
                    self.grafo[x].remove(y)
                else:
                    self.grafo[x].add(y)
            self.seleccion = None
            self.invalidar()
            self.mensaje = f'Conexión {a}–{nodo} '+('eliminada' if quitar else 'añadida')+'. Vuelve a resolver el grafo.'

    def resolver(self):
        self.invalidar()
        self.seleccion = None
        grafo = deepcopy(self.grafo)
        try:
            inicio = perf_counter_ns()
            colores, cantidad = resolver_coloreado(grafo)
            tiempo_ms = (perf_counter_ns()-inicio)/1_000_000
            if (set(colores) != set(self.grafo) or
                any(not isinstance(c,int) or c<1 for c in colores.values()) or
                cantidad != len(set(colores.values())) or
                any(colores[a]==colores[b] for a,b in self.aristas)):
                raise ValueError('El algoritmo devolvió una coloración inválida.')
            self.coloracion = colores
            self.cantidad = cantidad
            self.paso = len(self.grafo)
            self.tiempo_ms = tiempo_ms
            self.mensaje = f'Solución exacta: {cantidad} colores, sin conflictos.'
        except (ValueError, RuntimeError) as error:
            self.error = str(error)
            self.mensaje = 'No se pudo resolver: '+self.error

    def iniciar_pasos(self):
        if self.cantidad is not None:
            self.paso = 0
            self.mensaje = 'Recorrido visual de la solución: pulsa Siguiente zona.'

    def siguiente(self):
        if self.cantidad is None or self.paso >= len(self.grafo):
            return
        nodo = list(self.grafo)[self.paso]
        self.paso += 1
        self.mensaje = f'Zona {nodo}: energía {self.coloracion[nodo]}. '+('Recorrido completado.' if self.paso==len(self.grafo) else 'Continúa con Siguiente zona.')

    def mostrar_todo(self):
        if self.cantidad is not None:
            self.paso = len(self.grafo)
            self.mensaje = f'Solución completa: {self.cantidad} colores, sin conflictos.'
