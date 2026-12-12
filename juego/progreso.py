"""Desbloqueos locales del prototipo. Nunca condiciona el arranque a poder escribir."""
import json
from pathlib import Path

RUTA=Path(__file__).resolve().parents[1]/'.progreso_local.json'


def mahoraga_desbloqueado(ruta=RUTA):
    try:return json.loads(Path(ruta).read_text()).get('mahoraga') is True
    except (OSError,ValueError,AttributeError):return False


def guardar_mahoraga(ruta=RUTA):
    ruta=Path(ruta)
    try:
        temporal=ruta.with_suffix('.tmp')
        temporal.write_text(json.dumps({'version':1,'mahoraga':True}))
        temporal.replace(ruta)
        return True
    except OSError:return False
