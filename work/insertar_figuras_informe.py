"""Inserta figuras APA 7 (capturas y gráficas) en el informe corregido, sin tocar el resto.

Uso:
    python work/insertar_figuras_informe.py ENTRADA.docx CARPETA_FIGURAS SALIDA.docx
Las figuras se numeran con campos SEQ de Word y el índice de figuras es un campo TOC \\c "Figura".
"""
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches

# (archivo, título, nota)
CAPTURAS = [
    ('captura_inicio.png', 'Pantalla de inicio del prototipo',
     'Captura estática generada con el código de dibujo de la interfaz (revisión 47e226a). '
     'No es una captura de la ventana de Tk.'),
    ('captura_combate_knapsack.png', 'Combate con la selección de técnicas por Knapsack',
     'Captura estática generada con el código de dibujo de la interfaz (revisión 47e226a). '
     'Muestra las técnicas disponibles, la energía del turno y el botón de sugerencia.'),
    ('captura_comparacion_knapsack.png', 'Comparación de Knapsack entre la heurística propia y la de la comunidad',
     'Captura estática de una sola ejecución por método, sobre el mismo catálogo y capacidad 100. '
     'Es una demostración y no sustituye las mediciones de la Tabla 6.'),
    ('captura_comparacion_set_cover.png', 'Comparación de Set Cover en la primera fase de Geto',
     'Captura estática de una sola ejecución por método, con el universo y los patrones de la primera fase. '
     'Es una demostración y no sustituye las mediciones de la Tabla 7.'),
    ('captura_comparacion_graph_coloring.png', 'Comparación de Graph Coloring en el combate contra Geto',
     'Captura estática de una sola ejecución por método, sobre el grafo del combate. '
     'Es una demostración y no sustituye las mediciones de la Tabla 11.'),
]

GRAFICAS = [
    ('figura_1_calidad_knapsack.png', 'Daño relativo al óptimo en 0/1 Knapsack según el número de técnicas',
     'Elaboración propia con los datos de la Tabla 6 (30 instancias por tamaño y nueve lotes por método). '
     'La línea punteada marca el óptimo (100 %).'),
    ('figura_2_tiempo_knapsack.png', 'Tiempo mediano por llamada en 0/1 Knapsack',
     'Elaboración propia con los datos de la Tabla 6. El eje vertical usa escala logarítmica. '
     'La programación dinámica se incluye como referencia del cálculo del óptimo.'),
    ('figura_3_set_cover_aleatorio.png', 'Tiempo mediano de Set Cover en instancias aleatorias',
     'Elaboración propia con los datos de la Tabla 8. Las bandas muestran el rango intercuartílico de las '
     'medianas por instancia (12 instancias por tamaño). El eje vertical usa escala logarítmica.'),
    ('figura_4_set_cover_disjunto.png', 'Tiempo mediano de Set Cover con patrones disjuntos',
     'Elaboración propia con los datos de la Tabla 10. El eje vertical usa escala logarítmica.'),
    ('figura_5_coloreado_aleatorio.png', 'Tiempo mediano de Graph Coloring en grafos aleatorios',
     'Elaboración propia con los datos de la Tabla 11. Las bandas muestran el rango intercuartílico de las '
     'medianas por instancia (12 grafos por tamaño). El eje vertical usa escala logarítmica.'),
    ('figura_6_coloreado_completo.png', 'Tiempo mediano de Graph Coloring en grafos completos',
     'Elaboración propia con los datos de la Tabla 12. El eje vertical usa escala logarítmica.'),
]


def buscar(doc, inicio, estilo=None):
    for p in doc.paragraphs:
        if p.text.strip().startswith(inicio) and (estilo is None or p.style.name == estilo):
            return p
    raise ValueError(f'No se encontró el párrafo: {inicio!r}')


class Insertor:
    """Inserta párrafos nuevos en orden, después de un ancla."""

    def __init__(self, doc, ancla, antes=False):
        self.doc = doc
        self.ancla = ancla._p
        self.antes = antes
        self.ultimo = ancla._p

    def _colocar(self, paragraph):
        if self.antes:
            self.ancla.addprevious(paragraph._p)
        else:
            self.ultimo.addnext(paragraph._p)
            self.ultimo = paragraph._p

    def parrafo(self, texto, estilo=None):
        p = self.doc.add_paragraph(texto, style=estilo)
        self._colocar(p)
        return p

    def encabezado(self, texto):
        return self.parrafo(texto, 'Heading 2')

    def figura(self, numero, imagen, titulo, nota):
        p_titulo = self.doc.add_paragraph()
        p_titulo.paragraph_format.keep_with_next = True
        r = p_titulo.add_run('Figura ')
        r.bold = True
        campo = OxmlElement('w:fldSimple')
        campo.set(qn('w:instr'), ' SEQ Figura \\* ARABIC ')
        run = OxmlElement('w:r')
        rpr = OxmlElement('w:rPr')
        negrita = OxmlElement('w:b')
        rpr.append(negrita)
        run.append(rpr)
        texto = OxmlElement('w:t')
        texto.text = str(numero)
        run.append(texto)
        campo.append(run)
        p_titulo._p.append(campo)
        p_titulo.add_run().add_break()
        t = p_titulo.add_run(titulo)
        t.italic = True
        self._colocar(p_titulo)

        p_img = self.doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(str(imagen), width=Inches(6.0))
        self._colocar(p_img)

        p_nota = self.doc.add_paragraph()
        n = p_nota.add_run('Nota.')
        n.italic = True
        p_nota.add_run(' ' + nota + ' Fuente: Cruz Pineda et al. (2026).')
        self._colocar(p_nota)


def agregar_indice_figuras(doc, titulos):
    """Índice de figuras como campo TOC \\c "Figura", con texto inicial para que se vea sin actualizar."""
    ancla = buscar(doc, 'Tabla 13. Tiempos de Graph Coloring en fases')
    encabezado = doc.add_paragraph()
    encabezado.add_run('ÍNDICE DE FIGURAS').bold = True
    entradas = []
    for n, titulo in enumerate(titulos, start=1):
        p = doc.add_paragraph()
        p.add_run(f'Figura {n}. {titulo}\t1')
        entradas.append(p)
    primero, ultimo = entradas[0], entradas[-1]
    # Campo que abarca las entradas: inicio en la primera, fin en la última.
    inicio = OxmlElement('w:r')
    fc = OxmlElement('w:fldChar')
    fc.set(qn('w:fldCharType'), 'begin')
    inicio.append(fc)
    instr = OxmlElement('w:r')
    it = OxmlElement('w:instrText')
    it.set(qn('xml:space'), 'preserve')
    it.text = ' TOC \\h \\z \\c "Figura" '
    instr.append(it)
    sep = OxmlElement('w:r')
    fs = OxmlElement('w:fldChar')
    fs.set(qn('w:fldCharType'), 'separate')
    sep.append(fs)
    # El párrafo no tiene pPr ni runs previos: el campo empieza al inicio del párrafo.
    primero._p.insert(0, inicio)
    primero._p.insert(1, instr)
    primero._p.insert(2, sep)
    fin = OxmlElement('w:r')
    fe = OxmlElement('w:fldChar')
    fe.set(qn('w:fldCharType'), 'end')
    fin.append(fe)
    ultimo._p.append(fin)
    anterior = ancla._p
    for elemento in [encabezado] + entradas:
        anterior.addnext(elemento._p)
        anterior = elemento._p


def activar_actualizacion_campos(doc):
    settings = doc.settings.element
    actualizar = OxmlElement('w:updateFields')
    actualizar.set(qn('w:val'), 'true')
    settings.append(actualizar)


def main():
    entrada, carpeta, salida = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    doc = Document(str(entrada))

    # 1. Índice de figuras, después del índice de tablas.
    agregar_indice_figuras(doc, [t for _, t, _ in CAPTURAS + GRAFICAS])

    # 2. Sección 6.5 con capturas, antes de la sección VII.
    ancla_vii = buscar(doc, 'VII. Resultados y discusión', 'Heading 1')
    ins = Insertor(doc, ancla_vii, antes=True)
    ins.encabezado('6.5 Interfaz del prototipo y comparaciones')
    ins.parrafo('La Figura 1 muestra la pantalla de inicio del prototipo y la Figura 2, el combate con la '
                'selección de técnicas por 0/1 Knapsack. Las Figuras 3 a 5 presentan la vista de comparación '
                'que el jugador abre desde la interfaz para cada problema.')
    carpeta_capturas = carpeta.parent / 'capturas'
    for n, (archivo, titulo, nota) in enumerate(CAPTURAS, start=1):
        ins.figura(n, carpeta_capturas / archivo, titulo, nota)

    # 3. Gráficas después de cada tabla correspondiente.
    def bloque(ancla_texto, texto_previo, indices):
        insertor = Insertor(doc, buscar(doc, ancla_texto))
        insertor.parrafo(texto_previo)
        for i in indices:
            archivo, titulo, nota = GRAFICAS[i]
            insertor.figura(len(CAPTURAS) + i + 1, carpeta / archivo, titulo, nota)

    bloque('Nota. Treinta instancias por tamaño',
           'Las Figuras 6 y 7 comparan la calidad y el tiempo de las dos heurísticas de 0/1 Knapsack con los '
           'valores de la Tabla 6.', [0, 1])
    bloque('Nota. Para cada entrada se calculó una mediana',
           'La Figura 8 representa las medianas de la Tabla 8, incluidas sus bandas de cuartiles.', [2])
    bloque('Nota. Cada tiempo es la mediana de nueve lotes en una instancia',
           'La Figura 9 muestra la progresión de la Tabla 10 en escala logarítmica.', [3])
    bloque('Nota. Doce grafos por tamaño',
           'La Figura 10 representa las medianas de la Tabla 11 para los grafos aleatorios.', [4])
    bloque('Nota. En cada grafo, ambos métodos',
           'La Figura 11 muestra los tiempos de la Tabla 12 para los grafos completos.', [5])

    activar_actualizacion_campos(doc)
    doc.save(str(salida))
    print('Guardado:', salida)


if __name__ == '__main__':
    main()
