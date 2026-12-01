"""Áreas de energía sobre el suelo: capas transparentes, ondas y corrientes."""
import math
from PIL import Image, ImageDraw
from juego.dominios import DOMINIOS
from juego.dominio_combate import SEGUNDOS_POR_GRUPO


def dibujar_zonas(ui, w, transcurrido=None):
    d = ui.combate.dominio
    propagando = transcurrido is not None and transcurrido < d.propagacion
    # Una sola capa reciclada: sin acumular PhotoImages en cada fotograma.
    reloj = getattr(ui, 'reloj', 0)
    fotograma = int((transcurrido if propagando else reloj)*24)
    clave = (int(w), ui.personaje, fotograma, propagando, tuple(d.colores.items()))
    if getattr(ui, '_suelo_clave', None) != clave:
        ancho = int(w-56)
        capa = Image.new('RGBA', (ancho, 310))
        draw = ImageDraw.Draw(capa)
        tono = DOMINIOS[ui.personaje]['color'].lstrip('#')
        rgb = tuple(int(tono[i:i+2], 16) for i in (0, 2, 4))
        pulso = transcurrido/SEGUNDOS_POR_GRUPO if propagando else 0
        grupo = min(d.fases, int(pulso)+1) if propagando else 0
        centros = []
        for i, nodo in enumerate(d.grafo):
            cx = ancho*(.20+i*.15)
            cy = 221+(19 if i%2 else -8)
            centros.append((cx, cy))
            color = d.colores[nodo]
            intensidad = max(0, 1-abs(pulso-(color-.5))*1.35) if propagando else 0
            for escala, alpha in ((1.12, 7), (1, 16), (.86, 13)):
                puntos = []
                for j in range(65):
                    a = j*math.tau/64
                    ondulacion = 1+.10*math.sin(3*a+i)+.06*math.cos(5*a-i)
                    puntos.append((cx+math.cos(a)*ancho*.125*escala*ondulacion,
                                   cy+math.sin(a)*27*escala*ondulacion))
                draw.polygon(puntos, fill=(*rgb, int(alpha+intensidad*42)))
                draw.line(puntos, fill=(*rgb, int(28+intensidad*150)), width=2 if intensidad>.3 else 1)
            # Corrientes de luz cortas, sin vértices ni letras sobre la arena.
            for j in range(4):
                a = reloj*.7+i+j*1.7
                px = cx+math.cos(a)*ancho*.08
                py = cy+math.sin(a)*19
                draw.line((px-8, py+2, px+8, py-2), fill=(*rgb, int(35+intensidad*160)), width=2)
            if propagando and color == grupo:
                avance = pulso % 1
                r = 12+avance*ancho*.15
                draw.ellipse((cx-r,cy-r*.23,cx+r,cy+r*.23), outline=(*rgb,int(210*(1-avance))),width=3)
                # Arco que lleva energía desde el hechicero a las áreas activas.
                curva=[]
                for j in range(25):
                    t=j/24
                    curva.append((ancho*.25+(cx-ancho*.25)*t,
                                  210+(cy-210)*t-math.sin(t*math.pi)*48))
                draw.line(curva,fill=(*rgb,110),width=2)
        if propagando:
            # La corriente converge hacia el rival antes de liberar la técnica.
            avance = min(1,transcurrido/d.propagacion)
            x = ancho*(.25+.49*avance)
            y = 208-math.sin(avance*math.pi)*60
            for r, alpha in ((20,12),(12,30),(6,160),(2,245)):
                draw.ellipse((x-r,y-r,x+r,y+r),fill=(*rgb,alpha))
        ui.originales['suelo_dominio'] = capa
        ui.imagenes = {k:v for k,v in ui.imagenes.items() if k[0]!='suelo_dominio'}
        ui._suelo_clave = clave
    ui.imagen('suelo_dominio',28,162,w-56,310)
