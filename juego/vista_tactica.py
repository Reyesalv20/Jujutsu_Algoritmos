"""Lectura del dominio: modelo matemático y presentación, sin alterar el combate."""
from copy import deepcopy
from itertools import combinations
import math
from time import perf_counter_ns
from graph_coloring_comunidad import resolver_coloreado_comunidad
from graph_coloring import resolver_coloreado
from juego.medicion import formatear_tiempo
from juego.dominios import DOMINIOS
from juego.suelo_dominio import centros_zonas
from juego.encuentro_geto import posiciones_geto, RUTAS

PALETA = ('#8ccfff', '#eeb879', '#c19cff', '#77ddbb', '#ff8ba5')


class AnalisisDominio:
    def __init__(self, dominio, ahora):
        self.grafo = deepcopy(dominio.grafo)
        self.activo = dominio.activo
        self.metodo = getattr(dominio, 'metodo', 'propio')
        self.aristas = [(a,b) for a in self.grafo for b in sorted(self.grafo[a]) if a < b]
        if dominio.colores:
            self.colores = dict(dominio.colores)
            self.cantidad = dominio.fases
            self.tiempo_ms = dominio.tiempo_ms
        else:
            inicio = perf_counter_ns()
            resolver = resolver_coloreado if self.metodo=='propio' else resolver_coloreado_comunidad
            self.colores, self.cantidad = resolver(self.grafo)
            self.tiempo_ms = (perf_counter_ns()-inicio)/1_000_000
        self.grupos = {c: [n for n in self.grafo if self.colores[n] == c]
                       for c in range(1,self.cantidad+1)}
        self.conflictos = [(a,b) for a,b in self.aristas if self.colores[a] == self.colores[b]]
        self.clique = ()
        for k in range(len(self.grafo), 0, -1):
            candidatos = (ns for ns in combinations(self.grafo,k)
                          if all(b in self.grafo[a] for a,b in combinations(ns,2)))
            self.clique = next(candidatos, ())
            if self.clique:
                break
        self.paso = 0
        self.abierto = ahora
        self.cambio = ahora
        self.zona = None

    def ir(self, paso, ahora):
        self.paso = max(0, min(2, paso))
        self.cambio = ahora
        self.zona = None


def dibujar_analisis(ui, w, ahora):
    a = ui.analisis
    tono = DOMINIOS[ui.personaje]['color']
    progreso = min(1,max(0,(ahora-a.cambio)/.28))
    suave = progreso*progreso*(3-2*progreso)
    dy = 10*(1-suave)
    # Superficie oscura estable: se anima el contenido, no el tamaño de la arena.
    ui.caja(28,90,w-56,706,'#0e111c','#35405a')
    ui.texto(50,108,'LECTURA DEL CAMPO  /  GRAPH COLORING',10,tono,True)
    ui.texto(50,132,'Vista táctica del dominio',25,'#f0f3ff',True)
    from juego.combate_grupal import FORMACIONES
    geto=ui.combate.grupal and ui.combate.encuentro=='geto'
    subtitulo = ('Geto · '+('Oleada '+str(ui.combate.oleada+1) if ui.combate.oleada<2 else 'Jefe final')) if geto else ('Formación '+FORMACIONES[ui.combate.formacion] if ui.combate.grupal else ui.combate.villano['nombre'])
    ui.texto(50,170,DOMINIOS[ui.personaje]['nombre']+'  ·  '+subtitulo,11,'#a5b2cc')
    ui.boton(w-264,112,214,36,'Cerrar · volver al combate',ui.cerrar_analisis)
    ui.texto(w-264,157,'COMBATE EN PAUSA · ESC para cerrar',9,tono)
    for i, titulo in enumerate(('01  OBJETIVOS','02  INTERFERENCIAS','03  SOLUCIÓN')):
        x=50+i*((w-100)/3)
        ui.boton(x,204,(w-124)/3,36,titulo,
                 lambda p=i: ui.paso_analisis(p),a.paso==i)
    izquierda=50
    panel=(w-124)/2
    derecha=74+panel
    ui.caja(izquierda,260,panel,302,'#131a28','#29364d')
    ui.caja(derecha,260,panel,302,'#111624','#29364d')
    ui.texto(izquierda+16,273,'OBJETIVOS EN LA ARENA',10,tono,True)
    ui.texto(derecha+16,273,'EL MODELO MATEMÁTICO',10,tono,True)
    fondo='dominio_'+DOMINIOS[ui.personaje]['id'] if a.activo else 'arena'
    ui.imagen(fondo,izquierda+1,300,panel-2,261,oscuro=True)
    # La miniatura usa las mismas coordenadas relativas que las áreas del combate.
    if geto:
        posiciones=posiciones_geto(panel,len(ui.combate.objetivos),amplia=ui.personaje==2)
        mini={n:(izquierda+posiciones[i][0],300+posiciones[i][1]*261/310)
              for n in a.grafo for i,o in enumerate(ui.combate.objetivos) if o['nombre']==n}
    else:
        mini={n:(izquierda+x,300+y*261/310) for n,(x,y) in zip(a.grafo,centros_zonas(panel,len(a.grafo)))}
    if geto and a.paso==1:
        ui.caja(izquierda+1,300,panel-2,261,'#111a2a')
        orden=RUTAS[ui.combate.oleada]
        for i,o in enumerate(ui.combate.objetivos):
            if o['nombre'] not in a.grafo:continue
            y1=327+i*26;y2=327+orden[i]*26
            resaltado=a.zona==o['nombre']
            ui.canvas.create_line(izquierda+48,y1,izquierda+panel-48,y2,fill=tono if resaltado else '#7485a5',width=3 if resaltado else 2)
            ui.texto(izquierda+12,y1-7,o['nombre'],9,tono)
            ui.texto(izquierda+panel-35,y2-7,o['nombre'],9,tono)
        ui.texto(izquierda+90,305,'EMISIÓN → DESTINOS · Un cruce crea una arista',9,tono)
    cx=derecha+panel/2;cy=425+dy
    grafo={n:(cx+math.cos(-math.pi/2+i*math.tau/len(a.grafo))*min(155,panel*.34),
              cy+math.sin(-math.pi/2+i*math.tau/len(a.grafo))*100)
           for i,n in enumerate(a.grafo)}
    if a.paso >= 1:
        for origen,destino in a.aristas:
            resaltada=a.zona in (origen,destino)
            color=tono if resaltada else '#475a77'
            x1,y1=grafo[origen];x2,y2=grafo[destino]
            ui.canvas.create_line(x1,y1,x1+(x2-x1)*suave,y1+(y2-y1)*suave,
                                  fill=color,width=3 if resaltada else 2)
    ui.tactica_hits=[]
    for n in a.grafo:
        destino=PALETA[(a.colores[n]-1)%len(PALETA)] if a.paso==2 else '#9baec9'
        origen='#9baec9'
        color='#'+''.join(f'{round(int(origen[i:i+2],16)*(1-suave)+int(destino[i:i+2],16)*suave):02x}' for i in (1,3,5))
        superficies=((*grafo[n],False),) if geto and a.paso==1 else ((*mini[n],True),(*grafo[n],False))
        for x,y,es_mini in superficies:
            seleccionado=a.zona==n
            if es_mini:
                ui.canvas.create_oval(x-36,y-15,x+36,y+15,outline=color,width=3 if seleccionado else 1)
                r=10
            else:
                r=19+3*suave
            if seleccionado:
                ui.canvas.create_oval(x-r-7,y-r-7,x+r+7,y+r+7,outline=tono,width=2)
            ui.canvas.create_oval(x-r,y-r,x+r,y+r,fill=color if a.paso==2 else '#202d43',outline=color,width=2)
            ui.canvas.create_text(x,y,text=n[0] if n in ('Jogo','Hanami','Mahito') else n,fill='#101725' if a.paso==2 else '#eff4ff',font=('Helvetica',11,'bold'))
            if n in ('Jogo','Hanami','Mahito'):
                ui.canvas.create_text(x,y+32,text=n,fill=color,font=('Helvetica',10,'bold'))
            ui.tactica_hits.append((x-28,y-25,x+28,y+25,n))
    textos=(
        'Cada enemigo es un vértice. Señala un objetivo para localizarlo en la arena y en el grafo.',
        'Una arista representa interferencia entre objetivos: no pueden recibir la misma descarga simultánea.',
        'Un color es una descarga de un turno. El dominio alcanza a todo ese grupo sin evasión; Knapsack elige las técnicas.'
    )
    explicacion=textos[a.paso]
    if geto and a.paso==1:explicacion='Si dos trayectorias se cruzan entre carriles, sus descargas se separan. Esa intersección genera una arista.'
    if a.paso==2 and ui.personaje==2:explicacion='Cada color reúne objetivos de un turno. Megumi refuerza sus invocaciones, pero su dominio incompleto no impide la evasión.'
    ui.texto(50,580+dy,explicacion,12,'#e0e7f5',width=int(w-100))
    if a.paso==2:
        for c,nodos in a.grupos.items():
            x=50+(c-1)*(w-100)/a.cantidad
            ui.texto(x,621,f'TURNO {c}  ·  '+', '.join(nodos),11,PALETA[(c-1)%len(PALETA)],True)
        k=len(a.clique)
        prueba=(f"{', '.join(a.clique)} están conectadas entre sí: hacen falta al menos {k} colores. "
                f'La solución usa {a.cantidad}: mínimo demostrado.' if k==a.cantidad else
                (f'El mínimo de {a.cantidad} colores se obtuvo probando cantidades crecientes con backtracking.' if a.metodo=='propio' else
                 f'La búsqueda DSATUR con poda agota las alternativas: {a.cantidad} colores es el mínimo.'))
        ui.texto(50,650,prueba,10,'#a5b2cc',width=int(w-100))
        ui.texto(50,682,f'{len(a.grafo)} objetivos  ·  {len(a.aristas)} interferencias  ·  {a.cantidad} descargas / turnos  ·  '+('Sin conflictos' if not a.conflictos else 'Hay conflictos'),11,tono,True)
    else:
        ui.texto(50,632,'La interferencia por cruces es una regla del prototipo; no es una propiedad oficial del anime.' if geto else 'Formación del juego: Dispersa, Cruzada o Cerrada.',10,'#a5b2cc',width=int(w-100))
    ui.boton(50,727,130,34,'← Anterior',lambda:ui.paso_analisis(a.paso-1),habilitado=a.paso>0)
    ui.boton(192,727,170,34,'Siguiente paso →',lambda:ui.paso_analisis(a.paso+1),True,habilitado=a.paso<2)
    estado='Plan del ciclo actual' if a.activo else 'Vista previa: no activa el dominio'
    ui.texto(390,732,estado,10,tono)
    ui.texto(w-320,732,'Graph Coloring: '+formatear_tiempo(a.tiempo_ms),10,tono)
    ui.texto(50,774,'Explicación del modelo y de la solución final; no es una traza de los intentos internos del backtracking.',9,'#8393af')
