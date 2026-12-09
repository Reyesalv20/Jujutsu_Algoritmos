"""Oleadas de Geto. Criaturas, cifras y rutas son diseño del prototipo."""
from itertools import combinations

OLEADAS = (
    (65,75,85,70,80),
    (80,90,100,85,95,90,80,100),
    (240,),
)
RUTAS = ((1,0,3,2,4), (2,1,0,5,4,3,7,6), (0,))


def objetivos_geto(oleada):
    if oleada == 2:
        return [dict(id='geto', nombre='Geto', vida=240, danio=16,
                     color='#d8bd80', tema='Manipulación de espíritus malditos',
                     ataque='ENERGÍA MALDITA', audio='mahito', sprite=0)]
    colores=('#bd9bea','#8fcbe5','#a0d5a5','#e38b97','#bcadf0','#cbd7d8','#81c4bd','#d7b481')
    return [dict(id=f'geto_m{i+1}',nombre=f'M{i+1}',vida=vida,
                 danio=3+(i%2),color=colores[i],tema='Espíritu maldito',
                 ataque='ASALTO DE MALDICIONES',audio='mahito',sprite=i+1)
            for i,vida in enumerate(OLEADAS[oleada])]


def grafo_rutas(oleada, objetivos, vivos):
    """Dos descargas interfieren si sus rutas rectas se cruzan entre carriles.

    Cada objetivo tiene carril de salida i y carril de llegada RUTAS[i].
    Invertir su orden implica una intersección interior de los dos segmentos.
    """
    orden=RUTAS[oleada]
    grafo={objetivos[i]['nombre']:set() for i in vivos}
    for i,j in combinations(vivos,2):
        if (i-j)*(orden[i]-orden[j]) < 0:
            a,b=objetivos[i]['nombre'],objetivos[j]['nombre']
            grafo[a].add(b);grafo[b].add(a)
    return grafo


def posiciones_geto(ancho, cantidad, amplia=False):
    """Anclas del suelo: profundidad estable y espacio para cuerpos y rótulos."""
    if cantidad == 1:
        return [(ancho*(.80 if amplia else .76),270)]
    if cantidad == 5:
        composicion=((.60,118),(.82,118),(.48,270),(.70,270),(.92,270))
    elif cantidad == 8:
        composicion=tuple((x,118) for x in (.48,.62,.76,.90))+tuple((x,270) for x in (.50,.64,.78,.92))
    else:
        columnas=(cantidad+1)//2
        composicion=tuple((.48+(i%columnas)*(.44/max(1,columnas-1)),148+(i//columnas)*122) for i in range(cantidad))
    if amplia:
        # Despejar el centro para las invocaciones sin sacar al último enemigo.
        composicion=tuple((.54+(x-.48)*(.38/.44),y) for x,y in composicion)
    return [(ancho*x,y) for x,y in composicion]
