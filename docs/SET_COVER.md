# Set Cover

## Contrato

`resolver_set_cover(zonas_requeridas, ataques)` recibe un conjunto de identificadores de zona y un diccionario que asocia cada identificador de ataque con el conjunto de zonas que alcanza. Los identificadores son cadenas. Devuelve `(ids_ataques_elegidos, zonas_sin_cubrir)` como lista de identificadores distintos y conjunto de zonas pendientes. Los ataques tienen el mismo coste y la función trabaja con conjuntos nuevos, de modo que conserva las entradas.

Con un universo vacío devuelve `([], set())`. Si la unión de todos los ataques deja zonas requeridas fuera, elige la menor cantidad de ataques que cubre todas las zonas alcanzables y devuelve las restantes como pendientes. Si ningún ataque cubre una zona requerida, devuelve la lista vacía y todas las zonas requeridas como pendientes.

## Búsqueda y garantía

1. Se intersecta la cobertura de cada ataque con las zonas requeridas, se descartan las coberturas vacías y se calcula la unión de las restantes. Las zonas requeridas que quedan fuera de esa unión son inalcanzables.
2. Como en el algoritmo original, la función recursiva prueba combinaciones de un tamaño fijo. Al elegir un ataque, quita de las pendientes las zonas que cubre y avanza al siguiente índice. Así evita elegir un ataque dos veces y probar permutaciones de la misma combinación.
3. La búsqueda empieza con un ataque y aumenta el tamaño hasta encontrar una combinación que cubra toda la unión alcanzable. El primer tamaño que funciona es óptimo porque se agotaron las combinaciones más pequeñas. Si hay varios óptimos, se devuelve el primero según el orden del diccionario.

El método es exacto. Usa el `set` de Python para representar la cobertura y conserva la búsqueda por retroceso del ejemplo original. Con `n` ataques útiles y `z` zonas requeridas, el peor caso toma `O(z · 2ⁿ)` después de preparar las coberturas. Para un tamaño objetivo `k`, cada prefijo de longitud `d` usa los primeros `n - k + d` ataques, de modo que quedan suficientes índices para completar la selección. Al sumar por profundidad hay a lo sumo `C(n + 1, k)` llamadas y, al sumar por tamaño, a lo sumo `2ⁿ⁺¹`. Cada llamada opera sobre hasta `z` zonas. El espacio auxiliar es `O(n · z + z)` por las coberturas guardadas y los conjuntos pendientes en la pila. El crecimiento exponencial y la profundidad de la pila limitan las instancias grandes.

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
