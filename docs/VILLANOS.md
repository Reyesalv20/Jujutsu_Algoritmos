# Villanos de la demo

En el menú, el botón **Rival** alterna entre Jogo, Hanami y Mahito. Después de elegir, pulsa Comenzar exorcismo. Reiniciar mantiene al mismo enemigo. Cambiar rival inicia una nueva partida.

| Rival | Vida | Daño por respuesta | Representación de ataque |
| --- | --- | --- | --- |
| Jogo | 300 | 25 | Bola de fuego y llamaradas |
| Hanami | 360 | 20 | Raíces que avanzan por el suelo y emergen |
| Mahito | 400 | 30 | Ondas y contorno asimétrico de deformación |

Estos valores y nombres de ataques son decisiones provisionales del juego. Las animaciones son representaciones simplificadas inspiradas en el anime, no una reproducción de todas las habilidades de los personajes.

Cada enemigo tiene cuatro poses (reposo, preparación, ataque y daño), un color de interfaz y sonidos originales de carga e impacto. Solo responde si sobrevive al ataque del jugador. Knapsack se conserva sin modificaciones.

## Archivos

- `juego/villanos.py`: datos de los tres enemigos.
- `juego/combate.py`: aplica vida y daño del rival seleccionado.
- `juego/interfaz.py`: selección y efectos visuales.
- `assets/villanos_poses.png`: cuatro poses por enemigo.
- `assets/villanos_poses.json`: límites reales de filas y columnas para recortar correctamente el atlas.
- `work/crear_audio_villanos.py`: genera los seis efectos WAV originales.

Se revisaron renders de los tres enemigos. Se verificaron sus valores de vida, daño, reinicio, selección, derrota y victoria sin respuesta enemiga, además de los WAV y los recortes de poses. La reproducción audible y la ventana real requieren comprobación en escritorio.
