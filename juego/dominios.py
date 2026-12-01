"""Expansiones visuales del dominio: no cambian el algoritmo ni el combate."""
import math
from PIL import Image, ImageDraw, ImageOps

DURACION_DOMINIO = 4.2
DOMINIOS = [
    {'id':'gojo', 'nombre':'VACÍO INFINITO', 'color':'#97d8ff', 'oscuro':'#152c52'},
    {'id':'sukuna', 'nombre':'SANTUARIO MALÉVOLO', 'color':'#ff6478', 'oscuro':'#421327'},
    {'id':'megumi', 'nombre':'JARDÍN DE SOMBRAS QUIMERA', 'color':'#75dfc5', 'oscuro':'#103a39'},
]


def fase_dominio(t):
    if t < .65:
        return 'sello'
    if t < 1.55:
        return 'ruptura'
    if t < 3.3:
        return 'revelacion'
    if t < DURACION_DOMINIO:
        return 'zonas'
    return 'terminado'


def dibujar_dominio(ui, w, t):
    """Dibuja la transición en el Canvas de la aplicación."""
    c=ui.canvas
    personaje=ui.personaje
    datos=DOMINIOS[personaje]
    tono=datos['color']
    fase=fase_dominio(t)
    x0,y0,ancho,alto=28,88,w-56,660
    cx,cy=w/2,390
    ui.caja(x0,y0,ancho,alto,'#060810')
    ui.imagen('arena',x0,y0,ancho,alto,oscuro=True)
    recurso='dominio_'+datos['id']
    if fase != 'sello':
        if fase == 'ruptura' and recurso in ui.originales:
            progreso=min(1,max(0,(t-.65)/.9))
            # Revelación radial sobre la calle; cambia el entorno, no la escala del personaje.
            paso=round(progreso*14)
            clave=(recurso,int(ancho),alto,paso)
            if getattr(ui,'revelacion_clave',None)!=clave:
                fondo=ImageOps.fit(ui.originales[recurso],(int(ancho),alto),Image.Resampling.LANCZOS)
                mascara=Image.new('L',fondo.size,0)
                d=ImageDraw.Draw(mascara)
                radio=math.hypot(ancho/2,alto/2)*(paso/14)**.65
                mx,my=ancho/2,cy-y0
                d.ellipse((mx-radio,my-radio,mx+radio,my+radio),fill=255)
                fondo.putalpha(mascara)
                ui.originales['revelacion_dominio']=fondo
                ui.imagenes={k:v for k,v in ui.imagenes.items() if k[0]!='revelacion_dominio'}
                ui.revelacion_clave=clave
            ui.imagen('revelacion_dominio',x0,y0,ancho,alto)
        else:
            ui.imagen(recurso,x0,y0,ancho,alto)
    ui.caja(x0,y0,ancho,24,'#05060b')
    ui.caja(x0,719,ancho,29,'#05060b')
    ui.texto(48,92,'EXPANSIÓN DE DOMINIO',10,tono,True)
    # Sello y anillos orbitales: el cuerpo permanece al tamaño normal del combate.
    if t < 1.55:
        for j in range(3):
            radio=50+j*25+12*math.sin(t*7+j)
            c.create_oval(cx-radio,cy-radio*.7,cx+radio,cy+radio*.7,outline=tono,width=2)
        for j in range(20):
            angulo=j*math.tau/20+t*3
            radio=130-35*min(1,t/.65)
            px=cx+math.cos(angulo)*radio;py=cy+math.sin(angulo)*radio*.8
            c.create_line(px,py,px+math.cos(angulo)*18,py+math.sin(angulo)*18,fill=tono,width=2)
        if getattr(ui,'poses',None):
            pose='pose_dominio_'+datos['id']
            ui.originales[pose]=ui.poses[personaje][1]
            ui.imagen(pose,cx-115,255,230,250)
        if fase=='ruptura':
            radio=min(700,(t-.65)*900)
            for j in range(14):
                angulo=j*math.tau/14
                finx=max(x0,min(w-28,cx+math.cos(angulo)*radio))
                finy=max(114,min(718,cy+math.sin(angulo)*radio*.7))
                c.create_line(cx,cy,finx,finy,fill=tono,width=1 if j%2 else 2)
    if fase in ('revelacion','zonas'):
        if personaje == 0:
            # Corrientes orbitales y estrellas: profundidad de vacío infinito.
            for j in range(3):
                radio=110+j*60+math.sin(t*3+j)*7
                c.create_oval(cx-radio,350-radio*.30,cx+radio,350+radio*.30,outline=tono,width=2)
            for j in range(36):
                px=45+(j*173+t*(10+j%5))%(w-90)
                py=135+(j*97)%430
                r=1+(j%3)*.7
                c.create_oval(px-r,py-r,px+r,py+r,fill='#d7edff',outline='')
        elif personaje == 1:
            # Cortes carmesí y partículas alrededor del santuario.
            for j in range(10):
                px=80+(j*137)%(w-160)
                py=145+(j*53)%340
                avance=(t*70+j*17)%130
                c.create_line(px-avance,py+avance,px+30,py-30,fill=tono,width=2)
            for j in range(17):
                px=70+(j*83)%(w-140);py=650-(t*45+j*29)%400
                c.create_oval(px-2,py-2,px+2,py+2,fill='#ffb088',outline='')
        else:
            # Jardín líquido: ondas de sombra, pequeñas miradas entre la oscuridad.
            for j in range(7):
                radio=35+((t*38+j*36)%220)
                c.create_oval(cx-radio*1.7,550-radio*.22,cx+radio*1.7,550+radio*.22,outline=tono,width=1)
            for j in range(4):
                px=100+j*(w-200)/4;py=250+(j%2)*85
                c.create_line(px-13,py,px-5,py+2,fill=tono,width=2)
                c.create_line(px+5,py+2,px+13,py,fill=tono,width=2)
    # El cierre anticipa las áreas que quedarán integradas al suelo.
    if fase=='zonas':
        from juego.suelo_dominio import dibujar_zonas
        dibujar_zonas(ui, w)
    if t >= .65:
        ui.caja(w/2-360,594,720,87,'#0b0b16',datos['oscuro'])
        c.create_text(cx,617,text='EXPANSIÓN DE DOMINIO',fill=tono,font=('Helvetica',11,'bold'))
        c.create_text(cx,653,text=datos['nombre'],fill='#f6f3ff',font=('Helvetica',25,'bold'))
    else:
        c.create_text(cx,610,text='CONCENTRANDO ENERGÍA',fill=tono,font=('Helvetica',16,'bold'))
    ui.texto(48,724,'Dominio desplegado · tus técnicas recorren las corrientes de energía' if fase=='zonas' else 'El campo de batalla está cambiando…',10,tono)
    ui.boton(w-190,766,162,32,'Omitir transición',ui.finalizar_dominio)
