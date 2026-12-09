# Arena panorámica y composición del combate

La escena normal utiliza `assets/arena_panoramica.png`, un nuevo fondo generado con la herramienta integrada de generación de imágenes. El arte anterior se conserva para el menú y como respaldo. No requiere red durante el juego.

El escenario está diseñado en proporción 3:1: ciudad nocturna, luna roja completamente encuadrada, horizonte bajo y amplio suelo de batalla. En ventanas muy anchas el render extiende los laterales con desenfoque y transición suave, evitando cortar la parte superior de la luna. El encuadre y el velo de iluminación se recalculan solo al cambiar el ancho.

La arena ocupa una superficie continua de 420 píxeles de alto. Se retiraron las franjas opacas que cortaban el fondo bajo el HUD y el mensaje; un velo transparente superior e inferior mantiene la legibilidad. Los dominios conservan sus ilustraciones propias.

Las criaturas reutilizan el atlas original con escalas mayores: fila trasera 108/100 y delantera 136/116 píxeles para cinco/ocho enemigos; Geto final 250. La fila trasera se alejó para dejar libres las barras de vida. Las anclas se comparten con selección, impactos, coberturas, áreas del dominio y miniatura táctica. Geto se dibuja detrás de sus invocaciones, con escala y luz de fondo; el héroe conserva su escala.

Sombras suaves, sellos de suelo, iluminación de contorno desde la máscara alfa, entrada escalonada y disolución ayudan a integrar los sprites. Las auras usan variantes cacheadas por criatura y estado; las sombras comparten un recurso. Las estelas de ataque tienen núcleo, halo y partículas radiales. La energía y su PhotoImage se reciclan en una única capa a 24 muestras por segundo, sin acumular una imagen por fotograma. Todos estos efectos son visuales: no cambian daño, vida, algoritmos ni gasto de recursos.

## Procedencia del fondo

Herramienta: `image_gen`, generación nueva, sin editar los archivos anteriores. Salida copiada al proyecto desde `exec-5b39432b-d388-4dbb-b3d5-ac0f463ccec4.png`. Prompt: panorama anime de combate 3:1, intersección japonesa en ruinas de noche, edificios a los extremos, luna roja visible en el centro superior, nubes violetas, horizonte al 42 %, asfalto mojado con reflejos y marcas en perspectiva; sin personajes, texto, logos ni interfaz. El fondo es arte generado para el prototipo, no una imagen oficial del anime.

## Verificación

Se renderizaron las dos oleadas, el jefe, el dominio de Gojo y fotogramas de entrada y ataque mediante el adaptador Canvas estático. Las pruebas comprueban separación de filas, límites de la arena al ancho mínimo, ausencia de cambios en reglas al dibujar y reutilización de las capas. Esto no sustituye comprobar fluidez, entrada y audio en Tk nativo.

## Identidad de las técnicas

El combate grupal selecciona los efectos por la familia de la técnica real, no solo por su color: Azul atrae, Rojo expande ondas y Púrpura converge Azul/Rojo y reutiliza los cuatro estados del atlas original de Gojo. Sukuna conserva tajos diagonales, además de las llamas de Kamino. Megumi conserva las sombras que recorren el suelo y emergen como garras, la serpiente, los rayos de Nue y las oleadas de agua. Golpes físicos, curación y defensa permanecen diferenciados. Cada efecto se dirige a los objetivos del ataque actual, también dentro del dominio. Las pruebas verifican diferencias de forma con un mismo color, las cuatro fases de Púrpura y el destino de cada grupo.
