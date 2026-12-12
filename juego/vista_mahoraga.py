"""Puesta en escena del ritual: rueda independiente, poses y ataques interpolados."""
import math
from PIL import Image, ImageDraw, ImageOps
from juego.composicion_batalla import centro_jugador
from juego.invocaciones_megumi import impacto_combo

DURACION_RITUAL=6.0
DORADO='#ead59a'


def suave(t):
    t=max(0,min(1,t));return t*t*(3-2*t)


def cargar_mahoraga(ruta):
    with Image.open(ruta) as archivo:atlas=archivo.convert('RGBA')
    celdas=[]
    for i in range(4):
        x,y=i%2,i//2
        celda=atlas.crop((round(x*atlas.width/2),round(y*atlas.height/2),round((x+1)*atlas.width/2),round((y+1)*atlas.height/2)))
        caja=celda.getbbox()
        celdas.append(celda.crop(caja) if caja else celda)
    escala=min(340/max(c.height for c in celdas),420/max(c.width for c in celdas))
    poses=[]
    for celda in celdas:
        figura=celda.resize((round(celda.width*escala),round(celda.height*escala)),Image.Resampling.LANCZOS)
        lienzo=Image.new('RGBA',(440,360));lienzo.alpha_composite(figura,((440-figura.width)//2,350-figura.height))
        poses.append(lienzo)
    return poses


def rueda(ui,x,y,r,angulo=0,luz=1):
    c=ui.canvas;tono=DORADO if luz>.5 else '#776c52'
    c.create_oval(x-r,y-r,x+r,y+r,outline=tono,width=2)
    c.create_oval(x-r*.70,y-r*.70,x+r*.70,y+r*.70,outline='#8d805e',width=1)
    for i in range(8):
        a=angulo+i*math.tau/8;dx,dy=math.cos(a),math.sin(a)
        c.create_line(x+dx*r*.22,y+dy*r*.22,x+dx*r*1.13,y+dy*r*1.13,fill=tono,width=2)
        cx,cy=x+dx*r*1.13,y+dy*r*1.13
        c.create_oval(cx-r*.1,cy-r*.1,cx+r*.1,cy+r*.1,fill='#f7e8b7' if luz>.8 else tono,outline='')
    c.create_oval(x-4,y-4,x+4,y+4,fill=tono,outline='')


def actor(ui,x,suelo,altura,pose=0,aparicion=1,opacidad=1,invertir=False):
    poses=getattr(ui,'poses_mahoraga',None)
    if not poses:return
    clave=(pose,round(aparicion*32),round(opacidad*24),invertir)
    if getattr(ui,'_maho_actor_clave',None)!=clave:
        imagen=poses[pose].copy()
        if invertir:imagen=ImageOps.mirror(imagen)
        if aparicion<1 or opacidad<1:
            mascara=Image.new('L',imagen.size)
            ImageDraw.Draw(mascara).rectangle((0,0,imagen.width,round(imagen.height*aparicion)),fill=round(255*opacidad))
            from PIL import ImageChops
            imagen.putalpha(ImageChops.multiply(imagen.getchannel('A'),mascara))
        ui.originales['maho_actor']=imagen
        ui.imagenes={k:v for k,v in ui.imagenes.items() if k[0]!='maho_actor'}
        ui._maho_actor_clave=clave
    ancho=altura*440/360
    ui.imagen('maho_actor',x-ancho/2,suelo-altura*aparicion,ancho,altura)


def movimiento_respuesta(w,t,patron=0):
    base=w*.80;meta=centro_jugador(w,2)+w*.13
    llegada=suave((t-.13)/.22);salida=suave((t-.53)/.33)
    x=base+(meta-base)*llegada*(1-salida)
    suelo=462-(math.sin(llegada*math.pi)*90 if patron==2 and t<.5 else 0)
    pose=1 if t<.30 else (2 if t<.53 else 0)
    return x,suelo,pose


def ancla_rueda(x,suelo,altura,pose,invertir=False):
    dx,dy=((0,-15),(20,22),(30,28),(0,70))[pose]
    return x+(-dx if invertir else dx)*altura/260,suelo-altura+dy*altura/260


def dibujar_jefe(ui,w):
    g=ui.combate;c=ui.canvas
    x,y=w*.80,462
    t=ui.reloj_turno() if ui.animacion else None
    vivo=g.enemigo>0 or (t is not None and t<impacto_combo(ui.animacion))
    pose=0 if vivo else 3
    if t is not None and t>=1.12 and ui.animacion.get('contraataque') and g.enemigo>0:
        x,y,pose=movimiento_respuesta(w,t-1.12,g.ataque_mahoraga)
    elif t is not None and g.enemigo>0 and ui.animacion.get('objetivos'):
        impacto=impacto_combo(ui.animacion)
        if impacto<t<impacto+.2:x+=math.sin((t-impacto)*90)*3
    altura=260
    radio=75-max(0,462-y)*.15
    c.create_oval(x-radio,453,x+radio,470,fill='#101119',outline='#6d6450')
    actor(ui,x,y,altura,pose)
    angulo=g.giros_rueda*math.pi/4
    if t is not None:
        anterior=ui.animacion.get('rueda_anterior',g.giros_rueda)
        progreso=suave((t-impacto_combo(ui.animacion)-.02)/.28)
        angulo=(anterior+(g.giros_rueda-anterior)*progreso)*math.pi/4
    rx,ry=ancla_rueda(x,y,altura,pose)
    rueda(ui,rx,ry,24,angulo)
    ui.texto(w*.55,102,'MAHORAGA · RITUAL DE SOMETIMIENTO',12,DORADO,True)
    vida=g.enemigo
    adaptaciones=g.adaptaciones
    if t is not None and t<impacto_combo(ui.animacion):
        vida=ui.animacion.get('enemigo_anterior',vida)
        adaptaciones=ui.animacion.get('adaptacion_anterior',adaptaciones)
    ui.texto(w*.55,122,f'{vida}/650 · Próximo: {g.proximo_ataque[0]}',10,'#d3d9e2')
    ui.caja(w*.55,145,w*.40,5,'#342c26')
    if vida:ui.caja(w*.55,145,w*.40*vida/650,5,DORADO)
    etiquetas={'sombras':'Sombras','rayo':'Rayo','agua':'Agua'}
    lista=' · '.join(etiquetas.get(k,k)+f' −{v}%' for k,v in sorted(adaptaciones.items())) or 'Sin adaptación: varía tus ataques'
    ui.texto(w*.37,166,lista,10,'#efdaad',True,width=int(w*.59))


def dibujar_respuesta(ui,w,t):
    if not .15<t<.6:return
    patron=ui.combate.ataque_mahoraga
    x,y,_=movimiento_respuesta(w,t,patron)
    hx=centro_jugador(w,2)+20
    progreso=suave((t-.20)/.18)
    if patron==1:puntos=(x+10,y-160,hx+(x-hx)*(1-progreso),310)
    else:
        puntos=[]
        for j in range(25):
            a=-1.1+j/24*2.3*progreso
            puntos.extend((hx+math.cos(a)*130,310+math.sin(a)*100))
    for grosor,tono in ((15,'#6c6350'),(7,'#decca1'),(2,'#ffffed')):
        ui.canvas.create_line(*puntos,fill=tono,width=grosor)
    if .33<t<.49:
        for i in range(10):
            a=i*math.tau/10;r=20+(t-.33)*250
            ui.canvas.create_line(hx+math.cos(a)*r*.4,310+math.sin(a)*r*.4,hx+math.cos(a)*r,310+math.sin(a)*r,fill='#f5e9c6',width=2)


def dibujar_escena(ui,w,t,demo=False):
    ui.imagen('arena_panoramica' if 'arena_panoramica' in ui.originales else 'arena',28,92,w-56,690,oscuro=True)
    ui.texto(50,105,'FINAL ALTERNATIVO / '+('INVOCACIÓN DESBLOQUEADA' if demo else 'RITUAL SECRETO'),11,DORADO,True)
    ui.texto(50,132,'General Divino Mahoraga',28,'#f3ecdb',True)
    ui.texto(50,174,'Una demostración del juego; Megumi no lo domina en esta parte del anime.',11,'#a7b5c9')
    ui.figura(w*.18,490,'#75dfc5')
    emerge=suave((t-1.55)/2.0)
    x=w*(.54 if demo else .68);y=660+14*(1-suave((t-3.5)/.6));altura=345
    pose=0;inverso=demo
    if demo and t>6:
        fase=(t-6)%3.2
        pose=1 if fase<.65 else (2 if fase<1.15 else 0)
        x+=suave((fase-.6)/.4)*(1-suave((fase-1.2)/.5))*w*.22
        # Blanco de práctica: no altera los enemigos ni las estadísticas del encuentro.
        golpe=max(0,math.sin(max(0,min(1,(fase-.95)/.28))*math.pi))*14
        ui.imagen('geto_sprite_1',w*.89-55+golpe,505,110,135)
        ui.texto(w*.85,650,'BLANCO DE PRUEBA',10,'#9ba8bc',True)
        if .95<fase<1.25:
            for k in range(3):
                ui.canvas.create_line(w*.85+k*15,490,w*.91+k*15,615,fill='#f1e3bb',width=3)
    # Pozo de sombra y líneas de energía en perspectiva.
    for i in range(3):
        r=(80+i*25)*max(.1,suave(t/1.5))
        ui.canvas.create_oval(x-r,y-12-i*4,x+r,y+12+i*4,outline=('#314b4b','#528075','#c2bd86')[i],width=2)
    if .8<t<4.5:
        for i in range(18):
            a=i*2.4+t;radio=75+20*math.sin(i+t)
            px=x+math.cos(a)*radio;py=y-((t*70+i*23)%270)
            ui.canvas.create_oval(px-1,py-1,px+2,py+2,fill='#acbda7',outline='')
    if t>.9:
        rx,ry=ancla_rueda(x,y,altura,pose,demo)
        rueda(ui,rx,ry,43,(t*.5 if t<3.5 else math.pi/4+suave((t-3.5)/.5)*math.pi/4),min(1,t/2))
    if t>1.55:actor(ui,x,y,altura,pose,emerge,min(1,emerge*1.5),inverso)
    if 3.5<t<4.5:
        avance=suave((t-3.5)/1)
        for i in range(12):
            a=i*math.pi/6
            ui.canvas.create_line(x+math.cos(a)*25,y+math.sin(a)*8,x+math.cos(a)*avance*210,y+math.sin(a)*avance*48,fill='#a39378',width=2)
    etapa=('Preparando el sello…' if t<1.5 else 'La sombra toma forma…' if t<3.5 else 'La rueda despierta.' if t<4.5 else 'El ritual comienza.' if not demo else 'Mahoraga responde a la invocación.')
    ui.texto(50,565,etapa,19,DORADO,True,width=int(w*.40))
    detalle=('Demostración de la invocación sometida.\nUn final alternativo del videojuego.\nNo consume turnos ni recursos.' if demo else 'Adaptación por familia de ataque.\nRepetir una técnica reduce su daño futuro.\nSi Megumi cae, el ritual termina en derrota.')
    ui.texto(50,608,detalle,12,'#bdc9da',width=int(w*.39))
    if demo:
        ui.boton(50,717,230,38,'Repetir invocación',ui.demostrar_mahoraga)
        ui.boton(294,717,230,38,'Volver al menú',ui.volver)
    else:
        ui.boton(50,717,240,38,'Omitir · comenzar ritual',ui.finalizar_ritual)
        ui.boton(304,717,220,38,'Volver al resultado',ui.cancelar_ritual)
