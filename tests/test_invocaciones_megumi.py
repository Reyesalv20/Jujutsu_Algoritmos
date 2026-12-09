import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from juego.invocaciones_megumi import cargar_shikigami, dibujar_invocaciones, INVOCACIONES
from juego.animacion import tiempo_invocacion
from juego.combate import Combate
from juego.tecnicas import tecnicas_personaje
from tests import test_dominios


class InvocacionesMegumiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.figuras=cargar_shikigami('assets/megumi/shikigami.png')

    def crear(self):
        return SimpleNamespace(personaje=2,shikigami=self.figuras,
            animacion={'objetivos':[0,1],'tecnica':'NUE','invocaciones':['Nue']},
            originales={},imagenes={},imagen=Mock(),
            posicion_objetivo=lambda w,i:(700+i*170,280+i*150))

    def test_atlas_transparente_y_catalogo_completo_sin_tecnicas_inventadas(self):
        self.assertEqual(len(self.figuras),9)
        self.assertEqual(set(INVOCACIONES),{t['nombre'].upper() for t in tecnicas_personaje(2)})
        for imagen in self.figuras:
            self.assertEqual(imagen.mode,'RGBA')
            self.assertIsNotNone(imagen.getbbox())
            self.assertLess(imagen.getchannel('A').getextrema()[0],255)

    def test_multiples_invocaciones_y_capa_reciclada(self):
        ui=self.crear();ui.animacion['invocaciones']=['Perros divinos','Nue','Huida de conejos']
        vistos=set()
        for t in (.12,.3,.55,.8,1.02):
            self.assertTrue(dibujar_invocaciones(ui,1180,t))
            vistos.update(ui._shikigami_puntos)
        self.assertEqual(vistos,{0,1,3,7})
        self.assertEqual(list(ui.originales),['invocaciones_megumi'])
        self.assertEqual(ui.animacion['objetivos'],[0,1])
        self.assertFalse(dibujar_invocaciones(ui,1180,1.1))

    def test_cada_tecnica_muestra_su_criatura(self):
        for nombre,indices in INVOCACIONES.items():
            ui=self.crear();ui.animacion['invocaciones']=[nombre]
            self.assertTrue(dibujar_invocaciones(ui,1180,.55))
            self.assertEqual(set(ui._shikigami_puntos),set(indices))
            self.assertIsNotNone(ui.originales['invocaciones_megumi'].getbbox())

    def test_apoyo_tambien_invoca_y_otros_personajes_no(self):
        ui=self.crear();ui.animacion.update(objetivos=[],invocaciones=['Huida de conejos'])
        self.assertTrue(dibujar_invocaciones(ui,1180,.55))
        ui.personaje=0;self.assertFalse(dibujar_invocaciones(ui,1180,.55))

    def test_se_guarda_seleccion_antes_de_que_el_modelo_la_limpie(self):
        p=test_dominios.DominioTest().crear(2)
        p.combate=Combate(personaje=2,grupal=True,encuentro='geto')
        p.combate.elegidas={'Nue','Perro divino: Totalidad'}
        with patch('juego.interfaz.time.monotonic',return_value=10):p.atacar()
        self.assertEqual(set(p.animacion['invocaciones']),{'Nue','Perro divino: Totalidad'})
        self.assertFalse(p.combate.elegidas)
        self.assertEqual(p.combate.ultimo_danio,126)

    def test_tiempo_continuo_y_contraataque_a_velocidad_normal(self):
        limite=1.12*1.65
        self.assertAlmostEqual(tiempo_invocacion(limite),1.12)
        self.assertLess(abs(tiempo_invocacion(limite-.0001)-1.12),.001)
        self.assertAlmostEqual(tiempo_invocacion(limite+.4),1.52)
        self.assertAlmostEqual(tiempo_invocacion(.825),.5)
