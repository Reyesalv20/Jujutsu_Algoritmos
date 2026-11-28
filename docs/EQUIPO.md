# Reparto propuesto del equipo

| Responsable | Rama propuesta | Archivo propio | Entrega |
|---|---|---|---|
| Ruth | `codex/prototipo-juego` | `knapsack.py` | Seleccionar técnicas con energía limitada y explicar la búsqueda |
| Compañera 1 | `codex/algoritmo-2` | `algoritmo_2.py` | Algoritmo pendiente de confirmar, ejemplo y explicación de complejidad |
| Compañera 2 | `codex/algoritmo-3` | `algoritmo_3.py` | Algoritmo pendiente de confirmar, ejemplo y explicación de complejidad |

Las ramas de las compañeras son propuestas: todavía no están creadas. Antes de programar sus módulos, acordar el nombre del algoritmo, qué decisión toma dentro del juego, sus parámetros y qué devuelve. No se asignan algoritmos sin confirmar los requisitos de la clase.

## Acuerdo para integrar

Cada módulo expone una función; no abre ventanas, solicita datos con input ni imprime al importarse. Los ejemplos van bajo `if __name__ == "__main__":`. Usar una persona responsable de integrar en `main.py` para reducir conflictos.

Contrato actual de Ruth:

```python
resolver_knapsack(tecnicas, energia_maxima)
# Entrada: lista de diccionarios con nombre (único en el juego), energia y danio.
# Energía y daño: números no negativos.
# Salida: (lista de nombres elegidos, daño total, energía usada).
```

## Flujo de trabajo

1. Revisar esta base juntas y confirmar los dos algoritmos faltantes.
2. Integrar la base en `main` después de revisarla.
3. Cada compañera actualiza `main` y crea su rama desde esa versión.
4. Cada una trabaja en su archivo y entrega un ejemplo pequeño con resultado esperado.
5. Revisar e integrar una rama a la vez; después conectar su función desde `main.py`.

Ejemplo para la compañera 1, después de que la base esté en main:

```sh
git switch main
git pull --ff-only
git switch -c codex/algoritmo-2
```

## Próximos acuerdos

Confirmar algoritmos exigidos por el docente, responsables de integración, reglas definitivas y si la presentación necesita mediciones de tiempos. La interfaz actual permite empezar a probar; aún no contiene mapas, animaciones ni los otros dos algoritmos.
