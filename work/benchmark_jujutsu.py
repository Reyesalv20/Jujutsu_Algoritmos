"""Benchmark reproducible de Knapsack, Set Cover y Graph Coloring (semilla 42).

Compara, sobre las mismas entradas, las implementaciones del proyecto (propias
y de la comunidad) y una referencia externa para Set Cover (Branch and Reduce).
Cada resultado se verifica fuera del intervalo cronometrado.

Uso desde la raíz del repositorio:
    python work/benchmark_jujutsu.py --out RUTA_SALIDA
"""
import argparse
import csv
import hashlib
import json
import platform
import random
import statistics
import subprocess
import sys
from collections import Counter
from datetime import datetime
from itertools import chain, combinations
from pathlib import Path
from time import perf_counter_ns

import networkx as nx

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from knapsack import resolver_knapsack  # noqa: E402
from knapsack_comunidad import resolver_knapsack_comunidad  # noqa: E402
from set_cover import resolver_set_cover  # noqa: E402
from set_cover_comunidad import resolver_set_cover_comunidad  # noqa: E402
from graph_coloring import resolver_coloreado  # noqa: E402
from graph_coloring_comunidad import resolver_coloreado_comunidad  # noqa: E402
from juego.encuentro_geto import objetivos_geto, grafo_rutas  # noqa: E402
from juego.cobertura import Cerco  # noqa: E402

SEMILLA = 42
LOTES = 9
LOTES_LENTOS = 3
UMBRAL_NS = 1_500_000
MAX_LLAMADAS = 512
MODULOS = ['knapsack.py', 'knapsack_comunidad.py', 'set_cover.py',
           'set_cover_comunidad.py', 'graph_coloring.py', 'graph_coloring_comunidad.py']


# ---------------------------------------------------------------- referencia
def dp_optimo(tecnicas, capacidad):
    """Programación dinámica 0/1 (referencia del valor óptimo)."""
    D = [0] * (capacidad + 1)
    for t in tecnicas:
        w, v = t['energia'], t['danio']
        for c in range(capacidad, w - 1, -1):
            D[c] = max(D[c], D[c - w] + v)
    return D[capacidad]


def preparar_cover(zonas_requeridas, ataques):
    coberturas = []
    alcanzables = set()
    for id_ataque, zonas in ataques.items():
        cobertura = zonas_requeridas & zonas
        if cobertura:
            coberturas.append((id_ataque, cobertura))
            alcanzables.update(cobertura)
    return coberturas, alcanzables, zonas_requeridas - alcanzables


def reduccion_por_dominancia(coberturas):
    maximales = []
    for id_ataque, zonas in sorted(coberturas, key=lambda par: len(par[1]), reverse=True):
        if not any(zonas <= mayor for _, mayor in maximales):
            maximales.append((id_ataque, zonas))
    return maximales


def restar_zonas(coberturas, zonas_cubiertas):
    restantes = []
    for id_ataque, zonas in coberturas:
        pendientes = zonas - zonas_cubiertas
        if pendientes:
            restantes.append((id_ataque, pendientes))
    return restantes


def cubrir_por_aristas(coberturas):
    grafo = nx.Graph()
    for id_ataque, zonas in coberturas:
        izquierda, derecha = zonas
        grafo.add_edge(izquierda, derecha, ataque=id_ataque)
    return [grafo.edges[arista]['ataque'] for arista in nx.min_edge_cover(grafo)]


def ramificar_y_reducir(coberturas):
    obligatorias = []
    while coberturas:
        coberturas = reduccion_por_dominancia(coberturas)
        frecuencias = Counter(chain.from_iterable(zonas for _, zonas in coberturas))
        zonas_forzadas = set()
        for id_ataque, zonas in coberturas:
            if any(frecuencias[zona] == 1 for zona in zonas):
                obligatorias.append(id_ataque)
                zonas_forzadas.update(zonas)
        if zonas_forzadas:
            coberturas = restar_zonas(coberturas, zonas_forzadas)
            continue
        id_pivote, zonas_pivote = coberturas[0]
        if len(zonas_pivote) == 2:
            return obligatorias + cubrir_por_aristas(coberturas)
        restantes = coberturas[1:]
        excluir = ramificar_y_reducir(restantes)
        incluir = [id_pivote] + ramificar_y_reducir(restar_zonas(restantes, zonas_pivote))
        return obligatorias + min((excluir, incluir), key=len)
    return obligatorias


def resolver_referencia(zonas_requeridas, ataques):
    """Branch and Reduce (Fomin, Grandoni y Kratsch, 2009), implementación experimental."""
    if not zonas_requeridas:
        return [], set()
    coberturas, _, inalcanzables = preparar_cover(zonas_requeridas, ataques)
    return ramificar_y_reducir(coberturas), inalcanzables


# ---------------------------------------------------------------- óptimos
def optimo_cover(universo, ataques):
    """Cardinalidad mínima por enumeración de subconjuntos (independiente de los métodos)."""
    alcanzables = set()
    for zonas in ataques.values():
        alcanzables |= zonas & universo
    if not alcanzables:
        return 0
    nombres = [n for n, z in ataques.items() if z & universo]
    for k in range(1, len(nombres) + 1):
        for combo in combinations(nombres, k):
            if alcanzables <= set().union(*(ataques[n] & universo for n in combo)):
                return k
    raise RuntimeError('Instancia sin cobertura')


def coloracion_valida(grafo, colores):
    return set(colores) == set(grafo) and all(
        colores[u] != colores[v] for u in grafo for v in grafo[u])


def chi_independiente(grafo):
    """Número cromático por búsqueda con saturación y ruptura de simetría (sin clique)."""
    nodos = list(grafo)

    def colorear(k):
        col = {}

        def rec(usados):
            if len(col) == len(nodos):
                return True
            u = max((x for x in nodos if x not in col),
                    key=lambda x: (len({col[v] for v in grafo[x] if v in col}), len(grafo[x])))
            prohibidos = {col[v] for v in grafo[u] if v in col}
            for c in range(1, min(usados + 1, k) + 1):
                if c in prohibidos:
                    continue
                col[u] = c
                if rec(max(usados, c)):
                    return True
                del col[u]
            return False

        return rec(0)

    for k in range(1, len(nodos) + 1):
        if colorear(k):
            return k
    return 0


# ---------------------------------------------------------------- instancias
def instancias_knapsack(rng):
    for n in (8, 12, 16, 20, 30, 50, 100):
        for r in range(30):
            tecnicas = [{'nombre': f'T{i}', 'energia': rng.randint(5, 60),
                         'danio': rng.randint(5, 120)} for i in range(n)]
            yield {'familia': 'Knapsack', 'id': f'n{n}-{r + 1:02d}', 'tamano': n,
                   'tecnicas': tecnicas, 'capacidad': sum(t['energia'] for t in tecnicas) // 2}


def instancias_set_cover(rng):
    zonas = [f'Z{i}' for i in range(10)]
    for p in range(6, 21, 2):
        for r in range(12):
            ataques = {f'P{i}': {z for z in zonas if rng.random() < 0.30} for i in range(p)}
            yield {'familia': 'Set Cover aleatorio', 'id': f'm{p}-{r + 1:02d}', 'tamano': p,
                   'universo': set(zonas), 'ataques': ataques}
    for oleada in range(3):
        obj = objetivos_geto(oleada)
        cerco = Cerco(obj, list(range(len(obj))), True)
        yield {'familia': 'Set Cover Geto', 'id': f'fase {oleada + 1}', 'tamano': len(obj),
               'universo': set(cerco.universo),
               'ataques': {k: set(v) for k, v in cerco.ataques.items()}}
    for n in (4, 6, 8, 10, 12, 14):
        yield {'familia': 'Set Cover sintético', 'id': f'disjuntos-{n}', 'tamano': n,
               'universo': {f'Z{i}' for i in range(n)},
               'ataques': {f'P{i}': {f'Z{i}'} for i in range(n)}}
    for g in (4, 2):
        ataques = {}
        for j in range(g):
            t = [f'Z{3 * j + k}' for k in range(3)]
            ataques[f'T{j}'] = set(t)
            for k in range(3):
                ataques[f'U{j}-{k}'] = {t[k]}
            for a, b in combinations(range(3), 2):
                ataques[f'D{j}-{a}{b}'] = {t[a], t[b]}
        yield {'familia': 'Set Cover sintético', 'id': f'dominados-{g * 7}', 'tamano': g * 7,
               'universo': {f'Z{i}' for i in range(3 * g)}, 'ataques': ataques}
    ataques = {f'P{i}': {f'Z{i}', f'Z{(i + 1) % 14}'} for i in range(14)}
    yield {'familia': 'Set Cover sintético', 'id': 'ciclo-14', 'tamano': 14,
           'universo': {f'Z{i}' for i in range(14)}, 'ataques': ataques}


def grafo_completo(n):
    return {f'V{i}': [f'V{j}' for j in range(n) if j != i] for i in range(n)}


def grafo_camino(n):
    g = {f'V{i}': [] for i in range(n)}
    for i in range(n - 1):
        g[f'V{i}'].append(f'V{i + 1}')
        g[f'V{i + 1}'].append(f'V{i}')
    return g


def grafo_corona(n):
    g = {f'A{i}': [] for i in range(n)} | {f'B{i}': [] for i in range(n)}
    for i in range(n):
        for j in range(n):
            if i != j:
                g[f'A{i}'].append(f'B{j}')
                g[f'B{j}'].append(f'A{i}')
    return g


def instancias_coloreado(rng):
    for n in range(4, 17, 2):
        for r in range(12):
            g = {f'V{i}': [] for i in range(n)}
            for i in range(n):
                for j in range(i):
                    if rng.random() < 0.5:
                        g[f'V{i}'].append(f'V{j}')
                        g[f'V{j}'].append(f'V{i}')
            yield {'familia': 'Grafo aleatorio', 'id': f'n{n}-{r + 1:02d}', 'tamano': n,
                   'grafo': g, 'lotes': LOTES}
    for oleada in range(3):
        obj = objetivos_geto(oleada)
        g = grafo_rutas(oleada, obj, list(range(len(obj))))
        yield {'familia': 'Graph Coloring Geto', 'id': f'fase {oleada + 1}', 'tamano': len(obj),
               'grafo': {k: list(v) for k, v in g.items()}, 'lotes': LOTES}
    for n in range(4, 11):
        yield {'familia': 'Grafo completo', 'id': f'K{n}', 'tamano': n,
               'grafo': grafo_completo(n), 'lotes': LOTES_LENTOS if n >= 9 else LOTES}
    yield {'familia': 'Caso estructurado', 'id': 'camino-8', 'tamano': 8,
           'grafo': grafo_camino(8), 'lotes': LOTES}
    yield {'familia': 'Caso estructurado', 'id': 'corona-8', 'tamano': 8,
           'grafo': grafo_corona(4), 'lotes': LOTES}


# ---------------------------------------------------------------- medición
def medir(metodos, lotes, n_fijo=None):
    """metodos: lista de (nombre, fn, pre). pre(lote) corre fuera del cronómetro."""
    n_por = {}
    for nombre, fn, pre in metodos:
        if n_fijo is not None:
            n_por[nombre] = n_fijo
            continue
        n = 1
        while True:
            pre(0)
            inicio = perf_counter_ns()
            for _ in range(n):
                fn()
            if perf_counter_ns() - inicio >= UMBRAL_NS or n >= MAX_LLAMADAS:
                break
            n *= 2
        n_por[nombre] = n
    registros = []
    for lote in range(lotes):
        r = lote % len(metodos)
        for nombre, fn, pre in metodos[r:] + metodos[:r]:
            pre(lote)
            n = n_por[nombre]
            inicio = perf_counter_ns()
            for _ in range(n):
                resultado = fn()
            duracion = perf_counter_ns() - inicio
            registros.append({'metodo': nombre, 'lote': lote, 'llamadas': n,
                              'duracion_ns': duracion, 'por_llamada_ns': duracion / n,
                              'resultado': resultado})
    return registros


SIN_PRE = lambda lote: None  # noqa: E731


def evaluar(inst, metodo, res):
    """Devuelve (valido, costo, es_optimo, razon_daño) según la familia."""
    if inst['familia'] == 'Knapsack':
        if metodo == 'dp':
            return res == inst['opt'], res, res == inst['opt'], 1.0
        nombres, danio, energia = res
        mapa = {t['nombre']: t for t in inst['tecnicas']}
        valido = (len(set(nombres)) == len(nombres)
                  and sum(mapa[n]['danio'] for n in nombres) == danio
                  and sum(mapa[n]['energia'] for n in nombres) == energia
                  and energia <= inst['capacidad'])
        return valido, danio, danio == inst['opt'], (danio / inst['opt'] if inst['opt'] else 1.0)
    if inst['familia'].startswith('Set Cover'):
        elegidos, inalcanzables = res
        u, at = inst['universo'], inst['ataques']
        alc = set().union(*(at[n] & u for n in at)) if at else set()
        cubiertos = set().union(*(at[n] & u for n in elegidos)) if elegidos else set()
        valido = (len(set(elegidos)) == len(elegidos) and set(elegidos) <= at.keys()
                  and alc <= cubiertos and inalcanzables == u - alc)
        return valido, len(elegidos), len(elegidos) == inst['opt'], None
    colores, k = res
    valido = coloracion_valida(inst['grafo'], colores) and k == len(set(colores.values()))
    return valido, k, k == inst['opt'], None


def metodos_de(inst):
    f = inst['familia']
    if f == 'Knapsack':
        cap, tec = inst['capacidad'], inst['tecnicas']
        return [('propio', lambda: resolver_knapsack(tec, cap), None),
                ('comunidad', lambda: resolver_knapsack_comunidad(tec, cap), None),
                ('dp', lambda: dp_optimo(tec, cap), None)]
    if f.startswith('Set Cover'):
        u, at = inst['universo'], inst['ataques']
        return [('propio', lambda: resolver_set_cover(set(u), at), None),
                ('referencia_br', lambda: resolver_referencia(set(u), at), None),
                ('comunidad', lambda: resolver_set_cover_comunidad(set(u), at), None)]
    g = inst['grafo']
    return [('propio', lambda: resolver_coloreado(g), None),
            ('comunidad', lambda: resolver_coloreado_comunidad(g), None)]


def referencia_optima(inst):
    f = inst['familia']
    if f == 'Knapsack':
        return dp_optimo(inst['tecnicas'], inst['capacidad'])
    if f.startswith('Set Cover'):
        return optimo_cover(inst['universo'], inst['ataques'])
    return chi_independiente(inst['grafo'])


def ejecutar(inst, filas_medicion):
    inst['opt'] = referencia_optima(inst)
    metodos = [(n, fn, SIN_PRE) for n, fn, _ in metodos_de(inst)]
    if inst['familia'] == 'Knapsack':
        # Una llamada por lote, con semilla propia de cada lote (fuera del cronómetro).
        metodos = [(n, fn, (lambda lote: random.seed(SEMILLA + lote)) if n == 'propio' else SIN_PRE)
                   for n, fn, _ in metodos]
        registros = medir(metodos, LOTES, n_fijo=1)
    else:
        registros = medir(metodos, inst.get('lotes', LOTES))
    por_metodo = {}
    for r in registros:
        valido, costo, optimo, ratio = evaluar(inst, r['metodo'], r['resultado'])
        por_metodo.setdefault(r['metodo'], []).append((r, valido, costo, optimo, ratio))
        filas_medicion.append({
            'familia': inst['familia'], 'id': inst['id'], 'tamano': inst['tamano'],
            'metodo': r['metodo'], 'lote': r['lote'], 'llamadas': r['llamadas'],
            'duracion_ns': r['duracion_ns'], 'por_llamada_ns': round(r['por_llamada_ns'], 3),
            'costo': costo, 'optimo': int(optimo), 'valido': int(valido),
            'razon_danio': '' if ratio is None else round(ratio, 6)})
    resumen = {}
    for metodo, lista in por_metodo.items():
        tiempos = [x[0]['por_llamada_ns'] for x in lista]
        razones = [x[4] for x in lista if x[4] is not None]
        resumen[metodo] = {
            'mediana_ns': statistics.median(tiempos),
            'lotes_optimo': sum(x[3] for x in lista),
            'lotes_validos': sum(x[1] for x in lista),
            'lotes': len(lista),
            'costo': lista[0][2],
            'optimo': inst['opt'],
            'razon_media': statistics.mean(razones) if razones else None}
    return resumen


# ---------------------------------------------------------------- formato
def num(x, dec):
    s = f'{x:,.{dec}f}'
    return s.replace(',', '\u0001').replace('.', ',').replace('\u0001', ' ')


def cuartiles(valores, dec):
    if len(valores) < 2:
        return num(valores[0], dec) if valores else '-'
    q1, _, q3 = statistics.quantiles(valores, n=4, method='inclusive')
    return f'[{num(q1, dec)}–{num(q3, dec)}]'


def info_entorno():
    def git(*args):
        return subprocess.run(['git', *args], cwd=RAIZ, capture_output=True,
                              text=True).stdout.strip()
    hashes = {m: hashlib.sha256((RAIZ / m).read_bytes()).hexdigest() for m in MODULOS}
    return {
        'fecha': datetime.now().isoformat(timespec='seconds'),
        'revision_git': git('rev-parse', 'HEAD'),
        'rama': git('rev-parse', '--abbrev-ref', 'HEAD'),
        'sistema': platform.platform(), 'procesador': platform.processor(),
        'python': platform.python_version(),
        'networkx': nx.__version__, 'semilla': SEMILLA,
        'lotes': LOTES, 'lotes_lentos': LOTES_LENTOS,
        'umbral_calibracion_ms': UMBRAL_NS / 1e6, 'max_llamadas_por_lote': MAX_LLAMADAS,
        'sha256_modulos': hashes}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True, help='carpeta de salida')
    args = parser.parse_args()
    salida = Path(args.out)
    salida.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEMILLA)
    mediciones = []
    filas = []  # resumen por instancia y método
    instancias = {'knapsack': list(instancias_knapsack(rng)),
                  'cover': list(instancias_set_cover(rng)),
                  'coloreado': list(instancias_coloreado(rng))}
    total = sum(len(v) for v in instancias.values())
    hecho = 0
    for grupo in instancias.values():
        for inst in grupo:
            resumen = ejecutar(inst, mediciones)
            for metodo, datos in resumen.items():
                filas.append({'familia': inst['familia'], 'id': inst['id'],
                              'tamano': inst['tamano'], 'metodo': metodo, **datos})
            hecho += 1
            print(f'{hecho}/{total} {inst["familia"]} {inst["id"]}', flush=True)

    with open(salida / 'mediciones.csv', 'w', newline='', encoding='utf-8') as f:
        escritor = csv.DictWriter(f, fieldnames=list(mediciones[0].keys()))
        escritor.writeheader()
        escritor.writerows(mediciones)
    with open(salida / 'resumen_instancias.csv', 'w', newline='', encoding='utf-8') as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)
    entorno = info_entorno()
    entorno['instancias'] = total
    entorno['lotes_medidos'] = len(mediciones)
    with open(salida / 'entorno.json', 'w', encoding='utf-8') as f:
        json.dump(entorno, f, ensure_ascii=False, indent=2)
    print('Listo:', salida)


if __name__ == '__main__':
    main()
