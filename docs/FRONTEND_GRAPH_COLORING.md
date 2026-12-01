# Graph Coloring dentro del dominio

Desde el combate, **Expandir dominio** ejecuta el algoritmo original del compañero y reproduce inmediatamente la expansión de 4,2 segundos. Al terminar (o al omitir), la arena se transforma y aparecen áreas de energía integradas al suelo. Ya no hay preparación por turnos, escudo ni editor durante la pelea.

Cada área es un vértice. Las aristas representan interferencias entre áreas: dos zonas conectadas no pueden recibir energía simultáneamente. Cada color identifica un grupo que puede activarse a la vez. Al atacar, las zonas pulsan por grupos y una corriente converge hacia el rival antes del golpe. No se muestran letras ni conexiones de grafo sobre la arena.

Cada grupo tarda 0,38 segundos: el mínimo de colores determina el menor número de pulsos y la duración de la propagación. El golpe y el contraataque esperan a que termine. El prototipo mantiene el combate por turnos: el enemigo no obtiene acciones adicionales durante esta propagación. Por tanto, actualmente minimizar colores mejora la latencia del ataque; no cambia el número de respuestas enemigas.

**Regla provisional de balance:** dentro del dominio, el daño total de las técnicas elegidas aumenta un 25%, redondeado hacia abajo. No depende del número de colores. El enemigo contraataca normalmente si sobrevive. El dominio permanece hasta terminar o reiniciar la partida; no cuesta energía en este prototipo. Estos parámetros requieren prueba de juego: expandirlo siempre resulta ventajoso y todavía no se ha equilibrado con un coste o duración limitada.

Knapsack sigue eligiendo técnicas dentro de los 100 puntos de energía con su heurística aleatoria original. No garantiza el óptimo. El refuerzo se aplica después a la selección completa; las tarjetas indican daño base y el total junto al botón de ataque incluye el refuerzo.

Mapas fijos: Jogo, camino de cinco zonas (dos grupos); Hanami, triángulo (tres); Mahito, ciclo impar de cinco zonas (tres). El editor editable se conserva en **Práctica de Graph Coloring**, desde el menú; sus cambios no alteran los mapas de combate. Su recorrido muestra una solución final, no los intentos internos del backtracking.

## Separación de responsabilidades

- `graph_coloring.py`: algoritmo original sin cambios.
- `juego/dominio_combate.py`: mapas, grupos, tiempo de propagación y refuerzo provisional.
- `juego/combate.py`: aplicación del daño y contraataque.
- `juego/suelo_dominio.py`: áreas transparentes, pulsos y corrientes de energía.
- `juego/dominios.py`: expansión cinematográfica.
- `juego/interfaz.py`: navegación y sincronización visual y sonora.

Las pruebas verifican coloración, refuerzo fijo, propagación, reinicio, ataques inválidos, victoria, derrota, omisión y cancelación. Se revisaron renders animados; queda pendiente comprobar fluidez y audio en una partida manual.
