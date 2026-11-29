# Demostración para el equipo

1. Instalar dependencias con `python3 -m pip install -r requirements.txt`.
2. Ejecutar `python3 main.py`.
3. Seleccionar personaje, elegir Jogo, Hanami o Mahito mediante Rival y pulsar Comenzar exorcismo. Todos comparten técnicas provisionalmente.
4. La intro comienza automáticamente al abrir la aplicación. Probar Música, Sonido y Volumen; OFF se respeta al entrar al combate.
5. Usar Cargar canción para un archivo local o Cambiar intro para alternar las dos canciones del menú.
6. Seleccionar técnicas o pedir una sugerencia a Knapsack; comprobar energía y liberar el ataque.
7. Observar carga, energía, partículas, impacto y daño. Reiniciar o cambiar de personaje.
8. Mostrar las pestañas Set Cover y Graph Coloring como espacios de integración, sin resultados inventados.

## Integración

Cada compañero debe compartir su módulo y un ejemplo de entrada y salida. Sus contratos todavía no están confirmados. Conectaremos esos módulos a la interfaz sin reescribir sus algoritmos. Knapsack continúa en su archivo y el estado del combate está separado de la pantalla.

## Pendiente de verificar

Los renders estáticos se revisaron visualmente. La reproducción de sonido y la animación en tiempo real requieren una prueba en escritorio: Tkinter y la salida de audio no pudieron iniciarse en el entorno del asistente. Las reglas del combate y los controles del motor de audio sí se comprobaron sin ventana ni altavoces.
