# Comparaciones de Set Cover y Graph Coloring

En Set Cover se comparan dos búsquedas exactas por retroceso. El método propio prueba combinaciones de tamaño creciente y el de la comunidad usa Branch and Reduce. En Graph Coloring se compara el método propio con DSATUR con ramificación y poda. Los módulos originales `set_cover.py` y `graph_coloring.py` se conservan intactos.

## Uso en combate

- **Set Cover → Comparar algoritmos:** compara sobre el universo y patrones actuales. Cada tarjeta muestra sellos, patrones, pendientes y reservas. **Usar este resultado** lleva el resultado al panel defensivo; después se debe **Desplegar cerco**. Elegirlo no gasta sellos ni turnos. Si excede la reserva, el despliegue normal lo impide; se puede volver a selección manual para cobertura parcial. No se sustituye la selección completa por una solución de máximo cubrimiento bajo presupuesto.
- **Comparar Graph Coloring:** botón superior junto a los paneles. Ambas tarjetas muestran tiempo, descargas y enemigos de cada grupo. **Usar este resultado** configura el algoritmo del dominio, sin activarlo ni gastar un turno. No se permite cambiar un ciclo con descargas pendientes. La estrategia elegida se utiliza al recalcular el siguiente ciclo y al cambiar de oleada; una nueva partida vuelve al método propio.

La comparación de Graph Coloring usa el grafo almacenado del plan actual. Durante un ciclo puede incluir objetivos que murieron después de planificarlo; el grafo se actualiza a los supervivientes al preparar el siguiente ciclo. La vista táctica indica el método utilizado y explica cómo se demuestra el mínimo.

## Referencias implementadas

### Set Cover con Branch and Reduce

Fomin, F. V., Grandoni, F. y Kratsch, D. (2009). [A measure & conquer approach for the analysis of exact algorithms](https://doi.org/10.1145/1552285.1552286). *Journal of the ACM*, 56(5), 1–32.

`set_cover_comunidad.py` adapta el algoritmo `msc` de Minimum Set Cover. Conserva el identificador de cada patrón, limita su cobertura a las rutas requeridas y separa las inalcanzables antes de iniciar la búsqueda. Cada llamada trabaja con las rutas que aún quedan por cubrir.

1. Si no quedan rutas pendientes, devuelve una lista vacía. Si el patrón más grande cubre todo, basta uno. Si le faltan rutas y otro patrón cubre todas las que faltan, dos es el mínimo.
2. Ordena los patrones por cobertura decreciente. Descarta un patrón si otro conservado cubre todas sus rutas por el mismo coste. Entre duplicados conserva el primero.
3. Si una ruta aparece en un solo patrón, toda solución debe incluirlo. Durante el paso 2 se registran las rutas vistas y las repetidas. Los patrones con alguna ruta sin repetir son obligatorios. Se eligen juntos, se restan sus rutas de los demás y se vuelve al paso 1.
4. Elige el patrón que cubre más rutas pendientes.
5. Si cubre dos rutas, todos los patrones restantes son pares. Un patrón de una sola ruta ya habría sido dominado u obligatorio. Se representa cada ruta como vértice y cada patrón como arista. NetworkX obtiene una cobertura mínima de aristas mediante un emparejamiento máximo y añade una arista incidente por cada vértice libre.
6. Si cubre más de dos rutas, primero se prueba incluirlo. Si esa solución usa `k` patrones y cada alternativa cubre a lo sumo `b` rutas, con `k − 1` patrones se pueden cubrir como máximo `(k − 1)·b` rutas. Si son menos de las pendientes, se omite la rama de exclusión. En otro caso se prueba excluirlo y se conserva la solución más corta, prefiriendo incluirlo en caso de empate.

Las reducciones preservan el mínimo y las dos ramas abarcan todas las posibilidades. Por eso el resultado minimiza el número de sellos para cubrir las rutas alcanzables. Por ejemplo, para A = {1, 2, 4, 5}, B = {1, 2, 3} y C = {4, 5, 6}, las rutas 3 y 6 obligan a elegir B y C. Si también se pide la ruta 7, ambos métodos la devuelven como pendiente.

Las salidas anticipadas y la poda del paso 6 son optimizaciones del juego. Tanto el juego como la referencia experimental `referencia_br` implementan el caso 2-MSC de la [figura 1 del artículo](https://people.idsia.ch/~grandoni/Pubblicazioni/FGK09jacm.pdf#page=8). Son dos implementaciones del mismo algoritmo.

#### Complejidad

Para `m` patrones de entrada, `q` patrones útiles, `z` rutas requeridas y `a` alcanzables, la preparación con conjuntos cuesta O(m·(z+1) + z) en promedio. Las cotas siguientes suponen tiempo esperado constante por consulta en una tabla hash.

- El método propio usa O((a+1)·2^q) tiempo de búsqueda y O(q·a + z) espacio auxiliar.
#### Cómo obtener T(n) para Branch and Reduce

Sea `n` el número de patrones de una llamada (al inicio, `n = q`). Usamos `a` como cota del número de rutas alcanzables durante toda la búsqueda.

| Paso de `_msc` | Trabajo local | Llamadas recursivas |
|---|---|---|
| 1. Caso vacío o comprobación de uno y dos patrones | O(1) si está vacío, O(n·a) tras ordenar en otro caso | 0 |
| 2. Ordenar y eliminar dominados | O(n log n) para ordenar y O(n²·a) para comparar conjuntos | 0 |
| 3. Identificar rutas únicas y restar las coberturas obligatorias | O(n·a) | 1 si hay un obligatorio |
| 4. Tomar el primero de la lista ordenada | O(1) | 0 |
| 5. Resolver pares por emparejamiento máximo | O(n + a³) | 0 |
| 6. Preparar las dos ramas y comparar resultados | O(n·a) | 1 o 2 |

En ambas ramas desaparece el patrón elegido. Al incluirlo también pueden desaparecer otros. Por tanto, cada llamada genera a lo sumo dos subproblemas con hasta `n − 1` patrones. Una cota conservadora para entradas no vacías es

`T(0) = O(1)`

`T(n) ≤ 2T(n − 1) + O(n²·a + a³)`

El árbol tiene como máximo `2^(q+1) − 1` llamadas. Al multiplicar por el coste máximo de una llamada obtenemos **O((q²·a + a³)·2^q)**. Es una cota sencilla y holgada porque el emparejamiento solo se ejecuta en las hojas de pares. El espacio auxiliar es O(q²·a + z) por las coberturas parciales de hasta q niveles de la pila.

### Graph Coloring: DSATUR con ramificación y poda

Fuente: Brélaz (1979), método DSATUR; Brown (1972), búsqueda de coloreado cromático por ramificación.

`graph_coloring_comunidad.py` es una implementación independiente, sin dependencia de NetworkX. Primero calcula una cota superior con DSATUR: en cada paso elige el vértice con más colores distintos entre sus vecinos ya coloreados y desempata por grado. Después calcula una cota inferior con un clique maximal voraz. Si ambas coinciden, la solución es óptima. Si no, pre-colorea el clique y ejecuta una búsqueda por ramificación y poda que solo explora colores capaces de mejorar la mejor solución conocida. Numera colores desde 1, como el juego.

La búsqueda es exacta: enumera coloraciones válidas y descarta las ramas que no pueden mejorar el resultado. En las pruebas del informe (84 grafos aleatorios, de 4 a 16 vértices) obtuvo el número cromático en todos los casos.

Con n vértices y e aristas:

- Propio: para k≥2, búsqueda O((Δ+1) k^n); para k=1, O(n(Δ+1)). Se suman los intentos desde 1 hasta χ, más las validaciones. Es exponencial en general, con memoria auxiliar O(n).
- Comunidad: cota superior DSATUR O(n²+e) y memoria O(n+e). La búsqueda con poda es exponencial en el peor caso, sin cota polinomial demostrada para esta variante.

## Medición y presentación académica

`juego/comparacion_algoritmos.py` ejecuta ambas funciones con copias independientes de la misma entrada. Las copias y el dibujo quedan fuera del intervalo; la validación y preparación propias de cada algoritmo quedan dentro. Se alterna el orden de ejecución entre comparaciones. La vista no altera el estado del juego hasta aplicar un plan.

La pantalla mide una llamada por método. En Set Cover se espera un empate en sellos, aunque los patrones elegidos pueden variar. Los tiempos dependen de la instancia y de cada ejecución.

Las mediciones de Set Cover de la revisión `47e226a` corresponden al algoritmo anterior de la comunidad. Para obtener tablas y figuras de Branch and Reduce, genera datos nuevos con `python work/benchmark_jujutsu.py --out resultados` (semilla 42). Usa esa carpeta como entrada de `work/tablas_benchmark.py` y `work/figuras_informe.py`. El juego y el benchmark usan NetworkX. Las gráficas requieren además Matplotlib.

Knapsack tiene su documentación aparte en [KNAPSACK_COMPARACION.md](KNAPSACK_COMPARACION.md).
