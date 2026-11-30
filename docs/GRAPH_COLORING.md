# Graph Coloring

Módulo: `graph_coloring.py`. Pruebas: `tests/test_graph_coloring.py`.

## Qué resuelve

Asigna un color entero a cada zona de un grafo de forma que dos zonas conectadas nunca compartan color, usando el menor número posible de colores.

## Contrato

```python
from graph_coloring import resolver_coloreado

coloracion, cantidad = resolver_coloreado(grafo)
# coloracion: {zona: color}, con colores enteros 1..cantidad
# cantidad:   número de colores distintos usados
```

- El grafo es no dirigido y se representa con un diccionario de vecinos: `{zona: [vecinos]}`. Los vecinos pueden darse como lista o como conjunto.
- Todos los vértices deben aparecer como claves, también los aislados.
- `validar_grafo` lanza `ValueError` si hay un vecino inexistente, una conexión asimétrica o una zona conectada consigo misma. Ninguna de estas entradas se corrige en silencio.
- Grafo vacío: `({}, 0)`.

## Funciones del módulo

| Función | Papel |
| --- | --- |
| `resolver_coloreado(grafo)` | Punto de entrada. Busca el mínimo número de colores. |
| `backtracking(grafo, k)` | Decide si existe coloración con `k` colores. Devuelve la coloración o `None`. |
| `validar_grafo(grafo)` | Comprueba la forma del grafo antes de resolverlo. |
| `_validar_k(k)` | Comprueba que `k` sea un entero no negativo. Uso interno. |

## Paso a paso

1. **Validación.** `validar_grafo` recorre todas las aristas y comprueba vecinos, autoaristas y simetría.
2. **Orden de visita.** Los vértices se procesan en el orden de las claves del diccionario. No hay reordenamiento por grado ni otra heurística.
3. **Prueba de un número de colores.** Para `k = 1, 2, …, n` (con `n` el número de vértices) se llama a `backtracking(grafo, k)`.
4. **Búsqueda en profundidad.** Para el vértice `i`, se prueban los colores `1..k` en orden. Un color se acepta si ningún vecino ya coloreado lo tiene. Después se desciende al vértice `i+1`. Si ninguna opción lleva a una solución completa, se deshace la asignación del vértice `i` (retroceso) y se prueba el siguiente color.
5. **Criterio de parada.** `backtracking` termina cuando todos los vértices tienen color (éxito) o cuando se agotan todas las opciones del primer vértice (no existe coloración con `k` colores).
6. **Resultado.** El primer `k` que devuelve una coloración es el número cromático. Se devuelve esa coloración y `cantidad` se calcula como la cantidad de valores distintos usados. Si `k = n` siempre hay solución, por lo que la línea `RuntimeError` del código es inalcanzable para entradas válidas.

Ejemplo con un triángulo `A-B-C`:

- `k = 1` falla: `A` toma 1 y `B` no puede tomar 1.
- `k = 2` falla: tras `A=1`, `B=2`, `C` no tiene color libre.
- `k = 3` tiene éxito: `{'A': 1, 'B': 2, 'C': 3}`, con `cantidad = 3`.

## Clasificación

**Exacto.** Para cada `k` la búsqueda examina todas las coloraciones posibles con esos colores, salvo las que ya violan una arista. Como `k` crece desde 1, el primer `k` con solución es el mínimo. Por eso el resultado es el número cromático y no una aproximación.

No hay garantía de aproximación porque no es una heurística.

## Complejidad

Sea `n` el número de vértices, `m` el número de aristas y `Δ` el grado máximo.

- **Validación:** `O(n + m)`.
- **Una llamada a `backtracking(grafo, k)`:** en el peor caso explora hasta `O(k^n)` nodos del árbol de búsqueda. Cada nodo cuesta `O(Δ)` para comprobar sus vecinos.
- **`resolver_coloreado`:** suma las búsquedas para `k = 1..χ`, donde `χ` es el número cromático. Para `k < χ` cada búsqueda falla y puede explorar todo su árbol. En el peor caso el coste total es exponencial en `n`.
- **Memoria:** `O(n)` para la coloración y la pila de recursión, que tiene profundidad `n`.

Esta complejidad es inherente al problema: el coloreado con `k ≥ 3` colores es NP-completo, y no se conoce un algoritmo polinomial exacto.

## Limitaciones

- El tiempo crece muy rápido con `n`. Los grafos grandes o muy densos pueden tardar demasiado.
- No se aplica poda más allá de la comprobación de vecinos. No hay cotas ni ordenamiento de vértices o colores.
- Los grafos desconectados se resuelven como un único problema, sin separar componentes.
- El resultado no es único: puede haber varias coloraciones óptimas, y el módulo devuelve una de ellas.

## Pruebas

`python -m unittest tests.test_graph_coloring` ejecuta 16 pruebas. Cubren:

- Casos normales: vértice aislado, camino, triángulo, ciclo par, componentes desconectadas.
- Caso vacío: `({}, 0)`.
- Entradas inválidas: no diccionario, vecino inexistente, asimetría, autoarista, `k` negativo.
- Comparación con fuerza bruta en 60 grafos aleatorios de hasta 6 vértices, con semilla fija.

Las pruebas comprueban restricciones (la coloración es válida y la cantidad es mínima), no salidas fijas. La validez se comprueba con un ayudante local `verificar` en las pruebas.

## Pendiente

- Mediciones de tiempo para grafos de distintos tamaños y densidades.
- Comparación con una heurística greedy. Se eliminó del módulo; si se reintroduce, debe quedar documentada como heurística y no como exacta.
- Un contraejemplo verificado donde greedy use más colores que el óptimo.
