"""Pruebas de graph_coloring. Comprueban restricciones, no salidas fijas."""
import copy
import itertools
import random
import unittest

from graph_coloring import (backtracking, greedy, resolver_coloreado,
                            validar_grafo, verificar)


def arista(grafo, a, b):
    """Añade una arista no dirigida en un grafo de listas."""
    grafo.setdefault(a, []).append(b)
    grafo.setdefault(b, []).append(a)
    return grafo


def minimo_por_fuerza_bruta(grafo):
    """Número cromático calculado probando todas las coloraciones (solo grafos pequeños)."""
    nodos = list(grafo)
    if not nodos:
        return 0
    for k in range(1, len(nodos) + 1):
        for valores in itertools.product(range(1, k + 1), repeat=len(nodos)):
            if verificar(grafo, dict(zip(nodos, valores)), k):
                return k
    return len(nodos)


class ResolverColoreadoTest(unittest.TestCase):
    def test_grafo_vacio(self):
        self.assertEqual(resolver_coloreado({}), ({}, 0))

    def test_vertice_aislado(self):
        coloracion, cantidad = resolver_coloreado({"A": []})
        self.assertEqual(cantidad, 1)
        self.assertTrue(verificar({"A": []}, coloracion, 1))

    def test_camino_de_tres_usa_dos_colores(self):
        grafo = arista(arista({"A": [], "B": [], "C": []}, "A", "B"), "B", "C")
        coloracion, cantidad = resolver_coloreado(grafo)
        self.assertEqual(cantidad, 2)
        self.assertTrue(verificar(grafo, coloracion, cantidad))

    def test_triangulo_requiere_tres_colores(self):
        grafo = arista(arista(arista({"A": [], "B": [], "C": []}, "A", "B"), "B", "C"), "A", "C")
        coloracion, cantidad = resolver_coloreado(grafo)
        self.assertEqual(cantidad, 3)
        self.assertTrue(verificar(grafo, coloracion, cantidad))

    def test_ciclo_de_cuatro_es_bipartito(self):
        grafo = {"A": [], "B": [], "C": [], "D": []}
        for a, b in [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")]:
            arista(grafo, a, b)
        coloracion, cantidad = resolver_coloreado(grafo)
        self.assertEqual(cantidad, 2)
        self.assertTrue(verificar(grafo, coloracion, cantidad))

    def test_componentes_desconectados(self):
        grafo = arista(arista({"A": [], "B": [], "C": [], "D": []}, "A", "B"), "C", "D")
        coloracion, cantidad = resolver_coloreado(grafo)
        self.assertEqual(cantidad, 2)
        self.assertTrue(verificar(grafo, coloracion, cantidad))

    def test_coincide_con_fuerza_bruta_en_grafos_aleatorios(self):
        generador = random.Random(2026)  # semilla local; no altera el estado global
        for _ in range(60):
            n = generador.randint(1, 6)
            grafo = {f"V{i}": [] for i in range(n)}
            for i, j in itertools.combinations(grafo, 2):
                if generador.random() < 0.5:
                    arista(grafo, i, j)
            coloracion, cantidad = resolver_coloreado(grafo)
            self.assertEqual(cantidad, minimo_por_fuerza_bruta(grafo), grafo)
            self.assertTrue(verificar(grafo, coloracion, cantidad), grafo)

    def test_no_modifica_la_entrada(self):
        grafo = arista({"A": [], "B": [], "C": []}, "A", "B")
        original = copy.deepcopy(grafo)
        resolver_coloreado(grafo)
        self.assertEqual(grafo, original)


class BacktrackingTest(unittest.TestCase):
    def test_triangulo_con_dos_colores_no_tiene_solucion(self):
        grafo = arista(arista(arista({"A": [], "B": [], "C": []}, "A", "B"), "B", "C"), "A", "C")
        self.assertIsNone(backtracking(grafo, 2))

    def test_devuelve_coloracion_valida_con_k_suficiente(self):
        grafo = arista({"A": [], "B": []}, "A", "B")
        coloracion = backtracking(grafo, 2)
        self.assertTrue(verificar(grafo, coloracion, 2))


class GreedyTest(unittest.TestCase):
    def test_triangulo_con_dos_colores_devuelve_none(self):
        grafo = arista(arista(arista({"A": [], "B": [], "C": []}, "A", "B"), "B", "C"), "A", "C")
        self.assertIsNone(greedy(grafo, 2))

    def test_si_responde_la_coloracion_es_valida(self):
        grafo = arista(arista({"A": [], "B": [], "C": []}, "A", "B"), "B", "C")
        coloracion = greedy(grafo, 3)
        self.assertTrue(verificar(grafo, coloracion, 3))


class VerificarTest(unittest.TestCase):
    def setUp(self):
        self.grafo = arista({"A": [], "B": []}, "A", "B")

    def test_acepta_coloracion_valida(self):
        self.assertTrue(verificar(self.grafo, {"A": 1, "B": 2}, 2))

    def test_rechaza_arista_con_mismo_color(self):
        self.assertFalse(verificar(self.grafo, {"A": 1, "B": 1}, 2))

    def test_rechaza_color_fuera_de_rango(self):
        self.assertFalse(verificar(self.grafo, {"A": 1, "B": 3}, 2))
        self.assertFalse(verificar(self.grafo, {"A": 0, "B": 1}, 2))

    def test_rechaza_coloracion_incompleta(self):
        self.assertFalse(verificar(self.grafo, {"A": 1}, 2))

    def test_rechaza_none(self):
        self.assertFalse(verificar(self.grafo, None, 2))


class ValidacionTest(unittest.TestCase):
    def test_rechaza_no_diccionario(self):
        with self.assertRaises(ValueError):
            validar_grafo([("A", "B")])

    def test_rechaza_vecino_inexistente(self):
        with self.assertRaises(ValueError):
            resolver_coloreado({"A": ["Z"]})

    def test_rechaza_conexion_asimetrica(self):
        with self.assertRaises(ValueError):
            resolver_coloreado({"A": ["B"], "B": []})

    def test_rechaza_autoarista(self):
        with self.assertRaises(ValueError):
            resolver_coloreado({"A": ["A"]})

    def test_rechaza_k_negativo_en_backtracking(self):
        with self.assertRaises(ValueError):
            backtracking({"A": []}, -1)

    def test_acepta_vecinos_como_conjunto(self):
        grafo = {"A": {"B"}, "B": {"A"}}
        self.assertEqual(resolver_coloreado(grafo)[1], 2)


if __name__ == "__main__":
    unittest.main()
