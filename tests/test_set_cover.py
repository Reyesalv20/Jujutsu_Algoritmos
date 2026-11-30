import unittest

from set_cover import resolver_set_cover


class TestSetCover(unittest.TestCase):
    def comprobar_solucion(self, zonas, ataques, cantidad, pendientes_esperadas):
        zonas_originales = zonas.copy()
        ataques_originales = {nombre: cobertura.copy() for nombre, cobertura in ataques.items()}

        elegidos, pendientes = resolver_set_cover(zonas, ataques)

        self.assertEqual(zonas, zonas_originales)
        self.assertEqual(ataques, ataques_originales)
        self.assertIsInstance(elegidos, list)
        self.assertIsInstance(pendientes, set)
        self.assertEqual(len(elegidos), cantidad)
        self.assertEqual(len(set(elegidos)), cantidad)
        self.assertTrue(set(elegidos) <= ataques.keys())
        cubiertas = set().union(*(ataques[nombre] for nombre in elegidos))
        self.assertEqual(pendientes, zonas - cubiertas)
        self.assertEqual(pendientes, pendientes_esperadas)

    def test_universo_vacio(self):
        self.comprobar_solucion(set(), {"norte": {"A"}}, 0, set())

    def test_un_ataque_cubre_todo(self):
        ataques = {"norte": {"A"}, "sur": {"B"}, "todo": {"A", "B", "fuera"}}
        self.comprobar_solucion({"A", "B"}, ataques, 1, set())

    def test_se_necesitan_varios_ataques(self):
        ataques = {"norte": {"A", "B", "C"}, "sur": {"C", "D", "E"}, "centro": {"B", "D"}}
        self.comprobar_solucion({"A", "B", "C", "D", "E"}, ataques, 2, set())

    def test_cobertura_parcial_minima(self):
        ataques = {"norte": {"A"}, "sur": {"B"}, "centro": {"A", "B", "fuera"}}
        self.comprobar_solucion({"A", "B", "C"}, ataques, 1, {"C"})

    def test_sin_ataques(self):
        self.comprobar_solucion({"A", "B"}, {}, 0, {"A", "B"})

    def test_ataques_redundantes_y_sin_cobertura_util(self):
        ataques = {"fuera": {"C"}, "vacio": set(), "norte": {"A"}, "sur": {"A"}, "centro": {"B"}}
        self.comprobar_solucion({"A", "B"}, ataques, 2, set())

    def test_varias_soluciones_optimas(self):
        ataques = {"norte": {"A", "B"}, "sur": {"A", "C"}, "centro": {"B", "C"}}
        self.comprobar_solucion({"A", "B", "C"}, ataques, 2, set())

    def test_ejemplo_original(self):
        zonas = set("12345678")
        ataques = {
            "primero": set("1235"),
            "segundo": set("3467"),
            "tercero": set("1258"),
            "cuarto": {"8"},
        }
        self.comprobar_solucion(zonas, ataques, 2, set())
