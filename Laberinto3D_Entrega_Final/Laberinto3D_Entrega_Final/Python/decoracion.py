"""Barriles y antorchas de pared dibujados con modelos OBJ reutilizados."""
import math
import random

from OpenGL.GL import *

from configuracion import BASE
from geometria import caras_expuestas
from modelo import Modelo


class Decoracion:
    def __init__(self, texturas):
        self.texturas = texturas
        self.barril = Modelo(BASE / 'modelos' / 'barril.obj')
        self.antorcha = Modelo(BASE / 'modelos' / 'antorcha.obj')
        self.llama = Modelo(BASE / 'modelos' / 'llama.obj')

    def construir(self, partida):
        azar = random.Random(partida.semilla + 71)
        self.barriles = partida.barriles
        caras = caras_expuestas(partida.mapa)
        azar.shuffle(caras)
        self.antorchas = []
        for f, c, nx, nz in caras:
            if abs(f - partida.salida[0]) + abs(c - partida.salida[1]) <= 2:
                continue
            if any(abs(f - fila) + abs(c - columna) < 4 for fila, columna, *_ in self.antorchas):
                continue
            self.antorchas.append((f, c, nx, nz))
            if len(self.antorchas) == partida.dificultad.esferas + 4:
                break

    def liberar(self):
        for modelo in (self.barril, self.antorcha, self.llama):
            modelo.liberar()

    def dibujar(self, tiempo):
        for x, z in self.barriles:
            # El barril de CUE5 mide 3 unidades: escala .20, centro a .30 del suelo.
            self.barril.dibujar(self.texturas['barril'], x, .30, z, sx=.20, sy=.20, sz=.20)

        for i, (f, c, nx, nz) in enumerate(self.antorchas):
            # El eje +Z local apunta desde el muro hacia el pasillo.
            x, z = c + .5 * nx, f + .5 * nz
            giro = math.degrees(math.atan2(nx, nz))
            escala, altura_soporte = 1.45, 1.40
            self.antorcha.dibujar(self.texturas['antorcha'], x, altura_soporte, z, giro, eje_y=1,
                                  sx=escala, sy=escala, sz=escala)
            alto = escala * (1 + .06 * math.sin(5 * tiempo + i))
            alcance = .175 * escala
            glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (.67, .40, .14, 1))
            self.llama.dibujar(self.texturas['llama'], x + alcance * nx, altura_soporte + .098 * escala, z + alcance * nz,
                              giro, eje_y=1, sx=escala, sy=alto, sz=escala)
            glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0, 0, 0, 1))
