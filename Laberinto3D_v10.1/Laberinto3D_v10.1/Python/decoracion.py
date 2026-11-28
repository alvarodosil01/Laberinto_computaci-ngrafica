"""Modelos reutilizados de CUE5, PLE3 y S09, con transformaciones de clase."""
import random
from OpenGL.GL import *
from geometria import caras_expuestas
from modelo import Modelo
from configuracion import BASE, ANCHO_PASILLO
from transformaciones import trasladar, rotar


class Decoracion:
    def __init__(self, cubo, esfera, texturas):
        self.cubo, self.esfera, self.texturas = cubo, esfera, texturas
        self.barril = Modelo(BASE / 'modelos' / 'barril.obj')
        self.cilindro = Modelo(BASE / 'modelos' / 'cilindro.obj')
        self.anillo = Modelo(BASE / 'modelos' / 'donut.obj')

    def construir(self, partida):
        mapa = partida.mapa
        azar = random.Random(partida.semilla + 71)
        self.barriles = partida.barriles
        caras = caras_expuestas(mapa)
        self.antorchas = azar.sample(caras, min(len(caras), partida.dificultad.esferas + 3))

    def liberar(self):
        for modelo in (self.barril, self.cilindro, self.anillo):
            modelo.liberar()

    def _portico(self, x, z, yaw):
        # PLE3: dos basas, dos fustes, dos capiteles y dintel.
        glPushMatrix()
        trasladar(x, 0, z)
        rotar(-yaw, 0, 1, 0)
        for lado in (-1, 1):
            self.cubo.dibujar(self.texturas['suelo'], lado*0.99, .13, 0, sx=.30, sy=.26, sz=.30)
            self.cilindro.dibujar(self.texturas['remate'], lado*0.99, 1.15, 0, sx=.23, sy=1.78, sz=.23)
            self.cubo.dibujar(self.texturas['arenisca'], lado*0.99, 2.10, 0, sx=.30, sy=.16, sz=.30)
        self.cubo.dibujar(self.texturas['suelo'], 0, 2.35, 0, sx=2.28, sy=.25, sz=.30)
        glPopMatrix()

    def dibujar(self, partida, tiempo):
        for x,z in self.barriles:
            # El barril del CUE5 mide 3 unidades: escala .20, centro a .30 del suelo.
            self.barril.dibujar(self.texturas['barril'], x,.30,z,sx=.20,sy=.20,sz=.20)
        f,c = partida.entrada
        self._portico(c+.5,f+.5,partida.yaw_inicial)
        f,c = partida.salida
        x,z = c+(ANCHO_PASILLO-1)/2,f-.75
        self._portico(x,z,0)
        # Anillo del S09: gira sobre el dintel, verde al poder atravesar la salida.
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (.15,.65,.22,1) if not partida.puerta.solida else (.55,.31,.08,1))
        glPushMatrix()
        trasladar(x, 2.11, z)
        rotar(tiempo*45,0,1,0)
        self.anillo.dibujar(self.texturas['entrada' if not partida.puerta.solida else 'esfera'], angulo=90,eje_x=1,sx=.38,sy=.38,sz=.38)
        glPopMatrix()
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0,0,0,1))
        # Antorchas: cilindro y esfera cálida; material emisivo, no luces adicionales.
        for f,c,nx,nz in self.antorchas:
            x,z=c+.57*nx,f+.57*nz
            self.cilindro.dibujar(self.texturas['madera'],x,1.53,z,sx=.075,sy=.37,sz=.075)
            glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (.85,.34,.045,1))
            self.esfera.dibujar(self.texturas['frente'],x,1.78,z,sx=.16,sy=.27,sz=.16)
            glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0,0,0,1))
