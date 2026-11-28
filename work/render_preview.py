"""Render estático de las órdenes Canvas para revisar composición sin iniciar Tk."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageDraw, ImageFont
import juego.interfaz as ui
from juego.combate import Combate

class Foto:
    def __init__(self, imagen): self.imagen = imagen
    def width(self): return self.imagen.width
    def height(self): return self.imagen.height

class Canvas:
    def __init__(self): self.delete('all')
    def move(self, *args): pass  # La captura estática omite la sacudida.
    def winfo_width(self): return 1180
    def delete(self, _):
        self.imagen = Image.new('RGB', (1180, 820), ui.BG)
        self.d = ImageDraw.Draw(self.imagen)
    def create_rectangle(self, *args, **kw):
        self.d.rectangle(args, fill=kw.get('fill'), outline=kw.get('outline') or None, width=kw.get('width',1))
    def create_line(self, *args, **kw):
        puntos = list(zip(args[::2], args[1::2]))
        self.d.line(puntos, fill=kw.get('fill'), width=kw.get('width',1))
    def create_oval(self,*args,**kw):
        self.d.ellipse(args,fill=kw.get('fill'),outline=kw.get('outline') or None,width=kw.get('width',1))
    def create_polygon(self,*args,**kw): self.d.polygon(args,fill=kw.get('fill'))
    def create_image(self,x,y,**kw):
        image=kw['image'].imagen
        self.imagen.paste(image,(round(x),round(y)),image)
    def create_text(self,x,y,**kw):
        family,size,weight=kw.get('font',('Helvetica',12,'normal'))
        font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if weight=='bold' else '')+'.ttf',size)
        text=kw['text']
        if 'width' in kw:
            lines=[]
            for line in text.split('\n'):
                current=''
                for word in line.split():
                    candidate=(current+' '+word).strip()
                    if font.getlength(candidate)>kw['width'] and current:
                        lines.append(current);current=word
                    else: current=candidate
                lines.append(current)
            text='\n'.join(lines)
        if kw.get('anchor') != 'nw':
            box=self.d.multiline_textbbox((0,0),text,font=font)
            x-=(box[2]-box[0])/2;y-=(box[3]-box[1])/2
        self.d.multiline_text((x,y),text,font=font,fill=kw.get('fill'),spacing=4)

ui.ImageTk.PhotoImage=Foto
a=ui.Interfaz.__new__(ui.Interfaz)
a.canvas=Canvas();a.imagenes={};a.originales={}
for n in ('arena','personajes'):
    a.originales[n]=Image.open(Path('assets')/('anime_'+n+'.png')).convert('RGBA')
from types import SimpleNamespace
a.audio=SimpleNamespace(musica_activa=False,silenciado=False,volumen=.35,pista=Path('ambiente.wav'),estado='Audio listo',alternar_silencio=lambda:None,cambiar_volumen=lambda:None,seleccionar_intro=lambda **kw:None)
from juego.sprites import cargar_poses
a.poses=cargar_poses('assets/anime_poses.png')
a.animacion=None;a.reloj=0
a.combate=Combate();a.personaje=0;a.panel='Knapsack';a.destello=False
for pantalla in ('inicio','combate'):
    a.pantalla=pantalla;a.dibujar()
    a.canvas.imagen.save(f'docs/capturas/{pantalla}.png')
print('Previsualizaciones estáticas guardadas; no sustituyen prueba de Tk.')

from unittest.mock import patch
from juego.animacion import duracion_turno
frames=[]
a.pantalla='combate'
a.combate.elegidas={'Púrpura','Golpe reforzado'}
a.combate.atacar()
base={'inicio':0,'impacto':True,'tecnica':'PÚRPURA','danio':155,
      'contraataque':True,'respuesta':False,'vida_anterior':100,
      'enemigo_anterior':300,'turno_anterior':1}
for i in range(27):
    t=i*.1
    a.reloj=t
    a.animacion=base if t<duracion_turno(True) else None
    with patch('juego.interfaz.time.monotonic',return_value=t):
        a.dibujar()
    if i==7:
        a.canvas.imagen.save('docs/capturas/ataque.png')
    frames.append(a.canvas.imagen.resize((944,656)).convert('P',palette=Image.Palette.ADAPTIVE,colors=128))
frames[0].save('docs/capturas/animacion.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=False)
print('Secuencia de poses renderizada en GIF.')

from juego.efectos import perfil
for personaje in [1,2]:
    a.personaje=personaje
    a.animacion={**base,'tecnica':perfil(personaje)['etiquetas'][3].upper()}
    with patch('juego.interfaz.time.monotonic',return_value=.7):
        a.dibujar()
    a.canvas.imagen.save('docs/capturas/'+perfil(personaje)['id']+'_efecto.png')
