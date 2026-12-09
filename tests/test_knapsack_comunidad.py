import random
import unittest
from copy import deepcopy
from unittest.mock import patch
from knapsack_comunidad import resolver_knapsack_comunidad as resolver
from juego.combate import Combate
from tests import test_dominios


def tecnica(i, energia, danio):
    return dict(nombre=str(i), energia=energia, danio=danio)


class ComunidadTest(unittest.TestCase):
    def test_mejor_individual_corrige_voraz(self):
        self.assertEqual(resolver([tecnica(0,1,2), tecnica(1,100,100)],100),(['1'],100,100))

    def test_ceros_inviables_y_posiciones_duplicadas(self):
        datos=[tecnica(0,0,7),tecnica(1,20,200),tecnica(2,2,3),tecnica(2,2,3)]
        antes=deepcopy(datos)
        self.assertEqual(resolver(datos,4),(['0','2','2'],13,4))
        self.assertEqual(resolver(datos,0),(['0'],7,0))
        self.assertEqual(datos,antes)
        self.assertEqual(resolver([],0),([],0,0))
        for datos,w in (([], -1),([tecnica(0,-1,1)],1),([tecnica(0,1,-1)],1)):
            with self.assertRaises(ValueError):resolver(datos,w)

    def test_factibilidad_y_garantia_con_oraculo_exhaustivo(self):
        rng=random.Random(2026)
        for _ in range(200):
            datos=[tecnica(i,rng.randrange(12),rng.randrange(25)) for i in range(8)]
            w=rng.randrange(20)
            nombres,danio,energia=resolver(datos,w)
            opt=max(sum(t['danio'] for i,t in enumerate(datos) if bits>>i&1)
                    for bits in range(256)
                    if sum(t['energia'] for i,t in enumerate(datos) if bits>>i&1)<=w)
            self.assertLessEqual(energia,w)
            self.assertEqual(len(nombres),len(set(nombres)))
            self.assertEqual(danio,sum(t['danio'] for t in datos if t['nombre'] in nombres))
            self.assertGreaterEqual(2*danio,opt)

    def test_comparacion_no_cambia_turno_seleccion_y_mide_solo_llamadas(self):
        g=Combate(grupal=True,encuentro='geto');g.elegidas={'Azul'}
        with patch('juego.combate.perf_counter_ns',side_effect=[1000,3000,4000,9000]):
            self.assertTrue(g.comparar_knapsack())
        self.assertEqual(g.comparacion_knapsack['propio']['tiempo_ms'],.002)
        self.assertEqual(g.comparacion_knapsack['comunidad']['tiempo_ms'],.005)
        self.assertEqual((g.vida,g.turno,g.elegidas),(100,1,{'Azul'}))
        for metodo in ('propio','comunidad'):
            self.assertTrue(g.usar_comparacion_knapsack(metodo))
            self.assertLessEqual(g.totales()[0],100)
            self.assertEqual(g.totales()[1],g.comparacion_knapsack[metodo]['danio'])
        g.reiniciar_grupo();self.assertIsNone(g.comparacion_knapsack)
        self.assertFalse(g.usar_comparacion_knapsack('comunidad'))

    def test_recorrido_interfaz_y_bloqueos(self):
        p=test_dominios.DominioTest().crear();p.comparar_heuristicas()
        self.assertEqual(p.panel,'Comparación')
        p.usar_heuristica('comunidad');self.assertEqual(p.panel,'Knapsack')
        p.animacion={'inicio':0};p.comparar_heuristicas()
        self.assertEqual(p.panel,'Knapsack')
        p.animacion=None;p.combate.vida=0;p.comparar_heuristicas()
        self.assertEqual(p.panel,'Knapsack')
