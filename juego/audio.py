"""Audio local: pygame cuando está disponible; afplay como alternativa en macOS."""
from pathlib import Path
import os
import shutil
import subprocess

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')


class Audio:
    def __init__(self):
        self.carpeta = Path(__file__).resolve().parents[1] / 'assets' / 'audio'
        self.songs = Path(__file__).resolve().parents[1] / 'songs'
        self.intro = 0
        self.pista = self.songs / 'Intro 1.mp3'
        if not self.pista.exists():
            self.pista = self.carpeta / 'ambiente.wav'
        self.personalizada = False
        self.volumen = 0.35
        self.silenciado = False
        self.musica_activa = False
        self.proceso = None
        self.efectos = []
        self.mixer = None
        self.estado = 'Audio no disponible'
        self.afplay = shutil.which('afplay')
        try:
            from pygame import mixer
            mixer.init()
            self.mixer = mixer
            self.estado = 'Audio listo'
        except Exception as error:
            # El juego sigue funcionando si falta un dispositivo de sonido.
            self.estado = 'Audio listo (macOS)' if self.afplay else f'Audio no disponible: {error}'

    def seleccionar_personaje(self, personaje):
        """Prioriza el audio local del usuario; usa una pieza original si falta."""
        if self.personalizada:
            return
        carpeta = self.carpeta / 'musica'
        nombres = {'gojo': 'Gojo Song.mp3', 'sukuna': 'Sukuna Song.mp3', 'megumi': 'Megumi.mp3'}
        opciones = [self.songs / nombres[personaje]] if personaje in nombres else []
        opciones.extend(carpeta / f'{personaje}{ext}' for ext in ('.mp3', '.ogg', '.wav'))
        opciones.append(self.carpeta / 'originales' / f'{personaje}.wav')
        nueva = next((ruta for ruta in opciones if ruta.exists()), self.carpeta / 'ambiente.wav')
        if nueva != self.pista:
            activa = self.musica_activa
            self.detener_musica()
            self.pista = nueva
            if activa:
                self.reproducir_musica()

    def seleccionar_intro(self, alternar=False):
        if self.personalizada:
            return
        if alternar:
            self.intro = 1 - self.intro
        opciones = [self.songs / f'Intro {self.intro+1}.mp3',
                    self.songs / f'Intro {2-self.intro}.mp3', self.carpeta / 'ambiente.wav']
        nueva = next((ruta for ruta in opciones if ruta.exists()), self.carpeta / 'ambiente.wav')
        if nueva != self.pista:
            activa = self.musica_activa
            self.detener_musica()
            self.pista = nueva
            if activa:
                self.reproducir_musica()

    def _detener_proceso(self):
        if self.proceso is not None:
            if self.proceso.poll() is None:
                self.proceso.terminate()
            self.proceso.wait()
            self.proceso = None

    def detener_musica(self):
        self.musica_activa = False
        if self.mixer:
            self.mixer.music.stop()
        self._detener_proceso()

    def reproducir_musica(self):
        if not self.pista.exists():
            self.estado = 'No se encontró el archivo de música'
            return
        self.detener_musica()
        self.musica_activa = True
        if self.silenciado:
            return
        try:
            if self.mixer:
                self.mixer.music.load(str(self.pista))
                self.mixer.music.set_volume(self.volumen)
                self.mixer.music.play(-1)
            elif self.afplay:
                self.proceso = subprocess.Popen([self.afplay, '-v', str(self.volumen), str(self.pista)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                self.musica_activa = False
                self.estado = 'Instala pygame para activar el audio'
        except Exception as error:
            self.musica_activa = False
            self.estado = f'No se pudo reproducir el archivo: {error}'

    def actualizar(self):
        """Repite afplay sin bloquear la ventana y recoge procesos terminados."""
        if self.proceso is not None and self.proceso.poll() is not None:
            codigo = self.proceso.returncode
            self.proceso = None
            if codigo != 0:
                self.musica_activa = False
                self.estado = 'No se pudo reproducir la música con afplay'
            elif self.musica_activa and not self.silenciado:
                self.reproducir_musica()
        activos = []
        for proceso in self.efectos:
            codigo = proceso.poll()
            if codigo is None:
                activos.append(proceso)
            elif codigo != 0:
                self.estado = 'Audio no disponible en este dispositivo'
        self.efectos = activos

    def efecto(self, nombre):
        if self.silenciado:
            return
        archivo = self.carpeta / f'{nombre}.wav'
        try:
            if self.mixer:
                sonido = self.mixer.Sound(str(archivo))
                ganancia = self.volumen*.45 if nombre in ('seleccion', 'pestana') else min(1, self.volumen + .15)
                sonido.set_volume(ganancia)
                sonido.play()
            elif self.afplay and len(self.efectos) < 4:
                ganancia = self.volumen*.45 if nombre in ('seleccion', 'pestana') else self.volumen
                self.efectos.append(subprocess.Popen([self.afplay, '-v', str(ganancia), str(archivo)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        except Exception:
            self.estado = 'No se pudo reproducir un efecto'

    def detener_efectos(self):
        """Interrumpe la expansión omitida sin apagar la música."""
        if self.mixer:
            self.mixer.stop()
        for proceso in self.efectos:
            if proceso.poll() is None:
                proceso.terminate()
            proceso.wait()
        self.efectos.clear()

    def alternar_silencio(self):
        estaba_activa = self.musica_activa
        self.silenciado = not self.silenciado
        if self.silenciado:
            if self.mixer:
                self.mixer.stop()
                self.mixer.music.pause()
            self._detener_proceso()
            for proceso in self.efectos:
                if proceso.poll() is None:
                    proceso.terminate()
                proceso.wait()
            self.efectos.clear()
        elif estaba_activa:
            self.reproducir_musica()

    def cambiar_volumen(self):
        self.volumen = {0.15: 0.35, 0.35: 0.6, 0.6: 0.15}.get(self.volumen, 0.35)
        if self.mixer:
            self.mixer.music.set_volume(self.volumen)
        elif self.musica_activa and not self.silenciado:
            self.reproducir_musica()

    def cerrar(self):
        self.detener_musica()
        for proceso in self.efectos:
            if proceso.poll() is None:
                proceso.terminate()
            proceso.wait()
        if self.mixer:
            self.mixer.quit()
