"""Agrupa por textura la geometría que se construye una vez por laberinto."""
from OpenGL.GL import *

from buffers import MallaGL
from geometria import construir_geometria_estatica


class EscenaEstatica:
    def __init__(self, texturas):
        self.texturas = texturas
        self.mallas = {}

    def construir(self, partida):
        self.liberar()
        grupos = construir_geometria_estatica(partida.mapa, partida.salida, partida.entrada, partida.musgo)
        for nombre, (vertices, indices) in grupos.items():
            if len(indices):
                self.mallas[nombre] = MallaGL(vertices, indices)

    def liberar(self):
        for malla in self.mallas.values():
            malla.liberar()
        self.mallas.clear()

    def dibujar(self, salida_abierta, techo=True):
        glEnable(GL_TEXTURE_2D)
        glColor3f(1, 1, 1)
        for nombre, malla in self.mallas.items():
            if nombre == 'techo' and not techo:
                continue
            if nombre == 'umbral':
                if salida_abierta:
                    glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (.30, .19, .08, 1))
                glBindTexture(GL_TEXTURE_2D, self.texturas['losas'])
                malla.dibujar()
                glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0, 0, 0, 1))
            else:
                glBindTexture(GL_TEXTURE_2D, self.texturas['pared' if nombre == 'techo' else nombre])
                malla.dibujar()
        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)
