"""Dos luces del pipeline fijo, siguiendo la configuración de PLE3 y CUE5."""
from OpenGL.GL import *

from configuracion import (
    ALTURA_OJOS, AMBIENTE_TERROR, ANTORCHA_ATENUACION, ANTORCHA_COLOR, ANTORCHA_INTENSIDAD, ANTORCHA_LUCES,
    LINTERNA_ANGULO, LINTERNA_EXPONENTE,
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
        # Luz de relleno débil para distinguir el relieve con la linterna apagada.
        _configurar_luz(GL_LIGHT0, (0.78, 0.85, 1.0), 0.16, (0.45, 1.0, 0.32, 0.0))
        if linterna:
            _configurar_luz(GL_LIGHT1, color, 1.78, ojo, (0.17, 0.045))
            glLightfv(GL_LIGHT1, GL_SPOT_DIRECTION, direccion)
            glLightf(GL_LIGHT1, GL_SPOT_CUTOFF, LINTERNA_ANGULO)
            glLightf(GL_LIGHT1, GL_SPOT_EXPONENT, LINTERNA_EXPONENTE)
    elif luz_local and not cenital:
        ambiente = 0.26
        _configurar_luz(GL_LIGHT0, color, 1.0, ojo, (0.20, 0.04))
    else:
        ambiente = 0.36
        _configurar_luz(GL_LIGHT0, color, 0.86, (0.52, 1.0, 0.67, 0.0))
        _configurar_luz(GL_LIGHT1, color, 0.29, (-0.72, 0.85, -0.47, 0.0))

    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (ambiente, ambiente, ambiente, 1.0))


def aplicar_antorchas(antorchas, jugador):
    """Una luz puntual cálida por antorcha, en GL_LIGHT3 y siguientes.

    `antorchas` es una lista de (x, y, z, intensidad). Como el pipeline fijo solo ofrece ocho luces
    (la 0 y la 1 son las generales o la linterna, y la 2 el relleno del personaje), se encienden las
    ANTORCHA_LUCES más cercanas al jugador; la atenuación hace que el cambio no se note.
    Se llama después de gluLookAt, igual que aplicar_luces.
    """
    x, z = jugador
    for i in range(ANTORCHA_LUCES):
        glDisable(GL_LIGHT0 + 3 + i)
    cercanas = sorted(antorchas, key=lambda a: (a[0] - x) ** 2 + (a[2] - z) ** 2)[:ANTORCHA_LUCES]
    for i, (ax, ay, az, intensidad) in enumerate(cercanas):
        _configurar_luz(GL_LIGHT0 + 3 + i, ANTORCHA_COLOR, ANTORCHA_INTENSIDAD * intensidad,
                        (ax, ay, az, 1.0), ANTORCHA_ATENUACION)
