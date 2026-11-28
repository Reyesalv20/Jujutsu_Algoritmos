# Animación por poses

Los sprites son dibujos distintos de un mismo personaje. Se alternan cuatro poses: reposo, preparación, ataque y recibir daño. Se conserva una escala común y la posición de los pies para evitar cambios bruscos de tamaño.

El archivo `assets/anime_poses.png` es un atlas de 4 filas y 4 columnas. Filas: Gojo, Sukuna, Megumi y la maldición genérica. Columnas: las cuatro poses anteriores. `juego/sprites.py` carga las imágenes; `juego/animacion.py` define cuándo mostrarlas; `juego/interfaz.py` las dibuja y reproduce efectos. No se cambió Knapsack.

Durante el turno primero se muestra la preparación y ataque del jugador. Si el enemigo sobrevive, se anima su preparación y contraataque. Las barras de vida cambian al producirse el impacto visual. Cuando el golpe derrota al enemigo, no hay respuesta. Los controles de combate quedan bloqueados durante la secuencia.

## Villanos

Actualmente hay una maldición genérica implementada. La propuesta para la entrega es un máximo inicial de tres villanos: Jogo, Hanami y Mahito. Aún no se agregaron sus imágenes, reglas ni combates. El equipo debe confirmar esta selección antes de ampliar el juego.

## Recurso generado

Herramienta: ImageGen integrada. Se usó `assets/anime_personajes.png` como referencia para conservar diseños. No son fotogramas extraídos del anime.

Prompt final:

Use case: stylized-concept. Asset type: animation sprite atlas for existing anime game. Reference image: preserve the four character identities, colors, clothing and 2D anime linework of the supplied atlas. Create ONE square transparent PNG atlas arranged in EXACTLY FOUR ROWS AND FOUR COLUMNS, sixteen separate full-body drawings. Equal-sized cells, no drawn grid or text. Row 1 all four cells Satoru Gojo with white spiky hair black blindfold dark high collar uniform. Row 2 all four cells Sukuna with pink hair facial markings dark robe and white inner robe. Row 3 all four cells Megumi black spiky hair navy uniform. Row 4 all four cells the same horned dark humanoid cursed spirit from reference. Columns across EACH row: column 1 idle battle stance; column 2 visibly different preparing/casting stance with hands gathering energy near chest; column 3 visibly different attacking pose lunging with arm fully extended; column 4 visibly different taking damage pose leaning back guarding body. First three rows face right, final row faces left. Every cell contains exactly ONE complete figure including feet and hair. Same character height and foot baseline inside every cell, stable camera and scale, generous transparent space around limbs. Keep each figure within its equal cell. Flat clean cel shaded anime artwork, crisp ink, consistent anatomy and costumes. No background, no floor, no shadows on floor, no particles outside figures, no lettering, no cell borders. These images will be switched in sequence as game animation; distinct poses essential.

Las capturas y el GIF de demostración se renderizan sin Tk con las mismas órdenes de dibujo. Permiten revisar la secuencia, pero no confirman fluidez ni audio en la ventana real.

## Efecto exclusivo de Gojo

Gojo ya no utiliza el rayo horizontal del contraataque de la maldición. Su animación está separada en `efecto_gojo()`:

- Azul: un núcleo atrae trazos y partículas hacia el centro.
- Rojo: ondas concéntricas se expanden hacia afuera.
- Púrpura: dos orbes azul y rojo convergen, se libera un orbe violeta y aparecen anillos de distorsión en el impacto.
- Golpe reforzado: una onda de choque breve.

Son representaciones gráficas simplificadas. Se verificó el dibujo de las fases de carga, desplazamiento e impacto para las cuatro técnicas, y que la maldición conserve su efecto propio. No se modificaron los daños, turnos ni Knapsack. La fluidez real sigue pendiente de comprobar en escritorio.
