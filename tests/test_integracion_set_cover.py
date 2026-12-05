import unittest
from unittest.mock import patch, Mock
from juego.combate import Combate
from juego.vista_cobertura import dibujar_cerco, dibujar_panel
from tests import test_dominios


class IntegracionSetCoverTest(unittest.TestCase):
    def crear(self):
        p=test_dominios.DominioTest().crear()
        p.combate=Combate(grupal=True,encuentro='geto')
        p.analisis=None
        return p

    def test_recorrido_pestana_resolver_aplicar_atacar(self):
        p=self.crear();p.cambiar_panel('Set Cover')
        self.assertIsNotNone(p.combate.cerco)
        p.resolver_cerco()
        self.assertTrue(p.combate.cerco.exacta)
        self.assertIsNotNone(p.combate.cerco.tiempo_ms)
        p.aplicar_cerco()
        self.assertEqual(p.panel,'Knapsack')
        self.assertEqual(p.combate.sellos,2)
        p.combate.elegidas={'Golpe reforzado'}
        with patch('juego.interfaz.time.monotonic',return_value=10):p.atacar()
        self.assertTrue(p.animacion['contraataque'])
        self.assertEqual(p.combate.vida,100)
        self.assertEqual(p.combate.ultimo_contraataque,0)
        self.assertEqual(p.combate.ultimo_bloqueado,17)
        with patch('juego.interfaz.time.monotonic',return_value=30):p.actualizar()
        self.assertIsNone(p.animacion)
        p.cambiar_panel('Set Cover')
        self.assertFalse(p.cerco_editable())
        p.canvas=Mock()
        dibujar_cerco(p,1180)
        p.canvas.create_oval.assert_not_called()  # No escudos activos tras consumirlos.
        p.texto=Mock();p.boton=Mock();p.caja=Mock()
        dibujar_panel(p,1180)
        self.assertTrue(any('CERCO CONSUMIDO' in str(llamada) for llamada in p.texto.call_args_list))

    def test_no_se_gastan_sellos_durante_expansion_ni_analisis(self):
        p=self.crear();p.cambiar_panel('Set Cover');p.resolver_cerco()
        for dominio,analisis in ((1,None),(None,Mock())):
            p.dominio=dominio;p.analisis=analisis
            self.assertFalse(p.cerco_editable())
            p.aplicar_cerco()
            self.assertEqual(p.combate.sellos,4)
            self.assertFalse(p.combate.cerco_usado)

    def test_se_conserva_el_plan_usado_y_se_limpia_en_siguiente_oleada(self):
        p=self.crear();p.cambiar_panel('Set Cover');p.resolver_cerco()
        plan=p.combate.cerco
        p.aplicar_cerco()
        p.combate.vidas_enemigos[0]=0
        self.assertIs(p.combate.preparar_cerco(),plan)
        p.combate.vidas_enemigos=[0]*5;p.combate.oleada_completa=True
        p.siguiente_oleada()
        p.cambiar_panel('Set Cover')
        self.assertEqual(len(p.combate.cerco.universo),8)
        self.assertIsNot(p.combate.cerco,plan)
        self.assertTrue(p.cerco_editable())
        self.assertEqual(p.combate.sellos,2)
