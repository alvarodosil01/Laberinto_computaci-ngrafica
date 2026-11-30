"""Lógica (sin OpenGL) de los objetos dinámicos: esferas coleccionables y puerta de salida."""
import math

from laberinto import celdas_puerta

from configuracion import (ALTURA_PARED, ALTURA_PUERTA, ESFERA_AMPLITUD,
                           ESFERA_FRECUENCIA, ESFERA_VEL_ROTACION, ESFERA_Y_BASE,
                           PUERTA_VELOCIDAD)


class Esfera:
    """Coleccionable situado en el centro de una celda transitable. No es un obstáculo."""

    def __init__(self, celda, fase):
        self.celda = celda
        self.x, self.z = float(celda[1]), float(celda[0])
        self.fase = fase                 # Desfase en radianes para que no se muevan al unísono.
        self.recogida = False

    def pose(self, t):
        """(altura del centro, ángulo de giro en grados) en el instante t (segundos).

        Depende solo del tiempo transcurrido t, nunca del número de fotogramas.
        """
        y = ESFERA_Y_BASE + ESFERA_AMPLITUD * math.sin(2 * math.pi * ESFERA_FRECUENCIA * t + self.fase)
        angulo = (ESFERA_VEL_ROTACION * t + math.degrees(self.fase)) % 360.0
        return y, angulo


class Puerta:
    """Dos hojas con bisagras que esperan al jugador después del desbloqueo."""
    CERRADA, DESBLOQUEADA, ABRIENDO, ABIERTA = 'cerrada', 'desbloqueada', 'abriendo', 'abierta'
    ALTURA = ALTURA_PARED / max(1, round(ALTURA_PARED / ALTURA_PUERTA))   # Hojas iguales que llenan el muro.

    def __init__(self, celda):
        self.celda = celda
        self.z = celda[0] - 0.26
        self.estado = self.CERRADA
        self.angulo = 0.0

    @property
    def desbloqueada(self):
        return self.estado != self.CERRADA

    @property
    def solida(self):
        # La salida sigue bloqueada hasta terminar la rotación de las hojas.
        return self.estado != self.ABIERTA

    def bloqueadas(self):
        return celdas_puerta(self.celda) if self.solida else frozenset()

    def desbloquear(self):
        if self.estado == self.CERRADA:
            self.estado = self.DESBLOQUEADA

    def abrir(self):
        if self.estado == self.DESBLOQUEADA:
            self.estado = self.ABRIENDO

    def actualizar(self, dt):
        if self.estado == self.ABRIENDO:
            self.angulo = min(90.0, self.angulo + PUERTA_VELOCIDAD * dt)
            if self.angulo >= 90.0:
                self.estado = self.ABIERTA
