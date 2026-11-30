"""Set Cover por búsqueda exacta de combinaciones de ataques."""


def resolver_set_cover(zonas_requeridas, ataques):
    """Devuelve (ids de ataques elegidos, zonas requeridas sin cubrir).

    Las zonas requeridas son un conjunto de cadenas. Los ataques son un
    diccionario de identificadores a conjuntos de zonas. Si faltan zonas
    imposibles de cubrir, minimiza los ataques para cubrir las alcanzables.
    """
    if not zonas_requeridas:
        return [], set()

    coberturas = []
    zonas_alcanzables = set()
    for id_ataque, zonas in ataques.items():
        cobertura = zonas_requeridas & zonas
        if cobertura:
            coberturas.append((id_ataque, cobertura))
            zonas_alcanzables.update(cobertura)

    zonas_sin_cubrir = zonas_requeridas - zonas_alcanzables
    if not zonas_alcanzables:
        return [], zonas_sin_cubrir

    ataques_elegidos = []

    def buscar(inicio, faltan, zonas_pendientes):
        if faltan == 0:
            return not zonas_pendientes

        for indice in range(inicio, len(coberturas) - faltan + 1):
            id_ataque, cobertura = coberturas[indice]
            ataques_elegidos.append(id_ataque)
            if buscar(indice + 1, faltan - 1, zonas_pendientes - cobertura):
                return True
            ataques_elegidos.pop()
        return False

    for cantidad in range(1, len(coberturas) + 1):
        if buscar(0, cantidad, zonas_alcanzables):
            break

    return ataques_elegidos, zonas_sin_cubrir


if __name__ == "__main__":
    zonas_requeridas = {"A", "B", "C", "D", "E"}
    ataques = {
        "corte_norte": {"A", "B", "C"},
        "corte_sur": {"C", "D", "E"},
        "corte_centro": {"B", "D"},
    }

    print(resolver_set_cover(zonas_requeridas, ataques))
