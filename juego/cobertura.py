"""Adaptador del Set Cover exacto del compañero y estado del cerco defensivo."""
from copy import deepcopy
from time import perf_counter_ns
from set_cover import resolver_set_cover
from juego.encuentro_geto import posiciones_geto

PATRONES = ('Manto norte','Manto sur','Abanico oeste','Abanico este','Cerco central','Lazo exterior')


class Cerco:
    def __init__(self, objetivos, vivos, geto=True):
        self.universo={objetivos[i]['nombre'] for i in vivos}
        self.firma=tuple(vivos)
        posiciones=posiciones_geto(1,len(objetivos)) if geto else [(x,240) for x in (.50,.69,.87)]
        self.ataques={p:set() for p in PATRONES}
        for i in vivos:
            nombre=objetivos[i]['nombre'];x,y=posiciones[i]
            if y<220:self.ataques[PATRONES[0]].add(nombre)
            else:self.ataques[PATRONES[1]].add(nombre)
            if x<=.72:self.ataques[PATRONES[2]].add(nombre)
            if x>=.62:self.ataques[PATRONES[3]].add(nombre)
            if .58<=x<=.85:self.ataques[PATRONES[4]].add(nombre)
            else:self.ataques[PATRONES[5]].add(nombre)
        self.elegidos=[]
        self.pendientes=set(self.universo)
        self.tiempo_ms=None
        self.error=None
        self.exacta=False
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
        except (ValueError,RuntimeError,TypeError) as error:
            self.error=str(error)
        self.revision+=1
