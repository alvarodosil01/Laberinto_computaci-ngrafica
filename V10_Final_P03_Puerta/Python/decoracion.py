"""Decoración sencilla reutilizando modelos y transformaciones de las prácticas."""
import math
import random
from OpenGL.GL import *
from geometria import caras_expuestas
from modelo import Modelo
from configuracion import BASE


class Decoracion:
    def __init__(self, cubo, esfera, texturas):
        self.cubo, self.esfera, self.texturas = cubo, esfera, texturas
        self.barril = Modelo(BASE / 'modelos' / 'barril.obj')
        self.cilindro = Modelo(BASE / 'modelos' / 'cilindro.obj')

    def construir(self, partida):
        mapa = partida.mapa
        azar = random.Random(partida.semilla + 71)
        self.barriles = partida.barriles
        caras = caras_expuestas(mapa)
        self.antorchas = azar.sample(caras, min(len(caras), partida.dificultad.esferas + 4))

    def liberar(self):
        for modelo in (self.barril, self.cilindro):
            modelo.liberar()

    def _antorcha(self, x, z, nx, nz, tiempo, fase):
        # Soporte de pared y mango sencillos, con una llama suave y estable.
        placa_x, placa_z = x - 0.08 * nx, z - 0.08 * nz
        brazo_sx, brazo_sz = (0.18, 0.05) if nx else (0.05, 0.18)
        self.cubo.dibujar(self.texturas['remate'], placa_x, 1.56, placa_z, sx=0.18, sy=0.20, sz=0.06)
        self.cubo.dibujar(self.texturas['piedra'], x - 0.03 * nx, 1.58, z - 0.03 * nz,
                          sx=brazo_sx, sy=0.05, sz=brazo_sz)
        self.cilindro.dibujar(self.texturas['madera'], x, 1.42, z, sx=0.07, sy=0.34, sz=0.07)
        self.cubo.dibujar(self.texturas['piedra'], x, 1.67, z, sx=0.11, sy=0.05, sz=0.11)
        llama = 1.80 + 0.03 * math.sin(tiempo * 5.5 + fase)
        ancho = 0.11 + 0.01 * math.sin(tiempo * 4.0 + fase)
        alto = 0.19 + 0.03 * math.sin(tiempo * 6.0 + fase)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0.82, 0.36, 0.06, 1))
        self.esfera.dibujar(self.texturas['frente'], x, llama, z, sx=ancho, sy=alto, sz=ancho)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0, 0, 0, 1))

    def dibujar(self, tiempo):
        for x, z in self.barriles:
            # El barril del CUE5 mide 3 unidades: escala .20, centro a .30 del suelo.
            self.barril.dibujar(self.texturas['barril'], x, 0.30, z, sx=0.20, sy=0.20, sz=0.20)

        # Antorchas decorativas sin añadir nuevas luces dinámicas.
        for i, (f, c, nx, nz) in enumerate(self.antorchas):
            x, z = c + 0.57 * nx, f + 0.57 * nz
            self._antorcha(x, z, nx, nz, tiempo, i * 0.7)
