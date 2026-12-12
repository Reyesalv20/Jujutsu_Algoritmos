"""Encuentro opcional: adaptación por familia y final alternativo de sometimiento."""
from juego.combate import Combate
from juego.tecnicas import tecnicas_personaje

MAHORAGA=dict(id='mahoraga',nombre='Mahoraga',vida=650,danio=12,color='#e1d49b',
              tema='Ritual de sometimiento',ataque='ESPADA DE LA EXTERMINACIÓN',audio='mahoraga',sprite=0)
PATRONES=(('Barrido de espada',12),('Estocada',16),('Salto y corte',20))


class RitualMahoraga(Combate):
    def __init__(self):
        super().__init__(personaje=2,grupal=True,encuentro='mahoraga')

    def reiniciar(self):
        self.adaptaciones={};self.giros_rueda=0;self.ultima_adaptacion=[]
        self.ataque_mahoraga=0
        super().reiniciar()
        self.mensaje='Ritual individual: varía las familias de ataque antes de que la rueda se adapte.'

    def reiniciar_grupo(self):
        super().reiniciar_grupo()
        self.objetivos=[dict(MAHORAGA)]
        self.vidas_enemigos=[MAHORAGA['vida']];self.maximos_enemigos=[MAHORAGA['vida']]
        self.danios_enemigos=[12];self.objetivo=0;self.respondedor=0
        self.actualizar_plan()

    def actualizar_plan(self):
        self.dominio.grafo={o['nombre']:set() for i,o in enumerate(self.objetivos) if self.vidas_enemigos[i]>0}
        self.dominio.colores={};self.dominio.fases=0;self.dominio.tiempo_ms=None
        self.cola_descargas=[]

    @property
    def tecnicas(self):
        catalogo=tecnicas_personaje(2)
        for t in catalogo:
            t['danio_base']=t['danio']
            t['resistencia']=self.adaptaciones.get(t['efecto'],0)
            t['danio']=t['danio']*(100-t['resistencia'])//100
        return catalogo

    @property
    def proximo_ataque(self):
        return PATRONES[(self.turno-1)%len(PATRONES)]

    def atacar(self):
        if self.terminado:return False
        if not self.seleccion_compatible:
            self.mensaje='Elige la pareja de perros o Totalidad, no ambas formas.'
            return False
        validas={t['nombre'] for t in self.tecnicas}
        energia,danio=self.totales()
        if not self.elegidas or not self.elegidas<=validas or energia>100:
            self.mensaje='Elige técnicas válidas sin superar 100 de energía.'
            return False
        seleccion=self.seleccion
        self.ataque_mahoraga=(self.turno-1)%len(PATRONES)
        nombre_respuesta,bruto=self.proximo_ataque
        self.ultimos_objetivos=[0] if danio else []
        self.ultimo_evadido=False;self.ultima_cura=0;self.ultimo_bloqueado=0;self.ultimos_protegidos=[]
        self.ultimo_danio=self.dominio.reforzar(danio)
        antes=self.enemigo
        self.vidas_enemigos[0]=max(0,antes-self.ultimo_danio)
        self.ultimos_danios={0:antes-self.enemigo} if danio else {}
        self.ultima_defensa=min(bruto,sum(t['defensa'] for t in seleccion))
        self.ultimo_contraataque=(bruto-self.ultima_defensa) if self.enemigo else 0
        self.vida=max(0,self.vida-self.ultimo_contraataque)
        familias={t['efecto'] for t in seleccion if t['danio_base']>0}
        self.ultima_adaptacion=sorted(f for f in familias if self.adaptaciones.get(f,0)<60) if self.enemigo else []
        if self.enemigo:
            for familia in familias:self.adaptaciones[familia]=min(60,self.adaptaciones.get(familia,0)+20)
        if self.ultima_adaptacion:self.giros_rueda+=1
        self.comparacion_knapsack=None;self.tiempo_knapsack_ms=None
        if self.enemigo==0:
            self.mensaje='Ritual completado: Mahoraga sometido. Final alternativo desbloqueado.'
        elif self.vida==0:
            self.mensaje='Megumi cayó. El ritual ha fracasado.'
        else:
            self.mensaje=f'{self.ultimo_danio} de daño · {nombre_respuesta}: recibes {self.ultimo_contraataque}. La rueda aprende las familias utilizadas.'
            self.turno+=1
        self.elegidas.clear()
        return True

    def preparar_cerco(self):return None
    def aplicar_cerco(self):return False
    def siguiente_oleada(self):return False
