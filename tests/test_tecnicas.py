import random
import unittest
from unittest.mock import patch
from juego.combate import Combate
from juego.tecnicas import tecnicas_personaje
from juego.dominio_combate import mapa_rival
from graph_coloring import resolver_coloreado
from tests import test_dominios


class CatalogosTest(unittest.TestCase):
    def test_ocho_acciones_y_catalogos_independientes(self):
        for personaje in range(3):
            acciones=tecnicas_personaje(personaje)
            self.assertEqual(len(acciones),8)
            self.assertEqual(len({t['nombre'] for t in acciones}),8)
            self.assertTrue(all(0<t['energia']<=100 for t in acciones))
            acciones[0]['danio']=9999
            self.assertNotEqual(tecnicas_personaje(personaje)[0]['danio'],9999)

    def test_knapsack_recibe_solo_el_catalogo_del_personaje(self):
        for personaje in range(3):
            g=Combate(personaje=personaje)
            with patch('juego.combate.resolver_knapsack',return_value=([],0,0)) as resolver:
                g.sugerir()
                if personaje!=2:
                    resolver.assert_called_once_with(g.tecnicas,100)
                else:
                    from juego.compatibilidad_tecnicas import conflicto
                    self.assertEqual(resolver.call_count,2)
                    nombres=set()
                    for llamada in resolver.call_args_list:
                        entrada,capacidad=llamada.args
                        self.assertEqual(capacidad,100)
                        self.assertTrue(all(t in g.tecnicas for t in entrada))
                        self.assertFalse(conflicto(2,[t['nombre'] for t in entrada]))
                        nombres.update(t['nombre'] for t in entrada)
                    self.assertEqual(nombres,{t['nombre'] for t in g.tecnicas})

    def test_sugerencia_real_es_factible_para_cada_personaje(self):
        estado=random.getstate()
        try:
            random.seed(42)
            for personaje in range(3):
                g=Combate(personaje=personaje);g.sugerir()
                self.assertTrue(g.elegidas <= {t['nombre'] for t in g.tecnicas})
                self.assertLessEqual(g.totales()[0],100)
                self.assertGreater(g.totales()[1],0)
        finally:
            random.setstate(estado)

    def test_tecnica_ajena_no_se_puede_ejecutar(self):
        g=Combate(personaje=2);g.elegidas={'Púrpura'}
        self.assertFalse(g.atacar())
        self.assertEqual((g.vida,g.enemigo,g.turno),(100,300,1))

    def test_curacion_no_causa_danio_y_respeta_tope(self):
        g=Combate();g.vida=90;g.elegidas={'Técnica inversa'}
        g.atacar()
        self.assertEqual(g.ultima_cura,10)
        self.assertEqual(g.vida,75)
        self.assertEqual(g.enemigo,300)
        self.assertEqual(g.ultimo_danio,0)

    def test_defensa_solo_en_el_turno_elegido(self):
        g=Combate();g.elegidas={'Infinito','Azul'};g.atacar()
        self.assertEqual((g.vida,g.enemigo),(100,250))
        g.elegidas={'Azul'};g.atacar()
        self.assertEqual(g.vida,75)
        self.assertEqual(g.ultima_defensa,0)

    def test_reinicio_conecta_personaje_y_animacion_usa_nombre_real(self):
        for personaje in range(3):
            p=test_dominios.DominioTest().crear(personaje)
            p.comenzar()
            self.assertEqual(p.combate.personaje,personaje)
            tecnica=next(t for t in p.combate.tecnicas if t['danio']>0)
            p.combate.elegidas={tecnica['nombre']};p.atacar()
            self.assertEqual(p.animacion['tecnica'],tecnica['nombre'].upper())
            self.assertEqual(p.animacion['efecto'],tecnica['efecto'])

    def test_mapas_ampliados_no_mutan_al_resolver(self):
        for rival,(zonas,colores) in enumerate(((6,2),(7,3),(8,4))):
            g=mapa_rival(rival)
            copia={n:set(v) for n,v in g.items()}
            self.assertEqual(len(g),zonas)
            solucion,k=resolver_coloreado(g)
            self.assertEqual(k,colores)
            self.assertEqual(g,copia)
            self.assertTrue(all(solucion[a]!=solucion[b] for a in g for b in g[a]))
