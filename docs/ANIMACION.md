# Animación por poses

Los sprites son dibujos distintos de un mismo personaje. Se alternan cuatro poses: reposo, preparación, ataque y recibir daño. Se conserva una escala común y la posición de los pies para evitar cambios bruscos de tamaño.

El archivo `assets/anime_poses.png` es un atlas de 4 filas y 4 columnas. Filas: Gojo, Sukuna, Megumi y la maldición genérica. Columnas: las cuatro poses anteriores. `juego/sprites.py` carga las imágenes; `juego/animacion.py` define cuándo mostrarlas; `juego/interfaz.py` las dibuja y reproduce efectos. No se cambió Knapsack.

Durante el turno primero se muestra la preparación y ataque del jugador. Si el enemigo sobrevive, se anima su preparación y contraataque. Las barras de vida cambian al producirse el impacto visual. Cuando el golpe derrota al enemigo, no hay respuesta. Los controles de combate quedan bloqueados durante la secuencia.

## Villanos

La demo usa a Jogo, Hanami y Mahito como rivales seleccionables, con poses y contraataques propios. La maldición genérica del atlas original se conserva como respaldo visual si falta el nuevo recurso. Ver `VILLANOS.md`.

## Vista previa

Las capturas y el GIF de demostración se renderizan sin Tk con las mismas órdenes de dibujo. Permiten revisar la secuencia, pero no confirman fluidez ni audio en la ventana real.

## Efecto exclusivo de Gojo

Gojo ya no utiliza el rayo horizontal del contraataque de la maldición. Su animación está separada en `efecto_gojo()`:

- Azul: un núcleo atrae trazos y partículas hacia el centro.
- Rojo: ondas concéntricas se expanden hacia afuera.
- Púrpura: dos orbes azul y rojo convergen, se libera un orbe violeta y aparecen anillos de distorsión en el impacto.
- Golpe reforzado: una onda de choque breve.

Son representaciones gráficas simplificadas. Se verificó el dibujo de las fases de carga, desplazamiento e impacto para las cuatro técnicas, y que la maldición conserve su efecto propio. No se modificaron los daños, turnos ni Knapsack. La fluidez real sigue pendiente de comprobar en escritorio.
