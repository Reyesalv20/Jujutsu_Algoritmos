"""Sprites y coreografía de las Diez Sombras. Solo presentación visual."""
import math
from juego.composicion_batalla import centro_jugador
from PIL import Image, ImageDraw, ImageOps, ImageChops

# Índices del atlas; no se incorporan técnicas nuevas al catálogo.
INVOCACIONES={
    'PERROS DIVINOS':(0,1), 'PERRO DIVINO: TOTALIDAD':(2,), 'NUE':(3,),
    'SAPO · GAMA':(4,), 'GRAN SERPIENTE':(5,), 'ELEFANTE MÁXIMO':(6,),
    'HUIDA DE CONEJOS':(7,7,7,7,7), 'POZO DESCONOCIDO':(8,8),
}


def cargar_shikigami(ruta):
    with Image.open(ruta) as archivo:atlas=archivo.convert('RGBA')
    figuras=[]
    for i in range(9):
        x,y=i%3,i//3
        celda=atlas.crop((round(x*atlas.width/3),round(y*atlas.height/3),round((x+1)*atlas.width/3),round((y+1)*atlas.height/3)))
        limites=celda.getbbox()
        figuras.append(celda.crop(limites) if limites else celda)
    return figuras


def suavizar(t):
    t=max(0,min(1,t));return t*t*(3-2*t)


def cargar_poses_perros(ruta):
    with Image.open(ruta) as archivo:atlas=archivo.convert('RGBA')
    filas=[]
    for fila in range(3):
        poses=[]
        for col in range(4):
            celda=atlas.crop((round(col*atlas.width/4),round(fila*atlas.height/3),round((col+1)*atlas.width/4),round((fila+1)*atlas.height/3)))
            limites=celda.getbbox()
            poses.append(celda.crop(limites) if limites else celda)
        filas.append(poses)
    return filas


def plan_combo(nombres):
    """Control, agua, electricidad y remate; ventanas solapadas con contacto propio."""
    nombres=list(dict.fromkeys(n.upper() for n in nombres if n.upper() in INVOCACIONES))
    # Respaldo visual para animaciones guardadas antes de aplicar la regla del modelo.
    if 'PERRO DIVINO: TOTALIDAD' in nombres and 'PERROS DIVINOS' in nombres:
        nombres.remove('PERROS DIVINOS')
    prioridad={'HUIDA DE CONEJOS':0,'SAPO · GAMA':1,'POZO DESCONOCIDO':1,
               'GRAN SERPIENTE':2,'ELEFANTE MÁXIMO':3,'NUE':4,
               'PERROS DIVINOS':5,'PERRO DIVINO: TOTALIDAD':5}
    nombres.sort(key=lambda n:prioridad[n])
    cantidad=len(nombres)
    duracion=.78 if cantidad==1 else .50
    return [(nombre,.03+(i*.45/(cantidad-1) if cantidad>1 else 0),duracion)
            for i,nombre in enumerate(nombres)]


def contactos_combo(animacion):
    nombres=animacion.get('invocaciones') or [animacion.get('tecnica','')]
    return [inicio+duracion*.58 for nombre,inicio,duracion in plan_combo(nombres)
            if nombre!='HUIDA DE CONEJOS']


def impacto_combo(animacion):
    return max(contactos_combo(animacion),default=.45)


def dibujar_invocaciones(ui,w,t):
    """Entrada, acción sobre el objetivo y retirada; sin modificar el daño resuelto."""
    ui._shikigami_puntos={}
    if getattr(ui,'personaje',None)!=2 or not .02<t<1.04:return False
    figuras=getattr(ui,'shikigami',None)
    if not figuras:return False
    eventos=plan_combo(ui.animacion.get('invocaciones') or [ui.animacion.get('tecnica','')])
    if not eventos:return False
    objetivos=ui.animacion.get('objetivos',[])
    destinos=[ui.posicion_objetivo(w,i) for i in objetivos] or [(w*.62,420)]
    falla=bool(ui.animacion.get('evadido'))
    puntos={};actores=[]
    caster=centro_jugador(w,2)
    for numero,(nombre,inicio,duracion) in enumerate(eventos):
        fase=(t-inicio)/duracion
        if not 0<fase<1:continue
        for j,indice in enumerate(INVOCACIONES[nombre]):
            destino=destinos[(numero+j)%len(destinos)]
            local=max(0,min(1,fase-j*(.045 if indice in (0,1) else .012)))
            progreso=suavizar((local-.18)/.37)
            nace=suavizar(local/.18)
            alpha=(1-suavizar((local-.76)/.24))
            ox=caster+w*.10+numero*19+j*12;oy=422-j*8
            pose=0 if local<.20 else (1 if local<.53 else (2 if local<.75 else 3))
            giro=0;invertir=False
            if indice in (0,1,2):
                invertir=indice==1 and len(destinos)==1
                lado=1 if invertir else -1
                meta=destino[0]+lado*(65 if indice!=2 else 77)
                # La segunda entrada llega desde atrás en una curva alta.
                x=ox+(meta-ox)*progreso
                y=oy+(destino[1]-oy)*progreso-math.sin(progreso*math.pi)*(58 if invertir else 35)
                if local>.75:x+=lado*suavizar((local-.75)/.25)*45
                medida=(148,112) if indice!=2 else (180,150)
                giro=(-6 if invertir else 6)*math.sin(local*math.pi)
            elif indice in (3,8):
                ox=caster+w*(.16+j*.08);oy=300+j*12
                x=ox+(destino[0]-50-ox)*progreso*.7
                y=oy-30*math.sin(local*math.pi)+(destino[1]-oy)*progreso*.25
                medida=(165,115) if indice==3 else (105,85)
                giro=math.sin(local*math.tau)*9
            elif indice==5:
                x=ox+(destino[0]-70-ox)*progreso
                y=oy+(destino[1]+7-oy)*progreso
                medida=(135,124) if destino[1]<350 else (160,177)
                giro=math.sin(local*math.pi)*-7
            elif indice==6:
                x=caster+w*.14+18*math.sin(local*math.pi);y=428-5*math.sin(local*math.pi)
                medida=(210,175)
            elif indice==7:
                x=caster+w*.07+j*30+progreso*w*.14
                y=447-j%2*15-math.sin(local*math.pi)*25
                medida=(50,42)
            else:
                x=caster+w*.14+progreso*40;y=420-12*math.sin(local*math.pi)
                medida=(112,102)
            puntos[indice]=(x,y)
            actores.append((indice,x,y,medida,nace,alpha,nombre,local,pose,giro,invertir,destino))
    ui._shikigami_puntos=puntos
    clave=(int(w),int(t*30),tuple(eventos),tuple(destinos),falla)
    if getattr(ui,'_invocacion_clave',None)!=clave:
        capa=Image.new('RGBA',(int(w-56),420));d=ImageDraw.Draw(capa)
        for indice,x,y,medida,nace,alpha,nombre,fase,pose,giro,invertir,destino in sorted(actores,key=lambda a:a[2]):
            if nace<=0 or alpha<=0:continue
            dx,dy=destino[0]-28,destino[1]-92-45
            px,py=x-28,y-92
            fuerza=math.sin(math.pi*max(0,min(1,(fase-.3)/.5)))
            rgb=(107,216,192)
            d.ellipse((px-36,py-5,px+36,py+6),fill=(4,13,22,round(180*alpha)),outline=(*rgb,round(120*alpha)))
            if indice==5 and .4<fase<.82 and not falla:
                # El cuerpo de Orochi rodea al objetivo en dos espiras.
                for k in range(2):
                    cy=dy+8+k*19
                    d.arc((dx-43,cy-15,dx+43,cy+15),20,335,fill=(206,221,222,round(210*fuerza)),width=7)
            fuente=figuras[indice]
            poses=getattr(ui,'poses_perros',None)
            if indice in (0,1,2) and poses:fuente=poses[indice][pose]
            if invertir:fuente=ImageOps.mirror(fuente)
            sprite=ImageOps.contain(fuente,medida,Image.Resampling.LANCZOS)
            if giro:sprite=sprite.rotate(giro,Image.Resampling.BICUBIC,expand=True)
            mascara=Image.new('L',sprite.size)
            ImageDraw.Draw(mascara).rectangle((0,int(sprite.height*(1-nace)),sprite.width,sprite.height),fill=round(255*alpha))
            sprite.putalpha(ImageChops.multiply(sprite.getchannel('A'),mascara))
            capa.alpha_composite(sprite,(round(px-sprite.width/2),round(py-sprite.height)))
            if falla:continue
            if indice in (0,1) and .50<fase<.76:
                # Mandíbulas cerrándose: dos arcos de dientes en el contacto real.
                cierre=suavizar((fase-.5)/.2);abertura=8*(1-cierre)+2
                for k in range(3):
                    cx=dx-9+k*9
                    d.line((cx-3,dy-abertura,cx,dy-abertura+4,cx+3,dy-abertura),fill=(240,251,247,round(240*alpha)),width=2)
                    d.line((cx-3,dy+abertura,cx,dy+abertura-4,cx+3,dy+abertura),fill=(240,251,247,round(240*alpha)),width=2)
            elif indice==2 and .48<fase<.78:
                for k in range(3):
                    d.line((dx-30+k*14,dy-30,dx+18+k*14,dy+30),fill=(159,247,219,round(245*alpha)),width=3)
            elif indice in (4,8) and .25<fase<.85:
                extension=suavizar((fase-.25)/.23)*(1-suavizar((fase-.72)/.13))
                boca=(px+25,py-30);fin=(boca[0]+(dx-boca[0])*extension,boca[1]+(dy-boca[1])*extension)
                d.line((*boca,*fin),fill=(214,145,167,round(230*alpha)),width=5)
                if extension>.9:d.arc((dx-27,dy-16,dx+27,dy+18),0,330,fill=(214,145,167,220),width=4)
            elif indice==3 and .42<fase<.8:
                for tx,ty in destinos:
                    ex,ey=tx-28,ty-92-50
                    trazo=[(px+15+(ex-px-15)*k/12+math.sin(k*3+t*40)*9,py-40+(ey-py+40)*k/12) for k in range(13)]
                    d.line(trazo,fill=(157,136,252,round(220*alpha)),width=6)
                    d.line(trazo,fill=(246,245,255,round(250*alpha)),width=2)
            elif indice==6 and .38<fase<.8:
                boca=(px+58,py-83)
                for tx,ty in destinos:
                    ex,ey=tx-28,ty-92-45
                    for k in range(4):
                        trazo=[(boca[0]+(ex-boca[0])*z/20,boca[1]+(ey-boca[1])*z/20+math.sin(z*.7-t*20+k)*7+k*4) for z in range(21)]
                        d.line(trazo,fill=(100,213,241,round(220*alpha)),width=3)
        ui.originales['invocaciones_megumi']=capa
        ui.imagenes={k:v for k,v in ui.imagenes.items() if k[0]!='invocaciones_megumi'}
        ui._invocacion_clave=clave
    ui.imagen('invocaciones_megumi',28,92,w-56,420)
    return True
