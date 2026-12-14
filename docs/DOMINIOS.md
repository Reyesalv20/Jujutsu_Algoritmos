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

77 pruebas pasan. Se renderizó la arena con tres enemigos, la descarga simultánea, la vista táctica y el resultado. Esto no verifica audio audible ni fluidez en Tkinter; queda pendiente una partida nativa. La revisión nativa anterior informó `pygame.error: mixer not initialized`.

## Fondos

Los fondos de Gojo, Sukuna y Megumi están en `assets/dominios/`.
