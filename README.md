# Jujutsu Kaisen: Domain Clash

Prototipo académico de combate por turnos, con estética de anime.

## Ejecutar

```sh
python3 -m pip install -r requirements.txt
python3 main.py
```

Requiere Python 3 y Tkinter en una sesión de escritorio. Pillow carga los recursos visuales; pygame reproduce música y efectos. En macOS hay una alternativa de audio mediante afplay.

## Demo

Selecciona Gojo, Sukuna o Megumi y comienza el exorcismo. Por ahora todos usan las técnicas de Gojo. Selecciona técnicas o pide una sugerencia con Knapsack y pulsa Liberar técnica. Cada turno tienes 100 de energía. Elige Jogo, Hanami o Mahito con el botón Rival; cada uno tiene vida, daño y contraataque propios. Reiniciar permite volver a jugar.

Hay auras, partículas, carga de energía, impacto, número de daño y sacudida de pantalla. La música provisional es una instrumental original; no es la canción del opening. Cargar canción permite usar un MP3, OGG o WAV local. La música comienza automáticamente al abrir el juego y puede apagarse con Música: ON/OFF. La elección de apagarla se respeta al cambiar de pantalla o personaje. Hay controles de música, silencio y volumen.

Set Cover y Graph Coloring muestran escenarios de ejemplo: todavía no están conectados a los módulos de los compañeros.

## Organización

- `knapsack.py`: heurística de Ruth; no se reemplazó su estrategia.
- `juego/combate.py`: estado y reglas provisionales.
- `juego/interfaz.py`: interfaz y animaciones.
- `juego/audio.py`: música y efectos.
- `assets/`: imágenes y audio del prototipo.
- `docs/RECURSOS.md`: procedencia y prompts de las imágenes.
- `docs/FRONTEND.md`: recorrido para la reunión.

## Verificación y limitaciones

Se comprobaron compilación, reglas del combate, archivos WAV y controles de audio con un motor simulado. Las previsualizaciones de `docs/capturas/` son renders estáticos de las órdenes de dibujo, no capturas de una ventana en ejecución. La apertura de Tkinter falló previamente con código 134 en el entorno del asistente, y afplay no pudo iniciar la salida de audio (AudioQueueStart -66680). La reproducción audible y la fluidez requieren comprobación en el escritorio del usuario.

## Poses de los personajes

La demo alterna cuatro imágenes por personaje: reposo, preparación, ataque y recibir daño. Son 16 dibujos nuevos en `assets/anime_poses.png`, generados con ImageGen. El enemigo contraataca si sobrevive. La lógica de daño sigue separada de la animación.

`docs/capturas/animacion.gif` muestra una secuencia renderizada sin abrir Tkinter. La ventana real sigue pendiente de verificación en escritorio. Más detalles y prompt: `docs/ANIMACION.md`.

Jogo, Hanami y Mahito están implementados como rivales seleccionables con cuatro poses, ataques y sonidos propios. Consulta `docs/VILLANOS.md` para los valores provisionales y archivos.

## Música y efectos por personaje

Cada personaje tiene una pista original y sonidos de carga e impacto propios. Gojo usa energía luminosa, Sukuna cortes y Megumi sombras. Cada personaje tiene ocho acciones propias investigadas, con costes y efectos de balance del prototipo; véase [técnicas y fuentes](docs/TECNICAS.md). No se modificó la heurística Knapsack.

Para música local, consulta `assets/audio/musica/README.md`. Las pistas incluidas son originales y no corresponden a las canciones de YouTube solicitadas.

## Canciones aportadas en songs

El menú usa `songs/Intro 1.mp3`; Cambiar intro alterna con `Intro 2.mp3`. Al comenzar el combate se carga `Gojo Song.mp3`, `Sukuna Song.mp3` o `Megumi.mp3`. Al regresar al menú vuelve la intro. No hace falta renombrar ni mover estos archivos. Ver `songs/README.md`.

## Final del combate

Después de terminar la última animación aparece una pantalla de VICTORIA si el rival llega a 0 de vida o DERROTA si el jugador llega a 0. Muestra la causa, la vida restante y los turnos jugados. Jugar de nuevo o Reintentar reinicia el combate contra el mismo rival; Elegir personaje y rival vuelve al menú. El sonido de resultado se reproduce una sola vez y respeta el silencio.

## Geto, oleadas y dominio

El encuentro inicial enfrenta al jugador con Geto: cinco maldiciones, después ocho y finalmente el jefe. El menú conserva como alternativa a Jogo, Hanami y Mahito. Graph Coloring agrupa los objetivos cuyas rutas de descarga no se cruzan; cada turno ofensivo alcanza a un grupo. Knapsack elige las técnicas con la energía disponible. Gojo y Sukuna tienen golpe garantizado dentro de su dominio; el dominio incompleto de Megumi conserva la evasión. Consulta [GETO.md](docs/GETO.md) para reglas, fuentes, arte y validación.
