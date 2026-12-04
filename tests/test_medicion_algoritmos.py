import unittest
from unittest.mock import patch
from juego.combate import Combate
from juego.dominio_combate import DominioCombate
from juego.vista_tactica import AnalisisDominio
from juego.coloreado import ColoreadoVisual


class MedicionAlgoritmosTest(unittest.TestCase):
    def test_knapsack_mide_cada_sugerencia_y_reinicio_limpia(self):
        g=Combate()
        self.assertIsNone(g.tiempo_knapsack_ms)
        with patch('juego.combate.perf_counter_ns',side_effect=[1_000_000,3_500_000,10_000_000,11_250_000]):
            g.sugerir();self.assertEqual(g.tiempo_knapsack_ms,2.5)
            g.sugerir();self.assertEqual(g.tiempo_knapsack_ms,1.25)
        g.reiniciar();self.assertIsNone(g.tiempo_knapsack_ms)

    def test_graph_guarda_tiempo_y_reutilizar_no_lo_convierte_en_cero(self):
        d=DominioCombate(0)
        self.assertIsNone(d.tiempo_ms)
        with patch('juego.dominio_combate.perf_counter_ns',side_effect=[1_000_000,1_025_000]) as reloj:
            d.organizar();d.organizar()
            self.assertEqual(reloj.call_count,2)
        self.assertEqual(d.tiempo_ms,.025)
        with patch('juego.vista_tactica.perf_counter_ns',side_effect=AssertionError('No debe recalcular')):
            a=AnalisisDominio(d,0)
        self.assertEqual(a.tiempo_ms,.025)
        self.assertEqual(a.colores,d.colores)

    def test_vista_previa_mide_sin_modificar_dominio(self):
        d=DominioCombate(0)
        with patch('juego.vista_tactica.perf_counter_ns',side_effect=[10_000,25_000]):
            a=AnalisisDominio(d,0)
        self.assertEqual(a.tiempo_ms,.015)
        self.assertIsNone(d.tiempo_ms)
        self.assertEqual(d.colores,{})
        self.assertFalse(d.activo)

    def test_cambiar_grafo_invalida_medicion_y_nueva_oleada_limpia_knapsack(self):
        g=Combate(grupal=True,encuentro='geto')
        g.sugerir();g.dominio.organizar()
        self.assertIsNotNone(g.tiempo_knapsack_ms)
        self.assertIsNotNone(g.dominio.tiempo_ms)
        g.actualizar_plan()
        self.assertIsNone(g.dominio.tiempo_ms)
        g.oleada_completa=True
        self.assertTrue(g.siguiente_oleada())
        self.assertIsNone(g.tiempo_knapsack_ms)
        self.assertIsNone(g.dominio.tiempo_ms)

    def test_practica_registra_tiempo_y_editar_lo_invalida(self):
        e=ColoreadoVisual()
        with patch('juego.coloreado.perf_counter_ns',side_effect=[100_000,100_100]):
            e.resolver()
        self.assertEqual(e.tiempo_ms,.0001)
        self.assertIsNotNone(e.cantidad)
        e.tocar('A');e.tocar('B')
        self.assertIsNone(e.tiempo_ms)
