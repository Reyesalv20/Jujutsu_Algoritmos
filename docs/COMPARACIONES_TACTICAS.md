# Comparaciones de Set Cover y Graph Coloring

Los módulos originales `set_cover.py` y `graph_coloring.py` se conservan intactos. Cada uno se compara con una implementación independiente de una regla voraz publicada. Son dos métodos por pantalla, sin algoritmos ocultos adicionales. Los propios son exactos y las referencias son heurísticas: no se presentan como si tuvieran las mismas garantías.

## Uso en combate

- **Set Cover → Comparar algoritmos:** compara sobre el universo y patrones actuales. Cada tarjeta muestra sellos, patrones, pendientes y reservas. **Usar este plan** lleva el resultado al panel defensivo; después se debe **Desplegar cerco**. Elegirlo no gasta sellos ni turnos. Si excede la reserva, el despliegue normal lo impide; se puede volver a selección manual para cobertura parcial. No se sustituye la selección completa por una solución de máximo cubrimiento bajo presupuesto.
- **Comparar Graph Coloring:** botón superior junto a los paneles. Ambas tarjetas muestran tiempo, descargas y enemigos de cada grupo. **Usar este plan** configura el algoritmo del dominio, sin activarlo ni gastar un turno. No se permite cambiar un ciclo con descargas pendientes. La estrategia elegida se utiliza al recalcular el siguiente ciclo y al cambiar de oleada; una nueva partida vuelve al método propio.

La comparación de Graph Coloring usa el grafo almacenado del plan actual. Durante un ciclo puede incluir objetivos que murieron después de planificarlo; el grafo se actualiza a los supervivientes al preparar el siguiente ciclo. La vista táctica identifica el método utilizado: un resultado voraz solo se declara mínimo si coincide con una cota inferior demostrada por clique.

## Referencias implementadas

### Set Cover: máxima cobertura adicional

Fuente: notas de Carnegie Mellon, capítulo 24, sección 24.3.1:
https://www.cs.cmu.edu/~15850/notes/lec24.pdf

`set_cover_comunidad.py` restringe las coberturas al universo requerido, separa las rutas inalcanzables y elige repetidamente el patrón que cubre más rutas todavía pendientes. Los empates se resuelven en el orden original. Devuelve la misma estructura que el módulo propio: identificadores y rutas inalcanzables.

Garantía: si a es el número de rutas alcanzables, el número de patrones elegidos es a lo sumo H_a veces el óptimo para cubrir esas rutas (a>0), donde H_a ≤ 1+ln(a). No se promete un mínimo. Justificación: se reparte el costo de cada elección entre las rutas nuevas; para las rutas de cada conjunto óptimo los cargos suman como máximo H_a. La suma sobre los conjuntos óptimos acota el costo total.

Ejemplo externo de diferencia: A={1,2,4,5}, B={1,2,3}, C={4,5,6}. El voraz elige A, B y C; el exacto elige B y C. No se modifica una oleada para forzar esta diferencia. En el juego ambas respuestas pueden coincidir.

Con m patrones originales, q útiles, z rutas requeridas, a alcanzables y t elecciones:

- Propio: preparación O(m z+z), búsqueda O((a+1) 2^q), memoria auxiliar O(q a+z).
- Comunidad: preparación O(m z+z), búsqueda O(m a t), memoria O(m a+z); t ≤ min(m,a).

Son cotas de operaciones con hashing esperado por elemento. El universo vacío tiene salida inmediata en el propio; la adaptación voraz sigue preparando las coberturas. Los tiempos de pantalla incluyen la preparación específica de cada función.

### Graph Coloring: primer color disponible

Fuente: documentación y regla de `greedy_color` de NetworkX:
https://networkx.org/documentation/stable/_modules/networkx/algorithms/coloring/greedy_coloring.html

`graph_coloring_comunidad.py` es una adaptación independiente sin dependencia de NetworkX. Utiliza el orden de entrada, sin ordenar por grado ni recolorear; esta selección de estrategia difiere del valor por defecto `largest_first` de NetworkX. Numera colores desde 1, como el juego.

Cada vértice recibe el menor color ausente entre sus vecinos ya coloreados. Cada arista tiene extremos distintos porque el extremo procesado después evita el color del primero. Usa a lo sumo Δ+1 colores: hay como máximo Δ colores prohibidos. Esta cota no garantiza obtener χ ni un factor constante de aproximación respecto de χ.

En el camino A-B-C-D, con orden A,D,B,C, usa tres colores aunque el mínimo es dos.

Con n vértices, e aristas y grado máximo Δ:

- Propio: para k≥2, búsqueda O((Δ+1) k^n); para k=1, O(n(Δ+1)). Se suman los intentos desde 1 hasta χ, más las validaciones. Es exponencial en general, con memoria auxiliar O(n).
- Comunidad: coloreado O(n+e), memoria O(n+Δ), bajo hashing esperado. Ambos usan la validación original: O(n+e) con conjuntos de vecinos y hasta O(n+e(Δ+1)) con listas. La referencia valida una vez; el original valida también por cada k.

## Medición y presentación académica

`juego/comparacion_algoritmos.py` ejecuta ambas funciones con copias independientes de la misma entrada. Las copias y el dibujo quedan fuera del intervalo; la validación y preparación propias de cada algoritmo quedan dentro. Se alterna el orden de ejecución entre comparaciones. La vista no altera el estado del juego hasta aplicar un plan.

Una llamada por método es una demostración, no un benchmark estadístico. Repetir con la misma entrada puede devolver la misma solución: ambos son deterministas. Menos sellos o descargas es mejor calidad; menos tiempo es mayor rapidez. No hay un ganador universal.

El informe anterior compara Set Cover con Branch and Reduce y Graph Coloring mediante una llamada real a NetworkX que incluye conversión. Las mediciones de ese informe NO corresponden a estas dos adaptaciones. Hay que actualizar los métodos principales, T(n), código, fuentes y repetir las mediciones antes de atribuir resultados al juego actual. Knapsack tiene su documentación aparte en `KNAPSACK_COMPARACION.md`.
