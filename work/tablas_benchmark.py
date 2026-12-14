"""Genera las tablas del informe a partir de resumen_instancias.csv (formato español).

Uso: python work/tablas_benchmark.py CARPETA_DE_RESULTADOS
Escribe tablas.md en la misma carpeta.
"""
import csv
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from benchmark_jujutsu import cuartiles, num  # noqa: E402


def leer(carpeta):
    with open(carpeta / 'resumen_instancias.csv', encoding='utf-8') as f:
        filas = list(csv.DictReader(f))
    for fila in filas:
        fila['tamano'] = int(fila['tamano'])
        fila['mediana_ns'] = float(fila['mediana_ns'])
        fila['lotes_optimo'] = int(fila['lotes_optimo'])
        fila['lotes_validos'] = int(fila['lotes_validos'])
        fila['lotes'] = int(fila['lotes'])
        fila['costo'] = int(fila['costo'])
        fila['optimo'] = int(fila['optimo'])
        fila['razon_media'] = float(fila['razon_media']) if fila['razon_media'] else None
    return filas


def indexar(filas):
    """(familia, id, metodo) -> fila."""
    return {(f['familia'], f['id'], f['metodo']): f for f in filas}


def tabla(encabezados, filas):
    linea = '| ' + ' | '.join(encabezados) + ' |'
    sep = '|' + '|'.join('---' for _ in encabezados) + '|'
    cuerpo = ['| ' + ' | '.join(str(c) for c in fila) + ' |' for fila in filas]
    return '\n'.join([linea, sep, *cuerpo])


def tablas_knapsack(filas):
    idx = indexar(filas)
    por_tam = {}
    for f in filas:
        if f['familia'] == 'Knapsack' and f['metodo'] == 'propio':
            por_tam.setdefault(f['tamano'], []).append(f['id'])
    salida = []
    for tam in sorted(por_tam):
        ids = por_tam[tam]
        def med(metodo):
            return statistics.median(idx[('Knapsack', i, metodo)]['mediana_ns'] for i in ids) / 1e6
        def razon(metodo):
            return statistics.mean(idx[('Knapsack', i, metodo)]['razon_media'] for i in ids) * 100
        def optimos(metodo):
            return sum(idx[('Knapsack', i, metodo)]['lotes_optimo'] for i in ids)
        salida.append([tam, num(med('propio'), 3), num(med('comunidad'), 3), num(med('dp'), 3),
                       num(razon('propio'), 2), optimos('propio'),
                       num(razon('comunidad'), 2), optimos('comunidad')])
    return tabla(['Técnicas', 'Propio (ms)', 'Comunidad (ms)', 'DP (ms)',
                  'Daño relativo propio (%)', 'Óptimos propio', 'Daño relativo comunidad (%)',
                  'Óptimos comunidad'], salida)


def tablas_set_cover(filas):
    idx = indexar(filas)
    aleatorios = sorted({f['tamano'] for f in filas if f['familia'] == 'Set Cover aleatorio'})
    fam = 'Set Cover aleatorio'
    t8, t9, conteos = [], [], {}
    for tam in aleatorios:
        ids = [f['id'] for f in filas if f['familia'] == fam and f['tamano'] == tam
               and f['metodo'] == 'propio']
        med = lambda m: [idx[(fam, i, m)]['mediana_ns'] / 1e3 for i in ids]  # noqa: E731
        p, b, c = med('propio'), med('referencia_br'), med('comunidad')
        t8.append([tam, f'{num(statistics.median(p), 2)} {cuartiles(p, 2)}',
                   f'{num(statistics.median(b), 2)} {cuartiles(b, 2)}',
                   f'{num(statistics.median(c), 2)} {cuartiles(c, 2)}'])
        br_rap = sum(x < y for x, y in zip(b, p))
        com_rap = sum(x < y for x, y in zip(c, p))
        con_min = lambda m: sum(idx[(fam, i, m)]['costo'] == idx[(fam, i, m)]['optimo'] for i in ids)  # noqa: E731,E501
        t9.append([tam, br_rap, com_rap, con_min('propio'), con_min('referencia_br'),
                   con_min('comunidad')])
        conteos.setdefault('br_rapido', 0)
        conteos['br_rapido'] += br_rap
        conteos.setdefault('com_rapido', 0)
        conteos['com_rapido'] += com_rap
        conteos.setdefault('com_minimo', 0)
        conteos['com_minimo'] += con_min('comunidad')
        conteos.setdefault('n', 0)
        conteos['n'] += len(ids)
    sint = [f for f in filas if f['familia'] == 'Set Cover sintético' and f['metodo'] == 'propio']
    disj = [f['id'] for f in sint if f['id'].startswith('disjuntos')]
    t10 = []
    for i in disj:
        pr = idx[('Set Cover sintético', i, 'propio')]
        br = idx[('Set Cover sintético', i, 'referencia_br')]
        co = idx[('Set Cover sintético', i, 'comunidad')]
        t10.append([pr['tamano'], num(pr['mediana_ns'] / 1e3, 2), num(br['mediana_ns'] / 1e3, 2),
                    num(co['mediana_ns'] / 1e3, 2)])
    geto = [f['id'] for f in filas if f['familia'] == 'Set Cover Geto' and f['metodo'] == 'propio']
    sint_ids = [f['id'] for f in sint if not f['id'].startswith('disjuntos')]
    t7_rows = []
    for fam_, ids in (('Set Cover Geto', geto), ('Set Cover sintético', sint_ids)):
        for i in ids:
            p = idx[(fam_, i, 'propio')]
            b = idx[(fam_, i, 'referencia_br')]
            c = idx[(fam_, i, 'comunidad')]
            t7_rows.append([i, p['optimo'], num(p['mediana_ns'] / 1e3, 2),
                            num(b['mediana_ns'] / 1e3, 2), num(c['mediana_ns'] / 1e3, 2),
                            c['costo']])
    return {
        't7': tabla(['Instancia', 'Óptimo', 'Propio (µs)', 'BR (µs)', 'Comunidad (µs)',
                     'Barreras comunidad'], t7_rows),
        't8': tabla(['Patrones', 'Propio (µs)', 'BR (µs)', 'Comunidad (µs)'], t8),
        't9': tabla(['Patrones', 'BR más rápido que propio', 'Comunidad más rápida que propio',
                     'Propio con mínimo', 'BR con mínimo', 'Comunidad con mínimo'], t9),
        't10': tabla(['Patrones', 'Propio (µs)', 'BR (µs)', 'Comunidad (µs)'], t10),
        'conteos': conteos}


def tablas_coloreado(filas):
    idx = indexar(filas)
    fam = 'Grafo aleatorio'
    tams = sorted({f['tamano'] for f in filas if f['familia'] == fam})
    t11, conteos = [], {'n': 0, 'com_rapida': 0, 'com_min': 0, 'prop_min': 0}
    for tam in tams:
        ids = [f['id'] for f in filas if f['familia'] == fam and f['tamano'] == tam
               and f['metodo'] == 'propio']
        p = [idx[(fam, i, 'propio')]['mediana_ns'] / 1e6 for i in ids]
        c = [idx[(fam, i, 'comunidad')]['mediana_ns'] / 1e6 for i in ids]
        rap = sum(x < y for x, y in zip(c, p))
        cm = sum(idx[(fam, i, 'comunidad')]['costo'] == idx[(fam, i, 'comunidad')]['optimo']
                 for i in ids)
        pm = sum(idx[(fam, i, 'propio')]['costo'] == idx[(fam, i, 'propio')]['optimo']
                 for i in ids)
        t11.append([tam, f'{num(statistics.median(p), 3)} {cuartiles(p, 3)}',
                    f'{num(statistics.median(c), 3)} {cuartiles(c, 3)}', rap, pm, cm])
        conteos['n'] += len(ids)
        conteos['com_rapida'] += rap
        conteos['com_min'] += cm
        conteos['prop_min'] += pm
    comp = [f for f in filas if f['familia'] == 'Grafo completo' and f['metodo'] == 'propio']
    t12 = []
    for f in comp:
        i = f['id']
        pr = idx[('Grafo completo', i, 'propio')]
        co = idx[('Grafo completo', i, 'comunidad')]
        t12.append([f['tamano'], num(pr['mediana_ns'] / 1e6, 3), num(co['mediana_ns'] / 1e6, 3),
                    pr['costo'], co['costo'], pr['optimo']])
    otros = []
    for fam_ in ('Graph Coloring Geto', 'Caso estructurado'):
        for f in [x for x in filas if x['familia'] == fam_ and x['metodo'] == 'propio']:
            i = f['id']
            pr = idx[(fam_, i, 'propio')]
            co = idx[(fam_, i, 'comunidad')]
            otros.append([i, pr['optimo'], num(pr['mediana_ns'] / 1e6, 3),
                          num(co['mediana_ns'] / 1e6, 3), pr['costo'], co['costo']])
    return {
        't11': tabla(['Vértices', 'Propio (ms)', 'Comunidad (ms)', 'Comunidad más rápida',
                      'Propio con mínimo', 'Comunidad con mínimo'], t11),
        't12': tabla(['Vértices', 'Propio (ms)', 'Comunidad (ms)', 'Colores propio',
                      'Colores comunidad', 'χ'], t12),
        't13': tabla(['Grafo', 'χ', 'Propio (ms)', 'Comunidad (ms)', 'Colores propio',
                      'Colores comunidad'], otros),
        'conteos': conteos}


def main():
    carpeta = Path(sys.argv[1])
    filas = leer(carpeta)
    kn = tablas_knapsack(filas)
    sc = tablas_set_cover(filas)
    gc = tablas_coloreado(filas)
    partes = ['## Tabla 6 (Knapsack)\n\n' + kn,
              '## Tabla 7 (Set Cover Geto y sintético)\n\n'
              'En las tablas 7 a 10, Propio usa backtracking por combinaciones. '
              'BR y Comunidad implementan Branch and Reduce con emparejamiento máximo.\n\n' + sc['t7'],
              '## Tabla 8 (Set Cover aleatorio, medianas y cuartiles)\n\n' + sc['t8'],
              '## Tabla 9 (Set Cover aleatorio, conteos)\n\n' + sc['t9'],
              '## Tabla 10 (Set Cover disjunto)\n\n' + sc['t10'],
              '## Tabla 11 (Graph Coloring aleatorio)\n\n' + gc['t11'],
              '## Tabla 12 (Graph Coloring completos)\n\n' + gc['t12'],
              '## Tabla 13 (Graph Coloring Geto y estructurados)\n\n' + gc['t13'],
              '## Conteos\n\n' + repr({'set_cover': sc['conteos'], 'graph': gc['conteos']})]
    (carpeta / 'tablas.md').write_text('\n\n'.join(partes) + '\n', encoding='utf-8')
    print('\n\n'.join(partes))


if __name__ == '__main__':
    main()
