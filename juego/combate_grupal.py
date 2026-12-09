"""Reglas de objetivos múltiples. Interferencia y balance son diseño del juego."""
from juego.villanos import VILLANOS
from juego.encuentro_geto import objetivos_geto, grafo_rutas
from juego.cobertura import Cerco

FORMACIONES = ('Dispersa', 'Cruzada', 'Cerrada')


def grafo_enemigos(formacion, vivos):
    nombres = [VILLANOS[i]['nombre'] for i in vivos]
    grafo = {n:set() for n in nombres}
    parejas = ((), (('Jogo','Hanami'),('Hanami','Mahito')),
               (('Jogo','Hanami'),('Hanami','Mahito'),('Jogo','Mahito')))[formacion]
    for a,b in parejas:
        if a in grafo and b in grafo:
            grafo[a].add(b);grafo[b].add(a)
    return grafo


class CombateGrupal:
    def reiniciar_grupo(self):
        self.objetivos = objetivos_geto(self.oleada) if self.encuentro == 'geto' else [dict(v) for v in VILLANOS]
        self.oleada_completa = False
        self.cerco = None
        self.cerco_usado = False
        self.barrera_objetivos = set()
        self.ultimos_protegidos = []
        self.ultimo_bloqueado = 0
        self.comparacion_knapsack = None
        self.tiempo_knapsack_ms = None
        self.vidas_enemigos = [o['vida'] for o in self.objetivos] if self.encuentro == 'geto' else [135,162,180]
        self.maximos_enemigos = list(self.vidas_enemigos)
        self.danios_enemigos = [o['danio'] for o in self.objetivos] if self.encuentro == 'geto' else [9,7,10]
        self.objetivo = 0
        self.respondedor = 0
        self.ultimos_objetivos = []
        self.ultimos_danios = {}
        self.ultimo_evadido = False
        self.ultimo_contraataque = 0
        self.cola_descargas = []
        self.numero_descarga = 0
        self.total_descargas = 0
        self.actualizar_plan()

    @property
    def vivos(self):
        return [i for i,v in enumerate(self.vidas_enemigos) if v>0]

    def actualizar_plan(self):
        self.dominio.grafo = grafo_rutas(self.oleada,self.objetivos,self.vivos) if self.encuentro == 'geto' else grafo_enemigos(self.formacion,self.vivos)
        self.dominio.colores = {}
        self.dominio.fases = 0
        self.dominio.tiempo_ms = None
        if self.dominio.activo:
            self.dominio.organizar()
        self.cola_descargas=[]

    def elegir_objetivo(self, indice):
        if not self.terminado and indice in self.vivos:
            self.objetivo=indice

    def cambiar_formacion(self):
        self.formacion=(self.formacion+1)%len(FORMACIONES)
        self.reiniciar()

    def preparar_descargas(self):
        # La planificación permanece estable durante un ciclo. Se recalcula
        # al terminarlo, usando exclusivamente los supervivientes.
        if not self.cola_descargas:
            self.actualizar_plan()
            self.dominio.organizar()
            self.cola_descargas = [
                [i for i in self.vivos if self.dominio.colores[self.objetivos[i]['nombre']]==c]
                for c in range(1,self.dominio.fases+1)]
            self.total_descargas=len(self.cola_descargas)
            self.numero_descarga=0

    def atacar_grupo(self):
        if not self.seleccion_compatible:
            self.mensaje='Elige Perros divinos o Totalidad; son formas alternativas.'
            return False
        energia,danio = self.totales()
        validas={t['nombre'] for t in self.tecnicas}
        if self.terminado or self.oleada_completa or not self.elegidas or not self.elegidas<=validas or energia>100:
            self.mensaje='Elige acciones propias sin superar 100 de energía.'
            return False
        self.ultima_cura=min(sum(t['cura'] for t in self.seleccion),100-self.vida)
        self.vida+=self.ultima_cura
        self.ultimo_evadido=False
        self.ultimos_objetivos=[]
        self.ultimos_danios={}
        ofensiva=danio>0
        if danio:
            if self.dominio.activo:
                self.preparar_descargas()
                objetivos=self.cola_descargas.pop(0)
                self.numero_descarga+=1
            else:
                if self.objetivo not in self.vivos:
                    self.objetivo=self.vivos[0]
                objetivos=[self.objetivo]
            self.ultimos_objetivos=list(objetivos)
            # Fuera del dominio hay una ventana de evasión anunciada en UI.
            self.ultimo_evadido=not self.golpe_garantizado and self.turno%3==0
            danio=0 if self.ultimo_evadido else self.dominio.reforzar(danio)
            for i in objetivos:
                antes=self.vidas_enemigos[i]
                self.vidas_enemigos[i]=max(0,antes-danio)
                self.ultimos_danios[i]=antes-self.vidas_enemigos[i]
        else:
            danio=0  # Curación/defensa no consume una descarga del dominio.
        self.ultimo_danio=danio
        supervivientes=self.vivos
        self.ultimos_protegidos=[i for i in supervivientes if ofensiva and self.objetivos[i]['nombre'] in self.barrera_objetivos]
        self.ultimo_bloqueado=sum(self.danios_enemigos[i] for i in self.ultimos_protegidos)
        bruto=sum(self.danios_enemigos[i] for i in supervivientes if i not in self.ultimos_protegidos)
        if ofensiva:self.barrera_objetivos.clear()
        self.ultima_defensa=min(bruto,sum(t['defensa'] for t in self.seleccion))
        self.ultimo_contraataque=bruto-self.ultima_defensa
        self.vida=max(0,self.vida-self.ultimo_contraataque)
        if supervivientes:
            fuentes=[i for i in supervivientes if i not in self.ultimos_protegidos]
            self.respondedor=max(fuentes or supervivientes,key=lambda i:self.danios_enemigos[i])
            if self.objetivo not in supervivientes:
                self.objetivo=supervivientes[0]
        if not supervivientes:
            if self.encuentro == 'geto' and self.oleada < 2:
                self.oleada_completa=True
                self.mensaje='Oleada despejada. Continúa para enfrentar las siguientes invocaciones.'
                self.turno+=1
            else:
                self.mensaje='¡Victoria! Geto y sus invocaciones fueron derrotados.' if self.encuentro == 'geto' else '¡Victoria! Todas las maldiciones fueron derrotadas.'
        elif self.vida==0:
            self.mensaje='Derrota. Las maldiciones supervivientes agotaron tu vida.'
        else:
            self.turno+=1
            nombres=', '.join(self.objetivos[i]['nombre'] for i in self.ultimos_objetivos)
            if self.ultimo_evadido:
                self.mensaje=f'{nombres} esquivó. El dominio incompleto de Megumi no garantiza impacto.' if self.dominio.activo else f'{nombres} esquivó. Evasión preparada en este turno.'
            elif self.dominio.activo and self.ultimos_objetivos:
                self.mensaje=f'Descarga {self.numero_descarga}/{self.total_descargas}: {nombres}. {danio} de daño por objetivo.'+(' Golpe garantizado.' if self.golpe_garantizado else '')
            elif nombres:
                self.mensaje=f'{nombres}: {danio} de daño.'
            else:
                self.mensaje='Acción de apoyo: el ciclo del dominio no avanza.'
            self.mensaje+=f' Respuesta conjunta: {self.ultimo_contraataque} de daño.'
        if self.ultima_cura or self.ultima_defensa:
            self.mensaje+=f' Curación +{self.ultima_cura} · Defensa {self.ultima_defensa}.'
        if self.ultimo_bloqueado:
            self.mensaje+=f' Cerco: {self.ultimo_bloqueado} de daño interceptado.'
        self.elegidas.clear()
        return True

    @property
    def golpe_garantizado(self):
        return self.dominio.activo and self.personaje != 2

    def siguiente_oleada(self):
        if self.encuentro != 'geto' or not self.oleada_completa or self.vida<=0 or self.oleada>=2:
            return False
        self.oleada+=1
        self.elegidas.clear()
        self.reiniciar_grupo()
        self.mensaje='Geto entra al combate.' if self.oleada==2 else 'Geto invoca ocho maldiciones. Analiza las rutas antes de atacar.'
        return True

    def cambiar_encuentro(self):
        self.encuentro='trio' if self.encuentro=='geto' else 'geto'
        self.reiniciar()

    def preparar_cerco(self):
        if not self.grupal or self.terminado or self.oleada_completa:
            return None
        if self.cerco_usado and self.cerco is not None:return self.cerco
        if self.cerco is None or self.cerco.firma!=tuple(self.vivos):
            self.cerco=Cerco(self.objetivos,self.vivos,self.encuentro=='geto')
        return self.cerco

    def aplicar_cerco(self):
        if not self.grupal or self.terminado or self.oleada_completa or self.cerco_usado:
            return False
        cerco=self.cerco
        if cerco is None or cerco.firma!=tuple(self.vivos) or cerco.error:
            return False
        coste=len(cerco.elegidos)
        if not 0<coste<=self.sellos or not cerco.cubiertos:
            return False
        self.sellos-=coste
        self.barrera_objetivos=set(cerco.cubiertos)
        self.cerco_usado=True
        self.mensaje=f'Cerco preparado: {len(self.barrera_objetivos)}/{len(cerco.universo)} rutas protegidas para tu próxima acción ofensiva.'
        return True
