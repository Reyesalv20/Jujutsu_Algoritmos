"""Composición de la invocación: profundidad, entrada escalonada y disolución.

Las anclas se comparten con impactos, selección y vista táctica.
No modifica las reglas del combate ni los recursos originales.
"""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from juego.invocaciones_megumi import impacto_combo, contactos_combo


def suavizar(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)


def entrada(edad, indice):
    return suavizar((edad-indice*.065)/.48)


def sprite(ui, indice, x, suelo, altura, opacidad=1, atenuado=False):
    nombre='geto_sprite_'+str(indice)
    if nombre not in ui.originales or opacidad<=0:
        return
    opacidad=round(max(0,min(1,opacidad))*16)/16
    # Una variante viva por figura: no acumular imágenes por fotograma.
    clave=(opacidad,atenuado)
    cache=getattr(ui,'_geto_tintes',{})
    recurso='geto_escena_'+str(indice)
    if cache.get(indice)!=clave:
        imagen=ui.originales[nombre].copy()
        if atenuado:
            from PIL import ImageEnhance
            imagen=ImageEnhance.Brightness(imagen).enhance(.78)
        if opacidad<1:
            imagen.putalpha(imagen.getchannel('A').point(lambda a:round(a*opacidad)))
        ui.originales[recurso]=imagen
        ui.imagenes={k:v for k,v in ui.imagenes.items() if k[0]!=recurso}
        cache[indice]=clave
        ui._geto_tintes=cache
    # El atlas está normalizado a 256×280: conservar esa proporción evita cortes.
    ancho=altura*256/280
    ui.imagen(recurso,x-ancho/2,suelo-altura,ancho,altura)


def sombra(ui,x,suelo,radio):
    recurso='sombra_invocacion'
    if recurso not in ui.originales:
        imagen=Image.new('RGBA',(256,64))
        dibujo=ImageDraw.Draw(imagen)
        dibujo.ellipse((22,20,234,46),fill=(4,5,13,155))
        ui.originales[recurso]=imagen.filter(ImageFilter.GaussianBlur(9))
    ui.imagen(recurso,x-radio*1.35,suelo-16,radio*2.7,36)


def resplandor(ui,indice,x,suelo,altura,seleccionado=False,fondo=False):
    """Luz de contorno desde la silueta; dos variantes fijas por criatura."""
    nombre='geto_sprite_'+str(indice)
    if nombre not in ui.originales:return
    recurso=f'geto_aura_{indice}_{int(seleccionado)}_{int(fondo)}'
    if recurso not in ui.originales:
        mascara=ui.originales[nombre].getchannel('A')
        borde=ImageChops.subtract(mascara.filter(ImageFilter.MaxFilter(7)),mascara)
        halo=mascara.filter(ImageFilter.GaussianBlur(9))
        fuerza=110 if seleccionado else (28 if fondo else 55)
        alpha=ImageChops.lighter(halo.point(lambda a:a*fuerza//255),borde.point(lambda a:a*(155 if seleccionado else 60)//255))
        luz=Image.new('RGBA',mascara.size,(173,124,239,0))
        luz.putalpha(alpha)
        ui.originales[recurso]=luz
    ancho=altura*256/280
    ui.imagen(recurso,x-ancho/2,suelo-altura,ancho,altura)


def dibujar_geto(ui,w,ahora):
    g=ui.combate
    reloj=getattr(ui,'reloj',0)
    edad=max(0,ahora-getattr(ui,'entrada_oleada',0))
    tiempo=ui.reloj_turno() if ui.animacion else None
    titulo=f'GETO · OLEADA {g.oleada+1}/2' if g.oleada<2 else 'GETO · ENFRENTAMIENTO FINAL'
    ui.texto(w*.57,105,titulo,12,'#d8bd80',True)
    ui.texto(w*.57,135,f'{len(g.vivos)} invocaciones activas' if g.oleada<2 else 'El invocador entra en primera línea',10,'#99a7bd')
    if g.oleada<2:
        # Capa del fondo: el invocador se dibuja antes que toda la formación.
        cx=28+(w-56)*.76
        suelo=280
        for r,tono in ((58,'#251c39'),(47,'#3e2c58'),(33,'#624783')):
            ui.canvas.create_oval(cx-r,208-r*.65,cx+r,208+r*.65,outline=tono,width=2)
        sombra(ui,cx,suelo,42)
        resplandor(ui,0,cx,suelo,134,fondo=True)
        sprite(ui,0,cx,suelo,134,entrada(edad+.15,0)*.9,True)
    for i,datos in enumerate(g.objetivos):
        x,y=ui.posicion_objetivo(w,i)
        grande=g.oleada==2
        fondo=y<400 and not grande
        alto=250 if grande else ((108 if fondo else 136) if len(g.objetivos)==5 else (100 if fondo else 116))
        radio=70 if grande else (45 if fondo else 55)
        visible=entrada(edad,i)
        vida=g.vidas_enemigos[i]
        anterior=vida
        if ui.animacion:
            anteriores=ui.animacion.get('vidas_anteriores')
            if anteriores is not None:anterior=anteriores[i]
        umbral=impacto_combo(ui.animacion) if ui.animacion and ui.animacion.get('invocaciones') else .45
        vida_mostrada=anterior if tiempo is not None and tiempo<umbral else vida
        muerte=0
        if vida==0 and anterior>0 and tiempo is not None:
            muerte=suavizar((tiempo-umbral)/max(.18,min(.6,1.08-umbral)))
        elif vida==0:
            muerte=1
        seleccionado=i==g.objetivo and not g.dominio.activo and vida>0
        tono=datos['color'] if vida_mostrada else '#586174'
        # Penumbra de contacto y sello de invocación en perspectiva.
        sombra(ui,x,y,radio)
        if vida_mostrada:
            ui.canvas.create_arc(x-radio,y-8,x+radio,y+10,start=15,extent=145,style='arc',outline='#6c486e',width=1)
            ui.canvas.create_arc(x-radio,y-8,x+radio,y+10,start=195,extent=145,style='arc',outline='#49375f',width=1)
        if seleccionado:
            pulso=2*math.sin(reloj*3)
            ui.canvas.create_oval(x-radio-4-pulso,y-9,x+radio+4+pulso,y+11,outline=tono,width=1)
            ui.canvas.create_polygon(x-4,y-alto-13,x+4,y-alto-13,x,y-alto-6,fill=tono)
        dx=0
        if tiempo is not None and i in ui.animacion.get('objetivos',[]) and not ui.animacion.get('evadido'):
            contactos=contactos_combo(ui.animacion) if ui.animacion.get('invocaciones') else [.45]
            contacto=max((c for c in contactos if c<=tiempo),default=tiempo)
            impacto=max(0,min(1,(tiempo-contacto)/.24))
            dx=math.sin(impacto*math.pi*2)*4*(1-impacto)
        flotacion=math.sin(reloj*1.6+i)*1.2
        if vida_mostrada and visible>.5 and muerte<.5:
            resplandor(ui,datos['sprite'],x+dx,y+flotacion,alto,seleccionado,fondo)
        foco_multiple=bool(ui.animacion and len(ui.animacion.get('invocaciones',[]))>1 and tiempo is not None and tiempo<1.04)
        sprite(ui,datos['sprite'],x+dx,y+flotacion-muerte*10,alto,visible*(1-muerte),fondo or foco_multiple)
        # Rótulos de suelo: nunca atraviesan los cuerpos de otra fila.
        etiqueta=f"{datos['nombre']}  {vida_mostrada}"
        ui.canvas.create_text(x,y+17,text=etiqueta,fill=tono,font=('Helvetica',10,'bold'))
        ui.caja(x-radio,y+28,radio*2,4,'#303043')
        if vida_mostrada:
            ui.caja(x-radio,y+28,radio*2*vida_mostrada/g.maximos_enemigos[i],4,tono)
        if vida>0 and visible>.75 and not ui.animacion and not g.dominio.activo:
            ui.acciones.append((x-radio-8,y-alto-12,x+radio+8,y+37,lambda n=i:g.elegir_objetivo(n)))
        if vida>0 and g.turno%3==0 and not g.golpe_garantizado:
            ui.canvas.create_text(x,y-alto-8,text='EVASIÓN',fill=tono,font=('Helvetica',8,'bold'))
