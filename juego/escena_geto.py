"""Composición de la invocación: profundidad, entrada escalonada y disolución.

Las anclas se comparten con impactos, selección y vista táctica.
No modifica las reglas del combate ni los recursos originales.
"""
import math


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
        suelo=294
        for r,tono in ((58,'#251c39'),(47,'#3e2c58'),(33,'#624783')):
            ui.canvas.create_oval(cx-r,238-r*.65,cx+r,238+r*.65,outline=tono,width=2)
        ui.canvas.create_oval(cx-46,suelo-5,cx+46,suelo+7,fill='#15121e',outline='#44324e')
        sprite(ui,0,cx,suelo,126,entrada(edad+.15,0)*.9,True)
    for i,datos in enumerate(g.objetivos):
        x,y=ui.posicion_objetivo(w,i)
        grande=g.oleada==2
        fondo=y<400 and not grande
        alto=224 if grande else (76 if fondo else 92)
        radio=67 if grande else (34 if fondo else 42)
        visible=entrada(edad,i)
        vida=g.vidas_enemigos[i]
        anterior=vida
        if ui.animacion:
            anteriores=ui.animacion.get('vidas_anteriores')
            if anteriores is not None:anterior=anteriores[i]
        vida_mostrada=anterior if tiempo is not None and tiempo<.45 else vida
        muerte=0
        if vida==0 and anterior>0 and tiempo is not None:
            muerte=suavizar((tiempo-.45)/.6)
        elif vida==0:
            muerte=1
        seleccionado=i==g.objetivo and not g.dominio.activo and vida>0
        tono=datos['color'] if vida_mostrada else '#586174'
        # Sombras y círculos pequeños anclan cada figura a su plano del suelo.
        ui.canvas.create_oval(x-radio,y-5,x+radio,y+7,fill='#11121c',outline='#333144')
        if seleccionado:
            pulso=2*math.sin(reloj*3)
            ui.canvas.create_oval(x-radio-4-pulso,y-9,x+radio+4+pulso,y+11,outline=tono,width=2)
            ui.canvas.create_polygon(x-4,y-alto-13,x+4,y-alto-13,x,y-alto-6,fill=tono)
        dx=0
        if tiempo is not None and i in ui.animacion.get('objetivos',[]) and not ui.animacion.get('evadido'):
            impacto=max(0,min(1,(tiempo-.45)/.32))
            dx=math.sin(impacto*math.pi*2)*4*(1-impacto)
        flotacion=math.sin(reloj*1.6+i)*1.2
        sprite(ui,datos['sprite'],x+dx,y+flotacion-muerte*10,alto,visible*(1-muerte),fondo)
        # Rótulos de suelo: nunca atraviesan los cuerpos de otra fila.
        etiqueta=f"{datos['nombre']}  {vida_mostrada}"
        ui.canvas.create_text(x,y+17,text=etiqueta,fill=tono,font=('Helvetica',9,'bold'))
        ui.caja(x-radio,y+26,radio*2,3,'#303043')
        if vida_mostrada:
            ui.caja(x-radio,y+26,radio*2*vida_mostrada/g.maximos_enemigos[i],3,tono)
        if vida>0 and visible>.75 and not ui.animacion and not g.dominio.activo:
            ui.acciones.append((x-radio-8,y-alto-12,x+radio+8,y+37,lambda n=i:g.elegir_objetivo(n)))
        if vida>0 and g.turno%3==0 and not g.golpe_garantizado:
            ui.canvas.create_text(x,y-alto-8,text='EVASIÓN',fill=tono,font=('Helvetica',8,'bold'))
