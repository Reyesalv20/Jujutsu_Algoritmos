"""Clics originales suaves: sin pitidos agudos ni samples externos."""
from array import array
from pathlib import Path
import math
import random
import wave

RATE = 22050
OUT = Path(__file__).resolve().parents[1] / 'assets' / 'audio'


def generar():
    for nombre, duracion in [('seleccion', .055), ('pestana', .095)]:
        rng = random.Random(19)
        muestras = []
        filtrado = 0
        for i in range(round(RATE*duracion)):
            t=i/RATE
            filtrado=.77*filtrado+.23*rng.uniform(-1,1)
            ataque=min(1,t/.003)
            if nombre == 'seleccion':
                # Golpe corto, cálido y amortiguado.
                cuerpo=math.sin(2*math.pi*330*t)*math.exp(-t*110)
                valor=ataque*(.19*cuerpo+.18*filtrado*math.exp(-t*130))
            else:
                # Deslizamiento breve de aire, con un pequeño toque de confirmación.
                aire=filtrado*math.sin(math.pi*t/duracion)**2*math.exp(-t*23)
                cuerpo=math.sin(2*math.pi*250*t)*math.exp(-t*65)
                valor=ataque*(.32*aire+.14*cuerpo)
            # Desvanecer completamente el final para evitar chasquidos digitales.
            valor*=min(1,(duracion-t)/.006)
            muestras.append(round(valor*28000))
        with wave.open(str(OUT/f'{nombre}.wav'), 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
            f.writeframes(array('h',muestras).tobytes())


if __name__ == '__main__':
    generar()
    print('Clic suave y transición de pestaña generados.')
