"""Aventurero articulado: modelos OBJ y cinemática directa (S09–S12)."""
import math
from OpenGL.GL import *
from configuracion import BASE
from modelo import Modelo
from texturas import cargar_textura


class Personaje:
    def __init__(self):
        carpeta = BASE / 'modelos' / 'personaje'
        nombres = ('cuerpo', 'cabeza', 'brazo', 'antebrazo', 'muslo', 'pierna')
        self.modelos = {nombre: Modelo(carpeta / (nombre + '.obj')) for nombre in nombres}
        carpeta = BASE / 'texturas' / 'personaje'
        self.texturas = [cargar_textura(carpeta / (color + '.png'), mipmaps=True)
                         for color in ('azul', 'rojo', 'verde')]
        self.reiniciar()

    def reiniciar(self):
        self.fase = self.marcha = 0.0

    def actualizar(self, distancia, dt):
        """La fase depende del desplazamiento real, no de las teclas pulsadas."""
        if distancia > 1e-5:
            self.fase = (self.fase + distancia * 6.0) % (2 * math.pi)
            self.marcha = min(1.0, self.marcha + dt * 8.0)
        else:
            self.marcha = max(0.0, self.marcha - dt * 8.0)

    def dibujar(self, x, z, yaw, aspecto=0):
        textura = self.texturas[aspecto % len(self.texturas)]
        # Luz de relleno solamente para el personaje, desde la cámara.
        # glPushAttrib conserva la linterna y los materiales del escenario.
        glPushAttrib(GL_LIGHTING_BIT | GL_ENABLE_BIT)
        glPushMatrix()
        try:
            glLoadIdentity()
            glEnable(GL_LIGHTING)
            glEnable(GL_LIGHT2)
            glLightfv(GL_LIGHT2, GL_POSITION, (0.35, 0.65, 1.0, 0.0))
            glLightfv(GL_LIGHT2, GL_AMBIENT, (0.24, 0.24, 0.24, 1))
            glLightfv(GL_LIGHT2, GL_DIFFUSE, (0.68, 0.66, 0.60, 1))
            glLightfv(GL_LIGHT2, GL_SPECULAR, (0.09, 0.09, 0.09, 1))
            glLightf(GL_LIGHT2, GL_SPOT_CUTOFF, 180)
        finally:
            glPopMatrix()
        glPushMatrix()
        try:
            glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, (0.9, 0.9, 0.9, 1))
            glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, (1, 1, 1, 1))
            glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.10, 0.10, 0.10, 1))
            glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0.04, 0.04, 0.04, 1))
            glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 12)
            glTranslatef(x, 0, z)
            glRotatef(-yaw, 0, 1, 0)
            glTranslatef(0, 0.012 * self.marcha * (1 - math.cos(2 * self.fase)), 0)
            self.modelos['cuerpo'].dibujar(textura)
            self.modelos['cabeza'].dibujar(textura, 0, .98, 0)
            for lado in (-1, 1):
                # Hombro -> codo. Cada hijo hereda la matriz de su padre.
                paso = lado * math.sin(self.fase) * self.marcha
                glPushMatrix()
                glTranslatef(lado * .182, .865, 0)
                glRotatef(-paso * 24, 1, 0, 0)
                glRotatef(lado * 7, 0, 0, 1)
                self.modelos['brazo'].dibujar(textura)
                glTranslatef(0, -.18, 0)
                glRotatef(8 + max(0, paso) * 18, 1, 0, 0)
                self.modelos['antebrazo'].dibujar(textura)
                glPopMatrix()
                # Cadera -> rodilla. No se utiliza cinemática inversa.
                glPushMatrix()
                glTranslatef(lado * .083, .49, 0)
                glRotatef(paso * 26, 1, 0, 0)
                self.modelos['muslo'].dibujar(textura)
                glTranslatef(0, -.22, 0)
                glRotatef(-max(0, paso) * 35, 1, 0, 0)
                self.modelos['pierna'].dibujar(textura)
                glPopMatrix()
        finally:
            glPopMatrix()
            glPopAttrib()

    def liberar(self):
        for modelo in self.modelos.values():
            modelo.liberar()
        glDeleteTextures(self.texturas)
