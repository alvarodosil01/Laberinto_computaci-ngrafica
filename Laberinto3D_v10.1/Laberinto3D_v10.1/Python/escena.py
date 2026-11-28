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

    def dibujar(self, puerta_desbloqueada):
        glEnable(GL_TEXTURE_2D)
        glColor3f(1, 1, 1)
        for nombre, malla in self.mallas.items():
            if nombre == 'portal':
                continue
            glBindTexture(GL_TEXTURE_2D, self.texturas[nombre])
            malla.dibujar()
        if puerta_desbloqueada:
            glDisable(GL_LIGHTING)
            glBindTexture(GL_TEXTURE_2D, self.texturas['portal'])
            self.mallas['portal'].dibujar()
            glEnable(GL_LIGHTING)
        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)
