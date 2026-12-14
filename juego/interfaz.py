"""Frontend con fondos y personajes ilustrados; algoritmos separados."""
from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance, ImageTk
import tkinter as tk
from tkinter import filedialog
import math
import time
from juego.audio import Audio
from juego.efectos import perfil
from juego.villanos import VILLANOS
from juego.sprites import cargar_poses, cargar_invocaciones
from juego.animacion import poses_turno, duracion_turno, tiempo_visual, tiempo_invocacion, ATAQUE, DANIO
from juego.combate import Combate
from juego.ritual_mahoraga import RitualMahoraga, PATRONES as PATRONES_MAHORAGA
from juego.progreso import mahoraga_desbloqueado, guardar_mahoraga
from juego.vista_mahoraga import cargar_mahoraga, dibujar_jefe, dibujar_respuesta, dibujar_escena, actor as actor_mahoraga, DURACION_RITUAL
from juego.medicion import formatear_tiempo
from juego.vista_cobertura import dibujar_panel as dibujar_panel_cobertura, dibujar_cerco
from juego.combate_grupal import FORMACIONES
from juego.encuentro_geto import posiciones_geto
from juego.composicion_batalla import centro_jugador
from juego.escena_geto import dibujar_geto, entrada
from juego.escenario_batalla import dibujar_escenario
from juego.energia_visual import dibujar_energia
from juego.invocaciones_megumi import cargar_shikigami, cargar_poses_perros, dibujar_invocaciones, impacto_combo
from juego.coloreado import ColoreadoVisual
from juego.dominios import DOMINIOS, DURACION_DOMINIO, dibujar_dominio
from juego.suelo_dominio import dibujar_zonas
from juego.dominio_combate import REFUERZO_PORCENTAJE
from juego.vista_tactica import AnalisisDominio, dibujar_analisis

BG = '#09090f'
PANEL = '#17151e'
MUTED = '#92a1b8'
WHITE = '#edf3fc'
PURPLE = '#c49aff'
TEAL = '#69dfcb'
PERSONAJES = [('Gojo', 'Control de energía', PURPLE),
              ('Sukuna', 'Expansión de dominio', '#ff8f98'),
              ('Megumi', 'Invocaciones y conflictos', TEAL)]
COLORES_ZONA = ['#86b9ff', '#ff6578', '#e5b87c', '#c196ff', '#69dfcb']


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
        panoramica=self.recursos / 'arena_panoramica.png'
        if panoramica.exists():
            with Image.open(panoramica) as imagen:
                self.originales['arena_panoramica']=imagen.convert('RGBA')
        atlas_poses = self.recursos / 'anime_poses.png'
        self.poses = cargar_poses(atlas_poses) if atlas_poses.exists() else None
        atlas_villanos = self.recursos / 'villanos_poses.png'
        self.poses_villanos = cargar_poses(atlas_villanos, numero_filas=3) if atlas_villanos.exists() else None
        archivo_fx = self.recursos / 'gojo_cinematica.png'
        if archivo_fx.exists():
            with Image.open(archivo_fx) as imagen:
                self.originales['gojo_fx'] = imagen.convert('RGBA')
        for dominio in DOMINIOS:
            ruta = self.recursos / 'dominios' / (dominio['id']+'.png')
            if ruta.exists():
                with Image.open(ruta) as imagen:
                    self.originales['dominio_'+dominio['id']] = imagen.convert('RGBA')
        atlas_geto = self.recursos / 'geto' / 'invocaciones.png'
        if atlas_geto.exists():
            for i, figura in enumerate(cargar_invocaciones(atlas_geto)):
                self.originales['geto_sprite_'+str(i)] = figura
        archivo_shikigami=self.recursos / 'megumi' / 'shikigami.png'
        self.shikigami=cargar_shikigami(archivo_shikigami) if archivo_shikigami.exists() else None
        archivo_perros=self.recursos / 'megumi' / 'perros_ataque.png'
        self.poses_perros=cargar_poses_perros(archivo_perros) if archivo_perros.exists() else None
        archivo_mahoraga=self.recursos / 'mahoraga' / 'poses.png'
        self.poses_mahoraga=cargar_mahoraga(archivo_mahoraga) if archivo_mahoraga.exists() else None
        self.mahoraga_desbloqueado=mahoraga_desbloqueado()
        self.ritual_entrada=None
        self.combate = Combate(grupal=True,encuentro='geto')
        self.grafo_ui = ColoreadoVisual()
        self.pantalla = 'inicio'
        self.personaje = 0
        self.panel = 'Knapsack'
        self.acciones = []
        self.destello = False
        self.audio = Audio()
        self.audio.reproducir_musica()
        self.animacion = None
        self.dominio = None
        self.dominio_activo = None
        self.analisis = None
        self.reloj = 0
        self.canvas.bind('<Configure>', lambda e: self.dibujar())
        self.canvas.bind('<Button-1>', self.click)
        self.canvas.bind('<Motion>', self.hover)
        ventana.bind('<Escape>', lambda e: self.escape())
        ventana.protocol('WM_DELETE_WINDOW', self.cerrar)
        self.dibujar()
        self.ventana.after(33, self.actualizar)

    def cerrar(self):
        self.audio.cerrar()
        self.ventana.destroy()

    def actualizar(self):
        if getattr(self, 'analisis', None) is not None:
            self.audio.actualizar()
            self.dibujar()
            self.ventana.after(33, self.actualizar)
            return
        self.reloj = time.monotonic()
        self.audio.actualizar()
        if self.pantalla in ('ritual','mahoraga_demo'):
            edad=self.reloj-self.ritual_entrada
            for instante,sonido in ((1.1,'mahoraga_rueda'),(3.6,'mahoraga_impacto')):
                if edad>=instante and sonido not in self.ritual_sonidos:
                    self.audio.efecto(sonido);self.ritual_sonidos.add(sonido)
            if self.pantalla=='mahoraga_demo' and edad>6:
                ciclo=int((edad-6)/3.2);fase=(edad-6)%3.2
                if fase>.95 and ciclo!=getattr(self,'demo_ultimo_golpe',-1):
                    self.audio.efecto('mahoraga_impacto');self.demo_ultimo_golpe=ciclo
            if self.pantalla=='ritual' and edad>=DURACION_RITUAL:self.finalizar_ritual()
            self.dibujar();self.ventana.after(33,self.actualizar)
            return
        if self.dominio is not None and self.reloj-self.dominio >= DURACION_DOMINIO:
            self.finalizar_dominio()
        if self.animacion:
            tiempo = self.reloj_turno()
            umbral=impacto_combo(self.animacion) if self.animacion.get('invocaciones') else .45
            if tiempo > umbral and not self.animacion['impacto']:
                self.audio.efecto(perfil(self.personaje)['id'] + '_impacto')
                self.animacion['impacto'] = True
            if self.combate.encuentro=='mahoraga' and tiempo>umbral+.02 and self.combate.giros_rueda>self.animacion.get('rueda_anterior',0) and not self.animacion.get('rueda_sonido'):
                self.audio.efecto('mahoraga_rueda');self.animacion['rueda_sonido']=True
            if self.animacion['contraataque'] and tiempo > 1.10 and not self.animacion.get('carga_enemiga'):
                self.audio.efecto(self.combate.villano.get('audio',self.combate.villano['id']) + '_carga')
                self.animacion['carga_enemiga'] = True
            if self.animacion['contraataque'] and tiempo > 1.48 and not self.animacion['respuesta']:
                self.audio.efecto(self.combate.villano.get('audio',self.combate.villano['id']) + '_impacto')
                self.animacion['respuesta'] = True
            if tiempo > duracion_turno(self.animacion['contraataque']):
                self.animacion = None
        if self.pantalla == 'combate' and self.combate.terminado and not self.animacion:
            self.mostrar_resultado()
        self.dibujar()
        self.ventana.after(33, self.actualizar)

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
        if getattr(self, 'analisis', None) is not None:
            self.analisis.zona = next((n for x1,y1,x2,y2,n in getattr(self,'tactica_hits',[])
                                       if x1<=evento.x<=x2 and y1<=evento.y<=y2),None)
        encima = any(x1 <= evento.x <= x2 and y1 <= evento.y <= y2
                     for x1, y1, x2, y2, _ in self.acciones)
        self.canvas.configure(cursor='hand2' if encima else '')

    def imagen(self, nombre, x, y, ancho, alto, celda=None, oscuro=False, anclar_suelo=False):
        """Escala y cachea los recursos; conserva referencias para Tkinter."""
        if nombre not in self.originales:
            return False
        clave = (nombre, int(ancho), int(alto), celda, oscuro, anclar_suelo)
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
                imagen = ImageOps.fit(original,(int(ancho),int(alto)),Image.Resampling.LANCZOS,centering=(.5,1 if anclar_suelo else .5))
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
        relleno=color if habilitado else '#171e2a'
        radio=min(9,h/3)
        puntos=(x+radio,y,x+w-radio,y,x+w,y,x+w,y+radio,x+w,y+h-radio,
                x+w,y+h,x+w-radio,y+h,x+radio,y+h,x,y+h,x,y+h-radio,x,y+radio,x,y)
        self.canvas.create_polygon(*puntos,smooth=True,splinesteps=16,fill=relleno,
                                   outline='#73608e' if activo and habilitado else '#344259',width=1)
        self.canvas.create_text(x+w/2, y+h/2, text=texto,
            fill=(BG if activo else WHITE) if habilitado else MUTED,
            font=('Helvetica', 11, 'bold'))
        if habilitado:
            self.acciones.append((x, y, x+w, y+h, accion))

    def click(self, evento):
        if self.animacion and getattr(self, 'analisis', None) is None:
            # Durante el ataque solo se permite abrir su explicación táctica.
            for x1,y1,x2,y2,accion in self.acciones:
                if accion == self.abrir_analisis and x1<=evento.x<=x2 and y1<=evento.y<=y2:
                    accion(); self.dibujar(); break
            return
        for x1, y1, x2, y2, accion in reversed(self.acciones):
            if x1 <= evento.x <= x2 and y1 <= evento.y <= y2:
                panel_anterior = self.panel
                accion()
                self.audio.efecto('pestana' if self.panel != panel_anterior else 'seleccion')
                self.dibujar()
                break

    def volver(self):
        if self.pantalla in ('ritual','mahoraga_demo') or self.combate.encuentro=='mahoraga':
            self.audio.detener_efectos()
        if self.combate.encuentro=='mahoraga':
            self.combate=Combate(personaje=self.personaje,grupal=True,encuentro='geto')
            self.ritual_entrada=None
        self.analisis = None
        if self.dominio is not None:
            self.audio.detener_efectos()
        self.dominio = None
        self.animacion = None
        self.pantalla = 'inicio'
        self.audio.seleccionar_intro()
        self.dibujar()

    def elegir(self, indice):
        self.personaje = indice

    def comenzar(self):
        if self.combate.encuentro=='mahoraga':
            self.ritual_origen=self.combate
            self.combate=RitualMahoraga()
            self.ritual_entrada=time.monotonic();self.ritual_sonidos=set()
            self.pantalla='ritual';self.animacion=None;self.analisis=None;self.dominio=None;self.dominio_activo=None
            self.panel='Knapsack';self.audio.efecto('mahoraga_ritual')
            return
        self.analisis = None
        self.dominio = None
        self.dominio_activo = None
        self.panel = 'Knapsack'
        self.combate.personaje = self.personaje
        self.combate.reiniciar()
        self.entrada_oleada=time.monotonic()
        self.pantalla = 'combate'
        self.audio.seleccionar_personaje(perfil(self.personaje)['id'])

    def mostrar_resultado(self):
        if self.combate.terminado and not self.animacion and self.pantalla == 'combate':
            self.pantalla = 'resultado'
            if self.combate.encuentro=='mahoraga' and self.combate.enemigo==0 and self.combate.vida>0:
                self.mahoraga_desbloqueado=True
                guardar_mahoraga()
            self.audio.efecto('victoria' if self.combate.enemigo == 0 else 'derrota')

    def iniciar_ritual(self):
        g=self.combate
        if not (g.encuentro=='geto' and g.personaje==2 and self.personaje==2 and g.terminado and g.enemigo==0 and g.vida>0):return
        self.ritual_origen=g
        self.combate=RitualMahoraga()
        self.ritual_entrada=time.monotonic();self.ritual_sonidos=set()
        self.animacion=None;self.analisis=None;self.dominio=None;self.dominio_activo=None
        self.panel='Knapsack';self.pantalla='ritual'
        self.audio.efecto('mahoraga_ritual')

    def finalizar_ritual(self):
        if self.pantalla!='ritual':return
        self.audio.detener_efectos()
        self.pantalla='combate';self.panel='Knapsack'

    def cancelar_ritual(self):
        self.audio.detener_efectos()
        origen=getattr(self,'ritual_origen',None)
        if origen is not None:
            self.combate=origen;self.pantalla='resultado';self.ritual_entrada=None
        else:self.volver()

    def demostrar_mahoraga(self):
        if not getattr(self,'mahoraga_desbloqueado',False):return
        self.personaje=2;self.animacion=None;self.analisis=None;self.dominio=None;self.dominio_activo=None
        self.ritual_entrada=time.monotonic();self.ritual_sonidos=set();self.demo_ultimo_golpe=-1;self.pantalla='mahoraga_demo'
        self.audio.efecto('mahoraga_ritual')

    def cambiar_panel(self, nombre):
        self.panel = nombre
        if nombre=='Set Cover' and self.combate.grupal:
            self.combate.preparar_cerco()
            self.cobertura_cambio=time.monotonic()
        if nombre == 'Graph Coloring':
            self.panel = 'Knapsack'
            self.desplegar_dominio()

    def desplegar_dominio(self):
        if self.animacion or self.combate.terminado or self.combate.dominio.activo or self.dominio is not None:
            return
        self.combate.dominio.organizar()
        self.dominio = time.monotonic()
        self.audio.efecto(DOMINIOS[self.personaje]['id']+'_dominio')

    def finalizar_dominio(self):
        if self.dominio is not None:
            self.audio.detener_efectos()
            self.combate.dominio.activar()
            self.dominio_activo = self.personaje
            self.dominio = None
            self.panel = 'Knapsack'

    def alternar(self, nombre):
        self.combate.alternar_tecnica(nombre)

    def atacar(self):
        if self.animacion or self.dominio is not None:
            return
        seleccion = self.combate.seleccion
        _, danio = self.combate.totales()
        rueda_anterior=getattr(self.combate,'giros_rueda',0)
        adaptacion_anterior=dict(getattr(self.combate,'adaptaciones',{}))
        vida_anterior = self.combate.vida
        enemigo_anterior = self.combate.enemigo
        vidas_anteriores = list(self.combate.vidas_enemigos) if self.combate.grupal else None
        turno_anterior = self.combate.turno
        if self.combate.atacar():
            self.audio.efecto(perfil(self.personaje)['id'] + '_carga')
            principal = max(seleccion, key=lambda t: t['danio'])
            etiqueta = principal['nombre']
            self.animacion = {'inicio': time.monotonic(), 'impacto': False,
                             'tecnica': etiqueta.upper(), 'efecto': principal['efecto'], 'danio': self.combate.ultimo_danio,
                             'propagacion': (.55 if self.combate.grupal and self.combate.dominio.activo else self.combate.dominio.propagacion) if self.combate.ultimo_danio else 0,
                             'cinematica': self.personaje == 0,
                             'rueda_anterior':rueda_anterior,'adaptacion_anterior':adaptacion_anterior,
                             'invocaciones': [t['nombre'] for t in seleccion] if self.personaje==2 else [],
                             'contraataque': ((self.combate.ultimo_contraataque > 0 or self.combate.ultimo_bloqueado > 0) if self.combate.grupal else self.combate.enemigo > 0), 'respuesta': False,
                             'vida_anterior': vida_anterior, 'enemigo_anterior': enemigo_anterior,
                             'turno_anterior': turno_anterior, 'vidas_anteriores': vidas_anteriores,
                             'objetivos': list(self.combate.ultimos_objetivos) if self.combate.grupal else [],
                             'evadido': self.combate.ultimo_evadido if self.combate.grupal else False}

    def reloj_turno(self):
        if self.animacion.get('invocaciones'):
            return tiempo_invocacion(time.monotonic()-self.animacion['inicio']-self.animacion.get('propagacion',0),len(self.animacion['invocaciones']))
        return tiempo_visual(time.monotonic()-self.animacion['inicio']-self.animacion.get('propagacion', 0),
                             self.animacion.get('cinematica', False))

    def figura(self, x, y, color, enemigo=False, indice=None, escala=1):
        c = self.canvas
        villano_indice = self.combate.indice_villano if indice is None else indice
        indice = (3 if enemigo else self.personaje) if indice is None else indice
        alto = (250 if self.pantalla == 'combate' else 280)*escala
        if getattr(self, 'poses', None):
            tiempo = self.reloj_turno() if self.animacion and self.pantalla == 'combate' else None
            if tiempo is not None and self.en_propagacion():
                tiempo = .2
            estados = poses_turno(tiempo, self.animacion['contraataque'] if tiempo is not None else True)
            pose = estados[1 if enemigo else 0] if self.pantalla == 'combate' else 0
            if (tiempo is not None and enemigo and self.combate.grupal and pose == DANIO
                    and (villano_indice not in self.animacion.get('objetivos',[]) or self.animacion.get('evadido'))):
                pose = 0
            if tiempo is not None and not enemigo and self.combate.grupal and self.combate.ultimo_contraataque==0 and pose==DANIO:
                pose=0
            if tiempo is not None and enemigo and self.animacion['danio'] == 0 and pose == DANIO:
                pose = 0
            if tiempo is not None:
                if pose == ATAQUE:
                    x += -22 if enemigo else 22
                elif pose == DANIO:
                    x += 10 if enemigo else -10
            else:
                y += math.sin(getattr(self, 'reloj', 0)*2.3+indice)*2
            nombre = f'pose_{indice}_{pose}'
            if enemigo and getattr(self, 'poses_villanos', None):
                nombre = f'villano_{villano_indice}_{pose}'
                self.originales[nombre] = self.poses_villanos[villano_indice][pose]
            else:
                self.originales[nombre] = self.poses[indice][pose]
            if self.imagen(nombre, x-115*escala, y-alto+90, 230*escala, alto):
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
        if getattr(self, 'analisis', None) is not None:
            dibujar_analisis(self, w, time.monotonic())
        elif self.dominio is not None:
            dibujar_dominio(self, w, max(0,time.monotonic()-self.dominio))
        elif self.pantalla == 'inicio':
            self.inicio(w)
        elif self.pantalla == 'practica':
            self.editor_coloreado(w)
        elif self.pantalla in ('ritual','mahoraga_demo'):
            dibujar_escena(self,w,max(0,time.monotonic()-self.ritual_entrada),self.pantalla=='mahoraga_demo')
        elif self.pantalla == 'resultado':
            self.resultado(w)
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
        rival = self.combate.villano
        g=self.combate
        self.boton(514,689,250,48,'Encuentro: '+('Geto' if g.encuentro=='geto' else 'Maldiciones'),g.cambiar_encuentro)
        if g.encuentro=='geto':
            self.texto(790,694,'GETO · MANIPULACIÓN DE ESPÍRITUS\nOleada de 5 → oleada de 8 → jefe',10,'#d8bd80')
        else:
            self.boton(790,689,340,48,'Formación: '+FORMACIONES[g.formacion],g.cambiar_formacion)
        self.boton(w-278, 750, 250, 28, 'Práctica de Graph Coloring', self.abrir_practica)
        if getattr(self,'mahoraga_desbloqueado',False):
            self.boton(28,744,290,34,'Invocar a Mahoraga · Demostración',self.demostrar_mahoraga,True)
        if not getattr(self,'mahoraga_desbloqueado',False):
            self.texto(28, 754, 'Demo académica · Prepara el dominio mientras combates.', 10, MUTED)
        self.texto(28, 780, self.etiqueta_audio(), 10, '#e8b5c2', width=int(w-56))

    def resultado(self, w):
        g = self.combate
        victoria = g.enemigo == 0
        color = TEAL if victoria else '#ff7185'
        personaje = PERSONAJES[self.personaje][0]
        ritual=g.encuentro=='mahoraga'
        extra=victoria and ((g.encuentro=='geto' and self.personaje==2) or ritual)
        rival = ('Geto' if g.encuentro=='geto' else 'las tres maldiciones') if g.grupal else g.villano['nombre']
        self.imagen('arena', 28, 92, w-56, 650, oscuro=True)
        self.figura(143, 458, PERSONAJES[self.personaje][2])
        if ritual:
            actor_mahoraga(self,w-160,490,220,3 if victoria else 0)
        elif g.grupal and g.encuentro=='geto':
            self.imagen('geto_sprite_0',w-240,260,180,240)
        else:
            self.figura(w-143, 458, g.villano['color'], enemigo=True)
        self.texto(73, 567, personaje.upper(), 16, WHITE, True)
        self.texto(w-270,567,('MAHORAGA' if ritual else ('GETO' if g.encuentro=='geto' else 'MALDICIONES')) if g.grupal else rival.upper(),16,g.villano['color'],True)
        x = w/2-300
        self.caja(x, 185, 600, 500 if extra else 425, '#15121f', color)
        self.canvas.create_text(w/2, 220, text='COMBATE FINALIZADO',
                               font=('Helvetica', 11, 'bold'), fill=color)
        self.canvas.create_text(w/2, 274, text='VICTORIA' if victoria else 'DERROTA',
                               font=('Helvetica', 44, 'bold'), fill=color)
        razon = (('Derrotaste las dos oleadas y a Geto.' if g.encuentro=='geto' else 'Todas las maldiciones llegaron a 0 de vida.') if g.grupal else f'Derrotaste a {rival}: su vida llegó a 0.') if victoria else 'Tu vida llegó a 0 antes de eliminar a todos los enemigos.'
        if ritual:razon=('Mahoraga sometido. Invocación desbloqueada en este final alternativo.' if victoria else 'Megumi cayó durante el ritual. Puedes volver a intentarlo.')
        self.canvas.create_text(w/2, 332, text=razon, width=530,
                               font=('Helvetica', 15), fill=WHITE)
        for i, (etiqueta, valor) in enumerate([
            ('TU VIDA', f'{g.vida}/100'),
            ('VIDA ENEMIGA TOTAL', str(g.enemigo)),
            ('TURNOS JUGADOS', str(g.turno)),
        ]):
            px = x+24+i*188
            self.caja(px, 378, 176, 90, '#211c2d')
            self.texto(px+12, 391, etiqueta, 10, MUTED, True)
            self.texto(px+12, 418, valor, 23, WHITE, True)
        self.boton(x+24, 505, 268, 48, 'Jugar de nuevo' if victoria else 'Reintentar', self.comenzar, True)
        self.boton(x+308, 505, 268, 48, 'Elegir personaje y rival', self.volver)
        if extra:
            self.boton(x+24,566,552,44,'Invocar a Mahoraga · Final alternativo' if ritual else 'Desafío secreto · Ritual de Mahoraga',self.demostrar_mahoraga if ritual else self.iniciar_ritual,True)
        self.canvas.create_text(w/2, 646 if extra else 582, text='Una nueva partida restaura tu vida y la de todas las maldiciones.',
                               font=('Helvetica', 10), fill=MUTED)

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
        if self.panel in ('Comparación', 'Comparación táctica'):
            if self.panel=='Comparación':self.panel_comparacion_knapsack(w)
            else:self.panel_comparacion_tactica(w)
            return
        g = self.combate
        nombre, _, color = PERSONAJES[self.personaje]
        vida, enemigo, turno = g.vida, g.enemigo, g.turno
        mensaje = g.mensaje
        if self.panel=='Set Cover' and not self.animacion:
            mensaje='CERCO DE CONTENCIÓN · Cubre rutas de contraataque con la menor cantidad de patrones.'
        if self.animacion:
            t = self.reloj_turno()
            vida = self.animacion['vida_anterior'] if t < 1.48 else g.vida
            enemigo = self.animacion['enemigo_anterior'] if t < .45 else g.enemigo
            turno = self.animacion['turno_anterior']
            mensaje = ('Las maldiciones supervivientes contraatacan…' if g.grupal else 'La maldición contraataca…') if t >= 1.1 and self.animacion['contraataque'] else 'Liberando técnica…'
            if g.encuentro=='mahoraga' and t>=1.12 and self.animacion['contraataque']:
                mensaje='Mahoraga ataca: '+PATRONES_MAHORAGA[g.ataque_mahoraga][0]
            if g.grupal and g.ultimo_bloqueado and t>=1.12:
                mensaje=f'El cerco intercepta {g.ultimo_bloqueado} de daño · Recibes {g.ultimo_contraataque}.'
            if self.en_propagacion():
                mensaje = 'El dominio dirige la descarga al grupo de objetivos…'
        fondo = 'dominio_'+DOMINIOS[self.personaje]['id'] if self.dominio_activo == self.personaje else 'arena'
        dibujar_escenario(self,w,fondo)
        self.zonas_combate(w)
        self.canvas.create_line(46,157,343,157,fill='#4c3b60',width=1)
        self.texto(46, 103, nombre.upper(), 16, color, True)
        self.barra(46,139,245,vida,100,color)
        self.texto(305,137,f'{vida}/100',10)
        self.texto(w/2-80,108,f'TURNO {turno:02d}',13,WHITE,True)
        self.figura(centro_jugador(w,self.personaje),350,color)
        if g.grupal:
            self.enemigos_grupo(w)
        else:
            self.texto(w-278,103,g.villano['nombre'].upper(),16,g.villano['color'],True)
            self.barra(w-291,139,245,enemigo,g.villano['vida'],g.villano['color'])
            self.figura(w*.73,350,g.villano['color'],True)
        # Partículas y auras animadas, sin modificar las decisiones del algoritmo.
        auras=[(centro_jugador(w,self.personaje),color)]
        if not (g.grupal and g.encuentro in ('geto','mahoraga')):
            auras.append((w*.73,g.villano['color']))
        for px, tono in auras:
            pulso=5*math.sin(getattr(self, 'reloj', 0)*3)
            self.canvas.create_oval(px-65-pulso, 417, px+65+pulso, 445, outline=tono, width=2)
            for i in range(9):
                fase=(getattr(self, 'reloj', 0)*30+i*25)%200
                dx=math.sin(i*2.4+fase/40)*65
                self.canvas.create_oval(px+dx, 430-fase, px+dx+3, 433-fase, fill=tono, outline='')
        if self.animacion and not self.en_propagacion():
            if g.grupal:
                self.efecto_ataque_grupal(w)
            else:
                self.efecto_ataque(w)
        if g.grupal and self.animacion:
            self.impactos_grupo(w)
        dibujar_cerco(self,w)
        self.canvas.create_line(43,475,w-43,475,fill='#49344f',width=1)
        self.texto(43, 481, mensaje, 10, WHITE, width=int(w-90))
        paneles=['Knapsack','Graph Coloring'] if g.encuentro=='mahoraga' else ['Knapsack','Set Cover','Graph Coloring']
        for i, panel in enumerate(paneles):
            self.boton(28+i*180, 521, 171, 34, ('Dominio activo' if g.dominio.activo else 'Expandir dominio') if panel=='Graph Coloring' else panel,
                       lambda p=panel: self.cambiar_panel(p), self.panel == panel,
                       habilitado=not (panel=='Graph Coloring' and g.dominio.activo))
        if self.panel != 'Set Cover' and g.encuentro!='mahoraga':
            self.boton(w-530,521,220,34,'Comparar Graph Coloring',lambda:self.comparar_otro('Graph Coloring'),habilitado=not self.animacion and self.dominio is None)
        self.boton(w-300, 521, 130, 34, 'Otro personaje', self.volver)
        self.boton(w-160, 521, 132, 34, 'Reiniciar', self.comenzar)
        if self.panel == 'Knapsack':
            self.panel_tecnicas(w)
        elif self.panel == 'Comparación':
            self.panel_comparacion_knapsack(w)
        elif self.panel == 'Comparación táctica':
            self.panel_comparacion_tactica(w)
        else:
            dibujar_panel_cobertura(self,w)
        if self.panel not in ('Comparación', 'Comparación táctica'):
            if g.encuentro=='mahoraga':
                self.texto(28,751,'RITUAL INDIVIDUAL · La rueda reduce hasta un 60 % el daño de las familias repetidas. Knapsack usa el daño actual.',10,'#e1d49b',True,width=int(w-56))
            else:self.controles_dominio(w)
        self.texto(28, 795, self.etiqueta_audio(), 10, '#e8b5c2', width=int(w-56))

    def panel_tecnicas(self, w):
        g=self.combate
        ancho=(w-350)/4
        for i, tecnica in enumerate(g.tecnicas):
            x=28+(i%4)*(ancho+8)
            y=570+(i//4)*68
            elegido=tecnica['nombre'] in g.elegidas
            tono=['#86b9ff','#ff6578','#e5b87c','#c196ff'][i%4]
            self.caja(x, y, ancho, 61, '#291e36' if elegido else '#191620', tono if elegido else '#3c2b40')
            self.caja(x, y, ancho, 3, tono)
            self.texto(x+8, y+9, ('● ' if elegido else '○ ')+tecnica['nombre'], 10, WHITE, True, width=int(ancho-16))
            detalle = f"{tecnica['energia']} EN · {tecnica['danio']} DAÑO"
            if g.encuentro=='mahoraga' and tecnica.get('resistencia'):
                detalle+=f" (base {tecnica['danio_base']})"
            if tecnica['cura']:
                detalle += f" · +{tecnica['cura']} VIDA"
            if tecnica['defensa']:
                detalle += f" · DEF {tecnica['defensa']}"
            self.texto(x+8, y+42, detalle, 9, tono)
            if not g.terminado and not self.animacion and not getattr(g,'oleada_completa',False):
                self.acciones.append((x,y,x+ancho,y+61,lambda n=tecnica['nombre']: self.alternar(n)))
        x=w-278
        energia,danio=g.totales()
        self.texto(x, 577, f'ENERGÍA {energia}/100 · DAÑO {g.dominio.reforzar(danio)}', 11,
                   '#ff6578' if energia>100 else TEAL, True)
        listo=not g.terminado and not self.animacion and not getattr(g,'oleada_completa',False)
        self.boton(x,600,250,32,'Sugerir con Knapsack',g.sugerir,habilitado=listo)
        self.texto(x,636,formatear_tiempo(g.tiempo_knapsack_ms),13,TEAL,True)
        if getattr(g,'oleada_completa',False):
            self.boton(x,655,250,45,'Enfrentar a Geto →' if g.oleada==1 else 'Siguiente oleada →',self.siguiente_oleada,True,habilitado=not self.animacion)
        else:
            self.boton(x,655,250,45,'LIBERAR TÉCNICA  →',self.atacar,True,listo and bool(g.elegidas) and energia<=100)
        self.boton(28,710,240,30,'Comparar heurísticas ↗',self.comparar_heuristicas,habilitado=listo)
        ayuda=('Perros divinos y Totalidad son formas alternativas; seleccionar una reemplaza la otra.' if self.personaje==2 else 'Knapsack busca daño; añade apoyo manualmente. La búsqueda aleatoria no garantiza el óptimo.')
        self.texto(285,719,ayuda,10,MUTED,width=int(w-320))

    def comparar_heuristicas(self):
        if (self.animacion or self.dominio is not None or getattr(self,'analisis',None) is not None):
            return
        if self.combate.comparar_knapsack():
            self.panel='Comparación'

    def usar_heuristica(self, metodo):
        if self.animacion or self.dominio is not None or getattr(self,'analisis',None) is not None:
            return
        if self.combate.usar_comparacion_knapsack(metodo):
            self.panel='Knapsack'

    def panel_comparacion_knapsack(self,w):
        from juego.vista_comparacion import dibujar
        g=self.combate
        if not g.comparacion_knapsack:
            self.panel='Knapsack'
            return
        datos={}
        for metodo,r in g.comparacion_knapsack.items():
            datos[metodo]=dict(calidad=r['danio'],tiempo_ms=r['tiempo_ms'],
                nombre='Búsqueda aleatoria' if metodo=='propio' else 'Voraz modificado',
                detalle=', '.join(r['nombres']) or 'Sin técnicas',
                nota=f"Energía: {r['energia']}/100 · "+(('100 intentos por forma; sin garantía de óptimo.' if self.personaje==2 else '100 intentos; sin garantía de óptimo.') if metodo=='propio' else 'Garantía: al menos OPT/2.'))
        dibujar(self,w,'Knapsack',datos,self.comparar_heuristicas,
                lambda:self.cambiar_panel('Knapsack'),self.usar_heuristica,
                habilitado=not g.terminado and not getattr(g,'oleada_completa',False))

    def comparar_otro(self, tipo):
        from copy import deepcopy
        from juego.comparacion_algoritmos import comparar
        if self.animacion or self.dominio is not None or getattr(self,'analisis',None) is not None:
            return
        g=self.combate
        if g.terminado or getattr(g,'oleada_completa',False):
            return
        if tipo == 'Set Cover':
            if not self.cerco_editable():return
            c=g.preparar_cerco()
            entrada=(set(c.universo),deepcopy(c.ataques))
        else:
            entrada=(deepcopy(g.dominio.grafo),)
        contador=getattr(self,'comparaciones_tacticas',0)
        resultados=comparar(tipo,entrada,invertir=bool(contador%2))
        self.comparaciones_tacticas=contador+1
        self.comparacion_tactica=(tipo,entrada,resultados)
        self.panel='Comparación táctica'

    def usar_comparacion_tactica(self, metodo):
        if self.animacion or self.dominio is not None or getattr(self,'analisis',None) is not None:return
        from copy import deepcopy
        datos=getattr(self,'comparacion_tactica',None)
        if not datos:return
        tipo,entrada,resultados=datos
        g=self.combate
        if metodo not in resultados or g.terminado or getattr(g,'oleada_completa',False):return
        r=resultados[metodo]
        if tipo=='Set Cover':
            if not self.cerco_editable():return
            c=g.preparar_cerco()
            if entrada!=(c.universo,c.ataques):return
            c.elegidos=list(r['salida'][0]);c.pendientes=set(r['salida'][1])
            c.tiempo_ms=r['tiempo_ms'];c.exacta=metodo=='propio';c.metodo=metodo;c.error=None;c.revision+=1
            self.cobertura_cambio=time.monotonic()
            self.panel='Set Cover'
        else:
            if entrada[0]!=g.dominio.grafo or getattr(g,'cola_descargas',[]):return
            g.dominio.colores=deepcopy(r['salida'][0]);g.dominio.fases=r['salida'][1]
            g.dominio.tiempo_ms=r['tiempo_ms'];g.dominio.metodo=metodo
            self.panel='Knapsack'
            g.mensaje = 'Plan del dominio aplicado: ' + (
                'backtracking exacto propio.' if metodo == 'propio'
                else 'DSATUR exacto de la comunidad.'
            )

    def panel_comparacion_tactica(self,w):
        from juego.vista_comparacion import dibujar
        tipo,entrada,resultados=self.comparacion_tactica
        g=self.combate;datos={}
        for metodo,r in resultados.items():
            salida=r['salida']
            if tipo=='Set Cover':
                cantidad=len(salida[0]);detalle=', '.join(salida[0]) or 'Sin patrones'
                nota=f"Pendientes: {len(salida[1])} · Reservas: {g.sellos} sellos"
                if cantidad>g.sellos:nota+=' · Reserva insuficiente'
            else:
                cantidad=salida[1]
                detalle='\n'.join('Grupo '+str(c)+': '+', '.join(n for n in salida[0] if salida[0][n]==c) for c in range(1,cantidad+1)) or 'Grafo vacío'
                nota='Sin conflictos'
            exacto=metodo=='propio' or tipo=='Graph Coloring'
            nota+=' · '+('Mínimo exacto' if exacto else 'No garantiza el mínimo')
            datos[metodo]=dict(calidad=cantidad,tiempo_ms=r['tiempo_ms'],detalle=detalle,nota=nota,
                nombre='Búsqueda exacta' if metodo=='propio' else ('Máxima cobertura adicional' if tipo=='Set Cover' else 'DSATUR con ramificación y poda'))
        permitido=self.cerco_editable() if tipo=='Set Cover' else not getattr(g,'cola_descargas',[])
        dibujar(self,w,tipo,datos,lambda:self.comparar_otro(tipo),
                lambda:self.cambiar_panel('Set Cover' if tipo=='Set Cover' else 'Knapsack'),
                self.usar_comparacion_tactica,habilitado=permitido)

    def efecto_ataque(self, w):
        t = self.reloj_turno()
        if self.animacion['contraataque'] and t >= 1.12:
            self.efecto_villano(w, t-1.12)
        elif t < 1.04:
            if dibujar_invocaciones(self,w,t):return
            if self.animacion.get('evadido'):
                return
            efecto = self.animacion.get('efecto')
            if efecto in ('cura', 'defensa'):
                self.efecto_apoyo(w, t, efecto)
            elif efecto in ('fuego', 'rayo', 'agua'):
                self.efecto_elemental(w, t, efecto)
            elif self.personaje == 0:
                self.efecto_gojo(w, t)
            elif self.personaje!=2 or not getattr(self,'shikigami',None):
                self.efecto_tematico(w, t, self.personaje)

    def efecto_villano(self, w, t):
        if self.combate.encuentro=='mahoraga':
            dibujar_respuesta(self,w,t)
            return
        """Fuego, raíces y distorsión: tres contraataques visualmente distintos."""
        c = self.canvas
        rival = self.combate.villano
        origen, objetivo = w*.73, centro_jugador(w,self.personaje)+w*.04
        progreso = max(0, min(1, (t-.22)/.16))
        x = origen + (objetivo-origen)*progreso
        if rival['id'] == 'jogo':
            if t < .28:
                c.create_oval(origen-30,270,origen+30,330,fill='#ff7434',outline='#ffda78',width=3)
            else:
                for i in range(7):
                    cx=x+i*12
                    alto=35+12*math.sin(t*30+i)
                    c.create_polygon(cx-20,340,cx-25,310,cx-9,310-alto,cx+5,305,
                                     cx+20,280,cx+30,325,cx+15,340,fill='#f06428',outline='#ffb445',width=2)
                c.create_oval(x-18,295,x+18,333,fill='#ffe8a1',outline='')
            if t > .36:
                for i in range(5):
                    cx=objetivo-65+i*32
                    alto=45+25*math.sin(i+t*13)**2
                    c.create_polygon(cx-15,429,cx-18,395,cx-4,429-alto,cx+11,393,cx+18,429,
                                     fill='#e5502b',outline='#ffb445',width=2)
        elif rival['id'] == 'hanami':
            for i in range(9):
                cx=origen+(objetivo-origen)*progreso*i/8
                c.create_line(cx+28,435,cx+8,415,cx-12,430,cx-33,408,fill='#41432c',width=12)
                c.create_line(cx+28,435,cx+8,415,cx-12,430,cx-33,408,fill='#9dab69',width=3)
            if t > .35:
                for i in range(5):
                    cx=objetivo-60+i*30
                    alto=90+20*math.sin(i+t*10)
                    c.create_polygon(cx-15,430,cx-4,430-alto,cx+11,385,cx+18,430,
                                     fill='#475e3c',outline='#c4d99a',width=2)
        else:
            for i in range(4):
                radio=18+i*10
                c.create_oval(x-radio,310-radio*.65,x+radio,310+radio*.65,
                              outline='#a9b1ff' if i%2 else '#634e91',width=3)
            if t > .36:
                # Contorno asimétrico alrededor del jugador, como una distorsión.
                puntos=[]
                for i in range(25):
                    angulo=i*math.tau/24
                    radio=52+13*math.sin(angulo*5+t*22)
                    puntos.extend((objetivo+math.cos(angulo)*radio,325+math.sin(angulo)*radio*1.4))
                c.create_line(*puntos,fill='#c3c5ff',width=3)
                for i in range(5):
                    cy=280+i*22
                    c.create_line(objetivo-40,cy,objetivo+40,cy+10,fill='#75638d',width=2)
        self.caja(w/2-215,174,430,32,'#251a23')
        self.texto(w/2-200,180,rival['nombre'].upper()+' / '+rival['ataque'],13,rival['color'],True)
        if t > .36:
            self.texto(objetivo-25,225-(t-.36)*60,f"−{rival['danio']}",30,rival['color'],True)
        if .36 < t < .56:
            c.move('all',math.sin(t*100)*5,math.cos(t*80)*3)

    def efecto_gojo(self, w, t):
        """Orbes, convergencia y distorsión; separado del rayo de la maldición."""
        c = self.canvas
        familia = self.animacion.get('efecto')
        tecnica = {'azul':'AZUL','rojo':'ROJO','purpura':'PÚRPURA','golpe':'GOLPE REFORZADO'}.get(familia, self.animacion['tecnica'])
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
        # Encuadre y energía durante la preparación, sin acercamiento del personaje.
        c.create_rectangle(28, 163, w-28, 181, fill='#08070d', outline='')
        c.create_rectangle(28, 450, w-28, 472, fill='#08070d', outline='')
        if t < .32:
            for i in range(12):
                angulo=i*math.tau/12+t*16
                r=95-t*160
                px=origen+math.cos(angulo)*r
                py=y+math.sin(angulo)*r*.7
                c.create_line(px,py,px+math.cos(angulo)*20,py+math.sin(angulo)*20,fill=tono,width=2)
            if tecnica == 'PÚRPURA':
                self.imagen('gojo_fx', origen-84, y-80, 168, 160, celda=0)
        elif tecnica == 'PÚRPURA':
            if t < .45:
                avance=(t-.32)/.13
                centro=origen+(destino-origen)*avance
                self.imagen('gojo_fx', centro-95, y-95, 190, 190, celda=1)
                for i in range(9):
                    px=centro-30-i*22
                    c.create_line(px, 270+i*9, px-16, 268+i*9, fill='#b4a0ff', width=2)
            else:
                progreso=min(1,(t-.45)/.45)
                frame=2 if progreso < .62 else 3
                tam=225+progreso*55
                self.imagen('gojo_fx', destino-tam/2, y-tam/2, tam, tam, celda=frame)
                # Fragmentos del suelo y líneas de ruptura del espacio.
                for i in range(12):
                    angulo=i*math.tau/12
                    radio=45+progreso*110
                    px=destino+math.cos(angulo)*radio
                    py=y+math.sin(angulo)*radio*.8
                    c.create_polygon(px-5,py-3,px+7,py-8,px+10,py+4,px,py+8,
                                     fill='#241c35',outline='#ba94e9',width=1)
                c.create_line(destino-100,395,destino-55,404,destino-30,393,
                              destino,414,destino+40,398,destino+80,408,
                              fill='#bfa7f3',width=2)
                if progreso < .12:
                    c.create_rectangle(29,182,w-29,449,fill='#f0dfff',outline='',stipple='gray50')
        self.caja(w/2-180,174,360,32,'#21162f')
        self.texto(w/2-165,180,'GOJO / '+self.animacion['tecnica'],16,claro,True)
        if .45<t<.65:
            c.move('all',math.sin(t*110)*5,math.cos(t*90)*3)

    def efecto_tematico(self, w, t, personaje):
        c = self.canvas
        x1, x2 = centro_jugador(w,personaje)+w*.04, w*.73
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

    def zonas(self, x, y, ancho):
        posiciones = [(x+i*(ancho/5), y+(12 if i%2 else 0)) for i in range(5)]
        for i, (px, py) in enumerate(posiciones):
            self.canvas.create_oval(px-16,py-16,px+16,py+16,fill='#25364b',outline=TEAL)
            self.canvas.create_text(px,py,text=chr(65+i),fill=WHITE,font=('Helvetica',11,'bold'))

    def editor_coloreado(self, w):
        estado = self.grafo_ui
        dominio = DOMINIOS[self.personaje]
        self.texto(28, 96, 'PRÁCTICA · GRAPH COLORING', 22, dominio['color'], True)
        self.texto(28, 132, 'Las zonas conectadas deben usar energías distintas. Encuentra el mínimo de colores.', 12, MUTED)
        self.boton(w-260, 96, 232, 38, '← Volver al menú', self.volver)
        derecha = w-338
        self.caja(28, 167, derecha-44, 468, '#121421', '#40324f')
        recurso = 'dominio_'+dominio['id'] if self.dominio_activo == self.personaje else 'arena'
        self.imagen(recurso, 29, 168, derecha-46, 466, oscuro=True)
        self.texto(48, 184, 'MAPA DE ZONAS · '+estado.nombre.upper(), 11, TEAL, True)
        self.texto(48, 210, f'{len(estado.grafo)} zonas / {len(estado.aristas)} conexiones', 11, MUTED)
        centro_x = (28+derecha-16)/2
        centro_y = 427
        radio = min(155, (derecha-90)/2)
        posiciones = {}
        for i,nodo in enumerate(estado.grafo):
            angulo = -math.pi/2+i*math.tau/len(estado.grafo)
            posiciones[nodo] = (centro_x+radio*math.cos(angulo), centro_y+radio*math.sin(angulo))
        visibles = estado.visibles
        for a,b in estado.aristas:
            x1,y1 = posiciones[a]; x2,y2 = posiciones[b]
            conflicto = (a,b) in estado.conflictos
            self.canvas.create_line(x1,y1,x2,y2,fill='#ff6578' if conflicto else '#7c759a',width=3)
        for nodo,(x,y) in posiciones.items():
            color_id = visibles.get(nodo)
            color = COLORES_ZONA[color_id-1] if color_id else '#272436'
            seleccionado = estado.seleccion == nodo
            if seleccionado:
                self.canvas.create_oval(x-39,y-39,x+39,y+39,outline=TEAL,width=2)
            self.canvas.create_oval(x-30,y-30,x+30,y+30,fill=color,outline=TEAL if seleccionado else WHITE,width=2)
            self.canvas.create_text(x,y,text=nodo,fill=BG if color_id else WHITE,font=('Helvetica',18,'bold'))
            if color_id:
                self.texto(x-28,y+38,'Energía '+str(color_id),10,color,True)
            self.acciones.append((x-30,y-30,x+30,y+30,lambda n=nodo: estado.tocar(n)))
        self.caja(derecha,167,310,468,PANEL,'#40324f')
        self.texto(derecha+16,184,'CONFIGURA EL DOMINIO',13,WHITE,True)
        for i,nombre in enumerate(['Camino','Triángulo','Ciclo','Completo']):
            x=derecha+16+(i%2)*143; y=218+(i//2)*42
            self.boton(x,y,135,34,nombre,lambda n=nombre: estado.cargar(n),estado.nombre==nombre)
        self.boton(derecha+16,316,278,42,'Resolver con backtracking',estado.resolver,True)
        resuelto=estado.cantidad is not None
        self.boton(derecha+16,372,278,34,'Iniciar recorrido por zonas',estado.iniciar_pasos,habilitado=resuelto)
        self.boton(derecha+16,415,135,34,'Siguiente zona',estado.siguiente,habilitado=resuelto and estado.paso<len(estado.grafo))
        self.boton(derecha+159,415,135,34,'Ver solución',estado.mostrar_todo,habilitado=resuelto)
        cantidad = str(estado.cantidad) if resuelto else '—'
        self.texto(derecha+16,473,'COLORES MÍNIMOS  '+cantidad,13,TEAL,True)
        self.texto(derecha+16,506,f'Zonas coloreadas: {estado.paso}/{len(estado.grafo)}',12,WHITE)
        tiempo=formatear_tiempo(estado.tiempo_ms)
        self.texto(derecha+16,535,'Tiempo del algoritmo: '+tiempo,11,MUTED)
        validacion = 'Sin conflictos' if resuelto and not estado.conflictos else 'Pendiente de resolver'
        if resuelto and estado.paso<len(estado.grafo):
            validacion = 'Recorrido parcial: sin conflictos'
        self.texto(derecha+16,564,validacion,11,TEAL if resuelto else MUTED,True)
        self.texto(derecha+16,595,'Exacto · escenarios pequeños (3–5 zonas)',10,MUTED)
        self.texto(28,652,estado.mensaje,12,'#ff7586' if estado.error else WHITE,width=int(w-56))
        if resuelto:
            for i in range(estado.cantidad):
                x=28+i*155
                self.caja(x,700,14,14,COLORES_ZONA[i])
                self.texto(x+22,699,'Energía '+str(i+1),11,MUTED)

        self.texto(28,746,'El recorrido revela la solución obtenida; no representa los intentos internos del backtracking.',10,MUTED)
        self.texto(28,775,'Modo de práctica: editar este grafo no altera los mapas ni el estado del combate.',10,MUTED)

    def abrir_practica(self):
        self.pantalla = 'practica'

    def controles_dominio(self, w):
        d = self.combate.dominio
        if self.combate.grupal:
            grupo = self.combate.cola_descargas[0] if self.combate.cola_descargas else []
            if not grupo and d.colores:
                grupo=[i for i in self.combate.vivos if d.colores.get(self.combate.objetivos[i]['nombre'])==1]
            siguientes = ', '.join(self.combate.objetivos[i]['nombre'] for i in grupo) or 'nuevo ciclo al atacar'
            garantia='Golpe garantizado' if self.combate.golpe_garantizado else 'Sin golpe garantizado'
            texto = ('DOMINIO · '+garantia+' +25% · Próxima: '+siguientes if d.activo else
                     'Elige un objetivo · Analiza el cruce de rutas para agrupar descargas.')
        elif d.activo:
            texto = f'DOMINIO ACTIVO  ·  Refuerzo +{REFUERZO_PORCENTAJE}%  ·  {d.fases} pulsos de energía sin interferencia'
        else:
            texto = 'Expande tu dominio: transforma la arena y refuerza tus técnicas.'
        self.texto(28, 751, texto, 10, DOMINIOS[self.personaje]['color'], True, width=int(w-320))
        self.boton(w-264,740,236,35,'Analizar dominio  ↗',self.abrir_analisis)
        self.texto(w-264,779,'Graph: '+formatear_tiempo(d.tiempo_ms),12,TEAL,True)

    def en_propagacion(self):
        return (self.animacion is not None and
                time.monotonic()-self.animacion['inicio'] < self.animacion.get('propagacion', 0))

    def zonas_combate(self, w):
        if self.combate.encuentro=='mahoraga':return
        if self.combate.dominio.activo:
            transcurrido = time.monotonic()-self.animacion['inicio'] if self.animacion else None
            dibujar_zonas(self, w, transcurrido)

    def efecto_apoyo(self, w, t, efecto):
        tono = '#9affd1' if efecto == 'cura' else DOMINIOS[self.personaje]['color']
        x = centro_jugador(w,self.personaje)+w*.04
        for i in range(4):
            r = 34+i*13+math.sin(t*10+i)*6
            self.canvas.create_oval(x-r,315-r,x+r,315+r,outline=tono,width=2)
        self.texto(w/2-160,180,self.animacion['tecnica'],14,tono,True,width=320)

    def efecto_elemental(self, w, t, efecto):
        tono = {'fuego':'#ff7b39','rayo':'#e9ddff','agua':'#8eeaff'}[efecto]
        progreso = max(0,min(1,(t-.25)/.25))
        origen=centro_jugador(w,self.personaje)+w*.04
        x = origen+(w*.73-origen)*progreso
        for i in range(9):
            dx = i*12
            y = 310+math.sin(t*18+i)*22
            if efecto == 'rayo':
                self.canvas.create_line(x-dx-15,y-16,x-dx+4,y,x-dx-7,y+17,fill=tono,width=3)
            else:
                self.canvas.create_oval(x-dx-14,y-12,x-dx+14,y+12,outline=tono,width=3)
        self.texto(w/2-170,180,self.animacion['tecnica'],14,tono,True,width=340)

    def abrir_analisis(self):
        if self.pantalla != 'combate' or self.dominio is not None or getattr(self,'analisis',None) is not None:
            return
        self.analisis = AnalisisDominio(self.combate.dominio, time.monotonic())
        self.audio.detener_efectos()

    def cerrar_analisis(self):
        if getattr(self,'analisis',None) is None:
            return
        pausa = time.monotonic()-self.analisis.abierto
        if self.animacion:
            self.animacion['inicio'] += pausa
        self.analisis = None

    def paso_analisis(self, paso):
        if getattr(self,'analisis',None) is not None:
            self.analisis.ir(paso,time.monotonic())

    def escape(self):
        if getattr(self,'analisis',None) is not None:
            self.cerrar_analisis()
        else:
            self.volver()

    def enemigos_grupo(self, w):
        if self.combate.encuentro=='mahoraga':
            dibujar_jefe(self,w)
            return
        g=self.combate
        if g.encuentro=='geto':
            self.enemigos_geto(w)
            return
        for i,fraccion in enumerate((.50,.69,.87)):
            datos=VILLANOS[i]
            x=28+(w-56)*fraccion
            vida=g.vidas_enemigos[i]
            if self.animacion and self.reloj_turno()<.45:
                anteriores=self.animacion.get('vidas_anteriores')
                if anteriores is not None:
                    vida=anteriores[i]
            seleccionado=i==g.objetivo and not g.dominio.activo
            self.caja(x-78,168,156,49,'#252237' if seleccionado else '#121822',datos['color'] if seleccionado else '#2f3b50')
            self.texto(x-68,175,datos['nombre'].upper(),11,datos['color'],True)
            self.texto(x+14,177,f'{vida}/{g.maximos_enemigos[i]}',9,MUTED)
            self.barra(x-68,202,136,vida,g.maximos_enemigos[i],datos['color'])
            if vida:
                self.figura(x,350,datos['color'],enemigo=True,indice=i,escala=.78)
                if not self.animacion and not g.dominio.activo:
                    self.acciones.append((x-78,168,x+78,465,lambda n=i:g.elegir_objetivo(n)))
                etiqueta=('OBJETIVO' if seleccionado else f'Respuesta {g.danios_enemigos[i]}')
                if g.turno%3==0 and not g.golpe_garantizado:
                    etiqueta='EVASIÓN PREPARADA'
                self.canvas.create_text(x,452,text=etiqueta,fill=datos['color'],font=('Helvetica',9,'bold'))
            else:
                self.canvas.create_text(x,360,text='DERROTADO',fill='#6d7789',font=('Helvetica',10,'bold'))

    def impactos_grupo(self, w):
        t=self.reloj_turno()
        if self.animacion.get('invocaciones'):
            umbral=impacto_combo(self.animacion)
            if t<umbral:return
            t=.45+t-umbral
        if not .35<t<.95:
            return
        for i in self.animacion.get('objetivos',[]):
            x,y=self.posicion_objetivo(w,i)
            color=DOMINIOS[self.personaje]['color']
            if self.animacion.get('evadido'):
                self.canvas.create_text(x,y-70,text='ESQUIVADO',fill='#cad3e3',font=('Helvetica',12,'bold'))
                continue
            if not self.animacion.get('invocaciones'):
                avance=max(0,min(1,(t-.35)/.16))
                self.canvas.create_line(w*.23,310,w*.23+(x-w*.23)*avance,310+(y-50-310)*avance,fill=color,width=3)
                r=24+(t-.35)*45
                self.canvas.create_oval(x-r,y-50-r,x+r,y-50+r,outline=color,width=2)
            self.canvas.create_text(x,y-80-(t-.35)*25,text=f"−{self.animacion['danio']}",fill=color,font=('Helvetica',18,'bold'))

    def efecto_ataque_grupal(self, w):
        t=self.reloj_turno()
        if self.animacion['contraataque'] and t>=1.12:
            if not (self.combate.ultimos_protegidos and self.combate.ultimo_contraataque==0):
                self.efecto_villano(w,t-1.12)
            return
        invocado=dibujar_invocaciones(self,w,t)
        if invocado:
            self.texto(45,181,'DIEZ SOMBRAS / '+ ' + '.join(self.animacion.get('invocaciones',[])),11,'#a1edda',True,width=int(w*.48))
            return
        efecto=self.animacion.get('efecto')
        if efecto in ('cura','defensa'):
            self.efecto_apoyo(w,t,efecto)
            return
        if self.animacion.get('evadido') or t>.9:
            return
        tono={'azul':'#8bd7ff','rojo':'#ff647a','purpura':'#c394ff',
              'fuego':'#ff994e','rayo':'#e6deff','agua':'#87e8fa'}.get(efecto,DOMINIOS[self.personaje]['color'])
        dibujar_energia(self,w,t,tono)
        self.texto(45,232,self.animacion['tecnica'],11,tono,True,width=260)

    def posicion_objetivo(self,w,indice):
        if self.combate.encuentro=='mahoraga':return w*.80,462
        if self.combate.encuentro=='geto':
            x,y=posiciones_geto(w-56,len(self.combate.objetivos),amplia=self.personaje==2)[indice]
            edad=max(0,time.monotonic()-getattr(self,'entrada_oleada',0))
            progreso=entrada(edad,indice)
            return 28+x+26*(1-progreso),162+y+4*(1-progreso)
        return 28+(w-56)*(.50,.69,.87)[indice],360

    def enemigos_geto(self,w):
        dibujar_geto(self,w,time.monotonic())

    def siguiente_oleada(self):
        if self.animacion or self.dominio is not None or getattr(self,'analisis',None) is not None:
            return
        if self.combate.siguiente_oleada():
            self.entrada_oleada=time.monotonic()
            self.audio.efecto('pestana')

    def alternar_patron(self,nombre):
        if not self.cerco_editable() or self.combate.cerco is None:return
        self.combate.cerco.alternar(nombre)
        self.cobertura_cambio=time.monotonic()

    def resolver_cerco(self):
        if not self.cerco_editable():return
        cerco=self.combate.preparar_cerco()
        if cerco is not None:
            cerco.resolver()
            self.cobertura_cambio=time.monotonic()

    def aplicar_cerco(self):
        if not self.cerco_editable():return
        if self.combate.aplicar_cerco():
            self.cobertura_cambio=time.monotonic()
            self.audio.efecto('energia')
            self.panel='Knapsack'

    def cerco_editable(self):
        g=self.combate
        return (g.grupal and g.encuentro!='mahoraga' and not g.terminado and not g.oleada_completa and not g.cerco_usado
                and self.animacion is None and self.dominio is None
                and getattr(self,'analisis',None) is None)
