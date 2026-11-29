"""Pistas y efectos originales por personaje; sin música ni samples externos."""
from pathlib import Path
from array import array
import math
import random
import wave

OUT = Path(__file__).resolve().parents[1] / 'assets' / 'audio'
RATE = 22050


def guardar(ruta, valores):
    datos = array('h', (int(max(-.95, min(.95, v))*28000) for v in valores))
    with wave.open(str(OUT / ruta), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes(datos.tobytes())


def pista(personaje):
    configuracion = {
        'gojo': ([110, 164.81, 146.83, 130.81], .25, .08),
        'sukuna': ([73.42, 77.78, 98, 73.42], .2, .17),
        'megumi': ([82.41, 110, 98, 123.47], .4, .05),
    }
    notas, paso, percusion = configuracion[personaje]
    duracion = paso*64
    rng = random.Random(41)
    for i in range(round(duracion*RATE)):
        t=i/RATE; local=t%paso; pulso=int(t/paso)
        nota=notas[(pulso//16)%4]
        base=.13*math.sin(2*math.pi*nota*t)*math.exp(-local*7)
        arp=.07*math.sin(2*math.pi*nota*[2,3,4,6][pulso%4]*t)*math.exp(-local*15)
        bombo=percusion*math.sin(2*math.pi*(46*local+.9*(1-math.exp(-local*40))))*math.exp(-local*25)
        ruido=(.018 if personaje=='sukuna' else .006)*rng.uniform(-1,1)*math.exp(-local*40)
        pad=.04*math.sin(2*math.pi*nota*.5*t)
        if personaje=='megumi':
            arp*=.5;pad+=.02*math.sin(2*math.pi*nota*.75*t)
        fade=max(0,min(1,t/.1,(duracion-t)/.1))
        yield (base+arp+bombo+ruido+pad)*fade


def sonido(personaje, impacto):
    duracion=.35 if impacto else .45
    rng=random.Random(37)
    fase=0
    for i in range(round(RATE*duracion)):
        t=i/RATE;u=t/duracion
        if personaje=='gojo':
            frecuencia=(720-600*u) if impacto else (160+1200*u*u)
            ruido=.10
        elif personaje=='sukuna':
            frecuencia=(1400-1300*u) if impacto else (400+500*u)
            ruido=.5*(math.sin(u*math.pi*3)**2)
        else:
            frecuencia=(140-105*u) if impacto else (65+140*u)
            ruido=.16
        fase+=2*math.pi*frecuencia/RATE
        envolvente=(math.exp(-u*5) if impacto else math.sin(math.pi*u))
        yield (.35*math.sin(fase)+ruido*rng.uniform(-1,1))*envolvente


if __name__=='__main__':
    (OUT/'originales').mkdir(exist_ok=True)
    for personaje in ['gojo','sukuna','megumi']:
        guardar(f'originales/{personaje}.wav',pista(personaje))
        for fase in ['carga','impacto']:
            guardar(f'{personaje}_{fase}.wav',sonido(personaje,fase=='impacto'))
    print('Generadas tres pistas originales y seis efectos por personaje.')
