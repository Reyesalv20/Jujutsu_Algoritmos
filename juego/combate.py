"""Reglas provisionales del combate; no depende de la interfaz gráfica."""
from knapsack import resolver_knapsack
from juego.villanos import VILLANOS
from juego.dominio_combate import DominioCombate

TECNICAS = [
    {"nombre": "Azul", "energia": 30, "danio": 50},
    {"nombre": "Rojo", "energia": 45, "danio": 70},
    {"nombre": "Golpe reforzado", "energia": 20, "danio": 35},
    {"nombre": "Púrpura", "energia": 80, "danio": 120},
]


class Combate:
    def __init__(self, villano=0):
        self.indice_villano = villano
        self.reiniciar()

    @property
    def villano(self):
        return VILLANOS[self.indice_villano]

    def cambiar_villano(self):
        self.indice_villano = (self.indice_villano + 1) % len(VILLANOS)
        self.reiniciar()

    def reiniciar(self):
        self.dominio = DominioCombate(self.indice_villano)
        self.ultimo_danio = 0
        self.vida = 100
        self.enemigo = self.villano['vida']
        self.turno = 1
        self.elegidas = set()
        self.mensaje = "Selecciona técnicas o pide una sugerencia. Cada turno recuperas 100 de energía."

    @property
    def terminado(self):
        return self.vida == 0 or self.enemigo == 0

    def totales(self):
        seleccion = [t for t in TECNICAS if t['nombre'] in self.elegidas]
        return sum(t['energia'] for t in seleccion), sum(t['danio'] for t in seleccion)

    def sugerir(self):
        if not self.terminado:
            nombres, _, _ = resolver_knapsack(TECNICAS, 100)
            self.elegidas = set(nombres)
            self.mensaje = "Sugerencia aleatoria lista. Puedes modificarla antes de atacar; no garantiza el óptimo."

    def atacar(self):
        if self.terminado:
            return False
        energia, danio = self.totales()
        if not self.elegidas or energia > 100:
            self.mensaje = "Selecciona al menos una técnica sin superar 100 de energía."
            return False
        self.ultimo_danio = 0
        danio = self.dominio.reforzar(danio)
        self.ultimo_danio = danio
        self.enemigo = max(0, self.enemigo - danio)
        if self.enemigo == 0:
            self.mensaje = f"¡Victoria! Derrotaste a {self.villano['nombre']}. Reinicia o elige otro rival."
        else:
            self.vida = max(0, self.vida - self.villano['danio'])
            if self.vida == 0:
                self.mensaje = "Derrota. Reinicia y prueba otra combinación de técnicas."
            else:
                self.turno += 1
                self.mensaje = f"Infligiste {danio} de daño. {self.villano['nombre']} respondió con {self.villano['danio']}. Energía recuperada."
        self.elegidas.clear()
        return True
