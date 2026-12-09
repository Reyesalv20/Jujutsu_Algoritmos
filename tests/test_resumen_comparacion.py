import unittest
from juego.vista_comparacion import ganadores


class ResumenComparacionTest(unittest.TestCase):
    def test_mas_rapido_no_se_confunde_con_mejor_danio(self):
        datos={'propio':dict(calidad=162,tiempo_ms=.2),
               'comunidad':dict(calidad=127,tiempo_ms=.02)}
        self.assertEqual(ganadores(datos,True),({'propio'},{'comunidad'}))

    def test_minimizacion_premia_ahorro_de_sellos_o_descargas(self):
        datos={'propio':dict(calidad=3,tiempo_ms=.03),
               'comunidad':dict(calidad=4,tiempo_ms=.01)}
        self.assertEqual(ganadores(datos,False),({'propio'},{'comunidad'}))

    def test_empates_incluyendo_cero_no_inventan_ganador(self):
        datos={'propio':dict(calidad=0,tiempo_ms=0),
               'comunidad':dict(calidad=0,tiempo_ms=0)}
        self.assertEqual(ganadores(datos,False),({'propio','comunidad'},{'propio','comunidad'}))
        datos['propio']['tiempo_ms']=.1
        self.assertEqual(ganadores(datos,False),({'propio','comunidad'},{'comunidad'}))
