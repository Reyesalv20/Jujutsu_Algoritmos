# Recursos visuales y audio

Las imágenes de esta versión se generaron con la herramienta integrada de ImageGen. Son ilustraciones nuevas para el prototipo académico, no capturas oficiales del anime.

Archivos: `assets/anime_arena.png` y `assets/anime_personajes.png`. Se conservan los recursos anteriores como alternativa.

## Prompts utilizados

### anime_personajes

Use case: stylized-concept. Asset type: transparent sprite atlas for Jujutsu Kaisen turn based fan game. EXACTLY four full body characters, evenly spaced in four equal-width cells in one wide horizontal row, transparent background. First quarter Satoru Gojo: faithful anime design, white spiky hair, black blindfold, dark purple high collar uniform, long slim proportions, confident battle gesture facing right. Second quarter Ryomen Sukuna in Yuji body: pink hair, recognizable black facial and body markings, dark kimono white inner robe, malicious expression facing right. Third quarter Megumi Fushiguro: recognizable black spiky hair, navy high collar uniform, hands in shadow summon sign facing right. Fourth quarter original terrifying humanoid cursed spirit, charcoal skin, red eyes, asymmetrical demonic horns, facing left. Visual style authentic hand drawn Japanese action anime animation cel, crisp black ink linework, flat cel shading with strong shadow shapes, expressive faces, faithful recognizable character proportions, violet rim light. NOT photorealistic NOT 3D models NOT plastic NOT chibi. Entire bodies visible from hair to shoes, generous padding in each equal cell, no overlapping across cell boundaries. No lettering no text no UI no ground or background.

### anime_arena

Use case: stylized-concept. Asset type: background painting for anime 2D combat game inspired by Jujutsu Kaisen Shibuya arc. Wide 16:9 horizontal frame. Abandoned Shibuya style Tokyo intersection at night, anime background painting with sharp architectural ink lines and hand painted shadows, dramatic red moon and violet curse energy haze, tall dark buildings receding into distance, broken street signs without readable words, red traffic lights, wet road with reflected crimson and purple light, cinematic atmosphere. Camera low to street, broad empty foreground for two fighters, no characters. Authentic anime frame style, graphic dark shadows, controlled saturated red accents, painterly texture, readable foreground and moody depth. NOT photorealistic, NOT 3D rendered. No text no logo no UI.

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

Los archivos locales de `assets/audio/musica/` tienen prioridad sobre las instrumentales. La reproducción real aún debe comprobarse en el equipo: el entorno del asistente no tiene salida de audio utilizable.

## Canciones aportadas posteriormente

La usuaria añadió cinco MP3 en `songs/`. Se verificaron sus metadatos y se conectaron al menú y a los personajes sin descargarlos, convertirlos ni renombrarlos. Las intros alternan mediante Cambiar intro; las canciones de personaje comienzan al entrar al combate. `songs/README.md` contiene la asignación. Estas canciones tienen prioridad sobre las pistas provisionales, salvo que se seleccione un archivo manualmente.

## Sonidos suaves de interfaz

Se reemplazó el pitido de selección por un clic amortiguado de 55 ms. Las pestañas de algoritmos usan una transición de aire de 95 ms. Ambos son originales y se generan con `work/crear_sonidos_ui.py`; su volumen queda por debajo de los efectos de combate y respeta el silencio. Se verificaron duración, selección del sonido y ganancia; la escucha final se realiza en escritorio.

El atlas de Geto y ocho maldiciones de relleno está en `assets/geto/invocaciones.png`, generado con ImageGen. Prompt, origen y limitaciones en GETO.md.
