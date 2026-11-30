"""Composiciones de rincón y antorchas de pared con modelos OBJ reutilizados."""
import math
import random

from OpenGL.GL import *

from configuracion import ALTURA_PARED, BASE, RADIO_DECORACION
from geometria import caras_expuestas
from modelo import Modelo

MODELOS = ('barril', 'antorcha', 'llama', 'cubo', 'estatua', 'armadura', 'saco', 'cofre', 'jarron', 'vela',
           'bandera', 'grilletes', 'enredadera', 'raices')
# Altura del origen de cada OBJ por encima de su base, antes de escalar.
ALTURA_ORIGEN = {'barril': 1.5, 'caja': .5, 'saco': .01, 'cofre': .005}
MECHAS = ((0, .19, 0), (.075, .14, .03), (-.065, .11, -.035))
EMISION_LLAMA = (.67, .40, .14, 1)


# (modelo, textura, cara del rincón, altura, escala horizontal, escala vertical).
ADORNOS_MURO = (
    (),
    (),
    (('enredadera', 'vegetacion', 0, ALTURA_PARED - .04, .78, .36),),
    (('bandera', 'bandera_roja', 0, 2.76, 1, 1),),
    (('raices', 'vegetacion', 0, ALTURA_PARED - .04, .83, .78),
     ('grilletes', 'hierro', 0, 1.81, 1, 1),
     ('enredadera', 'vegetacion', 1, ALTURA_PARED - .04, .78, .39)),
    (('bandera', 'bandera_azul', 0, 2.76, 1, 1),
     ('enredadera', 'vegetacion', 1, ALTURA_PARED - .04, .78, .36)),
)


class Decoracion:
    def __init__(self, texturas):
        self.texturas = texturas
        for nombre in MODELOS:
            setattr(self, nombre, Modelo(BASE / 'modelos' / (nombre + '.obj')))

    def construir(self, partida):
        azar = random.Random(partida.semilla + 71)
        e = partida.dificultad.esferas
        self.adornos = partida.adornos
        caras = caras_expuestas(partida.mapa)
        altos = [(x, z) for nombre, x, z, *_ in self.adornos if nombre in ('armadura', 'estatua')]
        self.antorchas = self._colocar_antorchas(caras, 3 * (e + 4), azar, partida.salida, altos)
        self.adornos_muro = []
        for i, (f, c, nx, nz) in enumerate(partida.rincones):
            paredes = ((f - nz, c, 0, nz), (f, c - nx, nx, 0))
            for nombre, textura, lado, y, ancho, largo in ADORNOS_MURO[i % len(ADORNOS_MURO)]:
                cara = paredes[lado]
                if cara not in self.antorchas:
                    self.adornos_muro.append((*cara, nombre, textura, y, ancho, largo))

    @staticmethod
    def _colocar_antorchas(caras, cantidad, azar, salida, altos):
        """Reserva caras separadas entre sí, lejos de la puerta y de las figuras altas."""
        azar.shuffle(caras)
        posiciones = []
        elegidas = []
        for f, c, nx, nz in caras:
            if abs(f - salida[0]) + abs(c - salida[1]) <= 2:
                continue
            x, z = c + .5 * nx, f + .5 * nz
            if any(math.hypot(x - a, z - b) < 2.8 for a, b in posiciones):
                continue
            if any(math.hypot(x - a, z - b) < 1.5 for a, b in altos):
                continue
            posiciones.append((x, z))
            elegidas.append((f, c, nx, nz))
            if len(elegidas) == cantidad:
                break
        return elegidas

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

    def dibujar(self, tiempo, jugador=None):
        """Dibuja la decoración. Con `jugador` = (x, z) solo se dibuja lo que está a RADIO_DECORACION o menos;
        sin él (vista cenital) se dibuja todo."""
        def cerca(x, z):
            return jugador is None or math.hypot(x - jugador[0], z - jugador[1]) < RADIO_DECORACION

        def muro(lista):
            return [(i, e) for i, e in enumerate(lista) if cerca(e[1] + .5 * e[2], e[0] + .5 * e[3])]

        velas = []
        for nombre, x, z, giro, escala, base in self.adornos:
            if not cerca(x, z):
                continue
            modelo = self.cubo if nombre == 'caja' else getattr(self, nombre)
            y = base + ALTURA_ORIGEN.get(nombre, 0) * escala
            modelo.dibujar(self.texturas[nombre], x, y, z, giro, eje_y=1, sx=escala, sy=escala, sz=escala)
            if nombre == 'vela':
                velas.append((x, z, giro))

        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, EMISION_LLAMA)
        for x, z, giro in velas:
            s, k = math.sin(math.radians(giro)), math.cos(math.radians(giro))
            for j, (mx, my, mz) in enumerate(MECHAS):
                alto = .35 * (1 + .15 * math.sin(7 * tiempo + x + z + 1.7 * j))
                self.llama.dibujar(self.texturas['llama'], x + mx * k + mz * s, my, z - mx * s + mz * k,
                                   sx=.35, sy=alto, sz=.35)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0, 0, 0, 1))

        for _, (f, c, nx, nz, nombre, textura, y, ancho, largo) in muro(self.adornos_muro):
            getattr(self, nombre).dibujar(self.texturas[textura], c + .5 * nx, y, f + .5 * nz,
                                          math.degrees(math.atan2(nx, nz)), eje_y=1,
                                          sx=ancho, sy=largo, sz=ancho)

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
