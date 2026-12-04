# Geto: invocaciones, oleadas y rutas de descarga

El menú inicia el encuentro **Geto**. El botón Encuentro permite alternar con Jogo, Hanami y Mahito, conservando sus formaciones.

## Secuencia jugable

1. Geto permanece como invocador mientras se enfrentan cinco maldiciones.
2. Al exorcizarlas, **Siguiente oleada** abre una segunda oleada de ocho.
3. Tras eliminarla, **Enfrentar a Geto** inicia el combate final contra él (240 de vida).
4. Solo se gana al derrotar al jefe; perder los 100 puntos de vida termina la partida en cualquiera de las fases.

El botón para avanzar se habilita después de la última animación. No se curan ni reinician los turnos entre oleadas. Se conserva el dominio activo y se recalcula su grafo con los nuevos objetivos. Reiniciar vuelve a la primera oleada y limpia todo el estado. Durante una oleada despejada no se pueden ejecutar más ataques.

Las criaturas M1–M8 son diseños de relleno del prototipo, no espíritus oficiales ni nombres atribuidos al manga. Sus vidas y respuestas son balance del juego. Primera oleada: vidas 65/75/85/70/80; segunda: 80/90/100/85/95/90/80/100. Sus respuestas alternan entre 3 y 4 de daño; el jefe responde con 16. Solo responden los supervivientes del turno.

## Por qué hay aristas

Cada objetivo tiene una trayectoria entre un carril de emisión y un carril de llegada. Si dos rutas cambian de orden entre ambos extremos, sus segmentos se cruzan. Ese cruce se transforma en una arista. No se escriben manualmente las conexiones del grafo de Geto.

La primera oleada usa el orden de llegada `[1,0,3,2,4]`: necesita **2 colores**. La segunda usa `[2,1,0,5,4,3,7,6]`: necesita **3 colores**. El jefe solo necesita uno. Estos carriles son un modelo táctico del juego, no una regla oficial del anime.

**Analizar dominio → Interferencias** muestra las rutas y el grafo juntos. Solución presenta los grupos calculados por el backtracking. Cada turno ofensivo alcanza a un grupo: cinco objetivos pueden cubrirse con dos descargas y ocho con tres. Eso no implica derrotarlos; depende del daño. El siguiente ciclo se calcula usando los supervivientes.

Knapsack sigue seleccionando técnicas bajo 100 de energía, con su heurística original de 100 intentos sin garantía de óptimo. El refuerzo del dominio (+25%) se aplica al daño de esa selección y se distribuye a cada objetivo del grupo. Curación y defensa no consumen una descarga ofensiva.

## Diferencias entre dominios

Gojo y Sukuna tienen golpe garantizado en esta adaptación: no fallan durante la evasión anunciada cada tercer turno. **Megumi no**: su dominio incompleto permite ataques colectivos y refuerzo, pero conserva esa ventana de fallo. No se atribuye a Megumi una habilidad de impacto garantizado que no posee. Los tres siguen necesitando las técnicas elegidas para causar daño.

La adaptación aún simplifica muchos detalles del anime: el dominio conserva un aumento numérico uniforme y no tiene coste ni duración limitada. Curación y defensa siguen sin enfriamientos. Es balance provisional, no simulación completa del canon.

## Referencias narrativas

- [Manipulación de Espíritus Malditos](https://jujutsu-kaisen.fandom.com/wiki/Cursed_Spirit_Manipulation): base de Geto como invocador.
- [Expansión de Dominio](https://jujutsu-kaisen.fandom.com/wiki/Domain_Expansion): diferencia del dominio incompleto de Megumi.

## Recurso visual

`assets/geto/invocaciones.png` es un atlas 3×3: Geto y ocho criaturas originales. Fue generado con la herramienta integrada **ImageGen**, con fondo transparente. No es una captura oficial del anime. El juego extrae las celdas y anima su desplazamiento y reacción al impacto; no se presentan como un atlas de cuatro poses por criatura.

Se mantiene el archivo generado sin editar y se procesa al cargar mediante `cargar_invocaciones`. El sonido de las maldiciones reutiliza los efectos abstractos de deformación existentes; no se añadieron voces ni muestras oficiales.

### Prompt final

Use case: stylized-concept. Asset type: transparent sprite atlas for an existing 2D anime academic battle game. Create ONE square 3 by 3 equal-cell sprite sheet, nine isolated full body figures, genuine transparent background, no words or borders. Each figure centered independently within its exact cell with ample transparent margins, consistent scale baseline and no overlap. TOP LEFT CELL: Suguru Geto from Jujutsu Kaisen 0, adult long black hair half bun, recognizable calm face, no forehead stitches, black monk robe and gold/yellow kasaya, white tabi, relaxed one hand raised summoning cursed spirits, facing slightly left toward player. Other eight cells: eight DISTINCT original unnamed low-level cursed spirits consistent with dark supernatural anime: a hunched one-eyed purple crawler; a long-armed blue wraith; a squat green many-eyed creature; a red-black horned beast; a violet floating mask spirit with trailing ink body; a pale insectoid creature; a dark teal worm-like monster; an ochre skeletal goblin. These eight creatures are original game filler, NOT Jogo Hanami Mahito and not named canonical characters. Hand-drawn cel-shaded anime, crisp dark ink outlines, readable silhouettes and restrained purple malice auras, coherent palette, no gore. No scenery, no floor or ground shadow, no frames, no grid lines, no lettering. Precise evenly spaced 3x3 layout so code can extract the nine equal cells.

## Validación

72 pruebas pasan, incluidos cruces, mínimos 2/3/1, avance entre oleadas, conservación del dominio y vida, golpe garantizado por personaje, victoria, derrota y reinicio. También se simularon victorias con Gojo, Sukuna y Megumi. Se renderizaron el menú, las tres fases, las nueve vistas de análisis, los ataques y el resultado. Queda pendiente verificar fluidez y reproducción audible en una partida nativa.

## Composición visual de las oleadas

Geto se dibuja en un plano del fondo antes de las invocaciones, con un aura discreta. La formación tiene dos profundidades estables: figuras pequeñas atrás y mayores delante. Las posiciones no se compactan al exorcizar enemigos, para conservar la correspondencia entre blanco, ruta, selección y grafo. Las etiquetas y barras finas están debajo de cada figura.

Las criaturas entran con desplazamiento y opacidad escalonados; el impacto tiene un movimiento corto amortiguado y las eliminadas se disuelven durante la animación. Los sprites conservan la proporción del atlas y sus anclas en el suelo. El Geto de la fase final avanza al plano de combate. Estas capas se presentan en `juego/escena_geto.py`, sin cambios en algoritmos, vidas, energía ni daño.

Se revisaron renders de las oleadas de cinco y ocho, el jefe, el análisis y la animación de entrada/ataque. La comprobación de fluidez y audio en escritorio sigue pendiente.
