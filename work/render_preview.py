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
        fuente=kw.get('font',('Helvetica',12,'normal'))
        family,size=fuente[:2]
        weight=fuente[2] if len(fuente)>2 else 'normal'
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
a.audio=SimpleNamespace(musica_activa=False,silenciado=False,volumen=.35,pista=Path('ambiente.wav'),estado='Audio listo',alternar_silencio=lambda:None,cambiar_volumen=lambda:None,seleccionar_intro=lambda **kw:None,efecto=lambda nombre:None)
from juego.sprites import cargar_poses
a.poses=cargar_poses('assets/anime_poses.png')
a.poses_villanos=cargar_poses('assets/villanos_poses.png',numero_filas=3)
a.originales['gojo_fx']=Image.open('assets/gojo_cinematica.png').convert('RGBA')
a.animacion=None;a.reloj=0;a.dominio=None;a.dominio_activo=None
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
      'enemigo_anterior':300,'turno_anterior':1,'cinematica':True}
for i in range(40):
    t=i*.1
    a.reloj=t
    from juego.animacion import tiempo_visual
    a.animacion=base if tiempo_visual(t,True)<duracion_turno(True) else None
    with patch('juego.interfaz.time.monotonic',return_value=t):
        a.dibujar()
    if i==14:
        a.canvas.imagen.save('docs/capturas/ataque.png')
    frames.append(a.canvas.imagen.resize((944,656)).convert('P',palette=Image.Palette.ADAPTIVE,colors=128))
frames[0].save('docs/capturas/animacion.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=False)
print('Secuencia de poses renderizada en GIF.')

from juego.efectos import perfil
for personaje in [1,2]:
    a.personaje=personaje
    a.animacion={**base,'tecnica':perfil(personaje)['etiquetas'][3].upper(),'cinematica':False}
    with patch('juego.interfaz.time.monotonic',return_value=.7):
        a.dibujar()
    a.canvas.imagen.save('docs/capturas/'+perfil(personaje)['id']+'_efecto.png')

from juego.villanos import VILLANOS
a.personaje=0
for i,rival in enumerate(VILLANOS):
    a.combate=Combate(i)
    a.combate.elegidas={'Azul','Rojo','Golpe reforzado'}
    a.combate.atacar()
    a.animacion={**base,'enemigo_anterior':rival['vida'],'tecnica':'PÚRPURA'}
    with patch('juego.interfaz.time.monotonic',return_value=3.02):
        a.dibujar()
    a.canvas.imagen.save('docs/capturas/'+rival['id']+'_contraataque.png')

a.personaje=0
for ganar in [True,False]:
    a.combate=Combate()
    while not a.combate.terminado:
        a.combate.elegidas={'Azul','Rojo','Golpe reforzado'} if ganar else {'Golpe reforzado'}
        a.combate.atacar()
    a.animacion=None
    a.pantalla='combate'
    a.mostrar_resultado()
    a.dibujar()
    a.canvas.imagen.save('docs/capturas/'+('victoria' if ganar else 'derrota')+'.png')
