import unittest
from unittest.mock import patch
from juego.combate import Combate
from juego.dominio_combate import SEGUNDOS_POR_GRUPO
from tests import test_dominios


class DominioCombateTest(unittest.TestCase):
    def test_colores_minimos_definen_propagacion_no_danio(self):
        for rival, fases in enumerate((2, 3, 3)):
            g = Combate(rival)
            d = g.dominio
            d.organizar()
            self.assertFalse(d.activo)
            self.assertEqual(d.reforzar(120), 120)
            d.activar()
            self.assertEqual(d.fases, fases)
            self.assertAlmostEqual(d.propagacion, fases*SEGUNDOS_POR_GRUPO)
            self.assertEqual(d.reforzar(120), 150)
            for a, vecinos in d.grafo.items():
                for b in vecinos:
                    self.assertNotEqual(d.colores[a], d.colores[b])

    def test_danio_reforzado_y_contraataque_sin_escudo(self):
        g=Combate();g.dominio.activar()
        for _ in range(2):
            g.elegidas={'Golpe reforzado'}
            enemigo=g.enemigo;vida=g.vida
            self.assertTrue(g.atacar())
            self.assertEqual(g.ultimo_danio,43)
            self.assertEqual(g.enemigo,enemigo-43)
            self.assertEqual(g.vida,vida-25)

    def test_invalido_no_causa_danio_ni_gasta_turno(self):
        g=Combate();g.dominio.activar()
        for elegidas in (set(), {'Púrpura','Rojo'}):
            g.elegidas=elegidas
            self.assertFalse(g.atacar())
            self.assertEqual((g.vida,g.enemigo,g.turno),(100,300,1))

    def test_victoria_no_contraataca_y_derrota_termina(self):
        g=Combate();g.dominio.activar();g.enemigo=43
        g.elegidas={'Golpe reforzado'};g.atacar()
        self.assertEqual((g.vida,g.enemigo),(100,0))
        g.reiniciar();g.dominio.activar();g.vida=25
        g.elegidas={'Golpe reforzado'};g.atacar()
        self.assertTrue(g.terminado)
        self.assertEqual(g.vida,0)

    def test_reiniciar_y_cambiar_rival_limpian_dominio(self):
        g=Combate();g.dominio.activar();g.reiniciar()
        self.assertFalse(g.dominio.activo)
        self.assertEqual(g.dominio.colores,{})
        g.cambiar_villano();g.dominio.activar()
        self.assertEqual(len(g.dominio.grafo),3)
        self.assertEqual(g.dominio.fases,3)

    def test_expansion_inmediata_omitir_activa_y_no_se_repite(self):
        p=test_dominios.DominioTest().crear()
        p.cambiar_panel('Graph Coloring')
        self.assertIsNotNone(p.dominio)
        self.assertFalse(p.combate.dominio.activo)
        p.finalizar_dominio()
        self.assertTrue(p.combate.dominio.activo)
        p.cambiar_panel('Graph Coloring')
        self.assertIsNone(p.dominio)

    def test_pulsos_retrasan_impacto_y_respuesta(self):
        p=test_dominios.DominioTest().crear()
        p.combate.dominio.activar()
        p.combate.elegidas={'Golpe reforzado'}
        with patch('juego.interfaz.time.monotonic',return_value=10):
            p.atacar()
        self.assertEqual(p.animacion['danio'],43)
        self.assertTrue(p.animacion['contraataque'])
        with patch('juego.interfaz.time.monotonic',return_value=10.3):
            self.assertTrue(p.en_propagacion())
            self.assertEqual(p.reloj_turno(),0)
            p.actualizar()
        p.audio.efecto.assert_called_once()  # Solo carga, aún sin impacto.
        with patch('juego.interfaz.time.monotonic',return_value=10+p.combate.dominio.propagacion+1.1):
            self.assertFalse(p.en_propagacion())
            self.assertGreater(p.reloj_turno(),.45)

    def test_escape_cancela_expansion_sin_activar_beneficio(self):
        p=test_dominios.DominioTest().crear()
        p.desplegar_dominio();p.volver()
        self.assertFalse(p.combate.dominio.activo)
