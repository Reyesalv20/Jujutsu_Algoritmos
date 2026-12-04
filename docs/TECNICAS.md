# Catálogos por personaje y fuentes

Se incluyen ocho acciones por personaje. No se afirma que sean ocho técnicas innatas diferentes: el catálogo combina técnicas, variantes documentadas, invocaciones y combate físico con energía maldita. Los nombres españoles son descriptivos; se conservan nombres originales para evitar ambigüedad. Hay habilidades de etapas avanzadas del manga.

## Gojo

| Acción | Energía | Daño base | Apoyo |
|---|---:|---:|---|
| Golpe reforzado | 20 | 35 | — |
| Azul | 30 | 50 | — |
| Rojo | 45 | 70 | — |
| Púrpura | 80 | 120 | — |
| Puño con Azul | 25 | 42 | — |
| Azul: salida máxima | 60 | 98 | — |
| Infinito | 25 | 0 | Evita hasta 25 de daño este turno |
| Técnica inversa | 35 | 0 | Recupera hasta 30 de vida |

Azul atrae, Rojo repele y Púrpura combina ambas aplicaciones. Azul de salida máxima y los puños reforzados con Azul son aplicaciones documentadas, no técnicas innatas adicionales. Infinito conserva un papel defensivo; la técnica inversa cura. Referencias: [entrevista de Shueisha sobre Azul, Rojo y Púrpura](https://www.bungei.shueisha.co.jp/interview/jujutsutaidan1/), [perfil de Gojo con referencias al manga](https://jujutsu-kaisen.fandom.com/wiki/Satoru_Gojo), [aplicaciones de Azul](https://jujutsu-kaisen.fandom.com/wiki/Cursed_Technique_Lapse%3A_Blue).

No añadimos Destello negro como un botón de éxito garantizado, ni Seis Ojos como un proyectil ofensivo.

## Sukuna

| Acción | Energía | Daño base | Apoyo |
|---|---:|---:|---|
| Golpe reforzado | 15 | 27 | — |
| Desmantelar · Kai | 25 | 44 | — |
| Cortar · Hachi | 35 | 59 | — |
| Telaraña | 40 | 66 | — |
| Llama divina · Kamino | 65 | 105 | — |
| Corte que divide el mundo | 85 | 138 | — |
| Amplificación de dominio | 25 | 0 | Evita hasta 20 de daño este turno |
| Técnica inversa | 35 | 0 | Recupera hasta 30 de vida |

Kai y Hachi son los cortes de Shrine. Kamino es la llama; Fūga es la orden de apertura, no una técnica distinta. Telaraña es una extensión de Hachi sobre una superficie; el corte que divide el mundo amplía el objetivo de Desmantelar. Amplificación no es expansión de dominio. Fuentes: [perfil de ORICON](https://www.oricon-group.com/news/2921/), [Shrine y sus aplicaciones](https://jujutsu-kaisen.fandom.com/wiki/Shrine), [Telaraña, capítulo 215](https://jujutsu-kaisen.fandom.com/wiki/Spiderweb), [amplificación de Sukuna](https://jujutsu-kaisen.fandom.com/wiki/Sukuna).

No se atribuyen a Sukuna invocaciones de Megumi como si fueran su técnica innata.

## Megumi

| Acción | Energía | Daño base | Apoyo |
|---|---:|---:|---|
| Perros divinos | 20 | 33 | — |
| Perro divino: Totalidad | 45 | 76 | — |
| Nue | 30 | 50 | — |
| Sapo · Gama | 15 | 23 | Evita hasta 5 de daño |
| Gran serpiente | 40 | 63 | — |
| Elefante máximo | 60 | 99 | — |
| Huida de conejos | 20 | 0 | Evita hasta 18 de daño |
| Pozo desconocido | 35 | 52 | Evita hasta 8 de daño |

Las invocaciones pertenecen a Diez Sombras. Totalidad hereda el poder de un perro destruido. Pozo desconocido (Well’s Unknown Abyss / Seiteishirazu) combina Nue y Sapo. Los conejos distraen: no se les atribuye un ataque destructivo. Fuentes: [perfil y lista de invocaciones de ORICON](https://us.oricon-group.com/news/2870/), [perfil con referencias al manga](https://jujutsu-kaisen.fandom.com/wiki/Megumi_Fushiguro).

No se ofrece Mahoraga como una invocación domesticada por Megumi, ni se le adjudican automáticamente todas las invocaciones utilizadas por Sukuna.

## Adaptaciones del prototipo

Los costes, daños, curación y reducción de daño son valores inventados **de balance**, no cifras del canon. El catálogo reúne acciones de distintas etapas; no simula la cronología ni la pérdida permanente de shikigami. En particular, perros originales y Totalidad aparecen como alternativas de un catálogo académico, no como una afirmación de que todos coexistan en la historia.

No se reproducen los requisitos narrativos completos de Kamino, votos vinculantes ni alternancia de amplificación y técnica innata. Las acciones seleccionadas representan una secuencia abstracta dentro de un turno. La reducción de daño es una aproximación defensiva; no convierte a Infinito en una defensa absoluta ni a la amplificación en un escudo universal del canon.

La curación se aplica antes del contraataque, con tope de 100 de vida. La defensa solo reduce el contraataque del turno seleccionado y no se acumula a turnos futuros. El refuerzo del dominio solo aumenta daño ofensivo, nunca curación o defensa.

## Knapsack y Graph Coloring

`resolver_knapsack` sigue intacta: 100 intentos aleatorios, diccionario de combinaciones visitadas, maximización de daño bajo 100 de energía, sin garantía de óptimo. Hay 256 subconjuntos posibles de ocho acciones; algunos superan el presupuesto. Las acciones de daño cero no mejoran el objetivo ofensivo: defensa y curación se añaden manualmente. No se simula que la heurística optimice supervivencia.

El encuentro alternativo enfrenta a tres enemigos. El combate principal usa a Geto y oleadas de invocaciones; véase GETO.md. Los vértices representan Jogo, Hanami y Mahito; las formaciones Dispersa, Cruzada y Cerrada requieren 1, 2 y 3 descargas, respectivamente. Cada turno ofensivo del dominio alcanza al grupo de un color. La regla y los valores grupales están en FRONTEND_GRAPH_COLORING.md. Los mapas de zonas de 6–8 vértices de la versión anterior se conservaron solo para pruebas de regresión, sin usarse en el combate principal.
