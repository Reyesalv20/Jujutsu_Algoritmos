import unittest
from juego.combate import Combate
from juego.combate_grupal import grafo_enemigos
from juego.vista_tactica import AnalisisDominio


class CombateGrupalTest(unittest.TestCase):
    def crear(self, formacion=1):
        g=Combate(grupal=True);g.formacion=formacion;g.reiniciar()
        return g

    def atacar(self,g,nombre='Azul'):
        g.elegidas={nombre};self.assertTrue(g.atacar())

    def test_cadena_alcanza_tres_en_dos_turnos(self):
        g=self.crear();g.dominio.activar()
        self.atacar(g)
        self.assertEqual(g.ultimos_objetivos,[0,2])
        self.assertEqual(g.vidas_enemigos,[73,162,118])
        self.assertEqual(g.vida,74)
        self.atacar(g)
        self.assertEqual(g.ultimos_objetivos,[1])
        self.assertEqual(g.vidas_enemigos,[73,100,118])
        self.assertEqual(g.numero_descarga,2)
        self.assertEqual(g.total_descargas,2)

    def test_formaciones_cambian_numero_real_de_turnos(self):
        for formacion,cantidad in enumerate((1,2,3)):
            g=self.crear(formacion);g.dominio.activar()
            cobertura=[]
            for _ in range(cantidad):
                self.atacar(g,'Golpe reforzado')
                cobertura+=g.ultimos_objetivos
            self.assertEqual(sorted(cobertura),[0,1,2])
            self.assertEqual(g.total_descargas,cantidad)

    def test_fuera_dominio_ataca_solo_objetivo_elegido(self):
        g=self.crear();g.elegir_objetivo(1);self.atacar(g)
        self.assertEqual(g.vidas_enemigos,[135,112,180])
        self.assertEqual(g.ultimos_objetivos,[1])

    def test_evasion_anunciada_solo_fuera_dominio(self):
        g=self.crear();g.turno=3;self.atacar(g)
        self.assertTrue(g.ultimo_evadido)
        self.assertEqual(g.vidas_enemigos,[135,162,180])
        g=self.crear();g.turno=3;g.dominio.activar();self.atacar(g)
        self.assertFalse(g.ultimo_evadido)
        self.assertEqual(g.ultimo_danio,62)

    def test_solo_supervivientes_contraatacan_y_victoria_espera_todos(self):
        g=self.crear();g.dominio.activar();self.atacar(g,'Púrpura')
        self.assertEqual(g.vidas_enemigos,[0,162,30])
        self.assertFalse(g.terminado)
        self.assertEqual(g.ultimo_contraataque,17)
        g.elegidas={'Rojo','Azul'};g.atacar()
        self.assertEqual(g.vidas_enemigos[1],12)
        self.atacar(g,'Azul')
        self.assertFalse(g.terminado)
        self.atacar(g,'Azul')
        self.assertEqual(g.vidas_enemigos,[0,0,0])
        self.assertTrue(g.terminado)
        self.assertEqual(g.ultimo_contraataque,0)

    def test_derrota_es_posible_por_respuesta_conjunta(self):
        g=self.crear();g.vida=20;self.atacar(g,'Golpe reforzado')
        self.assertEqual(g.vida,0)
        self.assertTrue(g.terminado)
        self.assertGreater(g.enemigo,0)

    def test_invalido_no_avanza_y_apoyo_no_consume_descarga(self):
        g=self.crear();g.dominio.activar()
        self.assertFalse(g.atacar())
        self.assertEqual(g.turno,1)
        self.atacar(g,'Infinito')
        self.assertEqual(g.numero_descarga,0)
        self.assertEqual(g.ultimos_objetivos,[])
        self.atacar(g);self.assertEqual(g.numero_descarga,1)

    def test_replanifica_solo_supervivientes_al_iniciar_nuevo_ciclo(self):
        g=self.crear();g.dominio.activar()
        self.atacar(g,'Púrpura');self.atacar(g,'Golpe reforzado')
        self.atacar(g,'Golpe reforzado')
        self.assertNotIn('Jogo',g.dominio.grafo)
        self.assertNotIn(0,g.ultimos_objetivos)

    def test_analisis_muestra_enemigos_y_solucion_usada(self):
        g=self.crear();g.dominio.activar()
        a=AnalisisDominio(g.dominio,10)
        self.assertEqual(set(a.grafo),{'Jogo','Hanami','Mahito'})
        self.assertEqual(a.colores,g.dominio.colores)
        self.assertEqual(a.grupos[1],['Jogo','Mahito'])
        self.assertEqual(a.conflictos,[])

    def test_reinicio_limpia_objetivos_plan_y_beneficio(self):
        g=self.crear();g.dominio.activar();self.atacar(g)
        g.reiniciar()
        self.assertEqual(g.vidas_enemigos,[135,162,180])
        self.assertFalse(g.dominio.activo)
        self.assertEqual(g.cola_descargas,[])
        self.assertEqual(g.vida,100)

    def test_todas_las_formaciones_y_personajes_terminan_sin_objetivos_invalidos(self):
        for personaje in range(3):
            for formacion in range(3):
                for dominio in (False,True):
                    g=self.crear(formacion);g.personaje=personaje
                    if dominio:g.dominio.activar()
                    tecnica=max(g.tecnicas,key=lambda t:t['danio'])
                    for _ in range(20):
                        if g.terminado:break
                        self.atacar(g,tecnica['nombre'])
                        self.assertTrue(all(v>=0 for v in g.vidas_enemigos))
                        self.assertTrue(all(0<=i<3 for i in g.ultimos_objetivos))
                    self.assertTrue(g.terminado)

    def test_defensa_y_cura_no_crean_daño_de_area(self):
        g=self.crear();g.dominio.activar();g.vida=70
        self.atacar(g,'Técnica inversa')
        self.assertEqual(g.vidas_enemigos,[135,162,180])
        self.assertEqual(g.vida,74)
        self.assertEqual(g.ultimo_danio,0)
        self.assertEqual(g.cola_descargas,[])
