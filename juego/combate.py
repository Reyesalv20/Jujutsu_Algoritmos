"""Reglas provisionales del combate; no depende de la interfaz gráfica."""
from copy import deepcopy
from knapsack_comunidad import resolver_knapsack_comunidad
from knapsack import resolver_knapsack
from time import perf_counter_ns
from juego.villanos import VILLANOS
from juego.dominio_combate import DominioCombate

from juego.tecnicas import tecnicas_personaje
from juego.compatibilidad_tecnicas import conflicto, resolver_compatible, PAREJA, TOTALIDAD
from juego.combate_grupal import CombateGrupal

# Compatibilidad para ejemplos anteriores; el combate usa su catálogo propio.
TECNICAS = tecnicas_personaje(0)


class Combate(CombateGrupal):
    def __init__(self, villano=0, personaje=0, grupal=False, encuentro='trio'):
        self.encuentro = encuentro
        self.grupal = grupal
        self.formacion = 1
        self.personaje = personaje
        self.indice_villano = villano
        self.reiniciar()

    @property
    def tecnicas(self):
        return tecnicas_personaje(self.personaje)

    @property
    def seleccion(self):
        return [t for t in self.tecnicas if t['nombre'] in self.elegidas]

    @property
    def villano(self):
        return self.objetivos[self.respondedor] if self.grupal else VILLANOS[self.indice_villano]

    def cambiar_villano(self):
        self.indice_villano = (self.indice_villano + 1) % len(VILLANOS)
        self.reiniciar()

    def reiniciar(self):
        self.dominio = DominioCombate(self.indice_villano)
        self.comparacion_knapsack = None
        self.comparaciones_knapsack = 0
        self.tiempo_knapsack_ms = None
        self.ultimo_danio = 0
        self.ultima_cura = 0
        self.ultima_defensa = 0
        self.vida = 100
        self.sellos = 4
        if self.grupal:
            self.oleada = 0
            self.reiniciar_grupo()
        else:
            self.enemigo = self.villano['vida']
        self.turno = 1
        self.elegidas = set()
        self.mensaje = "Selecciona técnicas o pide una sugerencia. Cada turno recuperas 100 de energía."

    @property
    def enemigo(self):
        return sum(self.vidas_enemigos) if self.grupal else self._enemigo

    @enemigo.setter
    def enemigo(self, valor):
        self._enemigo=valor

    @property
    def terminado(self):
        if self.grupal and self.encuentro == 'geto':
            return self.vida == 0 or (self.oleada == 2 and self.enemigo == 0)
        return self.vida == 0 or self.enemigo == 0

    def totales(self):
        seleccion = self.seleccion
        return sum(t['energia'] for t in seleccion), sum(t['danio'] for t in seleccion)

    def alternar_tecnica(self,nombre):
        if self.terminado or nombre not in {t['nombre'] for t in self.tecnicas}:return
        if nombre in self.elegidas:
            self.elegidas.remove(nombre)
            return
        self.elegidas.add(nombre)
        if conflicto(self.personaje,self.elegidas):
            otra=TOTALIDAD if nombre==PAREJA else PAREJA
            self.elegidas.remove(otra)
            self.mensaje='Formas alternativas: Totalidad reemplaza a la pareja de perros; no se invocan juntas.'

    @property
    def seleccion_compatible(self):
        return not conflicto(self.personaje,self.elegidas)

    def sugerir(self):
        if not self.terminado:
            tecnicas = self.tecnicas
            inicio = perf_counter_ns()
            nombres, _, _ = resolver_compatible(resolver_knapsack, tecnicas, 100, self.personaje)
            self.tiempo_knapsack_ms = (perf_counter_ns()-inicio)/1_000_000
            self.elegidas = set(nombres)
            self.mensaje = "Sugerencia aleatoria lista. Puedes modificarla antes de atacar; no garantiza el óptimo."

    def comparar_knapsack(self):
        if self.terminado or getattr(self, 'oleada_completa', False):
            return False
        tecnicas = self.tecnicas
        metodos = [('propio', resolver_knapsack), ('comunidad', resolver_knapsack_comunidad)]
        if self.comparaciones_knapsack % 2:
            metodos.reverse()
        resultados = {}
        for nombre, resolver in metodos:
            entrada = deepcopy(tecnicas)
            inicio = perf_counter_ns()
            nombres, danio, energia = resolver_compatible(resolver, entrada, 100, self.personaje)
            tiempo = (perf_counter_ns() - inicio) / 1_000_000
            resultados[nombre] = dict(nombres=nombres, danio=danio, energia=energia, tiempo_ms=tiempo)
        self.comparacion_knapsack = resultados
        self.comparaciones_knapsack += 1
        return True

    def usar_comparacion_knapsack(self, metodo):
        if (self.terminado or getattr(self, 'oleada_completa', False)
                or not self.comparacion_knapsack or metodo not in self.comparacion_knapsack):
            return False
        resultado = self.comparacion_knapsack[metodo]
        self.elegidas = set(resultado['nombres'])
        if metodo == 'propio':
            self.tiempo_knapsack_ms = resultado['tiempo_ms']
        self.mensaje = 'Selección aplicada: '+('búsqueda aleatoria.' if metodo == 'propio' else 'voraz modificado de la comunidad.')
        return True

    def atacar(self):
        if self.grupal:
            return self.atacar_grupo()
        if self.terminado:
            return False
        if not self.seleccion_compatible:
            self.mensaje='Elige Perros divinos o Totalidad; son formas alternativas.'
            return False
        energia, danio = self.totales()
        validas = {t['nombre'] for t in self.tecnicas}
        if not self.elegidas or not self.elegidas <= validas or energia > 100:
            self.mensaje = "Selecciona al menos una técnica sin superar 100 de energía."
            return False
        cura = sum(t['cura'] for t in self.seleccion)
        self.ultima_cura = min(cura, 100-self.vida)
        self.vida += self.ultima_cura
        self.ultima_defensa = min(self.villano['danio'], sum(t['defensa'] for t in self.seleccion))
        danio = self.dominio.reforzar(danio)
        self.ultimo_danio = danio
        self.enemigo = max(0, self.enemigo - danio)
        if self.enemigo == 0:
            self.mensaje = f"¡Victoria! Derrotaste a {self.villano['nombre']}. Reinicia o elige otro rival."
        else:
            self.vida = max(0, self.vida - (self.villano['danio']-self.ultima_defensa))
            if self.vida == 0:
                self.mensaje = "Derrota. Reinicia y prueba otra combinación de técnicas."
            else:
                self.turno += 1
                self.mensaje = f"Infligiste {danio} de daño. {self.villano['nombre']} respondió con {self.villano['danio']}. Energía recuperada."
        if self.ultima_cura or self.ultima_defensa:
            self.mensaje += f' Curación: +{self.ultima_cura}. Daño evitado: {self.ultima_defensa if self.enemigo else 0}.'
        self.elegidas.clear()
        return True
