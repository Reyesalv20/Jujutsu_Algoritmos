"""Secuencia visual del turno. No decide daños ni modifica los algoritmos."""
REPOSO, PREPARACION, ATAQUE, DANIO = range(4)


def poses_turno(tiempo, contraataque=True):
    """Devuelve columnas del atlas para jugador y enemigo."""
    if tiempo is None:
        return REPOSO, REPOSO
    if tiempo < .32:
        return PREPARACION, REPOSO
    if tiempo < .90:
        return ATAQUE, DANIO if tiempo >= .45 else REPOSO
    if contraataque:
        if tiempo < 1.35:
            return REPOSO, PREPARACION
        if tiempo < 1.80:
            return DANIO if tiempo >= 1.48 else REPOSO, ATAQUE
    return REPOSO, REPOSO


def duracion_turno(contraataque):
    return 2.05 if contraataque else 1.15


def tiempo_visual(transcurrido, cinematica=False):
    """Alarga solo la fase de Gojo y conserva el ritmo del contraataque."""
    transcurrido = max(0, transcurrido)
    if not cinematica:
        return transcurrido
    limite = 1.12
    factor = 2.2
    if transcurrido < limite*factor:
        return transcurrido/factor
    return limite + transcurrido-limite*factor


def tiempo_invocacion(transcurrido, cantidad=1):
    """Da tiempo a leer la invocación; el contraataque mantiene su velocidad."""
    transcurrido=max(0,transcurrido)
    limite=1.12;factor=min(2.55,1.65+.3*max(0,cantidad-1))
    if transcurrido<limite*factor:return transcurrido/factor
    return limite+transcurrido-limite*factor
