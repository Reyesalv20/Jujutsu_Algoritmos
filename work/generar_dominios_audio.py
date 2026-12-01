"""Tres sonidos originales de despliegue; sin voces ni muestras del anime."""
from array import array
from pathlib import Path
import math
import random
import wave

RATE=22050
DESTINO=Path(__file__).resolve().parents[1]/'assets'/'audio'


def generar():
    DESTINO.mkdir(parents=True,exist_ok=True)
    for personaje in ('gojo','sukuna','megumi'):
        rng=random.Random(502)
        fase=0;suave=0;datos=[]
        for i in range(RATE*3):
            t=i/RATE
            suave=.87*suave+.13*rng.uniform(-1,1)
            carga=min(1,t/.65)
            cola=math.exp(-max(0,t-.65)*1.3)
            if personaje=='gojo':
                fase+=math.tau*(130+400*min(t,.65))/RATE
                v=.14*math.sin(fase)+.09*math.sin(fase*2.5)
                v+=.18*suave
            elif personaje=='sukuna':
                fase+=math.tau*(55+50*min(t,.65))/RATE
                v=.22*math.sin(fase)+.10*math.sin(fase*1.5)+.32*suave
            else:
                fase+=math.tau*(48+40*math.sin(t*2)**2)/RATE
                v=.17*math.sin(fase)+.1*math.sin(fase*1.3)+.28*suave
            golpe=math.exp(-max(0,t-.65)*18) if t>=.65 else 0
            v=(v*carga*cola+.15*suave*golpe)*max(0,min(1,(3-t)/.15))
            datos.append(round(v*26000))
        with wave.open(str(DESTINO/(personaje+'_dominio.wav')),'wb') as f:
            f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE)
            f.writeframes(array('h',datos).tobytes())


if __name__=='__main__':
    generar()
