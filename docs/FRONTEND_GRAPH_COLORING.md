# Graph Coloring: enemigos y descargas del dominio

El menú inicia el encuentro de **Geto con oleadas de 5 y 8 maldiciones y un combate final**, explicado en GETO.md. El encuentro alternativo conserva a **Jogo, Hanami y Mahito juntos**. Cada enemigo tiene su vida, su respuesta y una tarjeta seleccionable. Fuera del dominio se elige un objetivo; solo ese enemigo recibe el ataque. En cada tercer turno hay una evasión anunciada en las tarjetas: el ataque normal falla. Es una regla determinista del prototipo, no una propiedad oficial de esos personajes.

## El dominio y la consecuencia jugable

**Expandir dominio** reproduce la cinemática inmediatamente. El dominio aumenta el daño ofensivo un 25%. Gojo y Sukuna impiden la evasión; Megumi conserva los fallos anunciados porque su dominio es incompleto. Cada turno ofensivo dispara **una descarga contra un grupo de enemigos del mismo color**: todos reciben el daño reforzado de las técnicas elegidas. La energía se paga una vez por selección, no una vez por objetivo. No se recorren todos los colores dentro de una animación: hace falta otro turno y otra selección para la siguiente descarga.

- Vértice: un enemigo.
- Arista: interferencia entre dos objetivos que impide incluirlos en una misma descarga.
- Color: un grupo que sí puede recibir simultáneamente la técnica del dominio.
- Objetivo: alcanzar a todos los enemigos con la menor cantidad de descargas/turnos de un ciclo.

Las interferencias y formaciones son reglas de diseño del juego; no se presentan como canon de Jujutsu Kaisen. El daño adicional es un beneficio del dominio, no una conversión de colores en daño. El golpe garantizado de Gojo y Sukuna impide esquivar la descarga; el dominio de Megumi no lo hace. Esto no impide el contraataque de los supervivientes.

## Formaciones

En el menú se puede cambiar de formación, reiniciando la partida:

| Formación | Interferencias | Mínimo de descargas |
|---|---|---:|
| Dispersa | Ninguna | 1: todos juntos |
| Cruzada (inicial) | Jogo–Hanami, Hanami–Mahito | 2: Jogo y Mahito; después Hanami |
| Cerrada | Todos los pares | 3: uno por descarga |

El algoritmo original determina los colores, sin grupos escritos manualmente. En Cruzada, dos turnos ofensivos permiten alcanzar a los tres enemigos. Esto no garantiza eliminarlos: depende del daño de las técnicas. Cada turno provoca la respuesta de todos los supervivientes, de modo que cubrir varios objetivos por descarga tiene una ventaja real respecto de atacar de uno en uno. Al terminar un ciclo, el siguiente se recalcula con los supervivientes. El análisis conserva el plan del ciclo en curso, incluidos los objetivos que ya fueron alcanzados.

## Knapsack

Cada personaje tiene ocho acciones documentadas en TECNICAS.md. **Sugerir con Knapsack** llama a la heurística original con ese catálogo y 100 de energía. Busca daño, no cobertura ni supervivencia; no garantiza el óptimo. La selección se puede modificar antes de atacar. El dominio aplica el refuerzo a la selección completa y distribuye el resultado a los objetivos del grupo actual.

La curación y la defensa conservan sus funciones y nunca se convierten en ataques de área. Un turno solo de apoyo no consume la próxima descarga. Los ataques inválidos no gastan turnos ni adelantan el ciclo.

## Balance provisional

En el combate grupal: vidas iniciales Jogo 135, Hanami 162 y Mahito 180; respuestas 9, 7 y 10, respectivamente. Solo contraatacan los que sobreviven al ataque. La defensa reduce la suma de sus respuestas. Se gana al eliminar a todos y se pierde al llegar a cero de vida. El jugador conserva 100 de vida y 100 de energía por turno.

El dominio aún no tiene coste ni duración limitada; curación y defensa tampoco tienen enfriamientos. Es un prototipo para probar la integración, pendiente de equilibrar. La simulación individual anterior se mantiene internamente para regresión; la interfaz principal usa combate grupal.

## Vista táctica

**Analizar dominio** pausa las animaciones y muestra tres pasos: enemigos, interferencias y solución. Arena y grafo comparten nombres; al señalar un objetivo se resalta en ambos. Se muestran los grupos reales y el mínimo de descargas. Para las formaciones actuales una arista o un triángulo permite demostrar el límite mínimo; el texto también contempla otros grafos sin atribuir una prueba incorrecta.

Antes de expandir, el análisis calcula una vista previa independiente sin activar el dominio. Durante la partida usa el plan del ciclo. Cerrar o Escape retoma la animación desde el mismo instante; la música conserva su estado. La explicación no es una traza de los intentos internos del backtracking. El editor de grafos editable sigue disponible como práctica desde el menú, sin alterar el combate.

## Separación y validación

`graph_coloring.py` y `knapsack.py` siguen sin cambios. `combate_grupal.py` administra formaciones, objetivos, ciclos, evasión y respuestas. `combate.py` conserva los catálogos y la entrada de reglas. `dominio_combate.py` resuelve el grafo y el refuerzo. La interfaz y las capas de dibujo muestran los objetivos y sincronizan los efectos.

98 pruebas pasan, incluidas cobertura por turnos, formación, contraataques de supervivientes, evasión, victoria, derrota, acciones de apoyo, replanteo y reinicio. Se renderizaron la arena, ataque grupal, análisis y resultado. Falta comprobar fluidez y audio en una partida nativa.

## Tiempo de ejecución visible

Knapsack muestra debajo de **Sugerir con Knapsack** el tiempo de la última sugerencia. Graph Coloring muestra su tiempo debajo de **Analizar dominio** y en la vista táctica; el modo de práctica usa el mismo formato. Antes de ejecutarlos se indica **Sin ejecutar**. Se presentan milisegundos con seis decimales para no redondear a cero los cálculos pequeños.

Se usa `time.perf_counter_ns()` justo antes y después de llamar a cada función. La diferencia se divide entre 1 000 000 para obtener milisegundos. Se mide la llamada completa al algoritmo, incluida su validación interna; se excluyen preparación del catálogo, copia del grafo, construcción de aristas, validación visual posterior, búsqueda de la clique explicativa, animaciones, audio y dibujo.

Al reutilizar una coloración se conserva la medición original; abrir la vista táctica no la sustituye por un cero ni mide el coste de copiar el resultado. Una vista previa calcula y muestra su propia medición sin alterar la partida. Cada nuevo grafo invalida su medición anterior. Reiniciar o cambiar de oleada limpia la medición de Knapsack; si el dominio sigue activo, la nueva oleada obtiene una nueva medición de Graph Coloring.

Estos valores son duraciones observadas en esa ejecución, no la complejidad teórica T(n), ni un promedio de experimentos. Pueden cambiar con las entradas, la selección aleatoria y la carga del equipo. Los algoritmos originales permanecen intactos. Set Cover también está integrado como cerco defensivo y muestra el tiempo de su llamada real; su recorrido se documenta en SET_COVER.md.

Verificación actual: 98 pruebas pasan. Se revisaron renders de combate, análisis y práctica con las etiquetas de tiempo.
