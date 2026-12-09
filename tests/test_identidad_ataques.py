import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from juego.energia_visual import dibujar_energia


class IdentidadAtaquesTest(unittest.TestCase):
    def crear(self):
        return SimpleNamespace(animacion={'objetivos':[1], 'tecnica':''},
            originales={}, imagenes={}, personaje=0,
            posicion_objetivo=lambda w,i:(850,420), imagen=Mock())

    def test_las_familias_se_distinguen_por_forma_y_no_solo_por_color(self):
        ui=self.crear();huellas=[]
        for efecto in ('azul','rojo','purpura','corte','sombras','fuego','rayo','agua','golpe'):
            ui.animacion['efecto']=efecto
            dibujar_energia(ui,1180,.58,'#b394ff')
            huellas.append(ui.originales['energia_ataque'].tobytes())
        self.assertEqual(len(set(huellas)),9)

    def test_purpura_conserva_los_cuatro_estados_del_atlas(self):
        ui=self.crear();ui.animacion['efecto']='purpura';ui.originales['gojo_fx']=object()
        for t in (.2,.38,.58,.82):dibujar_energia(ui,1180,t,'#b394ff')
        fases=[c.kwargs['celda'] for c in ui.imagen.call_args_list if c.args[0]=='gojo_fx']
        self.assertEqual(fases,[0,1,2,3])

    def test_cada_grupo_utiliza_las_posiciones_de_sus_objetivos(self):
        ui=self.crear();ui.animacion.update(efecto='corte',objetivos=[0,2,4])
        ui.posicion_objetivo=Mock(side_effect=lambda w,i:(600+i*90,300+i*25))
        dibujar_energia(ui,1180,.58,'#ff6578')
        self.assertEqual([c.args[1] for c in ui.posicion_objetivo.call_args_list],[0,2,4])
