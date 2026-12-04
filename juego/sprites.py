"""Carga un atlas 4×4 y prepara las poses para dibujarlas sin saltos de escala."""
from PIL import Image
from pathlib import Path
import json


def cargar_poses(ruta, numero_filas=4):
    """Filas: Gojo, Sukuna, Megumi, maldición. Columnas: cuatro estados."""
    with Image.open(ruta) as archivo:
        atlas = archivo.convert('RGBA')
    # Algunos atlas dibujados tienen márgenes irregulares: usar sus cortes reales.
    metadatos = Path(ruta).with_suffix('.json')
    cortes = json.loads(metadatos.read_text()) if metadatos.exists() else {}
    ys = cortes.get('filas', [round(i*atlas.height/numero_filas) for i in range(numero_filas+1)])
    xs = cortes.get('columnas', [round(i*atlas.width/4) for i in range(5)])
    if len(ys) != numero_filas+1 or len(xs) != 5 or ys[-1] != atlas.height or xs[-1] != atlas.width:
        raise ValueError('Los cortes del atlas no coinciden con sus dimensiones.')
    filas = []
    for fila in range(numero_filas):
        poses = []
        for columna in range(4):
            celda = atlas.crop((xs[columna], ys[fila], xs[columna+1], ys[fila+1]))
            caja = celda.getbbox()
            poses.append(celda.crop(caja) if caja else celda)
        # Una única escala por personaje mantiene su tamaño entre las poses.
        escala = min(230/max(p.width for p in poses), 270/max(p.height for p in poses))
        normalizadas = []
        for pose in poses:
            imagen = pose.resize((max(1, round(pose.width*escala)), max(1, round(pose.height*escala))),
                                 Image.Resampling.LANCZOS)
            lienzo = Image.new('RGBA', (256, 280))
            lienzo.alpha_composite(imagen, ((256-imagen.width)//2, 275-imagen.height))
            normalizadas.append(lienzo)
        filas.append(normalizadas)
    return filas


def cargar_invocaciones(ruta):
    """Extrae las nueve figuras del atlas 3×3 generado para Geto."""
    from PIL import ImageOps
    with Image.open(ruta) as fuente:
        atlas=fuente.convert('RGBA')
    figuras=[]
    for i in range(9):
        col,fila=i%3,i//3
        celda=atlas.crop((round(col*atlas.width/3),round(fila*atlas.height/3),
                         round((col+1)*atlas.width/3),round((fila+1)*atlas.height/3)))
        caja=celda.getbbox()
        if caja:celda=celda.crop(caja)
        figura=ImageOps.contain(celda,(240,270),Image.Resampling.LANCZOS)
        lienzo=Image.new('RGBA',(256,280))
        lienzo.alpha_composite(figura,((256-figura.width)//2,275-figura.height))
        figuras.append(lienzo)
    return figuras
