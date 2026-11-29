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
- `assets/villanos_poses.png`: doce ilustraciones nuevas generadas con ImageGen integrada.
- `assets/villanos_poses.json`: límites reales de filas y columnas para recortar correctamente el atlas.
- `work/crear_audio_villanos.py`: genera los seis efectos WAV originales.

Se revisaron renders de los tres enemigos. Se verificaron sus valores de vida, daño, reinicio, selección, derrota y victoria sin respuesta enemiga, además de los WAV y los recortes de poses. La reproducción audible y la ventana real requieren comprobación en escritorio.

## Prompt final del atlas

Use case: stylized-concept. Asset type: transparent anime sprite atlas for a Jujutsu Kaisen turn-based fan game. Create ONE landscape PNG with EXACTLY THREE ROWS AND FOUR COLUMNS of equal sized cells, 12 distinct full-body figures. Row1 Jogo: short stocky one-eyed cursed spirit, recognizable volcano-shaped dark head, tan skin, yellow spotted cloak and black pants. Row2 Hanami: tall broad muscular pale wood-like body, black markings, branch-like protrusions covering eyes, white pants, exposed upper body, recognizable anime design. Row3 Mahito: long light blue-gray hair, face and body stitches, patchwork dark top and dark pants, recognizable anime design. Each character faces LEFT toward opponent. Columns in each row: 1 neutral battle stance; 2 gathering own power with arms near chest; 3 clearly different attacking pose reaching/lunging toward left; 4 visibly recoiling from damage leaning back. Entire body and feet visible, generous padding, exactly one complete character in each equal cell, same scale and foot baseline across each row. No overlap between cells. Faithful crisp 2D action anime ink and flat cel shading, matching Jujutsu Kaisen anime character designs. No photorealism or 3D. Transparent background, no ground, no flames or particles outside bodies, no lettering, no grid lines, no UI. Twelve distinct poses in a 4 columns by 3 rows grid.
