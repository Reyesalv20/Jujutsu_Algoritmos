# Comparación de las dos heurísticas de Knapsack

En combate, abrir **Knapsack → Comparar heurísticas**. Se ejecutan ambos métodos sobre copias del mismo catálogo del personaje y capacidad 100. Cada tarjeta muestra técnicas, daño base, energía y tiempo. **Usar esta selección** aplica el resultado guardado, sin volver a ejecutar el algoritmo ni gastar un turno. Se puede ajustar manualmente antes de atacar. El dominio aumenta el daño posteriormente; los algoritmos comparan el daño base y no valoran curación o defensa.

## Algoritmos y procedencia

- **Propio:** `knapsack.py`, búsqueda aleatoria original de cien intentos, sin cambios. No garantiza el óptimo ni una razón de aproximación positiva uniforme.
- **Comunidad:** `knapsack_comunidad.py`, adaptación a nuestra interfaz de **ModifiedGreedy**, sección 1.2, teorema 1 de las notas de Chandra Chekuri (escriba Kyle Fox), curso CS 598CSC, University of Illinois, 9 de febrero de 2011: https://courses.grainger.illinois.edu/cs598csc/sp2011/Lectures/lecture_6.pdf

La referencia ordena por daño/energía, recorre sin repetir posiciones y agrega cada técnica que cabe. Compara esa selección con la técnica individual factible de mayor daño y conserva la mejor. Los empates mantienen un orden determinista. Es una implementación nuestra del algoritmo publicado, no código copiado de la universidad. No es programación dinámica ni mochila fraccionaria.

Adaptaciones de entrada: se rechazan energías o daños negativos; se excluyen las técnicas que individualmente superan la capacidad. Las técnicas de energía cero y daño positivo se incluyen siempre, antes de resolver el resto; las de daño cero se omiten. Las densidades se comparan con `Fraction` para evitar errores de redondeo.

## Garantía y complejidad

Para pesos positivos y valores no negativos, sea P el valor del prefijo anterior al primer elemento rechazado por el voraz y v el valor de ese elemento. La relajación fraccionaria da OPT ≤ P + v. La solución voraz completa vale al menos P y el mejor elemento individual vale al menos v. El resultado vale al menos max(P,v) ≥ OPT/2. Si todos caben, se alcanza OPT. Sumar los elementos gratuitos conserva la garantía para entradas con energía cero. Esta garantía corresponde a la referencia, no al método aleatorio.

Con n técnicas e I intentos:

| Método | Trabajo | Tiempo | Memoria auxiliar |
|---|---|---|---|
| Propio | Validación Θ(n); cada intento genera, convierte y evalúa hasta n posiciones | Θ(In); I=100 fijo: Θ(n) | O(min(I,2^n) n) |
| Comunidad | Validación y recorridos O(n); ordenación O(n log n) | Peor caso O(n log n); ordenación adaptativa puede mejorar en entradas ya ordenadas | O(n) |

Estas cotas usan costo unitario para operaciones numéricas y hashing esperado. `Fraction` y enteros Python tienen costos dependientes de la longitud en bits; las cotas anteriores no son un análisis de complejidad de bits. Que la búsqueda aleatoria tenga un crecimiento asintótico menor no implica que sea más rápida para ocho técnicas: ejecuta cien intentos y utiliza números aleatorios.

## Medición y límites

`Combate.comparar_knapsack` mide cada llamada con `perf_counter_ns`, excluyendo la copia del catálogo y el dibujo. Alterna cuál método corre primero en comparaciones sucesivas. La comparación no modifica vida, energía, turnos ni la selección hasta que el jugador aplica un resultado. Reiniciar o cambiar de oleada limpia los resultados.

La pantalla muestra **una medición por método**, no un benchmark estadístico. Repetir puede cambiar tiempos y el resultado aleatorio. No se calcula OPT en esa pantalla: comparar los daños entre dos heurísticas no demuestra optimalidad. Para el informe deben repetirse entradas y semillas y presentar dispersión y calidad frente a un oráculo separado. No se asegura que uno siempre gane ni se atribuyen a esta referencia los resultados antiguos obtenidos con DP.

## Verificación

Las pruebas comprueban el caso donde la mejor técnica corrige el fallo del voraz, entradas vacías, energía cero, elementos inviables, posiciones repetidas, validación y conservación de entradas. En 200 instancias pequeñas con semilla 2026 se enumera el óptimo y se verifica factibilidad y daño ≥ OPT/2. También se comprueba la medición, aplicación de ambas selecciones, limpieza y bloqueos de interfaz.

### Formas alternativas de Megumi

Megumi no puede elegir la pareja de Perros Divinos y Totalidad en el mismo turno. El adaptador ejecuta cada solver sobre dos escenarios 0/1 válidos y conserva el de mayor daño. El propio usa cien intentos por escenario; la referencia mantiene su garantía respecto del óptimo compatible. La medición incluye ambas llamadas para ambos métodos. Consulta `INVOCACIONES_MEGUMI.md` para la justificación, el efecto en T(n) y la distinción respecto del Knapsack clásico.
