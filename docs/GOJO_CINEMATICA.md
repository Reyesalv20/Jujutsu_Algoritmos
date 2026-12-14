# Cinemática de Gojo

Se mantiene al personaje en su tamaño habitual y se añaden cuatro capas ilustradas para la fusión de Azul y Rojo, la esfera Púrpura, la ruptura de impacto y la disipación. El efecto incluye encuadre, destello breve, partículas, fragmentos y distorsión. Las otras técnicas conservan sus colores y efectos propios.

`juego/animacion.py` alarga únicamente la fase del jugador cuando se selecciona Gojo. El impacto, las poses, la barra de vida y el sonido usan el mismo reloj visual. La respuesta enemiga conserva su velocidad normal. El turno completo pasa a aproximadamente 3,4 segundos si hay contraataque. No se modificaron daños ni Knapsack.

El atlas `assets/gojo_cinematica.png` contiene cuatro efectos con transparencia.
