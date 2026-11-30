"""Aventurero con articulaciones 3D según la sesión 14 y la PLE4."""
import math
from OpenGL.GL import *
from configuracion import BASE
from modelo import Modelo
from texturas import cargar_textura


# Ángulo inicial, mínimo y máximo (grados alrededor del eje X local).
ANGULOS_HOMBRO = (0, -20, 20)
ANGULOS_CODO = (8, 8, 22)
ANGULOS_CADERA = (0, -24, 24)
ANGULOS_RODILLA = (0, -34, 0)


class Articulacion:
    """Una pieza rígida con un desplazamiento relativo a su padre."""

    def __init__(self, r, modelo=None, padre=None, angulos=(0, 0, 0), apertura=0):
        self.r, self.modelo, self.padre = r, modelo, padre
        self.angulo_inicial, self.angulo_min, self.angulo_max = angulos
        self.angulo = self.angulo_inicial
        self.apertura = apertura
        self.hijos = []
        if padre is not None:
            padre.hijos.append(self)

    def girar(self, giro):
        self.angulo = max(self.angulo_min, min(self.angulo_max, self.angulo_inicial + giro))

    def dibujar(self, textura):
        glPushMatrix()
        try:
            # PLE4: L = T·R. La pila ya contiene W del padre, así que W = W_padre·L.
            glTranslatef(*self.r)
            glRotatef(self.angulo, 1, 0, 0)
            if self.apertura:
                glRotatef(self.apertura, 0, 0, 1)
            if self.modelo is not None:
                self.modelo.dibujar(textura)
            for hijo in self.hijos:
                hijo.dibujar(textura)
        finally:
            glPopMatrix()


class Personaje:
    def __init__(self):
        carpeta = BASE / 'modelos' / 'personaje'
        nombres = ('cuerpo', 'cabeza', 'brazo', 'antebrazo', 'muslo', 'pierna')
        self.modelos = {nombre: Modelo(carpeta / (nombre + '.obj')) for nombre in nombres}
        carpeta = BASE / 'texturas' / 'personaje'
        self.texturas = [cargar_textura(carpeta / (color + '.png'), mipmaps=True)
                         for color in ('azul', 'rojo', 'verde')]
        self.configurar_esqueleto()
        self.reiniciar()

    def configurar_esqueleto(self):
        self.pelvis = Articulacion((0, .49, 0))
        # El OBJ del cuerpo tiene su origen en el suelo, por debajo de la pelvis.
        torso = Articulacion((0, -.49, 0), self.modelos['cuerpo'], self.pelvis)
        Articulacion((0, .98, 0), self.modelos['cabeza'], torso)
        self.extremidades = {}
        for lado in (-1, 1):
            hombro = Articulacion((lado * .182, .865, 0), self.modelos['brazo'],
                                  torso, ANGULOS_HOMBRO, apertura=lado * 7)
            codo = Articulacion((0, -.18, 0), self.modelos['antebrazo'], hombro, ANGULOS_CODO)
            cadera = Articulacion((lado * .083, 0, 0), self.modelos['muslo'],
                                  self.pelvis, ANGULOS_CADERA)
            rodilla = Articulacion((0, -.22, 0), self.modelos['pierna'], cadera, ANGULOS_RODILLA)
            self.extremidades[lado] = (hombro, codo, cadera, rodilla)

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
            for lado, (hombro, codo, cadera, rodilla) in self.extremidades.items():
                # Cada brazo acompaña a la pierna contraria.
                paso = lado * math.sin(self.fase) * self.marcha
                # La rodilla flexiona al iniciar el avance del muslo.
                avance = max(0.0, lado * math.cos(self.fase + .35))
                hombro.girar(-20 * paso)
                codo.girar(14 * max(0, -paso) ** 2)
                cadera.girar(24 * paso)
                rodilla.girar(-34 * self.marcha * avance ** 2)
            self.pelvis.dibujar(textura)
        finally:
            glPopMatrix()
            glPopAttrib()

    def liberar(self):
        for modelo in self.modelos.values():
            modelo.liberar()
        glDeleteTextures(self.texturas)
