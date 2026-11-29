"""Crea una pieza instrumental y efectos originales, sin samples externos."""
from array import array
from pathlib import Path
import math
import random
import wave

RATE = 22050
OUT = Path(__file__).resolve().parents[1] / 'assets' / 'audio'
OUT.mkdir(parents=True, exist_ok=True)

def guardar(nombre, valores):
    datos = array('h', (round(max(-1, min(1, v)) * 26000) for v in valores))
    with wave.open(str(OUT / (nombre+'.wav')), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes(datos.tobytes())

def ambiente():
    # 8 compases a 120 BPM: secuencia original, no versión del opening.
    notas = [110, 110, 130.81, 98, 110, 146.83, 130.81, 98]
    for i in range(16*RATE):
        t=i/RATE; paso=int(t/.25); local=t% .25; golpe=t% .5
        nota=notas[int(t/2)%len(notas)]
        bajo=.12*math.sin(2*math.pi*nota*t)*math.exp(-local*10)
        arpegio=.055*math.sin(2*math.pi*nota*[2,3,4,3][paso%4]*t)*math.exp(-local*15)
        bombo=.21*math.sin(2*math.pi*(48*golpe+1.5*(1-math.exp(-golpe*30))))*math.exp(-golpe*22)
        pad=.035*(math.sin(2*math.pi*55*t)+math.sin(2*math.pi*82.4*t))
        envolvente=min(1,t/.12,(16-t)/.12)
        yield (bajo+arpegio+bombo+pad)*max(0,envolvente)

def efecto(nombre, duracion, inicio, fin, ruido=0):
    rng=random.Random(11); fase=0; muestras=[]
    for i in range(int(RATE*duracion)):
        u=i/(RATE*duracion); fase+=2*math.pi*(inicio+(fin-inicio)*u)/RATE
        envolvente=math.sin(math.pi*u)**.6
        muestras.append((.45*math.sin(fase)+ruido*rng.uniform(-1,1))*envolvente)
    guardar(nombre,muestras)

guardar('ambiente', ambiente())
from crear_sonidos_ui import generar
generar()
efecto('energia',.45,90,680,.08)
efecto('impacto',.32,160,35,.4)
efecto('victoria',.8,440,880)
efecto('derrota',.8,240,55,.1)
print('Pista original y cinco efectos generados.')
