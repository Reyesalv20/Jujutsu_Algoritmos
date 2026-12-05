# Indicaciones para integrar los algoritmos del equipo

**Proyecto:** Jujutsu Kaisen: Domain Clash  
**Entrega prevista:** 10 de diciembre de 2026  
**Propósito:** adaptar los algoritmos que cada integrante ya desarrolló para conectarlos al videojuego y poder explicar y comparar sus resultados.

## 1. Estado actual del proyecto

Actualizado tras la integración de Set Cover (merge `ba2d18e`). Los tres módulos están conectados:

- Knapsack conserva la heurística aleatoria de Ruth y su contrato de técnicas, daño y energía.
- Graph Coloring conserva el backtracking exacto, con colores enteros desde 1, y organiza descargas ofensivas por grupos.
- Set Cover conserva la búsqueda exacta del compañero, obtiene el mínimo de patrones y permite preparar un cerco para interceptar rutas enemigas.

La interfaz incluye el encuentro de Geto con dos oleadas, el encuentro alternativo de maldiciones y mediciones de los tres algoritmos. Consulta SET_COVER.md, GETO.md y FRONTEND_GRAPH_COLORING.md para las reglas implementadas. Las secciones siguientes conservan las propuestas y la lista de entrega originales como referencia del equipo; los contratos efectivos son los de los módulos ya integrados.

## 2. Distribución de archivos

| Responsable | Problema | Archivo principal | Documentación propia |
| --- | --- | --- | --- |
| Ruth | Knapsack 0/1 | `knapsack.py` | `docs/KNAPSACK.md` |
| Compañero/a 1 | Set Cover | `set_cover.py` | `docs/SET_COVER.md` |
| Compañero/a 2 | Graph Coloring | `graph_coloring.py` | `docs/GRAPH_COLORING.md` |

Se propone mantener los módulos en la raíz, como el Knapsack actual, para facilitar los imports. Cada integrante puede añadir pruebas en su propio archivo: `tests/test_set_cover.py` o `tests/test_graph_coloring.py`.

`main.py` inicia la aplicación. La pantalla está en `juego/interfaz.py`; las reglas, en `juego/combate.py`. Ruth coordinará los cambios de integración en esos archivos para evitar conflictos.

Los contratos siguientes son **propuestas de integración**. Si sus funciones actuales usan otra estructura, compartan su contrato real y acordaremos un adaptador pequeño. No cambien su estrategia únicamente para ajustarse a la interfaz.

## 3. Compañero/a 1: Set Cover

### Qué representa en el juego

El campo contiene zonas que deben quedar cubiertas. Cada ataque de dominio alcanza un subconjunto de zonas. El objetivo es elegir la **menor cantidad de ataques** que cubra todas las zonas requeridas.

En esta primera versión todos los ataques cuentan igual: no estamos minimizando energía ni daño. Si su algoritmo resuelve cobertura con costes, avisen para distinguir esa variante.

### Función propuesta

```python
def resolver_set_cover(zonas_requeridas, ataques):
    # Retorna: (ids_ataques_elegidos, zonas_sin_cubrir)
    ...
```

**Entrada de ejemplo:**

```python
zonas_requeridas = {"A", "B", "C", "D", "E"}

ataques = {
    "corte_norte": {"A", "B", "C"},
    "corte_sur": {"C", "D", "E"},
    "corte_centro": {"B", "D"},
}
```

**Una salida óptima para ese ejemplo:**

```python
(["corte_norte", "corte_sur"], set())
```

Los dos ataques cubren las cinco zonas; ninguno de los ataques disponibles las cubre por sí solo. Por eso dos es el mínimo en este caso.

### Acuerdos de datos

- Las zonas y los ataques se identifican con cadenas de texto únicas.
- La lista devuelta contiene identificadores presentes en `ataques`, sin repetirlos.
- `zonas_sin_cubrir` es exactamente la diferencia entre las zonas requeridas y la unión cubierta por los ataques elegidos.
- Las zonas que un ataque alcance fuera del conjunto requerido no cuentan para el objetivo.
- Si no existen zonas requeridas, devolver `([], set())`.
- Si no se pueden cubrir todas, devolver la selección que se haya encontrado y las zonas pendientes; no indicar éxito.
- Una selección incompleta producida por una heurística no demuestra por sí sola que la instancia sea imposible.

### Qué deben entregar

1. Su función dentro de `set_cover.py`, sin depender del videojuego.
2. Un ejemplo completo bajo `if __name__ == "__main__":`.
3. Una explicación de cómo eligen ataques, cómo se detienen y qué ocurre si falta cobertura.
4. Indicar si su estrategia es exacta o heurística y si tiene alguna garantía demostrada.
5. Pruebas y resultados de tiempo y calidad para el informe.

### Qué mostrará la interfaz cuando lo conectemos

Las zonas del campo, los ataques elegidos, la cantidad usada y las zonas pendientes. La cobertura se representará con colores o resaltados. El éxito del desafío exige cubrir todas las zonas requeridas.

## 4. Compañero/a 2: Graph Coloring

### Qué representa en el juego

Cada zona es un vértice. Una arista indica que dos zonas tienen un conflicto y **no pueden compartir color o tipo de energía**. El objetivo es obtener una coloración válida e intentar usar la menor cantidad de colores.

Una coloración válida no es necesariamente mínima. Usar menos colores solo cuenta como mejora si se siguen respetando todas las aristas.

### Función propuesta

```python
def resolver_coloreado(grafo):
    # Retorna: (color_por_zona, cantidad_colores)
    ...
```

**Entrada de ejemplo:**

```python
grafo = {
    "A": {"B"},
    "B": {"A", "C"},
    "C": {"B"},
}
```

**Una salida óptima para ese ejemplo:**

```python
({"A": 0, "B": 1, "C": 0}, 2)
```

A y C pueden compartir color porque no están conectados. B debe usar otro. Como existe al menos una arista, un solo color no basta.

### Acuerdos de datos

- Usar un grafo no dirigido representado mediante un diccionario de vecinos.
- Todos los vértices deben aparecer como claves, incluso los aislados.
- Las conexiones deben ser simétricas: si A tiene a B como vecino, B debe tener a A.
- Rechazar con `ValueError` vértices vecinos inexistentes, conexiones asimétricas o aristas de una zona consigo misma. Documentar si su módulo actual aplica otra política para adaptar la entrada.
- Devolver un color entero no negativo para cada vértice.
- Dos vértices unidos por una arista deben tener colores diferentes.
- `cantidad_colores` debe coincidir con la cantidad de valores de color distintos utilizados.
- Para un grafo vacío, devolver `({}, 0)`.
- Si hay aleatoriedad u órdenes de visita variables, puede haber diferentes salidas igualmente válidas.

### Qué deben entregar

1. Su función dentro de `graph_coloring.py`, sin depender del videojuego.
2. Un ejemplo completo bajo `if __name__ == "__main__":`.
3. Una explicación del orden de visita, la asignación de colores y el criterio de parada.
4. Indicar si encuentran el mínimo exacto o solamente una coloración heurística.
5. Pruebas y resultados de tiempo y calidad para el informe.

### Qué mostrará la interfaz cuando lo conectemos

El grafo del escenario, un color por zona, la cantidad de colores y cualquier conflicto detectado. Los números de color se convertirán en colores visuales; no deben devolver códigos gráficos ni objetos de Tkinter.

## 5. Reglas comunes de programación

- El módulo debe poder importarse sin abrir ventanas, reproducir audio, imprimir resultados ni solicitar `input()`.
- Los ejemplos y los `print` de demostración deben ir bajo `if __name__ == "__main__":`.
- Recibir entradas por parámetros y devolver resultados con `return`.
- Evitar modificar las colecciones de entrada; si necesitan cambiarlas, trabajar sobre copias.
- No depender de variables del frontend, imágenes, archivos de música ni nombres de personajes.
- No modificar `knapsack.py` ni el archivo del otro integrante.
- Documentar dependencias adicionales antes de incorporarlas.
- Registrar las semillas utilizadas si el algoritmo es aleatorio. No fijar una semilla global al importar el módulo.
- En caso de empate, se aceptan soluciones distintas que cumplan las restricciones y tengan el mismo valor objetivo.

## 6. Pruebas mínimas y experimentos

| Set Cover | Graph Coloring |
| --- | --- |
| Universo vacío | Grafo vacío |
| Un ataque cubre todo | Un vértice aislado |
| Se necesitan varios ataques | Camino de tres vértices |
| Existe una zona sin cobertura posible | Triángulo: requiere tres colores |
| Ataques redundantes o sin cobertura útil | Componentes desconectados |
| Varias soluciones con igual tamaño | Entradas inválidas y conflictos |

Las pruebas deben comprobar las restricciones, no solo comparar una lista o diccionario con una salida fija. Si hay varios óptimos, todos son aceptables.

Para el análisis académico, cada integrante debe preparar casos pequeños donde se conozca el óptimo y comparar su estrategia con un enfoque exacto. Si aún no tienen ese enfoque, indíquenlo como tarea pendiente. No presentar una heurística como exacta ni atribuirle una garantía de aproximación sin justificarla.

Registrar, como mínimo:

| Dato | Set Cover | Graph Coloring |
| --- | --- | --- |
| Tamaño | Zonas y ataques disponibles | Vértices y aristas |
| Tiempo | Segundos de ejecución | Segundos de ejecución |
| Calidad | Ataques utilizados y zonas pendientes | Colores utilizados y conflictos |
| Referencia | Óptimo conocido para instancias pequeñas | Óptimo conocido para instancias pequeñas |
| Repetibilidad | Identificador del caso, método y semilla si aplica | Identificador del caso, método y semilla si aplica |

Medir el algoritmo sin incluir la creación de la ventana, los dibujos, las animaciones ni la música. Usar los mismos datos para comparar métodos y repetir ejecuciones cuando corresponda. Separar los casos inválidos de los resultados válidos aunque parezcan usar menos ataques o colores.

## 7. Integración de los tres módulos

1. Recibir los módulos y ejecutar sus ejemplos individualmente.
2. Acordar o adaptar los contratos de entrada y salida.
3. Validar las salidas antes de mostrarlas como soluciones correctas.
4. Conectar Set Cover a su pestaña: mostrar ataques, cobertura y zonas pendientes.
5. Conectar Graph Coloring a su pestaña: dibujar colores y señalar conflictos.
6. Probar cada módulo por separado y después en la misma aplicación.
7. Acordar con el equipo qué consecuencia tendrá cada desafío dentro de la partida.

**Consecuencias implementadas:** Set Cover permite preparar cobertura defensiva por una acción ofensiva, con un presupuesto de sellos; Graph Coloring organiza qué enemigos reciben cada descarga del dominio. Las reglas concretas y sus adaptaciones de diseño están documentadas en SET_COVER.md y GETO.md.

No convertir arbitrariamente un número de color en daño ni usar la cantidad de ataques como energía. Cada problema debe conservar su definición. Los tres algoritmos deben seguir pudiendo ejecutarse sin la interfaz.

Las búsquedas exactas grandes pueden tardar mucho; primero usaremos ejemplos pequeños para la demo y ejecutaremos los experimentos grandes por separado, sin bloquear la ventana.

## 8. Trabajo con Git y GitHub

Actualmente existen `main` y `codex/prototipo-juego`. La rama de integración `Desarrollo` y las ramas individuales del plan todavía no se han creado en este repositorio.

Antes de crear ramas, Ruth debe compartir mediante commit y push la versión base acordada. Cada integrante comienza desde ese mismo commit. Si tienen cambios locales en su copia, guárdenlos antes de cambiar de rama.

Mientras usamos la base actual, los comandos propuestos son:

**Set Cover:**

```sh
git fetch origin
git switch -c feature/set-cover origin/codex/prototipo-juego
```

**Graph Coloring:**

```sh
git fetch origin
git switch -c feature/graph-coloring origin/codex/prototipo-juego
```

Si la rama personal ya existe, usar `git switch` con su nombre, sin `-c`. Si el equipo adopta `Desarrollo`, las ramas futuras deben partir de esa base compartida en lugar de la rama del prototipo.

Cada integrante hace commits de su propio trabajo y abre un Pull Request hacia la rama de integración acordada. Revisaremos e integraremos una entrega a la vez. No hacer merges sin revisión y autorización del equipo. No ejecutar `reset --hard` ni reemplazar archivos del otro integrante para resolver conflictos.

## 9. Lista de entrega para cada compañero/a

- [ ] Módulo que se importa sin efectos secundarios.
- [ ] Función y formato de entrada/salida documentados.
- [ ] Ejemplo ejecutable con resultado esperado o propiedades esperadas.
- [ ] Casos normales, vacíos e inválidos comprobados.
- [ ] Explicación paso a paso y análisis de complejidad de su implementación.
- [ ] Clasificación como exacto o heurístico y limitaciones reconocidas.
- [ ] Comparación con resultados óptimos en casos pequeños.
- [ ] Mediciones reproducibles de tiempo y calidad.
- [ ] Rama propia con commits y Pull Request para revisar.

**Prioridad inmediata:** entregar la función que ya tienen, un ejemplo y su contrato actual. Después conectaremos el resultado a la pestaña correspondiente; los experimentos y el informe avanzan en paralelo.
