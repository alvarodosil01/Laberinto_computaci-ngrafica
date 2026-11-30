"""Decoración del laberinto, dibujada con modelos OBJ reutilizados.

Suelo (con colisión, calculadas en `Partida`): barriles, cajas, sacos, cofres, jarrones, estatuas y armaduras.
Suelo (sin colisión): velas con su llama.
Muros: antorchas (con su luz), banderas, grilletes, raíces y enredaderas.
Techo: enredaderas colgantes, para que no parezca vacío.
"""
import math
import random

from OpenGL.GL import *

from configuracion import ALTURA_PARED, BASE, RADIO_DECORACION
from geometria import caras_expuestas
from modelo import Modelo

MODELOS = ('barril', 'antorcha', 'llama', 'cubo', 'estatua', 'armadura', 'saco', 'cofre', 'jarron', 'vela',
           'bandera', 'grilletes', 'enredadera', 'raices')
MECHAS = ((0, .19, 0), (.075, .14, .03), (-.065, .11, -.035))   # Punta de las tres velas de vela.obj.
EMISION_LLAMA = (.67, .40, .14, 1)
ESCALA_TECHO = ALTURA_PARED / 5.0   # Las raíces y enredaderas se modelaron para un techo a 5.


class Decoracion:
    def __init__(self, texturas):
        self.texturas = texturas
        for nombre in MODELOS:
            setattr(self, nombre, Modelo(BASE / 'modelos' / (nombre + '.obj')))

    def construir(self, partida):
        azar = random.Random(partida.semilla + 71)
        e = partida.dificultad.esferas
        self.barriles, self.cajas, self.sacos = partida.barriles, partida.cajas, partida.sacos
        self.estatuas, self.armaduras = partida.estatuas, partida.armaduras
        self.cofres, self.jarrones = partida.cofres, partida.jarrones
        caras = caras_expuestas(partida.mapa)
        altos = [(x, z) for x, z, *_ in self.estatuas + self.armaduras]   # Chocarían con la antorcha.

        # Cada cara de muro admite un solo elemento. Las antorchas se reservan primero y de forma muy
        # repartida; sin solaparse con estatuas, armaduras, cofres ni jarrones.
        usadas = []
        self.antorchas = self._reservar(caras, usadas, 3 * (e + 4), azar, partida.salida, 2.8, altos)
        self.banderas = [(*cara, azar.uniform(ALTURA_PARED - .8, ALTURA_PARED - .3))
                         for cara in self._reservar(caras, usadas, e + 3, azar, partida.salida)]
        self.lista_grilletes = [(*cara, azar.uniform(2.0, 2.5))
                                for cara in self._reservar(caras, usadas, e + 1, azar, partida.salida)]
        self.lista_raices = [(*cara, azar.uniform(.8, 1.2) * ESCALA_TECHO)
                             for cara in self._reservar(caras, usadas, e + 5, azar, partida.salida)]
        self.enredaderas = [(*cara, azar.uniform(.5, 1.1) * ESCALA_TECHO)
                            for cara in self._reservar(caras, usadas, 4 * e + 18, azar, partida.salida)]
        # Enredaderas colgando del techo sobre el suelo, cortas para quedar por encima de la cámara en tercera persona.
        celdas = [(f, c) for f, fila in enumerate(partida.mapa) for c, pared in enumerate(fila)
                  if not pared and abs(f - partida.salida[0]) + abs(c - partida.salida[1]) > 2]
        azar.shuffle(celdas)
        self.colgantes = []
        for f, c in celdas:
            x, z = c + azar.uniform(-.35, .35), f + azar.uniform(-.35, .35)
            if any(math.hypot(x - a, z - b) < 1.6 for a, b, *_ in self.colgantes):
                continue
            self.colgantes.append((x, z, azar.uniform(0, 360), azar.uniform(.4, .6) * ESCALA_TECHO))
            if len(self.colgantes) == 3 * e + 12:
                break
        self._colocar_velas(partida, caras, azar, 2 * (e + 3))

    @staticmethod
    def _reservar(caras, usadas, cantidad, azar, salida, distancia=1.2, evitar=()):
        """Elige hasta `cantidad` caras de muro libres: a `distancia` de las ya usadas, a más de 1.5 de los
        puntos `evitar` y lejos de la puerta. Las elegidas se añaden a `usadas` (centros de cara)."""
        azar.shuffle(caras)
        elegidas = []
        for f, c, nx, nz in caras:
            if abs(f - salida[0]) + abs(c - salida[1]) <= 2:
                continue
            x, z = c + .5 * nx, f + .5 * nz
            if any(math.hypot(x - a, z - b) < distancia for a, b in usadas):
                continue
            if any(math.hypot(x - a, z - b) < 1.5 for a, b in evitar):
                continue
            usadas.append((x, z))
            elegidas.append((f, c, nx, nz))
            if len(elegidas) == cantidad:
                break
        return elegidas

    def _colocar_velas(self, partida, caras, azar, cantidad):
        """Velas en el suelo, a un palmo de los muros y lejos de obstáculos, llaves y puerta."""
        fijos = partida.obstaculos + [(e.x, e.z) for e in partida.esferas]
        azar.shuffle(caras)
        self.velas = []
        for f, c, nx, nz in caras:
            x, z = c + .66 * nx, f + .66 * nz
            if abs(f - partida.salida[0]) + abs(c - partida.salida[1]) <= 2:
                continue
            if any(math.hypot(x - a, z - b) < .9 for a, b in fijos):
                continue
            if any(math.hypot(x - a, z - b) < 1.8 for a, b, _ in self.velas):
                continue
            self.velas.append((x, z, azar.uniform(0, 360)))
            if len(self.velas) == cantidad:
                break

    def luces(self, tiempo):
        """Posición e intensidad de la luz de cada antorcha: junto a la llama, con un parpadeo leve."""
        luces = []
        for i, (f, c, nx, nz) in enumerate(self.antorchas):
            parpadeo = 1 + .10 * math.sin(7 * tiempo + i) + .05 * math.sin(13 * tiempo + 2 * i)
            luces.append((c + .87 * nx, 1.56, f + .87 * nz, parpadeo))
        return luces

    def liberar(self):
        for nombre in MODELOS:
            getattr(self, nombre).liberar()

    def _en_muro(self, modelo, textura, f, c, nx, nz, y, **escala):
        """Dibuja un modelo pegado a la cara (f, c, nx, nz). Los modelos miran hacia +Z local."""
        modelo.dibujar(self.texturas[textura], c + .5 * nx, y, f + .5 * nz, math.degrees(math.atan2(nx, nz)),
                       eje_y=1, **escala)

    def dibujar(self, tiempo, jugador=None):
        """Dibuja la decoración. Con `jugador` = (x, z) solo se dibuja lo que está a RADIO_DECORACION o menos;
        sin él (vista cenital) se dibuja todo."""
        def cerca(x, z):
            return jugador is None or math.hypot(x - jugador[0], z - jugador[1]) < RADIO_DECORACION

        def suelo(lista):      # Elementos (x, z, ...) cercanos, con su índice original.
            return [(i, e) for i, e in enumerate(lista) if cerca(e[0], e[1])]

        def muro(lista):       # Elementos (f, c, nx, nz, ...) cercanos, con su índice original.
            return [(i, e) for i, e in enumerate(lista) if cerca(e[1] + .5 * e[2], e[0] + .5 * e[3])]

        for _, (x, z) in suelo(self.barriles):
            # El barril de CUE5 mide 3 unidades: escala .20, centro a .30 del suelo.
            self.barril.dibujar(self.texturas['barril'], x, .30, z, sx=.20, sy=.20, sz=.20)

        for i, (x, z, nx, nz) in suelo(self.cajas):
            giro = math.degrees(math.atan2(nx, nz))   # Alineada con el muro.
            self.cubo.dibujar(self.texturas['caja'], x, .21, z, giro, eje_y=1, sx=.42, sy=.42, sz=.42)
            if i % 2 == 0:  # Una segunda caja, más pequeña y girada, encima de algunas.
                self.cubo.dibujar(self.texturas['caja'], x, .42 + .15, z, giro + 25 + 40 * (i % 3), eje_y=1,
                                  sx=.30, sy=.30, sz=.30)

        for i, (x, z, nx, nz) in suelo(self.sacos):
            escala = .9 + .08 * (i % 4)
            self.saco.dibujar(self.texturas['saco'], x, 0, z, 47 * i, eje_y=1, sx=escala, sy=escala, sz=escala)

        for modelo, textura, lista in ((self.estatua, 'estatua', self.estatuas),
                                       (self.armadura, 'armadura', self.armaduras),
                                       (self.cofre, 'cofre', self.cofres),
                                       (self.jarron, 'jarron', self.jarrones)):
            for i, (x, z, nx, nz) in suelo(lista):
                escala = .85 + .15 * (i % 3) if modelo is self.jarron else 1
                # Los modelos miran hacia +Z local: se giran para mirar al pasillo.
                modelo.dibujar(self.texturas[textura], x, 0, z, math.degrees(math.atan2(nx, nz)), eje_y=1,
                               sx=escala, sy=escala, sz=escala)

        velas = suelo(self.velas)
        for _, (x, z, giro) in velas:
            self.vela.dibujar(self.texturas['vela'], x, 0, z, giro, eje_y=1)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, EMISION_LLAMA)
        for i, (x, z, giro) in velas:
            s, k = math.sin(math.radians(giro)), math.cos(math.radians(giro))
            for j, (mx, my, mz) in enumerate(MECHAS):
                alto = .35 * (1 + .15 * math.sin(7 * tiempo + 2 * i + 1.7 * j))
                self.llama.dibujar(self.texturas['llama'], x + mx * k + mz * s, my, z - mx * s + mz * k,
                                   sx=.35, sy=alto, sz=.35)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0, 0, 0, 1))

        for i, (f, c, nx, nz, y) in muro(self.banderas):
            self._en_muro(self.bandera, 'bandera_roja' if i % 2 else 'bandera_azul', f, c, nx, nz, y,
                          sx=1.4, sy=1.4, sz=1.4)
        for _, (f, c, nx, nz, y) in muro(self.lista_grilletes):
            self._en_muro(self.grilletes, 'hierro', f, c, nx, nz, y, sx=1.3, sy=1.3, sz=1.3)
        for _, (f, c, nx, nz, largo) in muro(self.lista_raices):
            self._en_muro(self.raices, 'vegetacion', f, c, nx, nz, ALTURA_PARED - .05, sx=1.5, sy=largo, sz=1.5)
        for _, (f, c, nx, nz, largo) in muro(self.enredaderas):
            self._en_muro(self.enredadera, 'vegetacion', f, c, nx, nz, ALTURA_PARED - .05, sx=1.6, sy=largo, sz=1.6)

        for _, (x, z, giro, largo) in suelo(self.colgantes):
            self.enredadera.dibujar(self.texturas['vegetacion'], x, ALTURA_PARED - .05, z, giro, eje_y=1,
                                    sx=1.6, sy=largo, sz=1.6)

        for i, (f, c, nx, nz) in muro(self.antorchas):
            # El eje +Z local apunta desde el muro hacia el pasillo.
            x, z = c + .5 * nx, f + .5 * nz
            giro = math.degrees(math.atan2(nx, nz))
            escala, altura_soporte = 1.45, 1.40
            self.antorcha.dibujar(self.texturas['antorcha'], x, altura_soporte, z, giro, eje_y=1,
                                  sx=escala, sy=escala, sz=escala)
            alto = escala * (1 + .06 * math.sin(5 * tiempo + i))
            alcance = .175 * escala
            glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, EMISION_LLAMA)
            self.llama.dibujar(self.texturas['llama'], x + alcance * nx, altura_soporte + .098 * escala, z + alcance * nz,
                              giro, eje_y=1, sx=escala, sy=alto, sz=escala)
            glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0, 0, 0, 1))
