import unittest
from unittest.mock import Mock, patch
from juego.combate import Combate
from juego.coloreado import ColoreadoVisual
from juego.interfaz import Interfaz
from juego.dominios import fase_dominio, DURACION_DOMINIO, DOMINIOS


class DominioTest(unittest.TestCase):
    def crear(self, personaje=0):
        p=Interfaz.__new__(Interfaz)
        p.personaje=personaje;p.panel='Knapsack';p.pantalla='combate'
        p.dominio=None;p.dominio_activo=None;p.animacion=None
        p.combate=Combate();p.grafo_ui=ColoreadoVisual()
        p.audio=Mock();p.ventana=Mock();p.dibujar=Mock()
        return p

    def test_cuatro_fases_y_fin(self):
        for t,fase in [(0,'sello'),(.65,'ruptura'),(1.55,'revelacion'),(3.3,'zonas'),(DURACION_DOMINIO,'terminado')]:
            self.assertEqual(fase_dominio(t),fase)

    def test_cada_personaje_usa_su_sonido(self):
        for i,datos in enumerate(DOMINIOS):
            p=self.crear(i)
            with patch('juego.interfaz.time.monotonic',return_value=10):
                p.desplegar_dominio()
            self.assertEqual(p.dominio,10)
            p.audio.efecto.assert_called_with(datos['id']+'_dominio')

    def test_final_automatico_no_modifica_combate_ni_resuelve_grafo(self):
        p=self.crear()
        with patch('juego.interfaz.time.monotonic',return_value=10):
            p.desplegar_dominio()
        with patch('juego.interfaz.time.monotonic',return_value=14.3):
            p.actualizar()
        self.assertIsNone(p.dominio);self.assertEqual(p.dominio_activo,0)
        self.assertEqual(p.panel,'Knapsack')
        self.assertEqual((p.combate.vida,p.combate.enemigo,p.combate.turno),(100,300,1))
        self.assertIsNone(p.grafo_ui.cantidad)

    def test_omitir_detiene_solo_efectos(self):
        p=self.crear();p.dominio=10;p.finalizar_dominio()
        self.assertIsNone(p.dominio);self.assertEqual(p.dominio_activo,0)
        p.audio.detener_efectos.assert_called_once()
        p.audio.detener_musica.assert_not_called()

    def test_dominio_activo_no_repite_cinematica(self):
        p=self.crear();p.dominio_activo=0;p.combate.dominio.activar();p.cambiar_panel('Graph Coloring')
        self.assertIsNone(p.dominio)
        p.audio.efecto.assert_not_called()

    def test_cancelar_cinematica_con_escape(self):
        p=self.crear();p.dominio_activo=0;p.desplegar_dominio();p.volver()
        self.assertEqual(p.pantalla,'inicio');self.assertIsNone(p.dominio)
        p.audio.detener_efectos.assert_called_once()

    def test_nueva_partida_limpia_dominio(self):
        p=self.crear();p.dominio_activo=0;p.panel='Graph Coloring';p.comenzar()
        self.assertIsNone(p.dominio_activo)
        self.assertEqual(p.panel,'Knapsack')
        p.cambiar_panel('Graph Coloring')
        self.assertIsNotNone(p.dominio)
        self.assertFalse(p.combate.dominio.activo)

    def test_no_interrumpe_ataque_ni_reabre_partida_terminada(self):
        p=self.crear();p.animacion={'inicio':10};p.desplegar_dominio()
        self.assertIsNone(p.dominio)
        p.animacion=None;p.combate.vida=0;p.desplegar_dominio()
        self.assertIsNone(p.dominio)
