"""Gráficas comparativas del informe, a partir de resumen_instancias.csv (benchmark v2).

Uso: python work/figuras_informe.py CARPETA_DE_RESULTADOS CARPETA_DE_SALIDA
Paleta: ranuras 1 a 3 de la paleta de referencia de dataviz (validadas en claro).
"""
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FixedLocator, FuncFormatter, LogLocator  # noqa: E402

AZUL = '#257de0'      # propio
NARANJA = '#f47230'   # comunidad
AQUA = '#00b894'      # referencia (BR / DP)
TEXTO = '#191919'
SECUNDARIO = '#666666'
REJILLA = '#e3e3e3'

plt.rcParams.update({
    'font.family': 'Arial', 'font.size': 9, 'axes.edgecolor': SECUNDARIO,
    'axes.labelcolor': TEXTO, 'xtick.color': TEXTO, 'ytick.color': TEXTO,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': REJILLA, 'grid.linewidth': 0.6,
    'legend.frameon': False, 'savefig.dpi': 300,
})


def fmt(valor, dec=0):
    s = f'{valor:,.{dec}f}'
    return s.replace(',', '\u0001').replace('.', ',').replace('\u0001', ' ')


def leer(carpeta):
    with open(carpeta / 'resumen_instancias.csv', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def agrupar(filas, familia, metodo, clave):
    """clave -> lista de (mediana_ns, razon_media) por instancia."""
    grupos = defaultdict(list)
    for f in filas:
        if f['familia'] == familia and f['metodo'] == metodo:
            razon = float(f['razon_media']) if f['razon_media'] else None
            grupos[clave(f)].append((float(f['mediana_ns']), razon))
    return grupos


def estilo(ax, xlabel, ylabel, log=False):
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(axis='x', visible=False)
    if log:
        ax.set_yscale('log')
        ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1.0,)))
        ax.yaxis.set_minor_locator(LogLocator(base=10, subs=(2, 3, 5, 7, 9)))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: fmt(v, 0 if v >= 1 else 2)
                                                   if v >= 1 else fmt(v, 3)))
    else:
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: fmt(v, 0)))


def etiquetar_final(ax, x, y, texto, color):
    ax.annotate(texto, xy=(x, y), xytext=(6, 0), textcoords='offset points',
                color=color, va='center', fontsize=9, fontweight='bold')


def guardar(fig, carpeta, nombre):
    fig.tight_layout()
    fig.savefig(carpeta / f'{nombre}.png', dpi=300)
    plt.close(fig)
    print('Figura guardada:', nombre)


def serie_mediana_iqr(grupos, claves, escala):
    med, q1, q3 = [], [], []
    for c in claves:
        vals = [v[0] / escala for v in grupos[c]]
        med.append(statistics.median(vals))
        if len(vals) > 1:
            a, _, b = statistics.quantiles(vals, n=4, method='inclusive')
        else:
            a = b = vals[0]
        q1.append(a)
        q3.append(b)
    return med, q1, q3


def figura_calidad_knapsack(filas, carpeta):
    tam = sorted({int(f['tamano']) for f in filas if f['familia'] == 'Knapsack'})
    prop = agrupar(filas, 'Knapsack', 'propio', lambda f: int(f['tamano']))
    com = agrupar(filas, 'Knapsack', 'comunidad', lambda f: int(f['tamano']))
    y_prop = [statistics.mean(r for _, r in prop[t]) * 100 for t in tam]
    y_com = [statistics.mean(r for _, r in com[t]) * 100 for t in tam]
    x = list(range(len(tam)))
    fig, ax = plt.subplots(figsize=(6.5, 3.5))
    ax.axhline(100, color=SECUNDARIO, linestyle=':', linewidth=1)
    ax.plot(x, y_prop, color=AZUL, marker='o', markersize=5, linewidth=1.8, label='Propio (muestreo)')
    ax.plot(x, y_com, color=NARANJA, marker='o', markersize=5, linewidth=1.8, label='Comunidad (ModifiedGreedy)')
    ax.set_xticks(x)
    ax.set_xticklabels([str(t) for t in tam])
    ax.set_ylim(60, 102)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: fmt(v, 0) + ' %'))
    estilo(ax, 'Número de técnicas', 'Daño relativo al óptimo')
    etiquetar_final(ax, x[-1], y_prop[-1], f'Propio {fmt(y_prop[-1], 2)} %', AZUL)
    etiquetar_final(ax, x[-1], y_com[-1], f'Comunidad {fmt(y_com[-1], 2)} %', NARANJA)
    ax.legend(loc='lower left')
    guardar(fig, carpeta, 'figura_1_calidad_knapsack')


def figura_tiempo_knapsack(filas, carpeta):
    tam = sorted({int(f['tamano']) for f in filas if f['familia'] == 'Knapsack'})
    series = {m: agrupar(filas, 'Knapsack', m, lambda f: int(f['tamano'])) for m in ('propio', 'comunidad', 'dp')}
    nombres = {'propio': ('Propio (muestreo)', AZUL), 'comunidad': ('Comunidad (ModifiedGreedy)', NARANJA),
               'dp': ('Programación dinámica (referencia)', AQUA)}
    x = list(range(len(tam)))
    fig, ax = plt.subplots(figsize=(6.5, 3.5))
    for m in ('dp', 'propio', 'comunidad'):
        y = [statistics.median(v[0] for v in series[m][t]) / 1e6 for t in tam]
        ax.plot(x, y, color=nombres[m][1], marker='o', markersize=5, linewidth=1.8, label=nombres[m][0])
        etiquetar_final(ax, x[-1], y[-1], fmt(y[-1], 3) + ' ms', nombres[m][1])
    ax.set_xticks(x)
    ax.set_xticklabels([str(t) for t in tam])
    estilo(ax, 'Número de técnicas', 'Tiempo mediano por llamada (ms, escala logarítmica)', log=True)
    ax.legend(loc='upper left')
    guardar(fig, carpeta, 'figura_2_tiempo_knapsack')


def figura_set_cover_aleatorio(filas, carpeta):
    pat = sorted({int(f['tamano']) for f in filas if f['familia'] == 'Set Cover aleatorio'})
    datos = [('propio', 'Propio (backtracking)', AZUL), ('referencia_br', 'Branch and Reduce (referencia)', AQUA),
             ('comunidad', 'Comunidad (voraz)', NARANJA)]
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    for metodo, nombre, color in datos:
        g = agrupar(filas, 'Set Cover aleatorio', metodo, lambda f: int(f['tamano']))
        med, q1, q3 = serie_mediana_iqr(g, pat, 1e3)
        ax.fill_between(pat, q1, q3, color=color, alpha=0.18, linewidth=0)
        ax.plot(pat, med, color=color, marker='o', markersize=4.5, linewidth=1.8, label=nombre)
        etiquetar_final(ax, pat[-1], med[-1], fmt(med[-1], 1) + ' µs', color)
    ax.set_xticks(pat)
    ax.set_xlim(pat[0] - 0.5, pat[-1] + 2.2)
    ax.set_yscale('log')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: fmt(v, 0)))
    estilo(ax, 'Número de patrones', 'Tiempo mediano (µs, escala logarítmica)', log=True)
    ax.legend(loc='upper left')
    guardar(fig, carpeta, 'figura_3_set_cover_aleatorio')


def figura_set_cover_disjunto(filas, carpeta):
    n = [4, 6, 8, 10, 12, 14]
    datos = [('propio', 'Propio (backtracking)', AZUL), ('referencia_br', 'Branch and Reduce (referencia)', AQUA),
             ('comunidad', 'Comunidad (voraz)', NARANJA)]
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    for metodo, nombre, color in datos:
        y = []
        for k in n:
            ids = [f for f in filas if f['familia'] == 'Set Cover sintético' and f['id'] == f'disjuntos-{k}'
                   and f['metodo'] == metodo]
            y.append(float(ids[0]['mediana_ns']) / 1e3)
        ax.plot(n, y, color=color, marker='o', markersize=5, linewidth=1.8, label=nombre)
        etiquetar_final(ax, n[-1], y[-1], fmt(y[-1], 1) + ' µs', color)
    ax.set_xticks(n)
    ax.set_xlim(3.5, 16)
    estilo(ax, 'Número de patrones disjuntos (igual al número de zonas)',
           'Tiempo mediano (µs, escala logarítmica)', log=True)
    ax.legend(loc='upper left')
    guardar(fig, carpeta, 'figura_4_set_cover_disjunto')


def figura_coloreado_aleatorio(filas, carpeta):
    tam = sorted({int(f['tamano']) for f in filas if f['familia'] == 'Grafo aleatorio'})
    datos = [('propio', 'Propio (backtracking)', AZUL), ('comunidad', 'Comunidad (DSATUR con poda)', NARANJA)]
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    for metodo, nombre, color in datos:
        g = agrupar(filas, 'Grafo aleatorio', metodo, lambda f: int(f['tamano']))
        med, q1, q3 = serie_mediana_iqr(g, tam, 1e6)
        ax.fill_between(tam, q1, q3, color=color, alpha=0.18, linewidth=0)
        ax.plot(tam, med, color=color, marker='o', markersize=4.5, linewidth=1.8, label=nombre)
        etiquetar_final(ax, tam[-1], med[-1], fmt(med[-1], 3) + ' ms', color)
    ax.set_xticks(tam)
    ax.set_xlim(tam[0] - 0.5, tam[-1] + 2.5)
    estilo(ax, 'Número de vértices', 'Tiempo mediano (ms, escala logarítmica)', log=True)
    ax.legend(loc='upper left')
    guardar(fig, carpeta, 'figura_5_coloreado_aleatorio')


def figura_coloreado_completo(filas, carpeta):
    n = list(range(4, 11))
    datos = [('propio', 'Propio (backtracking)', AZUL), ('comunidad', 'Comunidad (DSATUR con poda)', NARANJA)]
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    for metodo, nombre, color in datos:
        y = []
        for k in n:
            f = [x for x in filas if x['familia'] == 'Grafo completo' and x['id'] == f'K{k}' and x['metodo'] == metodo]
            y.append(float(f[0]['mediana_ns']) / 1e6)
        ax.plot(n, y, color=color, marker='o', markersize=5, linewidth=1.8, label=nombre)
        etiquetar_final(ax, n[-1], y[-1], fmt(y[-1], 3) + ' ms', color)
    ax.set_xticks(n)
    ax.set_xlim(3.5, 11.5)
    estilo(ax, 'Número de vértices (grafo completo K n)', 'Tiempo mediano (ms, escala logarítmica)', log=True)
    ax.legend(loc='upper left')
    guardar(fig, carpeta, 'figura_6_coloreado_completo')


def main():
    entrada, salida = Path(sys.argv[1]), Path(sys.argv[2])
    salida.mkdir(parents=True, exist_ok=True)
    filas = leer(entrada)
    figura_calidad_knapsack(filas, salida)
    figura_tiempo_knapsack(filas, salida)
    figura_set_cover_aleatorio(filas, salida)
    figura_set_cover_disjunto(filas, salida)
    figura_coloreado_aleatorio(filas, salida)
    figura_coloreado_completo(filas, salida)


if __name__ == '__main__':
    main()
