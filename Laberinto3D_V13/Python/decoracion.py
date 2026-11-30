"""Composiciones de rincón y antorchas de pared con modelos OBJ reutilizados."""
import math
import random

from OpenGL.GL import *

from configuracion import ALTURA_PARED, ANCHO_PASILLO, BASE, RADIO_DECORACION
from geometria import caras_expuestas
from modelo import Modelo

MODELOS = ('barril', 'antorcha', 'llama', 'cubo', 'estatua', 'armadura', 'saco', 'cofre', 'jarron', 'vela',
           'bandera', 'grilletes', 'enredadera', 'raices')
# Altura del origen de cada OBJ por encima de su base, antes de escalar.
ALTURA_ORIGEN = {'barril': 1.5, 'caja': .5, 'saco': .01, 'cofre': .005}
MECHAS = ((0, .19, 0), (.075, .14, .03), (-.065, .11, -.035))
EMISION_LLAMA = (.67, .40, .14, 1)
FACTOR_LARGO_ENREDADERA = 2.3
FACTOR_LARGO_RAICES = 1.15
FACTOR_ANCHO_VEGETACION = 1.16
GROSOR_EXTRA_VEGETACION = {'enredadera': .014, 'raices': .020}
SEPARACION_DEL_MURO = .045

# (modelo, textura, cara del rincón, altura, escala horizontal, escala vertical).
ADORNOS_MURO = (
    (),
    (),
    (),
    (('bandera', 'bandera_roja', 0, 2.96, 1.4, 1.4),),
    (('grilletes', 'hierro', 0, 1.81, 1, 1),),
    (('bandera', 'bandera_azul', 0, 2.96, 1.4, 1.4),),
)

# Vegetación que antes se anclaba a las composiciones de rincón.
VEGETACION_REUBICADA = {
    2: (('enredadera', .78, .36),),
    4: (('raices', .83, .78), ('enredadera', .78, .39)),
    5: (('enredadera', .78, .36),),
}


class Decoracion:
    def __init__(self, texturas):
        self.texturas = texturas
        for nombre in MODELOS:
            ruta = BASE / 'modelos' / (nombre + '.obj')
            grosor = GROSOR_EXTRA_VEGETACION.get(nombre, 0)
            if grosor:
                def engrosar(vertices, grosor=grosor):
                    # El atlas reserva UV (0.75, 0.5) para tallos y corteza.
                    tallos = (vertices[:, 6] == .75) & (vertices[:, 7] == .5)
                    vertices[tallos, :3] += grosor * vertices[tallos, 3:6]

                modelo = Modelo(ruta, ajustar_vertices=engrosar)
            else:
                modelo = Modelo(ruta)
            setattr(self, nombre, modelo)

    def construir(self, partida):
        azar = random.Random(partida.semilla + 71)
        e = partida.dificultad.esferas
        self.adornos = partida.adornos
        caras = caras_expuestas(partida.mapa)
        # Anclajes de V11.1 para conservar las caras y luces de las antorchas por semilla.
        altos = []
        for i, (f, c, nx, nz) in enumerate(partida.rincones):
            tipo = i % len(ADORNOS_MURO)
            if tipo in (3, 5):
                margen = .24 if tipo == 3 else .26
                altos.append((c - margen * nx, f - margen * nz))
        self.antorchas = self._reservar_caras(caras, 3 * (e + 4), azar, partida.salida, 2.8, altos)
        # Caras interiores de las jambas, con el soporte por delante de las hojas.
        f, c = partida.salida
        self.antorchas.extend(((f - .40, c - 1, 1, 0),
                               (f - .40, c + ANCHO_PASILLO, -1, 0)))
        self.adornos_muro = []
        for i, (f, c, nx, nz) in enumerate(partida.rincones):
            paredes = ((f - nz, c, 0, nz), (f, c - nx, nx, 0))
            for nombre, textura, lado, y, ancho, largo in ADORNOS_MURO[i % len(ADORNOS_MURO)]:
                cara = paredes[lado]
                if cara not in self.antorchas:
                    # El estandarte ancho se desplaza unos centímetros hacia el hueco.
                    dx = .06 * nx if nombre == 'bandera' else 0
                    self.adornos_muro.append((*cara, nombre, textura, y, ancho, largo, dx))

        ocupadas = [(c + .5 * nx, f + .5 * nz) for f, c, nx, nz, *_ in self.antorchas + self.adornos_muro]
        fe, ce = partida.entrada
        ocupadas.append((ce + .5, fe + .5))
        ocupadas.extend((c, f) for f, c, *_ in partida.rincones)
        # Las banderas anchas necesitan que la cara continúe a ambos lados.
        conjunto_caras = set(caras)
        paños = [(f, c, nx, nz) for f, c, nx, nz in caras
                 if (f - nx, c - nz, nx, nz) in conjunto_caras and (f + nx, c + nz, nx, nz) in conjunto_caras]
        existentes = sum(adorno[4] == 'bandera' for adorno in self.adornos_muro)
        banderas = self._reservar_caras(paños, e + 2 - existentes, azar, partida.salida, 4.0, ocupadas)
        for i, cara in enumerate(banderas):
            textura = 'bandera_roja' if i % 2 == 0 else 'bandera_azul'
            self.adornos_muro.append((*cara, 'bandera', textura, 2.96, 1.4, 1.4, 0))

        ocupadas.extend((c + .5 * nx, f + .5 * nz) for f, c, nx, nz in banderas)
        ocupadas.extend((x, z) for _, x, z, *_ in self.adornos)
        vegetacion = self._reservar_caras(caras, e + 3, azar, partida.salida, 2.4, ocupadas)
        self.colgantes = []
        for i, (f, c, nx, nz) in enumerate(vegetacion):
            if i % 3 == 2:
                self.colgantes.append((c + .57 * nx, f + .57 * nz, math.degrees(math.atan2(nx, nz))))
            else:
                nombre, largo = ('raices', .68) if i % 3 == 0 else ('enredadera', .30)
                self.adornos_muro.append((f, c, nx, nz, nombre, 'vegetacion', ALTURA_PARED - .04, .72, largo, 0))

        # Las piezas nuevas ocupan caras distintas de las ya reservadas.
        ocupadas.extend((c + .5 * nx, f + .5 * nz) for f, c, nx, nz in vegetacion)
        nuevas = self._reservar_caras(caras, 18, azar, partida.salida, 2.4, ocupadas)
        for i, (f, c, nx, nz) in enumerate(nuevas):
            if i % 6 == 5:
                self.colgantes.append((c + .57 * nx, f + .57 * nz, math.degrees(math.atan2(nx, nz))))
                continue
            nombre, largo = ('raices', .60) if i % 6 == 4 else ('enredadera', .24 + .025 * (i % 6))
            ancho = .90 if nombre == 'enredadera' and i % 2 == 0 else .72
            self.adornos_muro.append((f, c, nx, nz, nombre, 'vegetacion', ALTURA_PARED - .04, ancho, largo, 0))

        ocupadas.extend((c + .5 * nx, f + .5 * nz) for f, c, nx, nz in nuevas)
        reubicadas = [pieza for i in range(len(partida.rincones))
                     for pieza in VEGETACION_REUBICADA.get(i % len(ADORNOS_MURO), ())]
        otras = self._reservar_caras(caras, len(reubicadas), azar, partida.salida, 2.4, ocupadas)
        for (f, c, nx, nz), (nombre, ancho, largo) in zip(otras, reubicadas):
            self.adornos_muro.append((f, c, nx, nz, nombre, 'vegetacion', ALTURA_PARED - .04, ancho, largo, 0))

    @staticmethod
    def _reservar_caras(caras, cantidad, azar, salida, separacion, evitar):
        """Reserva caras separadas entre sí y alejadas de la salida y de los puntos ocupados."""
        if cantidad <= 0:
            return []
        azar.shuffle(caras)
        posiciones = []
        elegidas = []
        for f, c, nx, nz in caras:
            if abs(f - salida[0]) + abs(c - salida[1]) <= 2:
                continue
            x, z = c + .5 * nx, f + .5 * nz
            if any(math.hypot(x - a, z - b) < separacion for a, b in posiciones):
                continue
            if any(math.hypot(x - a, z - b) < 1.5 for a, b in evitar):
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

        for _, (f, c, nx, nz, nombre, textura, y, ancho, largo, dx) in muro(self.adornos_muro):
            separacion = 0
            ramificar = nombre == 'enredadera' and largo < .25
            if nombre == 'enredadera':
                largo = max(largo, .30)
            if textura == 'vegetacion':
                ancho *= FACTOR_ANCHO_VEGETACION
                largo *= FACTOR_LARGO_ENREDADERA if nombre == 'enredadera' else FACTOR_LARGO_RAICES
                separacion = SEPARACION_DEL_MURO
            distancia = .5 + separacion
            x, z = c + distancia * nx + dx, f + distancia * nz
            giro = math.degrees(math.atan2(nx, nz))
            modelo = getattr(self, nombre)
            modelo.dibujar(self.texturas[textura], x, y, z, giro, eje_y=1, sx=ancho, sy=largo, sz=ancho)
            if ramificar:
                # Una guía más corta cuelga del mismo remate, desplazada a lo largo de la cara.
                modelo.dibujar(self.texturas[textura], x + .22 * nz + .01 * nx, y, z - .22 * nx + .01 * nz,
                               giro, eje_y=1, sx=.62 * ancho, sy=.76 * largo, sz=.62 * ancho)

        for x, z, giro in self.colgantes:
            if cerca(x, z):
                ancho = .50 * FACTOR_ANCHO_VEGETACION
                self.enredadera.dibujar(self.texturas['vegetacion'], x, ALTURA_PARED - .04, z, giro, eje_y=1,
                                       sx=ancho, sy=.13 * FACTOR_LARGO_ENREDADERA, sz=ancho)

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
