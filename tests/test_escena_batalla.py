import unittest
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import Mock
from PIL import Image
from juego.combate import Combate
from juego.escenario_batalla import dibujar_escenario
from juego.escena_geto import dibujar_geto
from juego.encuentro_geto import posiciones_geto
from juego.energia_visual import dibujar_energia


class EscenaBatallaTest(unittest.TestCase):
    def crear(self):
        g=Combate(grupal=True,encuentro='geto')
        return SimpleNamespace(combate=g,reloj=2,entrada_oleada=0,animacion=None,
            originales={'geto_sprite_'+str(i):Image.new('RGBA',(256,280),(130,80,200,255)) for i in range(9)},
            imagenes={},imagen=Mock(),texto=Mock(),caja=Mock(),canvas=Mock(),acciones=[],
            posicion_objetivo=lambda w,i: (28+posiciones_geto(w-56,len(g.objetivos))[i][0],162+posiciones_geto(w-56,len(g.objetivos))[i][1]))

    def test_dibujar_no_modifica_reglas_y_cache_no_crece_con_el_reloj(self):
        ui=self.crear();antes=deepcopy(ui.combate.__dict__)
        for fase in range(3):
            ui.combate.oleada=fase;ui.combate.reiniciar_grupo()
            dibujar_escenario(ui,1180,'arena');dibujar_geto(ui,1180,2)
        cantidad=len(ui.originales)
        for t in (3,4,5,6):
            ui.reloj=t;dibujar_escenario(ui,1180,'arena');dibujar_geto(ui,1180,t)
        self.assertEqual(len(ui.originales),cantidad)
        self.assertEqual(ui.combate.vida,antes['vida'])
        self.assertEqual(ui.combate.turno,antes['turno'])
        self.assertEqual(ui.combate.sellos,antes['sellos'])

    def test_energia_recicla_una_capa_y_no_toca_las_vidas(self):
        ui=self.crear();vidas=list(ui.combate.vidas_enemigos)
        ui.animacion={'objetivos':[0,2,4]}
        for t in (.2,.4,.6,.8):dibujar_energia(ui,1180,t,'#c394ff')
        self.assertEqual(ui.combate.vidas_enemigos,vidas)
        self.assertEqual(ui.originales['energia_ataque'].size,(1124,420))
        self.assertEqual(sum(n=='energia_ataque' for n in ui.originales),1)

    def test_filas_y_rotulos_caben_en_la_arena_en_ancho_minimo(self):
        ancho=1100-56
        posiciones=posiciones_geto(ancho,8)
        for x,y in posiciones:
            self.assertGreater(x-60,0)
            self.assertLess(x+60,ancho)
            self.assertLess(162+y+32,472)
        # La vida de la fila trasera queda por encima del cuerpo delantero.
        self.assertLess(162+posiciones[0][1]+32,162+posiciones[4][1]-116)

    def test_panorama_ancho_preserva_el_cielo_y_reutiliza_el_encuadre(self):
        from PIL import ImageDraw
        ui=self.crear();fondo=Image.new('RGBA',(900,300),(10,10,25,255))
        ImageDraw.Draw(fondo).rectangle((400,5,440,30),fill=(255,0,0,255))
        ui.originales['arena_panoramica']=fondo
        dibujar_escenario(ui,2056,'arena')
        encuadre=ui.originales['arena_encuadre']
        self.assertEqual(encuadre.size,(2000,420))
        self.assertEqual(encuadre.getpixel((958,14))[:3],(255,0,0))
        ui.reloj=3;dibujar_escenario(ui,2056,'arena')
        self.assertIs(ui.originales['arena_encuadre'],encuadre)
