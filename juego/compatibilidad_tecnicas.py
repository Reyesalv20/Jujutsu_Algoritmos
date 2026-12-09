"""Formas alternativas de los Perros Divinos, fuera de los solvers originales."""
PAREJA='Perros divinos'
TOTALIDAD='Perro divino: Totalidad'


def conflicto(personaje,nombres):
    return personaje==2 and {PAREJA,TOTALIDAD} <= set(nombres)


def resolver_compatible(resolver,tecnicas,capacidad,personaje):
    """Dos escenarios 0/1 para Megumi; la mejor respuesta respeta la exclusión."""
    if personaje!=2:
        return resolver(tecnicas,capacidad)
    escenarios=([t for t in tecnicas if t['nombre']!=TOTALIDAD],
                [t for t in tecnicas if t['nombre']!=PAREJA])
    resultados=[resolver(escenario,capacidad) for escenario in escenarios]
    return max(resultados,key=lambda r:r[1])
