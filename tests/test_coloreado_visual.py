import copy
import unittest
from unittest.mock import patch
from juego.coloreado import ColoreadoVisual


class ColoreadoVisualTest(unittest.TestCase):
    def test_escenarios_y_soluciones(self):
        estado = ColoreadoVisual()
        for nombre, cantidad in [('Camino',2),('Triángulo',3),('Ciclo',3),('Completo',5)]:
            estado.cargar(nombre)
            original=copy.deepcopy(estado.grafo)
            estado.resolver()
            self.assertEqual(estado.cantidad,cantidad)
            self.assertEqual(estado.conflictos,[])
            self.assertEqual(estado.grafo,original)
            self.assertEqual(set(estado.visibles),set(original))

    def test_editar_invalida_resultado_y_conserva_simetria(self):
        e=ColoreadoVisual();e.resolver()
        e.tocar('A');e.tocar('B')
        self.assertNotIn('B',e.grafo['A']);self.assertNotIn('A',e.grafo['B'])
        self.assertIsNone(e.cantidad);self.assertEqual(e.visibles,{})
        e.tocar('A');e.tocar('B')
        self.assertIn('B',e.grafo['A']);self.assertIn('A',e.grafo['B'])

    def test_recorrido_y_salto_al_final(self):
        e=ColoreadoVisual();e.resolver();resultado=e.coloracion.copy()
        e.iniciar_pasos();self.assertEqual(e.visibles,{})
        e.siguiente();self.assertEqual(len(e.visibles),1)
        e.mostrar_todo();self.assertEqual(e.visibles,resultado)
        e.siguiente();self.assertEqual(e.visibles,resultado)

    def test_cancelar_seleccion_no_cambia_resultado(self):
        e=ColoreadoVisual();e.resolver();resultado=e.coloracion.copy()
        e.tocar('A');e.tocar('A')
        self.assertIsNone(e.seleccion);self.assertEqual(e.coloracion,resultado)

    def test_rechaza_salida_invalida_sin_presentarla_como_exito(self):
        e=ColoreadoVisual()
        with patch('juego.coloreado.resolver_coloreado',return_value=({'A':1},1)):
            e.resolver()
        self.assertIsNone(e.cantidad);self.assertIsNotNone(e.error)
        self.assertEqual(e.visibles,{})

    def test_cambiar_escenario_limpia_resultado_y_seleccion(self):
        e=ColoreadoVisual();e.resolver();e.tocar('A');e.cargar('Triángulo')
        self.assertIsNone(e.cantidad);self.assertIsNone(e.seleccion)
        self.assertEqual(len(e.grafo),3)
