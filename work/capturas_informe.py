"""Capturas estáticas del prototipo para el informe, con el mismo código de dibujo de la interfaz.

No abre la ventana de Tk: reemplaza el lienzo por un lienzo PIL que recibe las órdenes de dibujo.
Uso desde la raíz del repositorio:
    python work/capturas_informe.py CARPETA_DE_SALIDA
"""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import juego.interfaz as ui  # noqa: E402
from juego.combate import Combate  # noqa: E402
from juego.sprites import cargar_poses  # noqa: E402

FUENTES = {False: 'C:/Windows/Fonts/arial.ttf', True: 'C:/Windows/Fonts/arialbd.ttf'}


class Foto:
    def __init__(self, imagen):
        self.imagen = imagen

    def width(self):
        return self.imagen.width

    def height(self):
        return self.imagen.height


class Lienzo:
    def __init__(self):
        self.delete('all')

    def move(self, *args):
        pass

    def winfo_width(self):
        return 1180

    def delete(self, _):
        self.imagen = Image.new('RGB', (1180, 820), ui.BG)
        self.d = ImageDraw.Draw(self.imagen)

    def create_rectangle(self, *args, **kw):
        self.d.rectangle(args, fill=kw.get('fill'), outline=kw.get('outline') or None, width=kw.get('width', 1))

    def create_line(self, *args, **kw):
        self.d.line(list(zip(args[::2], args[1::2])), fill=kw.get('fill'), width=kw.get('width', 1))

    def create_oval(self, *args, **kw):
        self.d.ellipse(args, fill=kw.get('fill'), outline=kw.get('outline') or None, width=kw.get('width', 1))

    def create_polygon(self, *args, **kw):
        self.d.polygon(args, fill=kw.get('fill'))

    def create_image(self, x, y, **kw):
        imagen = kw['image'].imagen
        self.imagen.paste(imagen, (round(x), round(y)), imagen)

    def create_text(self, x, y, **kw):
        fuente = kw.get('font', ('Helvetica', 12, 'normal'))
        tamano = fuente[1]
        negrita = len(fuente) > 2 and fuente[2] == 'bold'
        font = ImageFont.truetype(FUENTES[negrita], tamano)
        texto = kw['text']
        if 'width' in kw:
            lineas = []
            for linea in texto.split('\n'):
                actual = ''
                for palabra in linea.split():
                    candidata = (actual + ' ' + palabra).strip()
                    if font.getlength(candidata) > kw['width'] and actual:
                        lineas.append(actual)
                        actual = palabra
                    else:
                        actual = candidata
                lineas.append(actual)
            texto = '\n'.join(lineas)
        if kw.get('anchor') != 'nw':
            caja = self.d.multiline_textbbox((0, 0), texto, font=font)
            x -= (caja[2] - caja[0]) / 2
            y -= (caja[3] - caja[1]) / 2
        self.d.multiline_text((x, y), texto, font=font, fill=kw.get('fill'), spacing=4)


ui.ImageTk.PhotoImage = Foto


def preparar_interfaz():
    a = ui.Interfaz.__new__(ui.Interfaz)
    a.canvas = Lienzo()
    a.imagenes = {}
    a.originales = {}
    for nombre in ('arena', 'personajes'):
        a.originales[nombre] = Image.open(RAIZ / 'assets' / f'anime_{nombre}.png').convert('RGBA')
    a.audio = SimpleNamespace(musica_activa=False, silenciado=False, volumen=.35, pista=Path('ambiente.wav'),
                              estado='Audio listo', alternar_silencio=lambda: None,
                              cambiar_volumen=lambda: None, seleccionar_intro=lambda **kw: None,
                              efecto=lambda nombre: None)
    a.poses = cargar_poses(str(RAIZ / 'assets' / 'anime_poses.png'))
    a.poses_villanos = cargar_poses(str(RAIZ / 'assets' / 'villanos_poses.png'), numero_filas=3)
    a.originales['gojo_fx'] = Image.open(RAIZ / 'assets' / 'gojo_cinematica.png').convert('RGBA')
    a.animacion = None
    a.reloj = 0
    a.dominio = None
    a.dominio_activo = None
    a.combate = Combate()
    a.personaje = 0
    a.panel = 'Knapsack'
    a.destello = False
    a.pantalla = 'combate'
    return a


def guardar(a, carpeta, nombre):
    a.dibujar()
    a.canvas.imagen.save(carpeta / f'{nombre}.png')
    print('Captura guardada:', nombre)


RAIZ = Path(__file__).resolve().parents[1]


def main():
    salida = Path(sys.argv[1])
    salida.mkdir(parents=True, exist_ok=True)
    a = preparar_interfaz()

    a.pantalla = 'inicio'
    guardar(a, salida, 'captura_inicio')

    a.pantalla = 'combate'
    a.panel = 'Knapsack'
    a.combate = Combate()
    a.combate.elegidas = {'Azul', 'Rojo'}
    guardar(a, salida, 'captura_combate_knapsack')

    a.combate = Combate()
    a.comparar_heuristicas()
    if a.panel == 'Comparación':
        guardar(a, salida, 'captura_comparacion_knapsack')
    else:
        print('No se abrió la comparación de Knapsack')

    a.combate = Combate(grupal=True, encuentro='geto')
    a.combate.preparar_cerco()
    try:
        a.comparar_otro('Set Cover')
        if a.panel == 'Comparación táctica':
            guardar(a, salida, 'captura_comparacion_set_cover')
        else:
            print('No se abrió la comparación de Set Cover')
    except Exception as error:  # noqa: BLE001
        print('Set Cover no capturado:', error)

    a.combate = Combate(grupal=True, encuentro='geto')
    try:
        a.combate.dominio.grafo  # noqa: B018
        a.comparar_otro('Graph Coloring')
        if a.panel == 'Comparación táctica':
            guardar(a, salida, 'captura_comparacion_graph_coloring')
        else:
            print('No se abrió la comparación de Graph Coloring')
    except Exception as error:  # noqa: BLE001
        print('Graph Coloring no capturado:', error)


if __name__ == '__main__':
    main()
