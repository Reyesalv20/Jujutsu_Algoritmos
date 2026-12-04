import unittest
from copy import deepcopy
from unittest.mock import patch
from juego.vista_tactica import AnalisisDominio
from juego.dominio_combate import DominioCombate
from tests import test_dominios


class VistaTacticaTest(unittest.TestCase):
    def test_previa_no_activa_ni_modifica_dominio(self):
        d=DominioCombate(0);antes=deepcopy(d.__dict__)
        a=AnalisisDominio(d,10)
        self.assertEqual(d.__dict__,antes)
        self.assertFalse(a.activo)
        self.assertEqual(a.cantidad,2)

    def test_grupos_aristas_y_prueba_de_minimo_son_reales(self):
        for rival,(zonas,k) in enumerate(((6,2),(7,3),(8,4))):
            d=DominioCombate(rival);d.activar()
            a=AnalisisDominio(d,10)
            self.assertEqual(a.colores,d.colores)
            self.assertEqual(len(a.grafo),zonas)
            self.assertEqual(a.conflictos,[])
            self.assertEqual(len(a.clique),k)
            self.assertEqual(set(n for ns in a.grupos.values() for n in ns),set(d.grafo))
            self.assertEqual(len(a.aristas),sum(map(len,d.grafo.values()))//2)

    def test_pasos_limitados_y_seleccion_limpia(self):
        a=AnalisisDominio(DominioCombate(1),10)
        a.zona='A';a.ir(9,11)
        self.assertEqual(a.paso,2);self.assertIsNone(a.zona)
        a.ir(-1,12);self.assertEqual(a.paso,0)

    def test_pausa_conserva_turno_y_posicion_temporal_del_ataque(self):
        p=test_dominios.DominioTest().crear()
        p.combate.elegidas={'Azul'}
        with patch('juego.interfaz.time.monotonic',return_value=10):p.atacar()
        with patch('juego.interfaz.time.monotonic',return_value=10.2):p.abrir_analisis()
        antes=deepcopy(p.combate.__dict__)
        animacion=dict(p.animacion)
        with patch('juego.interfaz.time.monotonic',return_value=50):p.actualizar()
        self.assertEqual(p.animacion,animacion)
        self.assertEqual(p.combate.vida,antes['vida'])
        self.assertEqual(p.combate.turno,antes['turno'])
        with patch('juego.interfaz.time.monotonic',return_value=50.2):
            p.escape()
            self.assertAlmostEqual(p.reloj_turno(),.2/2.2)
        self.assertIsNone(p.analisis)
        self.assertEqual(p.pantalla,'combate')
        p.audio.detener_musica.assert_not_called()

    def test_no_abre_durante_expansion_y_no_reinicia_pausa_al_reabrir(self):
        p=test_dominios.DominioTest().crear();p.dominio=1;p.abrir_analisis()
        self.assertIsNone(getattr(p,'analisis',None))
        p.dominio=None
        with patch('juego.interfaz.time.monotonic',return_value=10):p.abrir_analisis()
        with patch('juego.interfaz.time.monotonic',return_value=20):p.abrir_analisis()
        self.assertEqual(p.analisis.abierto,10)
