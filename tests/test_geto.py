import unittest
from juego.combate import Combate
from juego.encuentro_geto import grafo_rutas, objetivos_geto, RUTAS
from graph_coloring import resolver_coloreado


class GetoTest(unittest.TestCase):
    def crear(self,personaje=0):
        return Combate(grupal=True,encuentro='geto',personaje=personaje)

    def ataque(self,g,nombre='Púrpura'):
        g.elegidas={nombre};self.assertTrue(g.atacar())

    def test_oleadas_tienen_cinco_ocho_y_jefe(self):
        g=self.crear()
        for oleada,n,k in ((0,5,2),(1,8,3),(2,1,1)):
            g.oleada=oleada;g.reiniciar_grupo()
            self.assertEqual(len(g.objetivos),n)
            self.assertEqual(len(g.dominio.grafo),n)
            colores,cantidad=resolver_coloreado(g.dominio.grafo)
            self.assertEqual(cantidad,k)

    def test_aristas_se_derivan_de_cruces_sin_inventar_conflictos(self):
        for oleada in range(3):
            objetivos=objetivos_geto(oleada);vivos=list(range(len(objetivos)))
            grafo=grafo_rutas(oleada,objetivos,vivos)
            for i in vivos:
                for j in vivos:
                    cruce=(i-j)*(RUTAS[oleada][i]-RUTAS[oleada][j])<0
                    self.assertEqual(objetivos[j]['nombre'] in grafo[objetivos[i]['nombre']],cruce)

    def test_dos_descargas_cubren_la_primera_oleada(self):
        g=self.crear();g.dominio.activar()
        self.ataque(g)
        primeros=set(g.ultimos_objetivos)
        self.assertTrue(len(primeros)>1)
        self.ataque(g)
        self.assertEqual(primeros|set(g.ultimos_objetivos),set(range(5)))
        self.assertTrue(g.oleada_completa)
        self.assertFalse(g.terminado)
        self.assertFalse(g.atacar())
        self.assertEqual(g.ultimo_contraataque,0)

    def test_transicion_conserva_vida_dominio_y_recalcula_grafo(self):
        g=self.crear();g.dominio.activar();self.ataque(g);self.ataque(g)
        vida=g.vida;turno=g.turno
        self.assertTrue(g.siguiente_oleada())
        self.assertEqual(g.vida,vida);self.assertEqual(g.turno,turno)
        self.assertTrue(g.dominio.activo)
        self.assertEqual(len(g.objetivos),8)
        self.assertEqual(g.dominio.fases,3)
        self.assertEqual(g.cola_descargas,[])
        self.assertEqual(g.elegidas,set())
        self.assertFalse(g.siguiente_oleada())

    def test_victoria_solo_despues_de_geto(self):
        g=self.crear();g.dominio.activar()
        for _ in range(20):
            if g.terminado:break
            if g.oleada_completa:
                self.assertTrue(g.siguiente_oleada());continue
            self.ataque(g)
        self.assertEqual(g.oleada,2)
        self.assertEqual(g.enemigo,0)
        self.assertGreater(g.vida,0)
        self.assertTrue(g.terminado)
        self.assertFalse(g.siguiente_oleada())

    def test_megumi_sin_golpe_garantizado_pero_con_refuerzo(self):
        for personaje in range(3):
            g=self.crear(personaje);g.dominio.activar();g.turno=3
            nombre='Nue' if personaje==2 else 'Golpe reforzado'
            self.ataque(g,nombre)
            self.assertEqual(g.golpe_garantizado,personaje!=2)
            self.assertEqual(g.ultimo_evadido,personaje==2)
            self.assertEqual(g.dominio.reforzar(100),125)

    def test_derrota_impide_avanzar_y_reinicio_vuelve_a_cinco(self):
        g=self.crear();g.vida=1;self.ataque(g,'Golpe reforzado')
        self.assertTrue(g.terminado);self.assertFalse(g.siguiente_oleada())
        g.oleada=2;g.reiniciar()
        self.assertEqual(g.oleada,0);self.assertEqual(len(g.objetivos),5)
        self.assertFalse(g.dominio.activo);self.assertEqual(g.vida,100)

    def test_encuentro_anterior_se_conserva(self):
        g=self.crear();g.cambiar_encuentro()
        self.assertEqual(g.encuentro,'trio')
        self.assertEqual([o['nombre'] for o in g.objetivos],['Jogo','Hanami','Mahito'])
        g.cambiar_encuentro();self.assertEqual(len(g.objetivos),5)

    def test_encuentro_se_puede_ganar_con_los_tres_personajes(self):
        selecciones=({'Azul','Rojo','Golpe reforzado'},
                     {'Corte que divide el mundo','Golpe reforzado'},
                     {'Nue','Perro divino: Totalidad','Sapo · Gama'})
        for personaje,nombres in enumerate(selecciones):
            g=self.crear(personaje);g.dominio.activar()
            for _ in range(40):
                if g.terminado:break
                if g.oleada_completa:g.siguiente_oleada();continue
                g.elegidas=set(nombres)
                self.assertTrue(g.atacar())
            self.assertTrue(g.terminado)
            self.assertEqual(g.oleada,2)
            self.assertEqual(g.enemigo,0)
            self.assertGreater(g.vida,0)
