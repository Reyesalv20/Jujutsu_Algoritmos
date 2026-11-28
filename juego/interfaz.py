"""Frontend con fondos y personajes ilustrados; algoritmos separados."""
from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance, ImageTk
import tkinter as tk
from tkinter import filedialog
import math
import time
from juego.audio import Audio
from juego.efectos import perfil
from juego.sprites import cargar_poses
from juego.animacion import poses_turno, duracion_turno, ATAQUE, DANIO
from juego.combate import Combate, TECNICAS

BG = '#09090f'
PANEL = '#17151e'
MUTED = '#92a1b8'
WHITE = '#edf3fc'
PURPLE = '#c49aff'
TEAL = '#69dfcb'
PERSONAJES = [('Gojo', 'Control de energía', PURPLE),
              ('Sukuna', 'Expansión de dominio', '#ff8f98'),
              ('Megumi', 'Invocaciones y conflictos', TEAL)]


class Interfaz:
    def __init__(self, ventana):
        self.ventana = ventana
        ventana.title('Jujutsu Kaisen · Domain Clash')
        ventana.geometry('1180x820')
        ventana.minsize(1100, 820)
        self.canvas = tk.Canvas(ventana, bg=BG, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        self.recursos = Path(__file__).resolve().parent.parent / 'assets'
        self.imagenes = {}
        self.originales = {}
        for nombre in ('arena', 'personajes'):
            archivo = self.recursos / f'anime_{nombre}.png'
            if not archivo.exists():
                archivo = self.recursos / f'{nombre}.png'
            if archivo.exists():
                with Image.open(archivo) as imagen:
                    self.originales[nombre] = imagen.convert('RGBA')
        atlas_poses = self.recursos / 'anime_poses.png'
        self.poses = cargar_poses(atlas_poses) if atlas_poses.exists() else None
        self.combate = Combate()
        self.pantalla = 'inicio'
        self.personaje = 0
        self.panel = 'Knapsack'
        self.acciones = []
        self.destello = False
        self.audio = Audio()
        self.audio.reproducir_musica()
        self.animacion = None
        self.reloj = 0
        self.canvas.bind('<Configure>', lambda e: self.dibujar())
        self.canvas.bind('<Button-1>', self.click)
        self.canvas.bind('<Motion>', self.hover)
        ventana.bind('<Escape>', lambda e: self.volver())
        ventana.protocol('WM_DELETE_WINDOW', self.cerrar)
        self.dibujar()
        self.ventana.after(50, self.actualizar)

    def cerrar(self):
        self.audio.cerrar()
        self.ventana.destroy()

    def actualizar(self):
        self.reloj = time.monotonic()
        self.audio.actualizar()
        if self.animacion:
            tiempo = self.reloj - self.animacion['inicio']
            if tiempo > .45 and not self.animacion['impacto']:
                self.audio.efecto(perfil(self.personaje)['id'] + '_impacto')
                self.animacion['impacto'] = True
            if self.animacion['contraataque'] and tiempo > 1.48 and not self.animacion['respuesta']:
                self.audio.efecto('impacto')
                self.animacion['respuesta'] = True
            if tiempo > duracion_turno(self.animacion['contraataque']):
                self.animacion = None
                if self.combate.terminado:
                    self.audio.efecto('victoria' if self.combate.enemigo == 0 else 'derrota')
        self.dibujar()
        self.ventana.after(50, self.actualizar)

    def musica(self):
        if self.audio.musica_activa:
            self.audio.detener_musica()
        else:
            self.audio.reproducir_musica()

    def cargar_musica(self):
        archivo = filedialog.askopenfilename(title='Elegir música local',
            filetypes=[('Audio', '*.mp3 *.ogg *.wav'), ('Todos', '*')])
        if archivo:
            self.audio.personalizada = True
            self.audio.pista = Path(archivo)
            self.audio.reproducir_musica()

    def hover(self, evento):
        encima = any(x1 <= evento.x <= x2 and y1 <= evento.y <= y2
                     for x1, y1, x2, y2, _ in self.acciones)
        self.canvas.configure(cursor='hand2' if encima else '')

    def imagen(self, nombre, x, y, ancho, alto, celda=None, oscuro=False):
        """Escala y cachea los recursos; conserva referencias para Tkinter."""
        if nombre not in self.originales:
            return False
        clave = (nombre, int(ancho), int(alto), celda, oscuro)
        if clave not in self.imagenes:
            original = self.originales[nombre]
            if celda is not None:
                paso = original.width / 4
                original = original.crop((round(celda*paso), 0,
                                          round((celda+1)*paso), original.height))
                limites = original.getbbox()
                if limites:
                    original = original.crop(limites)
                imagen = ImageOps.contain(original, (int(ancho), int(alto)), Image.Resampling.LANCZOS)
            else:
                imagen = ImageOps.fit(original, (int(ancho), int(alto)), Image.Resampling.LANCZOS)
            if oscuro:
                imagen = ImageEnhance.Brightness(imagen).enhance(0.38)
            self.imagenes[clave] = ImageTk.PhotoImage(imagen)
        recurso = self.imagenes[clave]
        if celda is not None:
            x += (ancho - recurso.width()) / 2
            y += alto - recurso.height()
        self.canvas.create_image(x, y, image=recurso, anchor='nw')
        return True

    def texto(self, x, y, texto, tam=12, color=WHITE, negrita=False, **opciones):
        return self.canvas.create_text(x, y, text=texto, anchor='nw', fill=color,
            font=('Helvetica', tam, 'bold' if negrita else 'normal'), **opciones)

    def caja(self, x, y, w, h, color=PANEL, borde=None):
        self.canvas.create_rectangle(x, y, x+w, y+h, fill=color,
                                     outline=borde or color, width=1)

    def boton(self, x, y, w, h, texto, accion, activo=False, habilitado=True):
        color = PURPLE if activo else '#26334a'
        self.caja(x, y, w, h, color if habilitado else '#1b2433')
        self.canvas.create_text(x+w/2, y+h/2, text=texto,
            fill=(BG if activo else WHITE) if habilitado else MUTED,
            font=('Helvetica', 11, 'bold'))
        if habilitado:
            self.acciones.append((x, y, x+w, y+h, accion))

    def click(self, evento):
        if self.animacion:
            return
        for x1, y1, x2, y2, accion in reversed(self.acciones):
            if x1 <= evento.x <= x2 and y1 <= evento.y <= y2:
                self.audio.efecto('seleccion')
                accion()
                self.dibujar()
                break

    def volver(self):
        self.animacion = None
        self.pantalla = 'inicio'
        self.audio.seleccionar_intro()
        self.dibujar()

    def elegir(self, indice):
        self.personaje = indice

    def comenzar(self):
        self.combate.reiniciar()
        self.pantalla = 'combate'
        self.audio.seleccionar_personaje(perfil(self.personaje)['id'])

    def cambiar_panel(self, nombre):
        self.panel = nombre

    def alternar(self, nombre):
        if self.combate.terminado:
            return
        if nombre in self.combate.elegidas:
            self.combate.elegidas.remove(nombre)
        else:
            self.combate.elegidas.add(nombre)

    def atacar(self):
        if self.animacion:
            return
        nombres = set(self.combate.elegidas)
        _, danio = self.combate.totales()
        vida_anterior = self.combate.vida
        enemigo_anterior = self.combate.enemigo
        turno_anterior = self.combate.turno
        if self.combate.atacar():
            self.audio.efecto(perfil(self.personaje)['id'] + '_carga')
            principal = next((n for n in ['Púrpura', 'Rojo', 'Azul', 'Golpe reforzado'] if n in nombres), 'Azul')
            indice_tecnica = next(i for i, tecnica in enumerate(TECNICAS) if tecnica['nombre'] == principal)
            etiqueta = perfil(self.personaje)['etiquetas'][indice_tecnica]
            self.animacion = {'inicio': time.monotonic(), 'impacto': False,
                             'tecnica': etiqueta.upper(), 'danio': danio,
                             'contraataque': self.combate.enemigo > 0, 'respuesta': False,
                             'vida_anterior': vida_anterior, 'enemigo_anterior': enemigo_anterior,
                             'turno_anterior': turno_anterior}

    def figura(self, x, y, color, enemigo=False, indice=None):
        c = self.canvas
        indice = (3 if enemigo else self.personaje) if indice is None else indice
        alto = 250 if self.pantalla == 'combate' else 280
        if getattr(self, 'poses', None):
            tiempo = time.monotonic()-self.animacion['inicio'] if self.animacion and self.pantalla == 'combate' else None
            estados = poses_turno(tiempo, self.animacion['contraataque'] if tiempo is not None else True)
            pose = estados[1 if enemigo else 0] if self.pantalla == 'combate' else 0
            if tiempo is not None:
                if pose == ATAQUE:
                    x += -22 if enemigo else 22
                elif pose == DANIO:
                    x += 10 if enemigo else -10
            else:
                y += math.sin(getattr(self, 'reloj', 0)*2.3+indice)*2
            nombre = f'pose_{indice}_{pose}'
            self.originales[nombre] = self.poses[indice][pose]
            if self.imagen(nombre, x-115, y-alto+90, 230, alto):
                return
        if self.imagen('personajes', x-100, y-alto+90, 200, alto, celda=indice):
            return
        # Respaldo vectorial si faltan los recursos de imagen.
        c.create_oval(x-65, y+90, x+65, y+115, fill='#090d16', outline='')
        c.create_oval(x-72, y-95, x+72, y+105, outline=color, width=2)
        c.create_polygon(x-32, y-5, x+30, y-5, x+43, y+61,
                         x+18, y+68, x+9, y+105, x-7, y+105,
                         x-17, y+67, x-44, y+62, fill='#29324a', outline=color)
        c.create_oval(x-24, y-58, x+24, y-8, fill='#b7c2d9', outline=color, width=2)
        if enemigo:
            c.create_polygon(x-24, y-40, x-42, y-86, x-6, y-56, fill=color)
            c.create_polygon(x+24, y-40, x+42, y-86, x+6, y-56, fill=color)
        else:
            c.create_polygon(x-26, y-45, x-20, y-76, x-7, y-62,
                             x+6, y-81, x+13, y-61, x+29, y-64,
                             x+23, y-42, fill='#eef2ff')
        c.create_rectangle(x-21, y-40, x+21, y-28, fill=color, outline='')

    def dibujar(self):
        c = self.canvas
        c.delete('all')
        if len(self.imagenes) > 60:
            self.imagenes.clear()
        self.acciones = []
        w = max(c.winfo_width(), 1100)
        self.texto(28, 20, 'JUJUTSU KAISEN', 19, WHITE, True)
        self.texto(29, 47, 'D O M A I N   C L A S H', 10, '#ed566b', True)
        self.boton(w-542, 23, 140, 32,
                   'Música: ON' if self.audio.musica_activa else 'Música: OFF', self.musica)
        self.boton(w-394, 23, 110, 32,
                   'Sin sonido' if self.audio.silenciado else 'Sonido: ON', self.audio.alternar_silencio)
        self.boton(w-276, 23, 110, 32, f'Volumen {int(self.audio.volumen*100)}%', self.audio.cambiar_volumen)
        self.boton(w-158, 23, 130, 32, 'Cargar canción', self.cargar_musica)
        c.create_line(28, 75, w-28, 75, fill='#602334')
        if self.pantalla == 'inicio':
            self.inicio(w)
        else:
            self.batalla(w)

    def inicio(self, w):
        self.imagen('arena', 28, 90, w-56, 220, oscuro=True)
        self.texto(52, 111, 'INCIDENTE EN SHIBUYA', 11, '#ff7180', True)
        self.texto(52, 143, 'EXPANDE\nTU DOMINIO.', 36, WHITE, True)
        self.texto(54, 256, 'Elige a tu hechicero. Domina la energía. Cambia el destino.', 13, WHITE)
        ancho = (w-88)/3
        for i, (nombre, rol, color) in enumerate(PERSONAJES):
            x = 28+i*(ancho+16)
            self.caja(x, 330, ancho, 337, borde=color if i == self.personaje else '#3a2937')
            self.imagen('arena', x+1, 331, ancho-2, 270, oscuro=True)
            self.texto(x+16, 344, f'0{i+1} / HECHICERO', 10, color, True)
            self.figura(x+ancho/2, 510, color, indice=i)
            self.caja(x+1, 604, ancho-2, 62, '#19151f')
            self.texto(x+18, 611, nombre.upper(), 19, WHITE, True)
            self.texto(x+18, 641, rol, 10, MUTED)
            self.acciones.append((x, 330, x+ancho, 667, lambda i=i: self.elegir(i)))
        self.boton(28, 689, 260, 48, 'COMENZAR EXORCISMO  →', self.comenzar, True)
        self.boton(306, 689, 190, 48, 'Cambiar intro', lambda: self.audio.seleccionar_intro(alternar=True))
        self.texto(28, 754, 'Demo académica · Efectos por personaje; costes y daño compartidos provisionalmente.', 10, MUTED)
        self.texto(28, 780, self.etiqueta_audio(), 10, '#e8b5c2', width=int(w-56))

    def etiqueta_audio(self):
        if self.audio.estado.startswith(('No ', 'Audio no', 'Instala')):
            return self.audio.estado
        if self.audio.pista.name == 'ambiente.wav' or self.audio.pista.parent.name == 'originales':
            return 'Audio: instrumental original provisional. Usa «Cargar canción» para reproducir tu archivo local.'
        return 'Música local: ' + self.audio.pista.name

    def barra(self, x, y, w, valor, maximo, color):
        self.caja(x, y, w, 9, '#342739')
        if valor:
            self.caja(x, y, w*valor/maximo, 9, color)

    def batalla(self, w):
        g = self.combate
        nombre, _, color = PERSONAJES[self.personaje]
        vida, enemigo, turno = g.vida, g.enemigo, g.turno
        mensaje = g.mensaje
        if self.animacion:
            t = time.monotonic()-self.animacion['inicio']
            vida = self.animacion['vida_anterior'] if t < 1.48 else g.vida
            enemigo = self.animacion['enemigo_anterior'] if t < .45 else g.enemigo
            turno = self.animacion['turno_anterior']
            mensaje = 'La maldición contraataca…' if t >= 1.1 and self.animacion['contraataque'] else 'Liberando técnica…'
        self.imagen('arena', 28, 92, w-56, 380)
        self.caja(28, 92, w-56, 70, '#15101c')
        self.texto(46, 103, nombre.upper(), 16, color, True)
        self.texto(w-278, 103, 'MALDICIÓN · GRADO 1', 14, '#ff7482', True)
        self.barra(46, 139, 245, vida, 100, color)
        self.barra(w-291, 139, 245, enemigo, 300, '#f3536d')
        self.texto(305, 137, f'{vida}/100', 10)
        self.texto(w-352, 137, f'{enemigo}/300', 10)
        self.texto(w/2-50, 108, f'TURNO {turno:02d}', 13, WHITE, True)
        self.figura(w*.27, 350, color)
        self.figura(w*.73, 350, '#ed506f', True)
        # Partículas y auras animadas, sin modificar las decisiones del algoritmo.
        for px, tono in [(w*.27, color), (w*.73, '#ed506f')]:
            pulso=5*math.sin(getattr(self, 'reloj', 0)*3)
            self.canvas.create_oval(px-65-pulso, 417, px+65+pulso, 445, outline=tono, width=2)
            for i in range(9):
                fase=(getattr(self, 'reloj', 0)*30+i*25)%200
                dx=math.sin(i*2.4+fase/40)*65
                self.canvas.create_oval(px+dx, 430-fase, px+dx+3, 433-fase, fill=tono, outline='')
        if self.animacion:
            self.efecto_ataque(w)
        self.caja(28, 472, w-56, 35, '#1d1320')
        self.texto(43, 481, mensaje, 10, WHITE, width=int(w-90))
        for i, panel in enumerate(['Knapsack', 'Set Cover', 'Graph Coloring']):
            self.boton(28+i*180, 521, 171, 34, panel,
                       lambda p=panel: self.cambiar_panel(p), self.panel == panel)
        self.boton(w-300, 521, 130, 34, 'Otro personaje', self.volver)
        self.boton(w-160, 521, 132, 34, 'Reiniciar', g.reiniciar)
        if self.panel == 'Knapsack':
            self.panel_tecnicas(w)
        else:
            self.caja(28, 572, w-56, 171)
            titulo = 'COBERTURA DEL DOMINIO' if self.panel == 'Set Cover' else 'CONFLICTOS DE ENERGÍA'
            self.texto(48, 588, titulo, 17, WHITE, True)
            self.zonas(90, 662, w-220, self.panel == 'Graph Coloring')
            self.texto(48, 714, 'Escenario ilustrativo. Pendiente de conectar el algoritmo del equipo.', 11, MUTED)
        self.texto(28, 773, self.etiqueta_audio(), 10, '#e8b5c2', width=int(w-56))

    def panel_tecnicas(self, w):
        g=self.combate
        ancho=(w-350)/4
        for i, tecnica in enumerate(TECNICAS):
            x=28+i*(ancho+8)
            elegido=tecnica['nombre'] in g.elegidas
            tono=['#86b9ff','#ff6578','#e5b87c','#c196ff'][i]
            self.caja(x, 573, ancho, 121, '#291e36' if elegido else '#191620', tono if elegido else '#3c2b40')
            self.caja(x, 573, ancho, 4, tono)
            self.texto(x+12, 593, ('● ' if elegido else '○ ')+perfil(self.personaje)['etiquetas'][i], 12, WHITE, True)
            self.texto(x+12, 629, f"{tecnica['energia']} ENERGÍA", 10, tono, True)
            self.texto(x+12, 657, f"{tecnica['danio']} de daño", 12, MUTED)
            if not g.terminado and not self.animacion:
                self.acciones.append((x,573,x+ancho,694,lambda n=tecnica['nombre']: self.alternar(n)))
        x=w-278
        energia,danio=g.totales()
        self.texto(x, 577, f'ENERGÍA {energia}/100 · DAÑO {danio}', 11,
                   '#ff6578' if energia>100 else TEAL, True)
        listo=not g.terminado and not self.animacion
        self.boton(x, 607, 250, 36, 'Sugerir con Knapsack', g.sugerir, habilitado=listo)
        self.boton(x, 655, 250, 45, 'LIBERAR TÉCNICA  →', self.atacar, True,
                   listo and bool(g.elegidas) and energia<=100)
        self.texto(28, 717, 'Cada técnica se usa como máximo una vez por turno · Sugerencia aleatoria: no garantiza el óptimo.', 11, MUTED)

    def efecto_ataque(self, w):
        t = max(0, time.monotonic()-self.animacion['inicio'])
        c=self.canvas
        x1=w*.27; x2=w*.73
        contra = self.animacion['contraataque'] and t >= 1.12
        if t >= .9 and not contra:
            return
        if contra:
            t -= 1.12
            x1, x2 = x2, x1
        colores = {'PÚRPURA': ('#40205d', '#8143cd', '#ead1ff'),
                   'AZUL': ('#17364e', '#318ceb', '#d0faff'),
                   'ROJO': ('#591a31', '#eb3157', '#ffe4dc'),
                   'GOLPE REFORZADO': ('#514025', '#e5af4d', '#fff6dc')}
        oscuro, medio, claro = ('#591a31', '#eb3157', '#ffe4dc') if contra else colores.get(self.animacion['tecnica'], colores['PÚRPURA'])
        if not contra and self.personaje == 0:
            self.efecto_gojo(w, t)
            return
        if not contra and self.personaje in (1, 2):
            self.efecto_tematico(w, t, self.personaje)
            return
        if t<.34:
            radio=15+t*160
            c.create_oval(x1-radio,310-radio,x1+radio,310+radio,outline=medio,width=5)
            c.create_oval(x1-radio*.6,310-radio*.6,x1+radio*.6,310+radio*.6,outline=claro,width=3)
        else:
            destino=x1+(x2-x1)*min(1,(t-.34)/.2)
            for grosor,tono in [(37,oscuro),(23,medio),(9,claro)]:
                c.create_line(x1,310,destino,310,fill=tono,width=grosor)
            radio=28+22*math.sin(t*25)
            c.create_oval(destino-radio,310-radio,destino+radio,310+radio,outline='#f7dfff',width=4)
            if t>.5:
                for i in range(16):
                    angulo=i*math.pi/8
                    radio=(t-.5)*160
                    px=x2+math.cos(angulo)*radio
                    py=310+math.sin(angulo)*radio
                    c.create_line(px,py,px+math.cos(angulo)*14,py+math.sin(angulo)*14,fill=claro,width=2)
                self.texto(x2-25, 220-(t-.5)*60, f"−{25 if contra else self.animacion['danio']}", 30, '#fff1fa', True)
        self.caja(w/2-180, 174, 360, 32, '#27132f')
        self.texto(w/2-165, 180, 'CONTRAATAQUE' if contra else self.animacion['tecnica'], 16, '#ecceff', True)
        if .34<t<.64:
            c.move('all', math.sin(t*110)*5, math.cos(t*90)*3)

    def efecto_gojo(self, w, t):
        """Orbes, convergencia y distorsión; separado del rayo de la maldición."""
        c = self.canvas
        tecnica = self.animacion['tecnica']
        origen, destino, y = w*.27+48, w*.73, 305
        tonos = {'AZUL': ('#173657', '#408fff', '#d1faff'),
                 'ROJO': ('#58192c', '#ff456a', '#ffe5eb'),
                 'PÚRPURA': ('#392057', '#b263ff', '#fff0ff'),
                 'GOLPE REFORZADO': ('#273e55', '#8bc6ed', '#f2fdff')}
        oscuro, tono, claro = tonos.get(tecnica, tonos['PÚRPURA'])

        def orbe(x, cy, radio, color, centro):
            for aumento, grosor in [(14, 1), (8, 2), (3, 3)]:
                r=radio+aumento
                c.create_oval(x-r,cy-r,x+r,cy+r,outline=color,width=grosor)
            c.create_oval(x-radio,cy-radio,x+radio,cy+radio,fill=oscuro,outline=color,width=3)
            r=radio*.6
            c.create_oval(x-r,cy-r,x+r,cy+r,fill=color,outline=centro,width=2)
            r=radio*.22
            c.create_oval(x-r,cy-r,x+r,cy+r,fill=centro,outline='')

        if t < .32:
            progreso=t/.32
            if tecnica == 'PÚRPURA':
                # Azul y rojo convergen antes de liberar el orbe violeta.
                separacion=48*(1-progreso)
                orbe(origen-separacion,y-14*(1-progreso),12,'#438fff','#ccefff')
                orbe(origen+separacion,y+14*(1-progreso),12,'#ff416a','#ffe8e9')
            else:
                orbe(origen,y,10+12*progreso,tono,claro)
        elif t < .45:
            progreso=(t-.32)/.13
            x=origen+(destino-origen)*progreso
            # Una estela de motas, sin el haz horizontal del enemigo.
            for i in range(8):
                px=x-i*13
                r=max(1,7-i*.8)
                c.create_oval(px-r,y-r,px+r,y+r,fill=tono,outline='')
            orbe(x,y,22 if tecnica=='PÚRPURA' else 17,tono,claro)
            c.create_oval(x-48,y-23,x+48,y+23,outline=claro,width=2)
        else:
            progreso=min(1,(t-.45)/.45)
            if tecnica == 'AZUL':
                # Las motas se atraen hacia un núcleo azul, como un remolino.
                orbe(destino,y,22-10*progreso,tono,claro)
                for i in range(18):
                    angulo=i*math.tau/18+t*14
                    radio=100*(1-progreso)+15
                    px=destino+math.cos(angulo)*radio
                    py=y+math.sin(angulo)*radio*.72
                    c.create_line(px,py,destino+math.cos(angulo+.25)*radio*.65,
                                  y+math.sin(angulo+.25)*radio*.5,fill=tono,width=3)
            elif tecnica == 'ROJO':
                # Ondas que se expanden desde el impacto, en sentido de repulsión.
                for i in range(3):
                    radio=15+((progreso+i/3)%1)*105
                    c.create_oval(destino-radio,y-radio*.75,destino+radio,y+radio*.75,
                                  outline=tono if i%2 else claro,width=3)
            elif tecnica == 'PÚRPURA':
                orbe(destino,y,34-12*progreso,tono,claro)
                for i in range(3):
                    radio=36+progreso*75+i*9
                    c.create_oval(destino-radio,y-radio*.72,destino+radio,y+radio*.72,
                                  outline=tono if i%2 else claro,width=2)
            else:
                radio=16+progreso*70
                c.create_oval(destino-radio,y-radio,destino+radio,y+radio,outline=claro,width=4)
            for i in range(14):
                angulo=i*math.tau/14+t*2
                radio=28+progreso*95
                px=destino+math.cos(angulo)*radio
                py=y+math.sin(angulo)*radio*.8
                c.create_line(px,py,px+math.cos(angulo)*12,py+math.sin(angulo)*12,fill=tono,width=2)
            self.texto(destino-25,210-progreso*35,f"−{self.animacion['danio']}",30,claro,True)
        self.caja(w/2-180,174,360,32,'#21162f')
        self.texto(w/2-165,180,'GOJO / '+tecnica,16,claro,True)
        if .45<t<.65:
            c.move('all',math.sin(t*110)*5,math.cos(t*90)*3)

    def efecto_tematico(self, w, t, personaje):
        c = self.canvas
        x1, x2 = w*.27, w*.73
        if personaje == 1:
            # Cortes diagonales que aparecen sucesivamente alrededor del rival.
            if t < .34:
                for i in range(3):
                    x=x1-35+i*28
                    c.create_line(x-18,350,x+18,270,fill='#f34c68',width=3)
            else:
                for i in range(min(5, 1+int((t-.34)*18))):
                    cx=x2+(i-2)*22
                    cy=300+(i%2)*30
                    inclinacion=1 if i%2 else -1
                    c.create_line(cx-75,cy-90*inclinacion,cx+75,cy+90*inclinacion,fill='#6f122d',width=11)
                    c.create_line(cx-75,cy-90*inclinacion,cx+75,cy+90*inclinacion,fill='#ff5772',width=5)
                    c.create_line(cx-75,cy-90*inclinacion,cx+75,cy+90*inclinacion,fill='#fff1f0',width=1)
            titulo = self.animacion['tecnica']
        else:
            # Sombra que recorre el suelo y se eleva en forma de garras.
            avance=min(1,t/.5)
            for i in range(9):
                centro=x1+(x2-x1)*avance*i/8
                c.create_oval(centro-36,415-i%2*8,centro+36,442,fill='#080c1a',outline='#416b72',width=2)
            if t>.34:
                for i in range(5):
                    cx=x2-70+i*35
                    alto=80+35*math.sin(i+t*12)
                    c.create_polygon(cx-16,425,cx-7,425-alto,cx+10,393,cx+20,425,
                                     fill='#11192c',outline='#71cdbd',width=2)
            titulo = self.animacion['tecnica']
        self.caja(w/2-180,174,360,32,'#27132f')
        self.texto(w/2-165,180,titulo,16,'#ecceff',True)
        if t>.5:
            self.texto(x2-25,220-(t-.5)*60,f"−{self.animacion['danio']}",30,'#fff1fa',True)
        if .34<t<.64:
            c.move('all',math.sin(t*110)*5,math.cos(t*90)*3)

    def zonas(self, x, y, ancho, grafo):
        posiciones = [(x+i*(ancho/5), y+(12 if i%2 else 0)) for i in range(5)]
        if grafo:
            for i in range(4):
                self.canvas.create_line(*posiciones[i], *posiciones[i+1], fill='#63758d', width=2)
        for i, (px, py) in enumerate(posiciones):
            self.canvas.create_oval(px-16,py-16,px+16,py+16,fill='#25364b',outline=TEAL)
            self.canvas.create_text(px,py,text=chr(65+i),fill=WHITE,font=('Helvetica',11,'bold'))
