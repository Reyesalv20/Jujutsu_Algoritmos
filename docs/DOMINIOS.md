# Expansión inmediata y ataques dentro del dominio

**Expandir dominio** reproduce la expansión al pulsarlo: sello, ruptura radial, revelación y áreas sobre el suelo. Duración: 4,2 segundos. Al terminar, el fondo permanece en la arena con los dos combatientes visibles y a escala normal, sin zoom.

- Gojo: Vacío Infinito, corrientes cósmicas y anillos de luz.
- Sukuna: Santuario Malévolo, santuario carmesí y cortes de energía.
- Megumi: Jardín de Sombras Quimera, suelo líquido y siluetas.

Cada turno ofensivo dispara una descarga contra un grupo de enemigos calculado con Graph Coloring. Los demás colores requieren nuevos turnos; ahora los vértices representan enemigos, no áreas abstractas. Las áreas son transparentes y usan el tono del personaje, con ondas y corrientes. El refuerzo provisional es +25% de daño, independiente de la cantidad de colores. Se eliminó el escudo y la preparación por turnos.

Omitir activa el dominio y detiene sus efectos sin apagar la música. Escape cancela y vuelve al menú; si se cancela antes del cierre, el beneficio no se activa. Reiniciar limpia todo su estado. No se puede volver a expandir un dominio ya activo. El editor permanece como práctica desde el menú.

Consulta GETO.md para el encuentro inicial de oleadas y FRONTEND_GRAPH_COLORING.md para el encuentro alternativo. Megumi conserva el refuerzo, pero su dominio incompleto no tiene golpe garantizado.

## Archivos

`juego/dominios.py` contiene las fases y el dibujo. `juego/interfaz.py` conecta el evento, la temporización y la navegación. `juego/audio.py` permite detener los efectos al omitir. Los fondos son `assets/dominios/{gojo,sukuna,megumi}.png`. Los tres WAV originales se generan con `work/generar_dominios_audio.py`; no contienen voces ni samples del anime. Los sonidos respetan el silencio.

## Verificación

72 pruebas pasan. Se renderizó la arena con tres enemigos, la descarga simultánea, la vista táctica y el resultado. Esto no verifica audio audible ni fluidez en Tkinter; queda pendiente una partida nativa. La revisión nativa anterior informó `pygame.error: mixer not initialized`.

## Imágenes

Fondos nuevos generados con la herramienta integrada ImageGen, no capturas oficiales del anime. Prompts finales:

### gojo

Use case: stylized-concept. Asset type: full-screen background for 2D anime game domain transition. Cinematic anime background for Infinite Void domain expansion inspired by Satoru Gojo, wide landscape 16:9. An overwhelming black cosmic void, deep navy and cyan, an impossible luminous white circular singularity at central upper horizon, delicate blue-white concentric orbital rings and streams of floating starlight, tiny abstract data fragments and galaxies stretching into infinite depth. Wide dark reflective floor across bottom third, enormous scale, dramatic contrast with negative space in lower center for game overlays. Authentic inked anime background painting with precise light effects, not 3D, not photorealistic. No characters, no text, no UI, no logos. White flare localized not whole screen.

### sukuna

Use case: stylized-concept. Asset type: full-screen background for 2D anime game domain transition. Cinematic anime background for Malevolent Shrine domain expansion inspired by Ryomen Sukuna, wide landscape 16:9. A gigantic sinister weathered Japanese shrine with grotesque bone ornaments and a skull-like central gate, red-black roof, symmetrical central composition, towering above a blood-red reflective flooded ground. Crimson moonlit sky, black clouds, red slash-like energy trails, small floating rubble, ominous dark ink-brush atmosphere. Rich detailed hand-painted anime background, strong silhouette, central shrine behind horizon, empty reflective foreground bottom third for game overlays. Not photorealistic, not 3D. No characters, no text, no UI, no logos, no graphic gore.

### megumi

Use case: stylized-concept. Asset type: full-screen background for 2D anime game domain transition. Cinematic anime background for Chimera Shadow Garden domain expansion inspired by Megumi Fushiguro, wide landscape 16:9. A vast flooded garden of living black ink shadows, dark teal and midnight blue, ruined Japanese stone pillars and abstract branch silhouettes receding into fog, enormous indistinct shadowy wolf-like and bird-like shikigami silhouettes in background, luminous pale teal eyes almost hidden in mist. Liquid black floor across bottom third with spreading turquoise contour ripples, tendrils of shadow, dramatic negative space center foreground for game overlays. Authentic dark anime background painting, beautiful eerie atmosphere, not 3D or photorealistic. No human characters, no lettering, no UI, no logos.
