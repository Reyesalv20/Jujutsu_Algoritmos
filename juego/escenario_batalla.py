"""Iluminación continua y atmósfera de la arena, con una capa estática cacheada."""
import math
from PIL import Image, ImageDraw, ImageOps, ImageFilter


def dibujar_escenario(ui,w,fondo):
    ancho=int(w-56);alto=420
    recurso='arena_panoramica' if fondo=='arena' and 'arena_panoramica' in ui.originales else fondo
    # El panorama usa un encuadre propio; los dominios conservan sus ilustraciones.
    if recurso=='arena_panoramica':
        if getattr(ui,'_panorama_ancho',None)!=ancho:
            original=ui.originales[recurso]
            if ancho/alto>original.width/original.height:
                # En pantallas muy anchas, extender los bordes en vez de cortar la luna.
                imagen=ImageOps.fit(original,(ancho,alto),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(22))
                centro=ImageOps.contain(original,(ancho,alto),Image.Resampling.LANCZOS)
                mascara=Image.new('L',centro.size,255)
                dibujo=ImageDraw.Draw(mascara)
                for x in range(40):
                    dibujo.line((x,0,x,alto),fill=int(255*x/40))
                    dibujo.line((centro.width-1-x,0,centro.width-1-x,alto),fill=int(255*x/40))
                imagen.paste(centro,((ancho-centro.width)//2,0),mascara)
            else:
                imagen=ImageOps.fit(original,(ancho,alto),Image.Resampling.LANCZOS)
            ui.originales['arena_encuadre']=imagen
            ui.imagenes={k:v for k,v in ui.imagenes.items() if k[0]!='arena_encuadre'}
            ui._panorama_ancho=ancho
        recurso='arena_encuadre'
    ui.imagen(recurso,28,92,ancho,alto)
    clave=(ancho,alto)
    if getattr(ui,'_arena_velo_clave',None)!=clave:
        velo=Image.new('RGBA',clave)
        dibujo=ImageDraw.Draw(velo)
        for y in range(alto):
            arriba=max(0,1-y/100)*145
            abajo=max(0,(y-310)/110)*190
            dibujo.line((0,y,ancho,y),fill=(7,9,18,int(max(arriba,abajo))))
        for x in range(90):
            alpha=int(42*(1-x/90)**2)
            dibujo.line((x,0,x,alto),fill=(7,9,18,alpha))
            dibujo.line((ancho-1-x,0,ancho-1-x,alto),fill=(7,9,18,alpha))
        ui.originales['arena_velo']=velo
        ui.imagenes={k:v for k,v in ui.imagenes.items() if k[0]!='arena_velo'}
        ui._arena_velo_clave=clave
    ui.imagen('arena_velo',28,92,ancho,alto)
    # Motas ambientales discretas detrás de los actores. Nunca cruzan los controles.
    reloj=getattr(ui,'reloj',0)
    color='#8e628e' if fondo=='arena' else '#697a99'
    for i in range(16):
        x=45+((i*137.3+reloj*(3+i%3))%(ancho-34))
        y=200+((i*43-reloj*(2+i%4))%240)
        r=1 if i%3 else 1.6
        ui.canvas.create_oval(x-r,y-r,x+r,y+r,fill=color,outline='')
