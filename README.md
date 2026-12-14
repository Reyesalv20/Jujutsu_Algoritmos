# Jujutsu Kaisen: Domain Clash

Prototipo académico de combate por turnos, con estética de anime.

## Ejecutar

```sh
python3 -m pip install -r requirements.txt
python3 main.py
```

Requiere Python 3 y Tkinter en una sesión de escritorio. NetworkX resuelve el caso de pares en Set Cover. Pillow carga los recursos visuales; pygame reproduce música y efectos. En macOS hay una alternativa de audio mediante afplay.

## Demo

Selecciona Gojo, Sukuna o Megumi y comienza el exorcismo. Cada personaje tiene ocho acciones propias. El encuentro inicial es Geto, con dos oleadas y un jefe final; el menú permite alternar con Jogo, Hanami y Mahito. Knapsack sugiere técnicas bajo 100 de energía; Set Cover prepara un cerco defensivo con el mínimo de patrones; Graph Coloring organiza los grupos ofensivos del dominio. Reiniciar restaura el combate y los recursos.

Hay auras, partículas, carga de energía, impacto, número de daño y sacudida de pantalla. La música provisional es una instrumental original; no es la canción del opening. Cargar canción permite usar un MP3, OGG o WAV local. La música comienza automáticamente al abrir el juego y puede apagarse con Música: ON/OFF. La elección de apagarla se respeta al cambiar de pantalla o personaje. Hay controles de música, silencio y volumen.

Los tres algoritmos están conectados y muestran su tiempo de ejecución. Para Set Cover: abrir la pestaña, optimizar y desplegar el cerco; después lanzar el ataque desde Knapsack. Consulta [SET_COVER.md](docs/SET_COVER.md) para cobertura, sellos y límites.

## Organización

- `knapsack.py`: heurística aleatoria de Ruth, conservada.
- `set_cover.py`: búsqueda exacta del compañero para la cobertura.
- `graph_coloring.py`: backtracking exacto del compañero para el coloreado.
- `juego/combate.py`: estado y reglas provisionales.
- `juego/interfaz.py`: interfaz y animaciones.
- `juego/audio.py`: música y efectos.
- `assets/`: imágenes y audio del prototipo.
- `docs/RECURSOS.md`: recursos visuales y de audio.
- `docs/FRONTEND.md`: recorrido para la reunión.

## Verificación y limitaciones

Las pruebas de audio usan un motor simulado. Las imágenes de `docs/capturas/` son renders estáticos. Para comprobar el sonido y la fluidez hay que ejecutar el juego en el escritorio.

## Poses de los personajes

El atlas `assets/anime_poses.png` contiene cuatro poses por personaje (reposo, preparación, ataque y daño). El enemigo contraataca si sobrevive. El cálculo de daño es independiente de la animación.

El GIF `docs/capturas/animacion.gif` muestra la secuencia de un turno. Ver [Animación por poses](docs/ANIMACION.md).

Jogo, Hanami y Mahito están implementados como rivales seleccionables con cuatro poses, ataques y sonidos propios. Consulta `docs/VILLANOS.md` para los valores provisionales y archivos.

## Música y efectos por personaje

Cada personaje tiene una pista original y sonidos de carga e impacto propios. Gojo usa energía luminosa, Sukuna cortes y Megumi sombras. Cada personaje tiene ocho acciones propias investigadas, con costes y efectos de balance del prototipo; véase [técnicas y fuentes](docs/TECNICAS.md). No se modificó la heurística Knapsack.

Para música local, consulta `assets/audio/musica/README.md`. Las pistas incluidas son originales y no corresponden a las canciones de YouTube solicitadas.

## Canciones aportadas en songs

El menú usa `songs/Intro 1.mp3`; Cambiar intro alterna con `Intro 2.mp3`. Al comenzar el combate se carga `Gojo Song.mp3`, `Sukuna Song.mp3` o `Megumi.mp3`. Al regresar al menú vuelve la intro. No hace falta renombrar ni mover estos archivos. Ver `songs/README.md`.

## Final del combate

Después de la última animación aparece VICTORIA al derrotar al jefe final (o a todos los enemigos en el encuentro alternativo), o DERROTA si el jugador llega a 0 de vida. Muestra la causa, la vida restante y los turnos jugados. Jugar de nuevo o Reintentar reinicia el combate contra el mismo rival; Elegir personaje y rival vuelve al menú. El sonido de resultado se reproduce una sola vez y respeta el silencio.

## Geto, oleadas y dominio

El encuentro inicial enfrenta al jugador con Geto: cinco maldiciones, después ocho y finalmente el jefe. El menú conserva como alternativa a Jogo, Hanami y Mahito. Graph Coloring agrupa los objetivos cuyas rutas de descarga no se cruzan; cada turno ofensivo alcanza a un grupo. Knapsack elige las técnicas con la energía disponible. Gojo y Sukuna tienen golpe garantizado dentro de su dominio; el dominio incompleto de Megumi conserva la evasión. Consulta [GETO.md](docs/GETO.md) para reglas, fuentes, arte y validación.

### Comparación de Knapsack

En **Knapsack → Comparar heurísticas** puedes ejecutar la búsqueda aleatoria propia y el voraz modificado de la comunidad con el mismo catálogo y energía, comparar daño y tiempo y usar cualquiera de sus selecciones en combate. [Fuente, garantía, T(n) y protocolo de comparación](docs/KNAPSACK_COMPARACION.md).

En **Set Cover** puedes comparar el backtracking por combinaciones con **Branch and Reduce**. Ambos minimizan los sellos para cubrir las rutas alcanzables. **Graph Coloring** compara el método propio con DSATUR con ramificación y poda. Cada pantalla muestra el tiempo y el resultado de ambos métodos y permite aplicar el plan al combate. Consulta [uso, fuentes, garantías y T(n)](docs/COMPARACIONES_TACTICAS.md).

### Ritual secreto de Mahoraga

Al vencer a Geto con Megumi puedes iniciar un ritual opcional contra Mahoraga, con entrada propia, ataques de espada y adaptación que actualiza el daño usado por Knapsack. La victoria desbloquea una demostración de su invocación como final alternativo. [Acceso, reglas y verificación](docs/MAHORAGA.md).
