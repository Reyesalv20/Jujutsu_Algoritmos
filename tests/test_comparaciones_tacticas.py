import random
import unittest
from copy import deepcopy
from unittest.mock import patch
from set_cover import resolver_set_cover
from set_cover_comunidad import resolver_set_cover_comunidad
from graph_coloring import resolver_coloreado
from graph_coloring_comunidad import resolver_coloreado_comunidad
from juego.comparacion_algoritmos import comparar
from juego.combate import Combate
from juego.vista_tactica import AnalisisDominio
from tests import test_dominios


class ComparacionesTacticasTest(unittest.TestCase):
    def crear(self):
        p=test_dominios.DominioTest().crear()
        p.combate=Combate(grupal=True,encuentro='geto')
        return p

    def test_cover_obligatorios_y_rutas_inalcanzables(self):
        u=set(range(1,8));patrones={'a':{1,2,4,5},'b':{1,2,3},'c':{4,5,6}}
        antes=deepcopy(patrones)
        self.assertEqual(resolver_set_cover_comunidad(u,patrones),(['b','c'],{7}))
        self.assertEqual(len(resolver_set_cover(u,patrones)[0]),2)
        self.assertEqual(patrones,antes)
        self.assertEqual(resolver_set_cover_comunidad(set(),{}),([],set()))
        self.assertEqual(resolver_set_cover_comunidad({'x'},{}),([],{'x'}))

    def test_cover_dos_patrones_con_ruta_inalcanzable(self):
        patrones = {'a': {1, 2, 3}, 'b': {2, 4}, 'c': {1, 4}}
        elegidos, pendientes = resolver_set_cover_comunidad(set(range(1, 6)), patrones)
        self.assertEqual(len(elegidos), 2)
        self.assertEqual(set().union(*(patrones[p] for p in elegidos)), {1, 2, 3, 4})
        self.assertEqual(pendientes, {5})

    def test_cover_obligatorios_solapados_y_pares_restantes(self):
        patrones = {'a': {1, 2, 3}, 'b': {2, 3, 4}, 'c': {5, 6},
                    'd': {6, 7}, 'e': {7, 8}, 'f': {8, 9}, 'g': {9, 5}}
        universo = set(range(1, 10))
        elegidos, pendientes = resolver_set_cover_comunidad(universo, patrones)
        self.assertEqual(len(elegidos), 5)
        self.assertTrue({'a', 'b'} <= set(elegidos))
        self.assertEqual(set().union(*(patrones[p] for p in elegidos)), universo)
        self.assertFalse(pendientes)

    def test_cover_pares_ciclo_impar(self):
        # El emparejamiento máximo deja una zona libre en el ciclo de cinco.
        patrones = {str(i): {i, (i + 1) % 5} for i in range(5)}
        elegidos, pendientes = resolver_set_cover_comunidad(set(range(6)), patrones)
        self.assertEqual(len(elegidos), 3)
        self.assertEqual(set().union(*(patrones[n] for n in elegidos)), set(range(5)))
        self.assertEqual(pendientes, {5})

    def test_cover_excluir_el_mayor_da_el_minimo(self):
        # Sin dominancia ni zonas únicas, incluir "a" obliga a usar tres patrones.
        patrones = {'a': {1, 2, 3, 4}, 'b': {1, 2, 5}, 'c': {3, 4, 6},
                    'd': {1, 3, 5}, 'e': {2, 4, 6}}
        elegidos, pendientes = resolver_set_cover_comunidad(set(range(1, 7)), patrones)
        self.assertNotIn('a', elegidos)
        self.assertEqual(len(elegidos), 2)
        self.assertEqual(set().union(*(patrones[n] for n in elegidos)), set(range(1, 7)))
        self.assertEqual(pendientes, set())

    def test_cover_dominancia_duplicados_y_zonas_externas(self):
        patrones = {'menor': {1}, 'primero': {1, 2}, 'copia': {1, 2, 9}, 'fuera': {9}}
        self.assertEqual(resolver_set_cover_comunidad({1, 2, 3}, patrones), (['primero'], {3}))

    def test_cover_comparacion_muestra_dos_metodos_exactos(self):
        p = self.crear()
        p.comparar_otro('Set Cover')
        with patch('juego.vista_comparacion.dibujar') as dibujar:
            p.panel_comparacion_tactica(1180)
        datos = dibujar.call_args.args[3]
        self.assertEqual(datos['propio']['nombre'], 'Backtracking por combinaciones')
        self.assertEqual(datos['comunidad']['nombre'], 'Branch and Reduce')
        for metodo in datos.values():
            self.assertIn('Mínimo exacto', metodo['nota'])

    def test_graph_dsatur_bb_alcanza_minimo_en_camino_con_orden_desfavorable(self):
        g={'A':['B'],'D':['C'],'B':['A','C'],'C':['B','D']}
        antes=deepcopy(g)
        self.assertEqual(resolver_coloreado_comunidad(g)[1],2)
        self.assertEqual(resolver_coloreado(g)[1],2)
        self.assertEqual(g,antes)
        self.assertEqual(resolver_coloreado_comunidad({}),({},0))
        with self.assertRaises(ValueError):resolver_coloreado_comunidad({'A':['B']})

    def test_coloraciones_aleatorias_validas_y_cota_de_grado(self):
        rng=random.Random(99)
        for n in range(1,15):
            for _ in range(10):
                g={str(i):set() for i in range(n)}
                for i in range(n):
                    for j in range(i):
                        if rng.random()<.4:g[str(i)].add(str(j));g[str(j)].add(str(i))
                colores,k=resolver_coloreado_comunidad(g)
                self.assertLessEqual(k,1+max(map(len,g.values())))
                self.assertTrue(all(colores[a]!=colores[b] for a in g for b in g[a]))

    def test_comparacion_copia_entrada_y_cronometra_ambas(self):
        c=self.crear().combate.preparar_cerco();entrada=(c.universo,c.ataques);antes=deepcopy(entrada)
        with patch('juego.comparacion_algoritmos.perf_counter_ns',side_effect=[0,2000,3000,7000]):
            r=comparar('Set Cover',entrada)
        self.assertEqual(entrada,antes)
        self.assertEqual(r['propio']['tiempo_ms'],.002)
        self.assertEqual(r['comunidad']['tiempo_ms'],.004)

    def test_cover_aplica_sin_gastar_y_despliega_por_reglas_normales(self):
        p=self.crear();p.comparar_otro('Set Cover')
        self.assertEqual(p.panel,'Comparación táctica')
        p.usar_comparacion_tactica('comunidad')
        self.assertEqual(p.panel,'Set Cover')
        self.assertEqual(p.combate.sellos,4)
        self.assertTrue(p.combate.cerco.exacta)
        self.assertEqual(p.combate.cerco.metodo,'comunidad')
        self.assertTrue(p.combate.aplicar_cerco())
        self.assertEqual(p.combate.sellos,2)

    def test_no_aplica_cover_obsoleto(self):
        p=self.crear();p.comparar_otro('Set Cover');p.combate.vidas_enemigos[0]=0
        p.usar_comparacion_tactica('comunidad')
        self.assertEqual(p.combate.sellos,4)
        self.assertEqual(p.panel,'Comparación táctica')

    def test_graph_aplica_y_se_conserva_en_ciclos_sin_activar_dominio(self):
        p=self.crear();p.comparar_otro('Graph Coloring')
        p.usar_comparacion_tactica('comunidad')
        d=p.combate.dominio
        self.assertEqual(d.metodo,'comunidad');self.assertFalse(d.activo)
        self.assertEqual(AnalisisDominio(d,0).metodo,'comunidad')
        d.activar();p.combate.preparar_descargas()
        self.assertEqual(d.metodo,'comunidad')
        p.comparar_otro('Graph Coloring');p.usar_comparacion_tactica('propio')
        self.assertEqual(d.metodo,'comunidad')  # No cambia el ciclo en curso.
        p.combate.cola_descargas=[];p.usar_comparacion_tactica('propio')
        self.assertEqual(d.metodo,'propio')

    def test_bloqueos_de_animacion_expansion_y_modal(self):
        p=self.crear()
        for atributo,valor in (('animacion',{}),('dominio',10),('analisis',object())):
            setattr(p,atributo,valor if valor else {'inicio':0})
            p.comparar_otro('Graph Coloring')
            self.assertFalse(hasattr(p,'comparacion_tactica'))
            setattr(p,atributo,None)

    def test_cover_en_todas_las_subformaciones_coinciden_minimo_e_inalcanzables(self):
        from juego.cobertura import Cerco
        p=self.crear();g=p.combate;g.oleada=1;g.reiniciar_grupo()
        for mascara in range(256):
            c=Cerco(g.objetivos,[i for i in range(8) if mascara>>i&1])
            propios,faltan=resolver_set_cover(c.universo,c.ataques)
            comunidad,pendientes=resolver_set_cover_comunidad(c.universo,c.ataques)
            self.assertEqual(faltan,pendientes)
            cubiertos=set().union(*(c.ataques[n] for n in comunidad))
            self.assertEqual(c.universo-cubiertos,pendientes)
            self.assertEqual(len(comunidad),len(propios))
            self.assertEqual(len(comunidad),len(set(comunidad)))
