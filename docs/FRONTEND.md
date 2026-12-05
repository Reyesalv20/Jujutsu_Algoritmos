# Demostración para el equipo

1. Instalar dependencias con `python3 -m pip install -r requirements.txt` y ejecutar `python3 main.py`.
2. Seleccionar Gojo, Sukuna o Megumi. Cada personaje tiene ocho acciones propias. El encuentro inicial es Geto; se puede alternar con las maldiciones desde el menú.
3. Comprobar los controles de música. OFF debe conservarse al cambiar de pantalla. Cambiar intro alterna las canciones del menú y Cargar canción admite un archivo local.
4. En combate, seleccionar técnicas o pedir una sugerencia con **Knapsack**. Enseñar energía, daño y tiempo medido. La heurística no garantiza el óptimo.
5. Abrir **Set Cover**. Señalar el universo de rutas, los patrones y su cobertura. **Optimizar con Set Cover** obtiene la selección exacta; mostrar coste, pendientes y tiempo.
6. **Desplegar cerco** vuelve a las técnicas. Lanzar una acción ofensiva débil para dejar supervivientes y ver cómo se interceptan sus respuestas. El cerco cubre una sola acción ofensiva, cuesta sellos y solo se puede activar una vez por oleada.
7. **Expandir dominio** transforma el escenario. **Analizar dominio** muestra los objetivos, cruces de rutas y coloración. Cada color determina un grupo de un turno; no son los intentos internos del backtracking. Mostrar el tiempo de Graph Coloring.
8. Lanzar ataques para observar cómo se alcanzan los grupos. El dominio refuerza el daño; Gojo y Sukuna impiden la evasión, mientras Megumi conserva su limitación de dominio incompleto.
9. Completar las oleadas de cinco y ocho maldiciones y enfrentar a Geto. Solo se gana al vencer al jefe; llegar a cero de vida produce derrota. La siguiente oleada conserva vida, dominio y reservas restantes, y limpia el cerco usado.
10. Reintentar para verificar el reinicio de recursos y volver al menú. La práctica de Graph Coloring es independiente del combate.

## Arquitectura y estado

Los tres módulos están integrados. Los algoritmos originales están en la raíz: `knapsack.py`, `graph_coloring.py` y `set_cover.py`. No dependen de Tkinter ni del audio. Las reglas se adaptan desde `juego/`; los dibujos y animaciones permanecen separados.

- Técnicas y fuentes: TECNICAS.md.
- Oleadas e interferencias: GETO.md.
- Coloreado y dominio: FRONTEND_GRAPH_COLORING.md.
- Cobertura, recursos y cerco: SET_COVER.md.

98 pruebas pasan. Se revisaron renders y simulaciones de combate; fluidez y audio requieren una prueba manual en escritorio.
