"""Adaptador del Set Cover exacto del compañero y estado del cerco defensivo."""
from copy import deepcopy
from time import perf_counter_ns
from set_cover import resolver_set_cover

PATRONES = ('Manto norte','Manto sur','Abanico oeste','Abanico este','Cerco central','Lazo exterior')


class Cerco:
    def __init__(self, objetivos, vivos, geto=True):
        self.universo={objetivos[i]['nombre'] for i in vivos}
        self.firma=tuple(vivos)
        # Sectores de anclaje de cada formación: se intersectan con los vivos.
        # Ningún patrón cubre una fila completa por definición.
        formaciones = {
            5: ((0, 1), (3, 4), (0, 2), (2, 4), (1, 2, 3), (0, 4)),
            8: ((0, 1, 4), (2, 3, 7), (0, 4, 5), (3, 6, 7),
                (1, 2, 6), (4, 5, 7)),
            3: ((0,), (2,), (0, 1), (1, 2), (1,), (0, 2)),
            1: ((0,), (), (), (), (0,), ()),
        }
        if len(objetivos) not in formaciones:
            raise ValueError('Formación de cerco no definida.')
        sectores = formaciones[len(objetivos)]
        vivos_set = set(vivos)
        self.ataques = {
            patron: {objetivos[i]['nombre'] for i in indices if i in vivos_set}
            for patron, indices in zip(PATRONES, sectores)
        }
        self.elegidos=[]
        self.pendientes=set(self.universo)
        self.tiempo_ms=None
        self.error=None
        self.exacta=False
        self.metodo='manual'
        self.revision=0

    @property
    def cubiertos(self):
        return set().union(*(self.ataques[n] for n in self.elegidos)) & self.universo

    def alternar(self,nombre):
        if nombre not in self.ataques:raise ValueError('Patrón desconocido')
        if nombre in self.elegidos:self.elegidos.remove(nombre)
        else:self.elegidos.append(nombre)
        self.pendientes=self.universo-self.cubiertos
        self.exacta=False
        self.metodo='manual'
        self.error=None
        self.revision+=1

    def resolver(self):
        universo=set(self.universo)
        ataques=deepcopy(self.ataques)
        self.error=None
        self.tiempo_ms=None
        self.elegidos=[]
        self.pendientes=set(self.universo)
        self.exacta=False
        try:
            inicio=perf_counter_ns()
            elegidos,pendientes=resolver_set_cover(universo,ataques)
            duracion=(perf_counter_ns()-inicio)/1_000_000
            if (len(elegidos)!=len(set(elegidos)) or not set(elegidos)<=self.ataques.keys()):
                raise ValueError('El algoritmo devolvió patrones inválidos.')
            cubiertos=set().union(*(self.ataques[n] for n in elegidos)) & self.universo
            if set(pendientes)!=self.universo-cubiertos:
                raise ValueError('La cobertura devuelta no coincide con los patrones.')
            self.elegidos=list(elegidos)
            self.pendientes=set(pendientes)
            self.tiempo_ms=duracion
            self.exacta=True
            self.metodo='propio'
        except (ValueError,RuntimeError,TypeError) as error:
            self.error=str(error)
        self.revision+=1
