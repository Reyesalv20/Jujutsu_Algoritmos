import unittest
from itertools import combinations
from unittest.mock import patch
from juego.combate import Combate
from juego.compatibilidad_tecnicas import conflicto,resolver_compatible,PAREJA,TOTALIDAD
from juego.invocaciones_megumi import cargar_poses_perros,plan_combo,impacto_combo
from knapsack_comunidad import resolver_knapsack_comunidad
from knapsack import resolver_knapsack


class ComboMegumiTest(unittest.TestCase):
    def test_formas_alternativas_en_seleccion_manual_y_modelo(self):
        for grupal in (False,True):
            g=Combate(personaje=2,grupal=grupal,encuentro='geto')
            g.alternar_tecnica(PAREJA);g.alternar_tecnica(TOTALIDAD)
            self.assertEqual(g.elegidas,{TOTALIDAD})
            g.alternar_tecnica(PAREJA);self.assertEqual(g.elegidas,{PAREJA})
            g.elegidas={PAREJA,TOTALIDAD};antes=(g.vida,g.enemigo,g.turno)
            self.assertFalse(g.atacar());self.assertEqual((g.vida,g.enemigo,g.turno),antes)

    def test_ambas_sugerencias_respetan_exclusion_y_garantia_del_voraz(self):
        from random import Random
        rng=Random(2026)
        g=Combate(personaje=2)
        for _ in range(80):
            tecnicas=g.tecnicas
            for t in tecnicas:t['energia']=rng.randint(5,65);t['danio']=rng.randint(0,120)
            opt=0
            for k in range(9):
                for grupo in combinations(tecnicas,k):
                    if sum(t['energia'] for t in grupo)<=100 and not conflicto(2,[t['nombre'] for t in grupo]):
                        opt=max(opt,sum(t['danio'] for t in grupo))
            for funcion in (resolver_knapsack,resolver_knapsack_comunidad):
                nombres,danio,energia=resolver_compatible(funcion,tecnicas,100,2)
                self.assertFalse(conflicto(2,nombres));self.assertLessEqual(energia,100)
                if funcion==resolver_knapsack_comunidad:self.assertGreaterEqual(2*danio,opt)

    def test_comparacion_y_sugerir_no_inventan_pareja_mas_totalidad(self):
        g=Combate(personaje=2)
        for _ in range(10):
            g.sugerir();self.assertTrue(g.seleccion_compatible)
            g.comparar_knapsack()
            for r in g.comparacion_knapsack.values():self.assertFalse(conflicto(2,r['nombres']))

    def test_combo_control_electricidad_y_remate_con_ventanas_solapadas(self):
        nombres=[TOTALIDAD,'Nue','Sapo · Gama']
        plan=plan_combo(nombres)
        self.assertEqual([p[0] for p in plan],['SAPO · GAMA','NUE',TOTALIDAD.upper()])
        for a,b in zip(plan,plan[1:]):self.assertLess(b[1],a[1]+a[2])
        self.assertGreater(impacto_combo({'invocaciones':nombres}),.7)
        self.assertNotIn(PAREJA.upper(),[p[0] for p in plan_combo([PAREJA,TOTALIDAD])])

    def test_atlas_de_perros_tiene_poses_de_entrada_mordida_y_salida(self):
        atlas=cargar_poses_perros('assets/megumi/perros_ataque.png')
        self.assertEqual(len(atlas),3)
        for fila in atlas:
            self.assertEqual(len(fila),4)
            self.assertTrue(all(im.getbbox() for im in fila))
            self.assertEqual(len({im.tobytes() for im in fila}),4)
