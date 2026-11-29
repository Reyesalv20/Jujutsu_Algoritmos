"""Efectos originales: fuego, madera y distorsión, sin samples externos."""
from array import array
from pathlib import Path
import math
import random
import wave

RATE=22050
OUT=Path(__file__).resolve().parents[1]/'assets'/'audio'


def sonido(villano, impacto):
    rng=random.Random(73)
    duracion=.38 if impacto else .4
    fase=0
    for i in range(round(RATE*duracion)):
        t=i/RATE;u=t/duracion
        if villano=='jogo':
            fase+=2*math.pi*(110-75*u)/RATE
            v=.35*math.sin(fase)+.4*rng.uniform(-1,1)
        elif villano=='hanami':
            fase+=2*math.pi*(180-100*u)/RATE
            golpes=math.exp(-(u%.22)*35)
            v=(.45*math.sin(fase)+.23*rng.uniform(-1,1))*golpes
        else:
            fase+=2*math.pi*(170+70*math.sin(u*16))/RATE
            v=.24*math.sin(fase)+.19*math.sin(fase*1.47)+.06*rng.uniform(-1,1)
        envolvente=math.exp(-u*4) if impacto else math.sin(math.pi*u)
        yield v*envolvente


if __name__=='__main__':
    for villano in ['jogo','hanami','mahito']:
        for fase in ['carga','impacto']:
            datos=array('h',(int(max(-.95,min(.95,v))*28000) for v in sonido(villano,fase=='impacto')))
            with wave.open(str(OUT/f'{villano}_{fase}.wav'),'wb') as f:
                f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(datos.tobytes())
    print('Seis efectos originales para los villanos generados.')
