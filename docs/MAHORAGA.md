# Ritual secreto de Mahoraga

## Acceso y recorrido

1. Vencer las dos oleadas y a Geto con **Megumi**.
2. En la victoria aparece **Desafío secreto · Ritual de Mahoraga**.
3. Una entrada de seis segundos presenta el sello, la rueda, la aparición del general y el inicio del ritual. Se puede omitir o cancelar para volver al resultado anterior.
4. El ritual comienza con 100 de vida para Megumi y 650 para Mahoraga. La energía sigue siendo 100 por turno. No consume el resultado de la campaña anterior.
5. Al vencer se desbloquea **Invocar a Mahoraga · Final alternativo**. La demostración también aparece en el menú y puede repetirse.
6. Si Megumi cae, el ritual termina en derrota y puede reintentarse desde la pantalla de resultado.

El desbloqueo se guarda localmente en `.progreso_local.json`, excluido de Git. Si el directorio no permite escribir, el juego conserva el desbloqueo durante la sesión. Un archivo ausente o corrupto no impide arrancar. No necesita servicios externos.

## Adaptación y Knapsack

La adaptación es una regla simplificada de balance del videojuego. Después de un ataque no letal, Mahoraga obtiene 20 puntos porcentuales de resistencia por cada familia ofensiva usada, hasta 60 %. Una familia cuenta una vez por turno aunque se utilicen varias técnicas de ella. Las acciones únicamente defensivas no activan adaptación. La rueda gira un octavo de vuelta cuando aprende algo nuevo.

Las familias actuales de Megumi son sombras, rayo y agua. Una técnica con daño base D se valora como `D * (100 - resistencia) // 100`. El aumento de daño del dominio, si se activa, se aplica después como en el combate normal. Por ejemplo, Nue vale 50 antes de adaptación; después de su primer uso vale 40 y, al llegar al tope de resistencia, 20. No existe inmunidad inmediata ni se inventa un bono adicional de agua con electricidad.

`RitualMahoraga.tecnicas` devuelve un catálogo nuevo con el daño efectivo y conserva `danio_base` para mostrarlo en las tarjetas. **Las dos heurísticas de Knapsack reciben el mismo catálogo efectivo** y siguen respetando la exclusión entre la pareja de Perros Divinos y Totalidad. Los solvers originales no cambian. Sus mediciones siguen excluyendo el cálculo de este catálogo, que es preparación de la entrada.

La comparación representa una decisión del turno actual. Después de atacar se invalidan los resultados y tiempos anteriores porque cambió la resistencia. No se afirma optimizar toda la pelea ni la adaptación futura: la función objetivo sigue siendo el daño del turno. Repetir técnicas puede seguir siendo factible, pero variar familias ofrece más daño antes de que Mahoraga se adapte.

Graph Coloring y Set Cover permanecen en las oleadas del juego. No se presentan resultados triviales sobre un solo jefe como una nueva demostración de su dificultad. El ritual no ofrece cerco defensivo ni comparación de Graph Coloring. Se puede expandir el dominio de Megumi para mantener su refuerzo visual y de daño habitual.

## Respuesta de Mahoraga

La secuencia de respuesta se anuncia y rota entre barrido de espada (12), estocada (16) y salto con corte (20). La defensa de las técnicas reduce el daño como en el combate original. Si Mahoraga cae, no contraataca. Megumi no muere por haberlo derrotado.

La entrada del jefe, la rueda y los efectos son visuales; no aplican daño por fotograma. La rueda tiene **ocho brazos**, gira libremente y avanza un octavo por adaptación. Las poses son reposo, preparación de espada, corte y derrota. La animación interpola aproximación, salto y retorno, mantiene la rueda ligada a la pose y conserva el tamaño del héroe.

La demostración posterior es una escena sobre un blanco de práctica: no modifica enemigos, recursos o daño de la campaña. Se identifica explícitamente como final alternativo; no significa que Megumi lo domine en la historia del anime.

## Recursos

- `assets/mahoraga/poses.png`: atlas transparente 2×2. Se carga una vez, con escala común y ancla de suelo compartida para evitar saltos de tamaño entre poses.
- La rueda de ocho brazos es procedural e independiente del sprite; su ángulo se interpola después del último contacto de las invocaciones.
- El cuerpo emerge desde la sombra y se utilizan motas, ondas y trazos de espada. Los recursos del actor se reciclan y la entrada no acumula una textura por fotograma.
- `assets/audio/mahoraga_ritual.wav`, `mahoraga_rueda.wav`, `mahoraga_carga.wav` y `mahoraga_impacto.wav`: sonidos originales sintetizados para el prototipo. Usan los controles de volumen y silencio existentes; no interrumpen la canción del usuario.

El atlas es arte generado, no un recurso oficial del anime. Herramienta integrada `image_gen`, salida nueva `exec-737a5da0-d229-4818-902f-c84947cefb7d.png`, copiada al repositorio. Prompt: cuatro poses completas de Mahoraga en cuadrícula 2×2 con transparencia, orientado a la izquierda, anatomía pálida, pantalón blanco, espada en antebrazo; reposo, preparación, corte y derrota; sin rueda dibujada, sangre, texto o escenario. El render agrega la rueda por separado.

## Canon y adaptación académica

Mahoraga es un shikigami del ritual de las Diez Sombras, no un compañero domesticado por Megumi en Shibuya. La intervención de Sukuna salva a Megumi y anula el ritual; no hay una regla general según la cual matar a Mahoraga mate automáticamente a Megumi. El desenlace de sometimiento por el jugador es una rama alternativa creada para el juego.

Referencias usadas para el diseño:
- Crunchyroll, resumen del episodio 17 del arco Shibuya: https://www.crunchyroll.com/news/features/2023/11/20/jujutsu-kaisen-shibuya-incident-arc-episode-17-recap
- Ritual y adaptación: https://jujutsu-kaisen.fandom.com/wiki/Eight-Handled_Sword_Divergent_Sila_Divine_General_Mahoraga

## Verificación

La suite cubre adaptación posterior al golpe, límite del 60 %, daño efectivo de ambas heurísticas, victoria sin contraataque letal, derrota, los tres patrones, selecciones incompatibles, reinicio, cancelación, omisión, transición automática, guardado y lectura del desbloqueo. Se simula el recorrido completo desde las oleadas de Geto hasta la demostración.

Se renderizan etapas de la entrada, la pelea, respuestas de espada y la demostración con el adaptador Canvas. Las pruebas y los renders no sustituyen comprobar en Tk nativo la fluidez, audio y controles del equipo de presentación.
