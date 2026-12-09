"""Efectos de técnicas: identidad propia y destinos reales del combate grupal."""
import math
from juego.composicion_batalla import centro_jugador
from PIL import Image, ImageDraw, ImageFilter


def dibujar_energia(ui,w,t,tono):
    if not .08<t<.94:return
    objetivos=ui.animacion.get('objetivos',[])
    if not objetivos:return
    efecto=ui.animacion.get('efecto','golpe')
    tecnica=ui.animacion.get('tecnica','')
    posiciones=tuple(ui.posicion_objetivo(w,i) for i in objetivos)
    clave=(int(w),int(t*24),tono,efecto,tecnica,getattr(ui,'personaje',0),posiciones)
    if getattr(ui,'_energia_clave',None)!=clave:
        tam=(int(w-56),420)
        brillo=Image.new('RGBA',tam);nucleo=Image.new('RGBA',tam)
        halo=ImageDraw.Draw(brillo);d=ImageDraw.Draw(nucleo)
        rgb=tuple(int(tono[j:j+2],16) for j in (1,3,5))
        avance=max(0,min(1,(t-.32)/.13));avance=avance*avance*(3-2*avance)
        intensidad=max(0,min(1,(.94-t)/.18))
        origen=(centro_jugador(w,getattr(ui,'personaje',0))-28+35,310-92)
        invocados=getattr(ui,'_shikigami_puntos',{}) if getattr(ui,'personaje',None)==2 else {}
        if efecto=='agua' and 6 in invocados:
            px,py=invocados[6];origen=(px+65-28,py-85-92)
        impacto=max(0,min(1,(t-.45)/.45))

        def linea(puntos,color=rgb,ancho=3):
            halo.line(puntos,fill=(*color,int(130*intensidad)),width=ancho+12)
            d.line(puntos,fill=(*color,int(235*intensidad)),width=ancho)

        def orbe(cx,cy,r,color):
            halo.ellipse((cx-r-16,cy-r-16,cx+r+16,cy+r+16),fill=(*color,int(150*intensidad)))
            d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(*color,int(115*intensidad)),outline=(*color,int(240*intensidad)),width=3)
            d.ellipse((cx-3,cy-3,cx+3,cy+3),fill=(250,242,255,int(245*intensidad)))

        for indice,(x,y) in enumerate(posiciones):
            destino=(x-28,y-50-92);cx=origen[0]+(destino[0]-origen[0])*avance
            cy=origen[1]+(destino[1]-origen[1])*avance
            if efecto in ('azul','rojo','purpura'):
                if efecto=='purpura' and t<.32:
                    if indice==0:
                        separacion=44*(1-min(1,t/.32))
                        orbe(origen[0]-separacion,origen[1]-10,13,(65,145,255))
                        orbe(origen[0]+separacion,origen[1]+10,13,(255,65,105))
                else:
                    radio=(27 if efecto=='purpura' else 19)*(1-.3*impacto)
                    orbe(cx,cy,radio,rgb)
                    if .32<t<.45:
                        for k in range(5):
                            f=max(0,avance-k*.055)
                            orbe(origen[0]+(destino[0]-origen[0])*f,origen[1]+(destino[1]-origen[1])*f,max(2,7-k),rgb)
                    if t>.45:
                        for k in range(12 if efecto=='azul' else 3):
                            if efecto=='azul':
                                a=k*math.tau/12+t*12;r=85*(1-impacto)+16
                                linea([(cx+math.cos(a)*r,cy+math.sin(a)*r*.65),
                                       (cx+math.cos(a+.4)*r*.55,cy+math.sin(a+.4)*r*.35)],ancho=2)
                            else:
                                r=18+((impacto+k/3)%1)*(90 if efecto=='rojo' else 65)
                                d.ellipse((cx-r,cy-r*.65,cx+r,cy+r*.65),outline=(*rgb,int(220*intensidad)),width=3)
            elif efecto=='corte':
                # Sukuna: tajos que aparecen sobre cada objetivo, sin proyectil esférico.
                if t<.34:
                    for k in range(3):linea([(origen[0]-22+k*19,origen[1]+20),(origen[0]-5+k*19,origen[1]-25)],ancho=2)
                else:
                    cx,cy=destino
                    cantidad=6 if 'TELARAÑA' in tecnica.upper() else 4
                    for k in range(min(cantidad,1+int((t-.34)*20))):
                        dx=(k-(cantidad-1)/2)*17;signo=1 if k%2 else -1
                        puntos=[(cx+dx-47,cy-62*signo),(cx+dx+47,cy+62*signo)]
                        linea(puntos,(255,65,94),4)
                        d.line(puntos,fill=(255,240,231,int(240*intensidad)),width=1)
            elif efecto=='sombras' and not (getattr(ui,'personaje',None)==2 and getattr(ui,'shikigami',None)):
                # Megumi: la invocación emerge del suelo, nunca es un rayo de energía.
                suelo=y-92
                for k in range(7):
                    f=min(1,t/.42)*k/6
                    px=origen[0]+(destino[0]-origen[0])*f
                    py=origen[1]+90+(suelo-origen[1]-90)*f
                    d.ellipse((px-25,py-7,px+25,py+9),fill=(6,12,24,220),outline=(65,136,140,160))
                if t>.32:
                    cx=destino[0];alto=65*min(1,(t-.32)/.16)*(1-.3*impacto)
                    if 'SERPIENTE' in tecnica.upper():
                        puntos=[(cx+math.sin(k*.55+t*5)*(9+k),suelo-k*alto/18) for k in range(19)]
                        linea(puntos,(67,119,121),14)
                        d.ellipse((puntos[-1][0]-12,puntos[-1][1]-9,puntos[-1][0]+12,puntos[-1][1]+8),fill=(12,29,38,250),outline=(120,211,184,240),width=2)
                    else:
                        # Garras y silueta de invocación: reminiscencia del efecto original.
                        for k in range(4):
                            px=cx-39+k*25
                            d.polygon([(px-12,suelo),(px-4,suelo-alto-12*math.sin(k+t*9)),(px+8,suelo-25),(px+13,suelo)],fill=(9,18,31,245),outline=(102,205,181,235),width=2)
            elif efecto=='fuego':
                # Kamino: llama de punta afilada con estela incandescente.
                for k in range(6):
                    f=max(0,avance-k*.055);px=origen[0]+(destino[0]-origen[0])*f;py=origen[1]+(destino[1]-origen[1])*f
                    r=max(5,20-k*2)
                    halo.ellipse((px-r*2,py-r*2,px+r*2,py+r*2),fill=(255,75,15,int(90*intensidad)))
                    d.polygon([(px-r,py+r),(px-r*.5,py-9),(px+4,py-r*2),(px+r*.5,py-5),(px+r,py+r)],fill=(255,95+20*k,30,int(220*intensidad)))
                d.polygon([(cx-8,cy+12),(cx+3,cy-25),(cx+9,cy+12)],fill=(255,241,156,int(245*intensidad)))
            elif efecto=='rayo':
                # Nue: descargas ramificadas desde arriba hacia la maldición.
                if t<.32:
                    orbe(origen[0],origen[1],10,(186,162,255))
                else:
                    cx,cy=destino
                    for rama in range(3):
                        inicio=invocados.get(3,(cx+28,cy+92-105))
                        sx,sy=inicio[0]-28,inicio[1]-92-35
                        trazado=[(sx+(cx-sx)*k/8+math.sin(k*4+t*35)*14*(1-k/8)+(rama-1)*8,sy+(cy-sy)*k/8) for k in range(9)]
                        linea(trazado,(174,156,255),3)
                        d.line(trazado,fill=(249,243,255,int(245*intensidad)),width=1)
            elif efecto=='agua':
                # Elefante máximo: oleada ancha y salpicaduras, sin orbes.
                for k in range(5):
                    puntos=[(origen[0]+(cx-origen[0])*j/28,
                             origen[1]+(cy-origen[1])*j/28+math.sin(j*.5-t*16+k)*9+k*5) for j in range(29)]
                    linea(puntos,(91,207,238),3)
                if t>.45:
                    for k in range(9):
                        a=k*math.pi/8;r=12+impacto*55
                        d.ellipse((cx+math.cos(a)*r-2,cy-math.sin(a)*r-3,cx+math.cos(a)*r+2,cy-math.sin(a)*r+3),fill=(190,247,255,int(220*intensidad)))
            elif efecto=='golpe' and t>.32:
                # Golpe físico reforzado: ráfaga de impacto, no técnica de proyectil.
                cx,cy=destino
                for k in range(8):
                    a=k*math.tau/8;r=12+impacto*38
                    linea([(cx+math.cos(a)*r*.3,cy+math.sin(a)*r*.3),
                           (cx+math.cos(a)*r,cy+math.sin(a)*r)],ancho=2)
        imagen=Image.alpha_composite(brillo.filter(ImageFilter.GaussianBlur(5)),nucleo)
        ui.originales['energia_ataque']=imagen
        ui.imagenes={k:v for k,v in ui.imagenes.items() if k[0]!='energia_ataque'}
        ui._energia_clave=clave
    ui.imagen('energia_ataque',28,92,w-56,420)
    # Recuperar las ilustraciones originales de la secuencia de Púrpura.
    if efecto=='purpura' and 'gojo_fx' in ui.originales:
        if t<.32:
            ui.imagen('gojo_fx',w*.23-49,230,168,160,celda=0)
        elif t<=.45:
            avance=max(0,min(1,(t-.32)/.13))
            for x,y in posiciones:
                cx=w*.23+35+(x-w*.23-35)*avance
                cy=310+(y-50-310)*avance
                ui.imagen('gojo_fx',cx-70,cy-70,140,140,celda=1)
        else:
            progreso=min(1,(t-.45)/.45);frame=2 if progreso<.62 else 3
            tam=140 if len(objetivos)>1 else 185
            for x,y in posiciones:ui.imagen('gojo_fx',x-tam/2,y-50-tam/2,tam,tam,celda=frame)
