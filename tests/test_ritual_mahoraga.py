import random
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from juego.combate import Combate
from juego.ritual_mahoraga import RitualMahoraga
from juego.progreso import guardar_mahoraga,mahoraga_desbloqueado
from juego.vista_mahoraga import cargar_mahoraga,movimiento_respuesta
from tests import test_dominios


class RitualMahoragaTest(unittest.TestCase):
    def crear_ui(self):
        p=test_dominios.DominioTest().crear(2)
        p.combate=Combate(personaje=2,grupal=True,encuentro='geto')
        p.combate.oleada=2;p.combate.reiniciar_grupo();p.combate.vidas_enemigos=[0]
        p.pantalla='resultado';p.mahoraga_desbloqueado=False
        return p

    def test_estado_inicial_y_reinicio_aislados_de_geto(self):
        g=RitualMahoraga()
        self.assertEqual((g.vida,g.enemigo,g.personaje),(100,650,2))
        self.assertFalse(g.terminado);self.assertEqual(g.vivos,[0])
        g.elegidas={'Nue'};g.atacar();g.reiniciar()
        self.assertEqual((g.vida,g.enemigo,g.giros_rueda),(100,650,0))
        self.assertEqual(g.adaptaciones,{})
        self.assertIsNone(g.preparar_cerco());self.assertFalse(g.aplicar_cerco())

    def test_adaptacion_despues_del_golpe_y_por_familia_con_tope(self):
        g=RitualMahoraga()
        g.elegidas={'Nue'};self.assertTrue(g.atacar())
        self.assertEqual(g.ultimo_danio,50)
        self.assertEqual(next(t for t in g.tecnicas if t['nombre']=='Nue')['danio'],40)
        self.assertEqual(g.adaptaciones,{'rayo':20})
        for _ in range(4):g.elegidas={'Nue'};g.atacar()
        self.assertEqual(g.adaptaciones['rayo'],60)
        self.assertEqual(g.giros_rueda,3)
        self.assertEqual(next(t for t in g.tecnicas if t['nombre']=='Elefante máximo')['danio'],99)

    def test_no_cuenta_una_familia_dos_veces_ni_adapta_al_apoyo(self):
        g=RitualMahoraga();g.elegidas={'Perros divinos','Sapo · Gama'};g.atacar()
        self.assertEqual(g.adaptaciones['sombras'],20)
        antes=deepcopy(g.adaptaciones);giros=g.giros_rueda
        g.elegidas={'Huida de conejos'};g.atacar()
        self.assertEqual(g.adaptaciones,antes);self.assertEqual(g.giros_rueda,giros)

    def test_seleccion_incompatible_o_sin_energia_no_gasta_turno(self):
        g=RitualMahoraga()
        for nombres in ({'Perros divinos','Perro divino: Totalidad'},{'Elefante máximo','Perro divino: Totalidad'},set(),{'inexistente'}):
            g.elegidas=nombres;self.assertFalse(g.atacar())
            self.assertEqual((g.vida,g.enemigo,g.turno),(100,650,1))

    def test_victoria_no_mata_a_megumi_ni_genera_contraataque(self):
        g=RitualMahoraga();g.vida=1;g.vidas_enemigos=[1];g.elegidas={'Nue'}
        self.assertTrue(g.atacar());self.assertTrue(g.terminado)
        self.assertEqual((g.vida,g.enemigo,g.ultimo_contraataque),(1,0,0))
        self.assertFalse(g.atacar());self.assertEqual(g.giros_rueda,0)

    def test_derrota_y_patrones_de_ataque(self):
        g=RitualMahoraga();patrones=[]
        for _ in range(3):
            patrones.append(g.proximo_ataque)
            g.elegidas={'Nue'};g.atacar()
        self.assertEqual([x[1] for x in patrones],[12,16,20])
        g.vida=1;g.elegidas={'Nue'};g.atacar()
        self.assertEqual(g.vida,0);self.assertTrue(g.terminado)

    def test_ambas_heuristicas_reciben_danio_actual_y_pueden_ganar(self):
        estado=random.getstate()
        try:
            random.seed(2026)
            for metodo in ('propio','comunidad'):
                g=RitualMahoraga()
                for _ in range(15):
                    if g.terminado:break
                    g.comparar_knapsack();r=g.comparacion_knapsack[metodo]
                    esperados=sum(t['danio'] for t in g.tecnicas if t['nombre'] in r['nombres'])
                    self.assertEqual(r['danio'],esperados);self.assertLessEqual(r['energia'],100)
                    g.usar_comparacion_knapsack(metodo);g.atacar()
                self.assertEqual(g.enemigo,0);self.assertGreater(g.vida,0)
        finally:random.setstate(estado)

    def test_ruta_geto_ritual_omitir_y_cancelar(self):
        p=self.crear_ui();origen=p.combate
        with patch('juego.interfaz.time.monotonic',return_value=0):p.iniciar_ritual()
        self.assertIsInstance(p.combate,RitualMahoraga);self.assertEqual(p.pantalla,'ritual')
        p.cancelar_ritual();self.assertIs(p.combate,origen);self.assertEqual(p.pantalla,'resultado')
        p.iniciar_ritual();p.finalizar_ritual();self.assertEqual(p.pantalla,'combate')
        self.assertEqual(p.combate.enemigo,650)

    def test_entrada_automatica_y_bloqueo_de_desbloqueo(self):
        p=self.crear_ui();p.personaje=0;p.iniciar_ritual();self.assertEqual(p.pantalla,'resultado')
        p.personaje=2
        with patch('juego.interfaz.time.monotonic',return_value=0):p.iniciar_ritual()
        with patch('juego.interfaz.time.monotonic',return_value=6.1):p.actualizar()
        self.assertEqual(p.pantalla,'combate');self.assertEqual(p.combate.vida,100)
        p.demostrar_mahoraga();self.assertEqual(p.pantalla,'combate')

    def test_desbloquea_solo_al_vencer_y_persistencia_local(self):
        p=self.crear_ui();p.iniciar_ritual();p.finalizar_ritual()
        p.combate.vidas_enemigos=[0]
        with patch('juego.interfaz.guardar_mahoraga') as guardar:
            p.mostrar_resultado();guardar.assert_called_once()
        self.assertTrue(p.mahoraga_desbloqueado)
        p.demostrar_mahoraga();self.assertEqual(p.pantalla,'mahoraga_demo')
        p.volver();self.assertEqual(p.pantalla,'inicio');self.assertTrue(p.mahoraga_desbloqueado)
        self.assertEqual(p.combate.encuentro,'geto')
        with tempfile.TemporaryDirectory() as carpeta:
            ruta=Path(carpeta)/'progreso.json'
            self.assertFalse(mahoraga_desbloqueado(ruta))
            self.assertTrue(guardar_mahoraga(ruta));self.assertTrue(mahoraga_desbloqueado(ruta))
            ruta.write_text('roto');self.assertFalse(mahoraga_desbloqueado(ruta))

    def test_atlas_y_movimientos_suaves_sin_modificar_la_partida(self):
        poses=cargar_mahoraga('assets/mahoraga/poses.png')
        self.assertEqual(len(poses),4)
        self.assertTrue(all(p.size==(440,360) and p.getbbox() for p in poses))
        for patron in range(3):
            x0,y0,_=movimiento_respuesta(1180,0,patron)
            x1,y1,_=movimiento_respuesta(1180,.36,patron)
            xf,yf,_=movimiento_respuesta(1180,.9,patron)
            self.assertLess(x1,x0);self.assertAlmostEqual(xf,x0)
            self.assertAlmostEqual(yf,y0)

    def test_recorrido_completo_desde_geto_hasta_la_demostracion(self):
        p=test_dominios.DominioTest().crear(2)
        p.combate=Combate(personaje=2,grupal=True,encuentro='geto')
        p.combate.dominio.activar()
        for _ in range(40):
            g=p.combate
            if g.terminado:break
            if g.oleada_completa:g.siguiente_oleada();continue
            g.elegidas={'Nue','Perro divino: Totalidad','Sapo · Gama'}
            self.assertTrue(g.atacar())
        self.assertTrue(p.combate.terminado);self.assertGreater(p.combate.vida,0)
        p.pantalla='resultado';p.iniciar_ritual();p.finalizar_ritual()
        for _ in range(15):
            if p.combate.terminado:break
            p.combate.comparar_knapsack();p.combate.usar_comparacion_knapsack('comunidad');p.combate.atacar()
        self.assertEqual(p.combate.enemigo,0);self.assertGreater(p.combate.vida,0)
        with patch('juego.interfaz.guardar_mahoraga'):p.mostrar_resultado()
        p.demostrar_mahoraga();self.assertEqual(p.pantalla,'mahoraga_demo')


    def test_el_jefe_no_se_arrodilla_antes_del_contacto_final(self):
        from unittest.mock import Mock
        from juego.vista_mahoraga import dibujar_jefe
        p=self.crear_ui();p.combate=RitualMahoraga();p.combate.vidas_enemigos=[0]
        p.animacion={'invocaciones':['Nue'],'enemigo_anterior':30,'rueda_anterior':0,'adaptacion_anterior':{},'objetivos':[0]}
        p.canvas=Mock();p.texto=Mock();p.caja=Mock()
        with patch('juego.vista_mahoraga.actor') as actor:
            p.reloj_turno=lambda:.2;dibujar_jefe(p,1180)
            self.assertEqual(actor.call_args.args[4],0)
            p.reloj_turno=lambda:.8;dibujar_jefe(p,1180)
            self.assertEqual(actor.call_args.args[4],3)
