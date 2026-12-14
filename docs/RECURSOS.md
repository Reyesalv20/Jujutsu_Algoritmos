# Recursos visuales y audio

Las ilustraciones del prototipo son recursos no oficiales.

Archivos: `assets/anime_arena.png` y `assets/anime_personajes.png`. Se conservan los recursos anteriores como alternativa.

El atlas de Geto y sus ocho invocaciones está en `assets/geto/invocaciones.png`. Ver [Geto](GETO.md).

## Audio

`assets/audio/ambiente.wav` es una instrumental original sintetizada mediante `work/crear_audio.py`, no una adaptación de SPECIALZ. Los otros WAV son efectos originales de selección, carga, impacto, victoria y derrota. No se descargó ni se incorporó el audio de YouTube.

El botón del opening abre https://www.youtube.com/watch?v=5yb2N3pnztU en el navegador. Para música dentro del juego, usar Cargar canción con un archivo MP3, OGG o WAV local. No se copia el archivo seleccionado al repositorio. La música se reproduce en bucle al comenzar; volumen y silencio controlan el audio. Pygame es el motor recomendado; afplay es la alternativa en macOS. La ventana sigue funcionando si no hay audio.

## Audio y efectos por personaje

Se añadieron tres piezas instrumentales originales, sintetizadas sin samples ni melodías del anime:

- `assets/audio/originales/gojo.wav`: arpegios y tonos luminosos.
- `assets/audio/originales/sukuna.wav`: percusión más intensa y registro grave.
- `assets/audio/originales/megumi.wav`: textura lenta y ambiente oscuro.

`work/crear_audio_personajes.py` genera estas pistas y seis efectos: carga e impacto para cada personaje. No son canciones oficiales ni versiones de SPECIALZ. La música comercial solicitada no se descargó.

Los efectos visuales de Sukuna son cortes diagonales rojos; los de Megumi son sombras que avanzan por el suelo y emergen como garras; Gojo conserva sus efectos de energía según la técnica seleccionada. Son representaciones simplificadas para la demo. Los catálogos actuales contienen ocho acciones propias por personaje, con referencias en TECNICAS.md. Las animaciones representan familias de efectos, no reproducciones completas de cada técnica del anime. Knapsack no cambió.

Los archivos locales de `assets/audio/musica/` tienen prioridad sobre las instrumentales.

## Canciones del menú y del combate

La carpeta `songs/` contiene cinco MP3. El botón **Cambiar intro** alterna las canciones del menú. Al entrar en combate suena la pista del personaje. La selección manual tiene prioridad sobre estas pistas y las instrumentales de respaldo. Ver [asignación de canciones](../songs/README.md).

## Sonidos suaves de interfaz

Se reemplazó el pitido de selección por un clic amortiguado de 55 ms. Las pestañas de algoritmos usan una transición de aire de 95 ms. Ambos son originales y se generan con `work/crear_sonidos_ui.py`; su volumen queda por debajo de los efectos de combate y respeta el silencio. Se verificaron duración, selección del sonido y ganancia; la escucha final se realiza en escritorio.
