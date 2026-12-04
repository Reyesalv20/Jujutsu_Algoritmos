import unittest
from copy import deepcopy
from unittest.mock import patch
from juego.combate import Combate
from juego.cobertura import Cerco


class CoberturaTest(unittest.TestCase):
    def crear(self):
        return Combate(grupal=True,encuentro='geto')

    def armar(self,g):
        c=g.preparar_cerco();c.resolver()
        self.assertTrue(g.aplicar_cerco())
        return c

    def test_optimo_de_dos_patrones_cubre_oleadas(self):
        for oleada,n in ((0,5),(1,8),(2,1)):
            g=self.crear();g.oleada=oleada;g.reiniciar_grupo()
            c=g.preparar_cerco();c.resolver()
            self.assertEqual(len(c.universo),n)
            self.assertEqual(c.pendientes,set())
            self.assertEqual(len(c.elegidos),1 if n==1 else 2)
            self.assertTrue(c.exacta)

    def test_medicion_solo_del_algoritmo_y_datos_preservados(self):
        g=self.crear();c=g.preparar_cerco();antes=deepcopy(c.ataques)
        with patch('juego.cobertura.perf_counter_ns',side_effect=[1000,3200]):c.resolver()
        self.assertEqual(c.tiempo_ms,.0022)
        self.assertEqual(c.ataques,antes)

    def test_seleccion_manual_invalida_optimalidad_y_reporta_pendientes(self):
        c=self.crear().preparar_cerco();c.resolver()
        nombre=c.elegidos[0];c.alternar(nombre)
        self.assertFalse(c.exacta)
        self.assertEqual(c.pendientes,c.universo-c.cubiertos)
        self.assertTrue(c.pendientes)

    def test_resultado_invalido_no_se_aplica(self):
        g=self.crear();c=g.preparar_cerco()
        with patch('juego.cobertura.resolver_set_cover',return_value=(['inexistente'],set())):c.resolver()
        self.assertTrue(c.error);self.assertFalse(g.aplicar_cerco())
        self.assertEqual(g.sellos,4)

    def test_plan_completo_protege_una_sola_ofensiva(self):
        g=self.crear();self.armar(g)
        self.assertEqual(g.sellos,2)
        g.elegidas={'Golpe reforzado'};g.atacar()
        self.assertEqual(g.vida,100)
        self.assertGreater(g.ultimo_bloqueado,0)
        self.assertFalse(g.barrera_objetivos)
        g.elegidas={'Golpe reforzado'};g.atacar()
        self.assertLess(g.vida,100)
        self.assertEqual(g.ultimo_bloqueado,0)
        self.assertFalse(g.aplicar_cerco())

    def test_apoyo_no_consume_ni_activa_cerco_pendiente(self):
        g=self.crear();self.armar(g);pendientes=set(g.barrera_objetivos)
        g.elegidas={'Infinito'};g.atacar()
        self.assertEqual(g.barrera_objetivos,pendientes)
        self.assertEqual(g.ultimo_bloqueado,0)
        g.elegidas={'Azul'};g.atacar()
        self.assertFalse(g.barrera_objetivos)
        self.assertGreater(g.ultimo_bloqueado,0)

    def test_presupuesto_insuficiente_y_plan_vacio_no_gastan(self):
        g=self.crear();c=g.preparar_cerco()
        self.assertFalse(g.aplicar_cerco())
        c.resolver();g.sellos=1
        self.assertFalse(g.aplicar_cerco());self.assertEqual(g.sellos,1)

    def test_oleada_limpia_plan_y_conserva_reservas_reinicio_restaura(self):
        g=self.crear();self.armar(g)
        g.vidas_enemigos=[0]*5;g.oleada_completa=True
        self.assertTrue(g.siguiente_oleada())
        self.assertEqual(g.sellos,2)
        self.assertFalse(g.cerco_usado);self.assertIsNone(g.cerco)
        self.assertFalse(g.barrera_objetivos)
        g.reiniciar();self.assertEqual(g.sellos,4)

    def test_planes_obsoletos_y_partida_finalizada_no_se_aplican(self):
        g=self.crear();c=g.preparar_cerco();c.resolver()
        g.vidas_enemigos[0]=0
        self.assertFalse(g.aplicar_cerco())
        g.preparar_cerco().resolver();g.vida=0
        self.assertFalse(g.aplicar_cerco())

    def test_bloquea_solo_rutas_cubiertas_por_plan_parcial(self):
        g=self.crear();c=g.preparar_cerco();c.alternar('Manto norte')
        self.assertTrue(g.aplicar_cerco())
        g.elegidas={'Golpe reforzado'};g.atacar()
        self.assertEqual(g.ultimos_protegidos,[0,1])
        self.assertEqual(g.ultimo_bloqueado,7)
        self.assertEqual(g.ultimo_contraataque,10)
        self.assertEqual(g.vida,90)
