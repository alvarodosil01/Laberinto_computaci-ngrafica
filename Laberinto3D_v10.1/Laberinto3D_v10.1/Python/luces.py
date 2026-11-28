"""Dos luces del pipeline fijo, siguiendo la configuración de PLE3 y CUE5."""
from OpenGL.GL import *

from configuracion import (
    ALTURA_OJOS, AMBIENTE_TERROR, LINTERNA_ANGULO, LINTERNA_EXPONENTE,
)

NEGRO = (0.0, 0.0, 0.0, 1.0)


def _configurar_luz(luz, color, intensidad, posicion, atenuacion=(0.0, 0.0)):
    glEnable(luz)
    glLightfv(luz, GL_POSITION, posicion)
    glLightfv(luz, GL_AMBIENT, NEGRO)
    glLightfv(luz, GL_DIFFUSE, (*(canal * intensidad for canal in color), 1.0))
    glLightfv(luz, GL_SPECULAR, (*(canal * intensidad * 0.22 for canal in color), 1.0))
    glLightf(luz, GL_LINEAR_ATTENUATION, atenuacion[0])
    glLightf(luz, GL_QUADRATIC_ATTENUATION, atenuacion[1])
    glLightf(luz, GL_SPOT_CUTOFF, 180.0)


def aplicar_luces(jugador, direccion, color, terror, linterna, luz_local, cenital):
    """Se llama después de gluLookAt para transformar las luces del mundo a la vista."""
    x, z = jugador
    ojo = (x, ALTURA_OJOS, z, 1.0)
    glEnable(GL_LIGHTING)
    glDisable(GL_LIGHT0)
    glDisable(GL_LIGHT1)

    if terror and not cenital:
        ambiente = AMBIENTE_TERROR
        if linterna:
            _configurar_luz(GL_LIGHT1, color, 1.65, ojo, (0.13, 0.035))
            glLightfv(GL_LIGHT1, GL_SPOT_DIRECTION, direccion)
            glLightf(GL_LIGHT1, GL_SPOT_CUTOFF, LINTERNA_ANGULO)
            glLightf(GL_LIGHT1, GL_SPOT_EXPONENT, LINTERNA_EXPONENTE)
    elif luz_local and not cenital:
        ambiente = 0.26
        _configurar_luz(GL_LIGHT0, color, 1.0, ojo, (0.20, 0.04))
    else:
        ambiente = 0.39
        _configurar_luz(GL_LIGHT0, color, 0.77, (0.4, 1.0, 0.5, 0.0))
        _configurar_luz(GL_LIGHT1, color, 0.40, (-0.6, 0.8, -0.4, 0.0))

    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (ambiente, ambiente, ambiente, 1.0))
