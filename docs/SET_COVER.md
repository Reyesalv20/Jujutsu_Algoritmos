# Set Cover

## Contrato

`resolver_set_cover(zonas_requeridas, ataques)` recibe un conjunto de identificadores de zona y un diccionario que asocia cada identificador de ataque con el conjunto de zonas que alcanza. Los identificadores son cadenas. Devuelve `(ids_ataques_elegidos, zonas_sin_cubrir)` como lista de identificadores distintos y conjunto de zonas pendientes. Los ataques tienen el mismo coste y la función trabaja con conjuntos nuevos, de modo que conserva las entradas.

Con un universo vacío devuelve `([], set())`. Si la unión de todos los ataques deja zonas requeridas fuera, elige la menor cantidad de ataques que cubre todas las zonas alcanzables y devuelve las restantes como pendientes. Si ningún ataque cubre una zona requerida, devuelve la lista vacía y todas las zonas requeridas como pendientes.

## Búsqueda y garantía

1. Se intersecta la cobertura de cada ataque con las zonas requeridas, se descartan las coberturas vacías y se calcula la unión de las restantes. Las zonas requeridas que quedan fuera de esa unión son inalcanzables.
2. Como en el algoritmo original, la función recursiva prueba combinaciones de un tamaño fijo. Al elegir un ataque, quita de las pendientes las zonas que cubre y avanza al siguiente índice. Así evita elegir un ataque dos veces y probar permutaciones de la misma combinación.
3. La búsqueda empieza con un ataque y aumenta el tamaño hasta encontrar una combinación que cubra toda la unión alcanzable. El primer tamaño que funciona es óptimo porque se agotaron las combinaciones más pequeñas. Si hay varios óptimos, se devuelve el primero según el orden del diccionario.

El método es exacto. Usa el `set` de Python para representar la cobertura y conserva la búsqueda por retroceso del ejemplo original. Con `n` ataques útiles y `z` zonas requeridas, el peor caso toma `O(z · 2ⁿ)` después de preparar las coberturas. Para un tamaño objetivo `k`, cada prefijo de longitud `d` usa los primeros `n - k + d` ataques, de modo que quedan suficientes índices para completar la selección. Al sumar por profundidad hay a lo sumo `C(n + 1, k)` llamadas y, al sumar por tamaño, a lo sumo `2ⁿ⁺¹`. Cada llamada opera sobre hasta `z` zonas. El espacio auxiliar es `O(n · z + z)` por las coberturas guardadas y los conjuntos pendientes en la pila. El crecimiento exponencial y la profundidad de la pila limitan las instancias grandes.

## Algoritmo de la comunidad

`resolver_set_cover_comunidad(zonas_requeridas, ataques)` en `set_cover_comunidad.py` respeta el mismo contrato. Usa **Branch and Reduce**, una búsqueda por retroceso que elimina patrones dominados, selecciona los obligatorios y compara incluir o excluir el patrón que cubre más zonas pendientes. Cuando solo quedan pares, resuelve el caso 2-MSC mediante una cobertura mínima de aristas con NetworkX. Ambos algoritmos devuelven el mismo número mínimo de patrones y las mismas zonas inalcanzables. Los identificadores elegidos pueden variar si hay varios óptimos.

En **Set Cover → Comparar algoritmos** se pueden medir las dos búsquedas y aplicar cualquiera de los planes. La [comparación táctica](COMPARACIONES_TACTICAS.md) explica la fuente, la garantía y la complejidad de la adaptación.

## Ejecución

Desde la raíz del proyecto, `python set_cover.py` ejecuta el ejemplo de las indicaciones, con resultado `(['corte_norte', 'corte_sur'], set())`. Con `python -m unittest discover -s tests -v` se ejecutan las pruebas. El ejemplo original también está entre las pruebas. Sus conjuntos segundo y tercero cubren las ocho zonas, y ninguno las cubre por sí solo.

## Medición reproducible

El siguiente código mide únicamente la función. Reporta la mediana de cinco lotes de 1 000 llamadas, en segundos por llamada. Los casos son deterministas y se preparan antes de medir.

```python
from statistics import median
from timeit import repeat

from set_cover import resolver_set_cover

casos = {
    "indicaciones": (
        set("ABCDE"),
        {"norte": set("ABC"), "sur": set("CDE"), "centro": set("BD")},
    ),
    "original": (
        set("12345678"),
        {"primero": set("1235"), "segundo": set("3467"),
         "tercero": set("1258"), "cuarto": {"8"}},
    ),
    "parcial": (set("ABC"), {"norte": {"A"}, "sur": {"B"}, "centro": set("AB")}),
    "disjuntos": (set("ABCDEFGHIJ"), {zona: {zona} for zona in "ABCDEFGHIJ"}),
}

for caso, (zonas, ataques) in casos.items():
    elegidos, pendientes = resolver_set_cover(zonas, ataques)
    tiempos = repeat(lambda: resolver_set_cover(zonas, ataques), repeat=5, number=1000)
    segundos = median(tiempos) / 1000
    print(caso, len(zonas), len(ataques), len(elegidos), sorted(pendientes), f"{segundos:.9f}")
```

| Caso | Zonas | Ataques disponibles | Segundos por llamada (Python 3.14.8) | Ataques elegidos | Pendientes | Referencia exacta |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Indicaciones | 5 | 3 | 0.000014810 | 2 | Ninguna | 2 |
| Original | 8 | 4 | 0.000025128 | 2 | Ninguna | 2 |
| Parcial | 3 | 3 | 0.000011145 | 1 | C | 1 para cubrir A y B. C es inalcanzable. |
| Disjuntos | 10 | 10 | 0.001826901 | 10 | Ninguna | 10, uno por zona |

En los dos primeros casos, ningún ataque cubre todas las zonas y existe una pareja que sí las cubre. En el parcial, `centro` cubre las dos zonas alcanzables. En el disjunto, quitar cualquiera de los diez ataques deja su zona pendiente. Los tiempos corresponden a una ejecución local y pueden variar entre equipos.

## Integración en el videojuego: cerco de contención

El módulo del compañero ya está integrado en el combate tras el merge `ba2d18e`. Su estrategia exacta se conserva intacta. `juego/cobertura.py` adapta y valida la salida; `juego/vista_cobertura.py` presenta el plan y los efectos. Las reglas de recursos y protección viven en `juego/combate_grupal.py`.

### Modelo y objetivo

- Universo: rutas de contraataque de los enemigos vivos, identificadas con sus nombres.
- Conjuntos disponibles: seis patrones geométricos de barrera (norte, sur, oeste, este, central y exterior). Cada patrón enlaza sectores concretos de la formación y muestra las maldiciones que protege. Las coberturas se superponen y cambian entre formaciones; norte y sur no son filas completas.
- Objetivo: cubrir el universo usando el menor número de patrones, todos con el mismo coste de un sello.

Los patrones son recursos tácticos del prototipo, no técnicas canónicas nuevas de Gojo, Sukuna o Megumi. No se altera el daño de sus técnicas ni se convierten los colores de Graph Coloring en defensa.

### Recorrido en pantalla

1. Abrir **Set Cover** durante una oleada.
2. Pulsar **Optimizar con Set Cover**. Se muestran los patrones elegidos, rutas cubiertas y pendientes, coste y tiempo de ejecución.
3. También se puede seleccionar manualmente una cobertura parcial. Una selección manual no se presenta como óptima.
4. Pulsar **Desplegar cerco**. Se gastan los sellos y la pantalla vuelve a Knapsack; los escudos indican qué rutas están preparadas.
5. Elegir técnicas y ejecutar una acción ofensiva. Tras el ataque, el cerco intercepta la respuesta de los enemigos cubiertos que hayan sobrevivido. Las rutas no cubiertas responden normalmente; la defensa de técnicas se aplica al daño restante.
6. La protección se consume con esa acción ofensiva, incluso si el ataque fue esquivado. No se activa ni consume con un turno solo de curación o defensa.

Hay **cuatro sellos para todo el encuentro**, un coste de un sello por patrón y **una activación por oleada**. Conservar patrones permite reservar recursos para fases posteriores. Con todos los enemigos vivos, la primera oleada requiere dos patrones, la segunda tres y el jefe uno. Norte y sur juntos no cubren ninguna de las dos oleadas completas. Las bajas reducen el universo y pueden cambiar el mínimo. Los cuatro sellos no alcanzan para proteger por completo todas las fases: se puede reservar el cerco, esperar a reducir enemigos o desplegar cobertura parcial manual. No hay cobertura activada hasta confirmar el despliegue. Un plan vacío, obsoleto, inválido o por encima del presupuesto no gasta recursos.

Al avanzar de oleada se limpia el cerco anterior y se conservan los sellos restantes. Reiniciar restaura los cuatro sellos. El plan usado puede consultarse, pero se distingue **preparado** de **consumido**: un cerco agotado no vuelve a dibujar escudos activos. No se puede editar o desplegar durante una animación, una expansión, el análisis táctico o una partida terminada.

### Medición y garantías

La duración se mide con `perf_counter_ns()` alrededor de la llamada real a `resolver_set_cover`, antes de validar su salida y dibujar la interfaz. Se presenta en milisegundos con seis decimales. El tiempo no incluye las animaciones, la construcción de patrones ni el dibujo.

Una solución parcial informa las rutas pendientes; no se muestra como cobertura completa. El algoritmo exacto minimiza el número de conjuntos para cubrir las rutas alcanzables, según su contrato original. La protección no requiere desplegar el dominio ofensivo.

### Relación entre los tres algoritmos

| Algoritmo | Decisión | Consecuencia |
|---|---|---|
| Knapsack | Qué técnicas usar bajo el límite de energía | Daño base de la acción |
| Graph Coloring | Qué objetivos pueden recibir una misma descarga | Grupos ofensivos por turno dentro del dominio |
| Set Cover | Qué patrones cubren las rutas enemigas | Protección de una acción ofensiva con el mínimo gasto de sellos |

### Validación posterior al merge

98 pruebas pasan. Incluyen las ocho pruebas originales del compañero, las mediciones, la cobertura manual y exacta, la protección parcial y completa, consumo de un solo uso, recursos compartidos, reinicio, cambios de oleada y recorrido de la interfaz. Se simularon victorias usando los tres algoritmos con Gojo, Sukuna y Megumi. Se renderizaron el panel y la intercepción. Falta verificar fluidez y audio en una partida de escritorio.
