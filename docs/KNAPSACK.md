# Cómo explicar mi función

## Qué problema resuelve

Cada técnica es un objeto; su energía es el peso y su daño es el valor. Buscamos el mayor daño sin superar la energía. Es Knapsack 0/1 porque una técnica puede elegirse una vez o no elegirse dentro de cada turno.

## Cambios respecto al archivo original

El código está dentro de `resolver_knapsack(tecnicas, energia_maxima)`. Los datos y los print ya no se ejecutan al importar el archivo. La función entrega tres resultados mediante return para que main.py los utilice. Conservamos las banderas aleatorias y el diccionario de combinaciones visitadas. Inicializamos la mejor solución como la selección vacía, válida incluso si ninguna técnica cabe. El diccionario solo registra que una combinación ya se evaluó; no necesitamos almacenar todo su resultado.

## Recorrido del código

1. `import random` permite generar las banderas.
2. `def` define una función: recibe los datos del juego sin depender de variables globales.
3. Las validaciones rechazan energía o daño negativos con ValueError.
4. `combinaciones_probadas = {}` crea un diccionario vacío.
5. La mejor selección empieza vacía, con daño y energía cero.
6. `range(100)` repite hasta 100 intentos; no son necesariamente 100 combinaciones distintas.
7. El primer for genera un 0 o 1 por técnica. `append` añade cada bandera a una lista.
8. `tuple(banderas)` convierte la lista en una tupla que puede usarse como clave del diccionario.
9. `if clave in ...` detecta repeticiones. `continue` pasa al siguiente intento. Registrar True marca la combinación como visitada.
10. Los acumuladores vuelven a cero para evaluar cada combinación nueva de forma independiente.
11. `range(len(tecnicas))` recorre las posiciones. Una bandera igual a 1 selecciona esa técnica.
12. `+=` suma energía o daño al acumulador. `append` guarda el nombre seleccionado.
13. La condición con `and` exige energía válida y daño mayor que el mejor encontrado. En empate se conserva la selección anterior.
14. `return` devuelve los nombres, el daño y la energía, en ese orden.

## Ejemplo manual

Para Azul, Rojo, Golpe reforzado y Púrpura, las banderas (1, 1, 1, 0) producen 95 de energía y 155 de daño. (0, 1, 0, 1) produce 125 de energía: se descarta aunque su daño sea mayor.

## Qué sí puedo afirmar

Es una búsqueda aleatoria para el problema Knapsack, no una solución exacta. Puede generar repeticiones y omitir la mejor combinación. El diccionario evita recalcular una combinación repetida; no impide generarla otra vez. Cuatro técnicas tienen 2**4 = 16 subconjuntos, incluido el vacío.

Con n técnicas y k intentos, el tiempo esperado es O(k*n), suponiendo búsquedas de diccionario con costo esperado y considerando el recorrido de las claves. El espacio es O(min(k, 2**n)*n) por las tuplas guardadas. Las mejoras futuras deben comparar calidad y costo: enumeración completa para casos pequeños o programación dinámica si los requisitos lo permiten.

## Separación entre algoritmo y juego

Knapsack propone el ataque; main.py aplica el daño y controla los turnos. Las reglas del enemigo son provisionales y todavía no representan uno de los algoritmos de las compañeras.
