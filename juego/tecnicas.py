"""Acciones documentadas; costes y efectos numéricos son balance del prototipo.

Referencias y simplificaciones en docs/TECNICAS.md. No todas son técnicas
innatas distintas: hay aplicaciones, combate físico e invocaciones.
"""

def accion(nombre, energia, danio, efecto, *, cura=0, defensa=0):
    return dict(nombre=nombre, energia=energia, danio=danio, efecto=efecto,
                cura=cura, defensa=defensa)


CATALOGOS = (
    (
        accion('Golpe reforzado', 20, 35, 'golpe'),
        accion('Azul', 30, 50, 'azul'),
        accion('Rojo', 45, 70, 'rojo'),
        accion('Púrpura', 80, 120, 'purpura'),
        accion('Puño con Azul', 25, 42, 'azul'),
        accion('Azul: salida máxima', 60, 98, 'azul'),
        accion('Infinito', 25, 0, 'defensa', defensa=25),
        accion('Técnica inversa', 35, 0, 'cura', cura=30),
    ),
    (
        accion('Golpe reforzado', 15, 27, 'golpe'),
        accion('Desmantelar · Kai', 25, 44, 'corte'),
        accion('Cortar · Hachi', 35, 59, 'corte'),
        accion('Telaraña', 40, 66, 'corte'),
        accion('Llama divina · Kamino', 65, 105, 'fuego'),
        accion('Corte que divide el mundo', 85, 138, 'corte'),
        accion('Amplificación de dominio', 25, 0, 'defensa', defensa=20),
        accion('Técnica inversa', 35, 0, 'cura', cura=30),
    ),
    (
        accion('Perros divinos', 20, 33, 'sombras'),
        accion('Perro divino: Totalidad', 45, 76, 'sombras'),
        accion('Nue', 30, 50, 'rayo'),
        accion('Sapo · Gama', 15, 23, 'sombras', defensa=5),
        accion('Gran serpiente', 40, 63, 'sombras'),
        accion('Elefante máximo', 60, 99, 'agua'),
        accion('Huida de conejos', 20, 0, 'defensa', defensa=18),
        accion('Pozo desconocido', 35, 52, 'sombras', defensa=8),
    ),
)


def tecnicas_personaje(personaje):
    if not 0 <= personaje < len(CATALOGOS):
        raise ValueError('Personaje desconocido')
    return [dict(t) for t in CATALOGOS[personaje]]
