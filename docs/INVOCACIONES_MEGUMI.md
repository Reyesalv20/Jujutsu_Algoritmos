# Megumi: combos de acciones y formas alternativas

## Comportamientos investigados

- Los Perros Divinos originales son blanco y negro. El blanco muere; el negro hereda su poder y puede adoptar Totalidad. Totalidad se caracteriza especialmente por velocidad y garras capaces de herir maldiciones de grado especial. No se representa como un tercer perro independiente que acompaña a la pareja original.
- Nue ataca con electricidad y asaltos aéreos.
- Gama utiliza la lengua para sujetar o rescatar; Pozo desconocido combina rasgos de Nue y Gama en sapos alados de apoyo.
- Gran serpiente es una invocación de emboscada y restricción.
- Elefante máximo expulsa grandes cantidades de agua.
- Huida de conejos sirve como distracción, no como ataque de gran daño.

Fuentes revisadas:
- ORICON: https://www.oricon-group.com/news/2870/
- Perros Divinos y destrucción del blanco: https://jujutsu-kaisen.fandom.com/wiki/Divine_Dogs
- Totalidad y uso de sus garras: https://jujutsu-kaisen.fandom.com/wiki/Divine_Dog%3A_Totality
- Perfil de las invocaciones: https://www.crunchyroll.com/pl/news/guides/2023/12/14/megumi-fushiguro-shikigami

La coreografía adapta estos comportamientos a un combate académico. No agrega habilidades, daño por golpe individual, estados de aturdimiento ni nuevas bonificaciones por combinar agua y electricidad. Las cifras originales de daño y defensa siguen siendo balance del prototipo. Se conservan opciones de distintos momentos de la historia, como Gran serpiente: no es una simulación cronológica de la pérdida de shikigami.

## Acciones, no una fila de figuras

`plan_combo` organiza ventanas que se solapan: distracción y sujeción, agua, descarga aérea y remate canino. No requiere esos ingredientes para funcionar: una selección distinta genera su propia secuencia. Cada técnica tiene su entrada, acción sobre un objetivo real y retirada.

| Técnica | Presentación |
|---|---|
| Perros divinos | Anticipación, salto y cierre de mandíbulas. Con un solo objetivo, el negro ataca desde el lado contrario. |
| Perro divino: Totalidad | Salto, contacto con garras y retirada, con poses propias. |
| Nue | Vuelo y rayos desde su posición hacia el grupo de objetivos. |
| Sapo · Gama | Extensión de lengua, lazo de sujeción y retracción. |
| Gran serpiente | Emboscada junto al objetivo y espiras a su alrededor. |
| Elefante máximo | Aparición y torrente desde la trompa hacia los objetivos. |
| Huida de conejos | Enjambre en movimiento para distraer, también en acciones defensivas. |
| Pozo desconocido | Sapos alados que se aproximan y usan sus lenguas. |

No se muestran todas las criaturas inmóviles en un escenario. Las acciones entran y salen con solapamiento; las invocaciones previas se retiran mientras las siguientes atacan. La fase de Megumi dura 1.65 veces el tiempo visual para una técnica y aumenta gradualmente hasta 2.55 para combinaciones, sin cambiar la velocidad de la respuesta enemiga. No añade turnos.

El daño sigue resolviéndose una vez por el modelo. La interfaz conserva las vidas anteriores hasta el contacto final del combo y muestra entonces el daño total; no suma el mismo daño por mordida ni por fotograma. Las maldiciones reaccionan visualmente en los contactos y se disuelven después del último. Si hay evasión se omiten los efectos de contacto. Las barras, el daño y la selección del grupo siguen siendo del combate real.

## Exclusión de la pareja y Totalidad

Al seleccionar una de las dos formas, el juego reemplaza la otra y explica el motivo. El modelo también rechaza una selección incompatible construida fuera de la interfaz, sin gastar el turno. La animación tiene un respaldo que evita dibujar ambas en una grabación antigua.

Para sugerencias y comparaciones se utiliza `juego/compatibilidad_tecnicas.py`, conservando intactos los dos solvers de Knapsack. Ambos evalúan dos escenarios de capacidad 100:

1. Catálogo sin Totalidad: permite la pareja original.
2. Catálogo sin la pareja: permite Totalidad.

Se conserva la respuesta de mayor daño. La unión de esos escenarios representa todas las selecciones que respetan esa exclusión. El aleatorio realiza cien intentos por escenario (doscientos en total para Megumi). El voraz conserva su garantía de al menos OPT/2 respecto del óptimo sujeto a esa exclusión: el escenario que contiene un óptimo recibe también esa garantía. Ambos métodos reciben los mismos escenarios. Los tiempos de pantalla incluyen las dos llamadas y el adaptador; no son mediciones de una sola llamada de siete técnicas. Gojo y Sukuna conservan una llamada por comparación.

Esto es una restricción del catálogo del juego, no una modificación silenciosa de los algoritmos originales ni una afirmación de que el Knapsack 0/1 clásico incorpora conflictos. Con dos formas fijas, el costo asintótico mantiene su orden: dos veces el costo del solver más O(n) de filtrado. Los datos experimentales anteriores a esta adaptación deben identificarse por versión o repetirse.

## Recursos y rendimiento

- `assets/megumi/shikigami.png`: atlas transparente 3×3 con nueve criaturas.
- `assets/megumi/perros_ataque.png`: atlas 4×3 con cuatro poses de acción para blanco, negro y Totalidad.

Ambos son arte generado para el prototipo, no sprites oficiales. Se cargan una vez; la animación conserva proporciones y recicla una sola capa de tamaño de la arena, con muestreo a 30 fotogramas por segundo. No necesita red. Si falta el atlas de poses caninas se usa la ilustración básica; si falta el atlas general quedan los efectos anteriores como respaldo.

Procedencia: herramienta integrada `image_gen`, salidas nuevas copiadas al proyecto, sin reemplazar arte anterior:
- `exec-5146b406-6ac5-4a40-a309-872451f591e9.png`: cuadrícula 3×3 de shikigami, transparente, orientados a la derecha, sin texto ni interfaz.
- `exec-0ad5322d-aa8f-4dae-88a0-2ddee2c1d80c.png`: cuadrícula 4×3 con anticipación, salto con boca abierta, contacto con mandíbula cerrada/garras y recuperación; filas para blanco, negro y Totalidad. Sin sangre, víctimas ni fondo.

## Verificación

Se revisan fotogramas y GIF del combo Gama + Nue + Totalidad y de la pareja de perros atacando un objetivo. Las pruebas comprueban compatibilidad manual y forzada, ambas sugerencias, la garantía del voraz frente a enumeración exhaustiva con exclusión, secuencias solapadas, las doce poses de perros y conservación del daño. El render estático no sustituye comprobar fluidez y audio en Tk nativo.

## Distancia de combate

Megumi ocupa el 14 % del ancho de la escena, conservando su escala. En su encuentro con Geto las anclas enemigas se remapean hacia el sector derecho sin salir de la arena. Queda un corredor central de al menos 250 píxeles entre los límites conservadores de los cuerpos al ancho mínimo de ventana. Las invocaciones, la defensa y la respuesta enemiga comparten el ancla del hechicero; el suelo del dominio y la miniatura táctica comparten las posiciones de los enemigos. No cambian las rutas de interferencia, las coberturas o las reglas de los algoritmos. Gojo y Sukuna conservan su distribución.
