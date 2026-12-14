"""Branch and Reduce, figura 1 de Fomin, Grandoni y Kratsch (2009).
https://doi.org/10.1145/1552285.1552286
"""
import networkx as nx


def _restar(patrones, cubiertas):
    return [(nombre, zonas - cubiertas) for nombre, zonas in patrones
            if not zonas <= cubiertas]


def _msc(patrones, pendientes):
    if not pendientes:  # 1. Caso base
        return []

    # Si el mayor cubre todo, o se completa con otro, ya sabemos el mínimo.
    ordenados = sorted(patrones, key=lambda par: len(par[1]), reverse=True)
    nombre, mayor = ordenados[0]
    faltan = pendientes - mayor
    if not faltan:
        return [nombre]
    if len(faltan) <= len(mayor):
        for otro, zonas in ordenados[1:]:
            if faltan <= zonas:
                return [nombre, otro]

    # 2. Descartar dominados y registrar las zonas compartidas.
    activos = []
    vistas, repetidas = set(), set()
    for patron, zonas in ordenados:
        if any(zonas <= otras for _, otras in activos):
            continue
        activos.append((patron, zonas))
        repetidas.update(vistas & zonas)
        vistas.update(zonas)

    # 3. Elegir de una vez todos los patrones con alguna zona exclusiva.
    if repetidas != pendientes:
        obligatorios = [(p, z) for p, z in activos if not z <= repetidas]
        cubiertas = set().union(*(z for _, z in obligatorios))
        resto = _msc(_restar(activos, cubiertas), pendientes - cubiertas)
        return [p for p, _ in obligatorios] + resto

    # 4 y 5. Si el mayor tiene dos zonas, todos son pares.
    if len(mayor) == 2:
        grafo = nx.Graph()
        for patron, (u, v) in activos:
            grafo.add_edge(u, v, nombre=patron)
        elegidos = {grafo[u][v]["nombre"] for u, v in nx.min_edge_cover(grafo)}
        return [patron for patron, _ in activos if patron in elegidos]

    # 6. Excluir el mayor solo si aún se puede mejorar la solución.
    restantes = activos[1:]
    incluir = [nombre] + _msc(_restar(restantes, mayor), faltan)
    max_cobertura = len(restantes[0][1])
    if (len(incluir) - 1) * max_cobertura < len(pendientes):
        return incluir
    return min(incluir, _msc(restantes, pendientes), key=len)


def resolver_set_cover_comunidad(zonas_requeridas, ataques):
    """Devuelve los patrones mínimos y las zonas inalcanzables."""
    requeridas = set(zonas_requeridas)
    patrones = []
    alcanzables = set()
    for nombre, zonas in ataques.items():
        cobertura = requeridas.intersection(zonas)
        if cobertura:
            if cobertura == requeridas:
                return [nombre], set()
            patrones.append((nombre, cobertura))
            alcanzables.update(cobertura)
    return _msc(patrones, alcanzables), requeridas - alcanzables
