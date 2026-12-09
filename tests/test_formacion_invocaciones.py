import unittest
from juego.animacion import tiempo_invocacion


class FormacionInvocacionesTest(unittest.TestCase):
    def test_combinacion_tiene_mas_tiempo_sin_alterar_velocidad_de_respuesta(self):
        for cantidad in (2,3,4):
            self.assertLess(tiempo_invocacion(.9,cantidad),tiempo_invocacion(.9,1))
            factor=min(2.55,1.65+.3*(cantidad-1))
            limite=1.12*factor
            self.assertAlmostEqual(tiempo_invocacion(limite,cantidad),1.12)
            self.assertAlmostEqual(tiempo_invocacion(limite+.5,cantidad),1.62)
