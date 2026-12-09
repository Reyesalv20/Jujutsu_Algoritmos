"""Comparaciones legibles: calidad y rapidez se evalúan por separado."""
from juego.medicion import formatear_tiempo

COLORES = {'propio': '#c49aff', 'comunidad': '#69dfcb'}
NOMBRES = {'propio': 'Nuestro', 'comunidad': 'Comunidad'}


def ganadores(resultados, maximizar):
    """No atribuye optimalidad ni significación estadística a una medición."""
    calidad = {m: r['calidad'] for m,r in resultados.items()}
    mejor = (max if maximizar else min)(calidad.values())
    mejores = {m for m,v in calidad.items() if v == mejor}
    minimo = min(r['tiempo_ms'] for r in resultados.values())
    rapidos = {m for m,r in resultados.items() if r['tiempo_ms'] == minimo}
    return mejores, rapidos


def dibujar(ui,w,tipo,resultados,repetir,volver,usar,habilitado=True):
    maximizar=tipo=='Knapsack'
    mejores,rapidos=ganadores(resultados,maximizar)
    titulo_calidad='Más daño' if maximizar else ('Menos sellos' if tipo=='Set Cover' else 'Menos descargas')
    calidad='Empate en calidad' if len(mejores)==2 else titulo_calidad+': '+NOMBRES[next(iter(mejores))]
    rapidez='Mismo tiempo' if len(rapidos)==2 else 'Menor tiempo: '+NOMBRES[next(iter(rapidos))]
    ui.texto(32,100,'ANÁLISIS DEL COMBATE / '+tipo.upper(),11,'#92a1b8',True)
    ui.texto(32,125,'Compara. Elige. Vuelve al combate.',27,'#edf3fc',True)
    ui.caja(28,175,w-56,43,'#17232b','#31505a')
    ui.texto(44,187,calidad+'   ·   '+rapidez,14,'#a5eddf',True)
    ancho=(w-76)/2
    for i,metodo in enumerate(('propio','comunidad')):
        r=resultados[metodo];x=28+i*(ancho+20);tono=COLORES[metodo]
        ui.caja(x,236,ancho,414,'#131822','#354052')
        ui.caja(x,236,ancho,3,tono)
        ui.texto(x+20,255,NOMBRES[metodo].upper(),11,tono,True)
        ui.texto(x+20,278,r['nombre'],16,'#edf3fc',True,width=int(ancho-40))
        etiquetas=[]
        if len(mejores)==2:etiquetas.append('MISMA CALIDAD')
        elif metodo in mejores:etiquetas.append('MEJOR RESULTADO')
        if metodo in rapidos:etiquetas.append('MÁS RÁPIDO' if len(rapidos)==1 else 'MISMO TIEMPO')
        ui.texto(x+20,312,' · '.join(etiquetas) or 'RESULTADO VÁLIDO',10,tono,True)
        ui.texto(x+20,344,str(r['calidad']),36,'#edf3fc',True)
        unidad='DAÑO BASE' if maximizar else ('SELLOS' if tipo=='Set Cover' else 'DESCARGAS')
        ui.texto(x+110,356,unidad,12,'#a8b7cb',True)
        ui.texto(x+20,405,'TIEMPO DE EJECUCIÓN',10,'#a8b7cb',True)
        ui.texto(x+20,427,formatear_tiempo(r['tiempo_ms']),25,tono,True)
        ui.texto(x+20,478,r['detalle'],11,'#d3ddec',width=int(ancho-40))
        ui.texto(x+20,565,r['nota'],10,'#a8b7cb',width=int(ancho-40))
        ui.boton(x+20,604,ancho-40,32,'Usar este resultado' if habilitado else 'Espera a terminar el ciclo',lambda m=metodo:usar(m),activo=metodo in mejores,habilitado=habilitado)
    ui.boton(28,670,230,38,'Comparar de nuevo',repetir)
    ui.boton(272,670,230,38,'← Volver al combate',volver)
    ui.texto(28,730,'Calidad: '+('mayor daño es mejor.' if maximizar else 'menor cantidad es mejor.')+' La rapidez corresponde solo a esta medición.',11,'#a8b7cb',width=int(w-56))
    ui.texto(28,754,'Misma entrada para ambos · Repetir puede mantener el resultado y cambiar el tiempo.',10,'#7f90a9')
