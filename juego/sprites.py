"""Carga un atlas 4×4 y prepara las poses para dibujarlas sin saltos de escala."""
from PIL import Image


def cargar_poses(ruta):
    """Filas: Gojo, Sukuna, Megumi, maldición. Columnas: cuatro estados."""
    with Image.open(ruta) as archivo:
        atlas = archivo.convert('RGBA')
    filas = []
    for fila in range(4):
        poses = []
        for columna in range(4):
            celda = atlas.crop((round(columna*atlas.width/4), round(fila*atlas.height/4),
                                round((columna+1)*atlas.width/4), round((fila+1)*atlas.height/4)))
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
