import unittest
from juego.composicion_batalla import centro_jugador
from juego.encuentro_geto import posiciones_geto


class DistanciaMegumiTest(unittest.TestCase):
    def test_corredor_amplio_y_personajes_dentro_de_la_arena(self):
        for w in (1100,1180,1600):
            jugador=centro_jugador(w,2)
            self.assertGreaterEqual(jugador-115,28)
            for cantidad in (1,5,8):
                puntos=posiciones_geto(w-56,cantidad,amplia=True)
                for x,y in puntos:
                    self.assertGreaterEqual(28+x-65-(jugador+115),250)
                    self.assertLessEqual(28+x+65,w-28)
                    self.assertLess(y+162+32,472)
                for y in {y for _,y in puntos}:
                    fila=sorted(x for x,cy in puntos if cy==y)
                    self.assertTrue(all(b-a>110 for a,b in zip(fila,fila[1:])))

    def test_otros_personajes_conservan_sus_anclas(self):
        self.assertEqual(centro_jugador(1180,0),1180*.23)
        self.assertEqual(centro_jugador(1180,1),1180*.23)
        self.assertEqual(posiciones_geto(1124,5),posiciones_geto(1124,5,amplia=False))
