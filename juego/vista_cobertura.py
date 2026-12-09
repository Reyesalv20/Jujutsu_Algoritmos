"""Cerco de contención: patrones tácticos y protección de rutas enemigas."""
import math
import time
from juego.medicion import formatear_tiempo

COLORES=('#82d9e9','#b9a0f4','#f0bb83','#85dfbc','#e7a4cb','#b8c6f3')


def dibujar_panel(ui,w):
    g=ui.combate
    c=g.cerco
    if c is None:
        ui.texto(48,588,'Cerco disponible al comenzar una oleada.',15,'#a0afc6')
        ui.boton(w-278,655,250,45,'Volver a las técnicas',lambda:ui.cambiar_panel('Knapsack'))
        return
    permitido=ui.cerco_editable()
    ancho=(w-374)/3
    for i,(nombre,cobertura) in enumerate(c.ataques.items()):
        x=28+(i%3)*(ancho+12);y=570+(i//3)*67
        activo=nombre in c.elegidos
        tono=COLORES[i]
        ui.caja(x,y,ancho,59,'#252239' if activo else '#141c2a',tono if activo else '#354052')
        ui.caja(x,y,3,59,tono)
        ui.texto(x+12,y+9,('● ' if activo else '○ ')+nombre,11,'#edf3fc',True)
        ui.texto(x+12,y+33,'Cubre: '+(', '.join(sorted(cobertura)) or 'sin rutas'),9,tono,width=int(ancho-22))
        if permitido and cobertura:
            ui.acciones.append((x,y,x+ancho,y+59,lambda n=nombre:ui.alternar_patron(n)))
    x=w-278
    ui.texto(x,574,f'RESERVAS: {g.sellos} SELLOS',12,'#85dfbc',True)
    ui.texto(x,596,f'Coste: {len(c.elegidos)} · Cobertura: {len(c.cubiertos)}/{len(c.universo)}',10,'#a0afc6')
    ui.boton(x,612,250,30,'Optimizar con Set Cover',ui.resolver_cerco,True,habilitado=permitido)
    ui.texto(x,645,'Set Cover: '+formatear_tiempo(c.tiempo_ms),9,'#85dfbc')
    aplicar=permitido and not c.error and 0<len(c.elegidos)<=g.sellos and bool(c.cubiertos)
    etiqueta=('Cerco preparado ✓' if g.barrera_objetivos else 'Cerco consumido') if g.cerco_usado else 'Desplegar cerco →'
    ui.boton(x,663,250,37,etiqueta,ui.aplicar_cerco,habilitado=aplicar)
    if c.error:
        estado='No se pudo validar el plan: '+c.error
    elif g.cerco_usado:
        estado=('CERCO PREPARADO · Protege las rutas cubiertas durante tu próxima acción ofensiva.' if g.barrera_objetivos else
                'CERCO CONSUMIDO · La protección terminó. Podrás desplegar otro en la siguiente oleada.')
    elif len(c.elegidos)>g.sellos:
        estado='Reservas insuficientes. Selecciona menos patrones para una protección parcial.'
    elif c.exacta and c.pendientes:
        estado='Cobertura parcial · Rutas inalcanzables: '+', '.join(sorted(c.pendientes))
    elif c.exacta and not c.pendientes:
        estado=f'Óptimo exacto: {len(c.elegidos)} patrones cubren las {len(c.universo)} rutas. Cada patrón cuesta un sello.'
    elif c.metodo=='comunidad':
        estado='Voraz de la comunidad · No garantiza el mínimo · Pendientes: '+(', '.join(sorted(c.pendientes)) or 'ninguna')
    else:
        estado='Selección manual · Pendientes: '+(', '.join(sorted(c.pendientes)) or 'ninguna')
    ui.texto(28,711,estado,10,'#ed9fae' if c.error else '#cad7e8',width=int(w-56))
    ui.boton(w-530,521,220,34,'Comparar algoritmos ↗',lambda:ui.comparar_otro('Set Cover'),habilitado=permitido)
    ui.texto(28,730,'Un cerco por oleada · Protege una acción ofensiva · Patrones tácticos del juego.',9,'#94a4bf')


def dibujar_cerco(ui,w):
    g=ui.combate
    if not g.grupal:return
    mostrando=ui.panel=='Set Cover' and g.cerco is not None and not g.cerco_usado
    cubiertos=g.cerco.cubiertos if mostrando else g.barrera_objetivos
    bloqueados=g.ultimos_protegidos if ui.animacion else []
    if not cubiertos and not bloqueados:return
    progreso=max(0,min(1,(time.monotonic()-getattr(ui,'cobertura_cambio',0))/.4))
    progreso=progreso*progreso*(3-2*progreso)
    t=ui.reloj_turno() if ui.animacion else None
    for i,o in enumerate(g.objetivos):
        if o['nombre'] not in cubiertos and i not in bloqueados:continue
        if g.vidas_enemigos[i]<=0 and i not in bloqueados:continue
        x,y=ui.posicion_objetivo(w,i)
        tono='#85dfbc'
        radio=(24+12*progreso)*(1+.025*math.sin(getattr(ui,'reloj',0)*3+i))
        ui.canvas.create_oval(x-radio,y-86,x+radio,y-4,outline=tono,width=2)
        ui.canvas.create_line(x-radio-4,y-45,x-radio+3,y-54,x-radio+10,y-45,x-radio+3,y-36,x-radio-4,y-45,fill=tono,width=2)
        if mostrando:
            # Un hilo por patrón: los solapamientos conservan su identidad visual.
            for patron, cobertura in g.cerco.ataques.items():
                if patron not in g.cerco.elegidos or o['nombre'] not in cobertura:
                    continue
                indice=list(g.cerco.ataques).index(patron)
                origen=w*.32+indice*9
                puntos=[]
                for j in range(21):
                    f=(j/20)*progreso
                    puntos.extend((origen+(x-origen)*f,
                                   420+(y-43-420)*f-math.sin(f*math.pi)*(30+indice*6)))
                ui.canvas.create_line(*puntos,fill=COLORES[indice],width=1)
        if t is not None and i in bloqueados and 1.12<t<1.9:
            avance=min(1,(t-1.12)/.35)
            fin=x-32*avance
            ui.canvas.create_line(x,y-44,fin,y-44,fill=o['color'],width=3)
            r=12+24*avance
            ui.canvas.create_oval(fin-r,y-44-r,fin+r,y-44+r,outline=tono,width=2)
            ui.canvas.create_text(x,y-100,text='INTERCEPTADO',fill=tono,font=('Helvetica',9,'bold'))
