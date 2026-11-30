"""Genera los recursos propios del laberinto (OBJ y PNG): llave, armadura, estatua, caja, saco, cofre,
jarrón, vela, bandera, grilletes, enredadera y raíces.

Uso:  python herramientas/generar_recursos.py
Escribe en Python/modelos y Python/texturas. Los modelos se construyen con primitivas
(caja, cilindro/cono, esfera y toro) y se guardan con v / vt / vn / f, que es el formato que lee obj.py.
Todos los modelos miran hacia +Z y tienen su origen en el suelo (la llave, en su centro).
"""
import math
from pathlib import Path

import numpy as np
import pygame

PYTHON = Path(__file__).resolve().parent.parent / 'Python'


# --------------------------------------------------------------------------------------
# Malla y primitivas
# --------------------------------------------------------------------------------------
def unitario(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


class Malla:
    """Acumula vértices (posición, normal, uv) y triángulos; cada vértice usa el mismo índice en v, vt y vn."""

    def __init__(self):
        self.vertices, self.normales, self.uvs, self.caras = [], [], [], []

    def _vertice(self, p, n, uv):
        self.vertices.append(tuple(p))
        self.normales.append(tuple(unitario(n)))
        self.uvs.append(tuple(uv))
        return len(self.vertices)          # Los índices de OBJ empiezan en 1.

    def _rejilla(self, filas, columnas, funcion, uv_fijo):
        """Malla (filas+1) x (columnas+1) con funcion(i, j) -> (p, n, uv). i recorre columnas; j, filas."""
        base = len(self.vertices)
        for j in range(filas + 1):
            for i in range(columnas + 1):
                p, n, uv = funcion(i, j)
                self._vertice(p, n, uv if uv_fijo is None else uv_fijo)
        ancho = columnas + 1
        for j in range(filas):
            for i in range(columnas):
                a = base + j * ancho + i + 1
                b, c, d = a + 1, a + ancho, a + ancho + 1
                self.caras += [(a, b, d), (a, d, c)]

    def caja(self, centro, tam, giro=0.0, uv_fijo=None):
        """Caja de dimensiones `tam` = (x, y, z), girada `giro` grados alrededor de Y."""
        c, t = np.asarray(centro, float), np.asarray(tam, float) / 2
        s, k = math.sin(math.radians(giro)), math.cos(math.radians(giro))
        rot = np.array([[k, 0, s], [0, 1, 0], [-s, 0, k]])
        for eje in range(3):
            a, b = (eje + 1) % 3, (eje + 2) % 3
            for signo in (-1, 1):
                n = np.zeros(3)
                n[eje] = signo
                ua, ub = np.zeros(3), np.zeros(3)
                ua[a], ub[b] = t[a], t[b]
                base = len(self.vertices)
                for pa, pb, uv in ((-1, -1, (0, 0)), (1, -1, (1, 0)), (1, 1, (1, 1)), (-1, 1, (0, 1))):
                    p = c + rot @ (n * t[eje] + pa * ua + pb * ub)
                    self._vertice(p, rot @ n, uv if uv_fijo is None else uv_fijo)
                self.caras += [(base + 1, base + 2, base + 3), (base + 1, base + 3, base + 4)]

    def barra(self, p0, p1, r0, r1=None, seg=16, tapas=True, urep=1.0, vrep=1.0, uv_fijo=None):
        """Cilindro o tronco de cono entre dos puntos. Con r1 = 0 es un cono."""
        r1 = r0 if r1 is None else r1
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        eje = p1 - p0
        largo = np.linalg.norm(eje)
        eje = eje / largo
        a = np.array([1.0, 0, 0]) if abs(eje[0]) < 0.9 else np.array([0, 1.0, 0])
        u = unitario(np.cross(eje, a))
        w = np.cross(eje, u)

        def lado(i, j):
            th = 2 * math.pi * i / seg
            d = math.cos(th) * u + math.sin(th) * w
            p, r = (p0, r0) if j == 0 else (p1, r1)
            return p + r * d, d * largo + eje * (r0 - r1), (i / seg * urep, j * vrep)

        self._rejilla(1, seg, lado, uv_fijo)
        if not tapas:
            return
        for p, r, n in ((p0, r0, -eje), (p1, r1, eje)):
            if r <= 0:
                continue
            centro = self._vertice(p, n, (0.5, 0.5) if uv_fijo is None else uv_fijo)
            anillo = []
            for i in range(seg + 1):
                th = 2 * math.pi * i / seg
                d = math.cos(th) * u + math.sin(th) * w
                anillo.append(self._vertice(p + r * d, n, (0.5 + 0.5 * math.cos(th), 0.5 + 0.5 * math.sin(th))
                                            if uv_fijo is None else uv_fijo))
            self.caras += [(centro, anillo[i], anillo[i + 1]) for i in range(seg)]

    def esfera(self, centro, rx, ry=None, rz=None, seg=16, anillos=10, uv_fijo=None):
        """Elipsoide de semiejes rx, ry, rz."""
        ry = rx if ry is None else ry
        rz = rx if rz is None else rz
        c = np.asarray(centro, float)

        def punto(i, j):
            th, ph = 2 * math.pi * i / seg, math.pi * j / anillos
            d = np.array([math.sin(ph) * math.cos(th), math.cos(ph), math.sin(ph) * math.sin(th)])
            return c + d * (rx, ry, rz), d / (rx, ry, rz), (i / seg, j / anillos)

        self._rejilla(anillos, seg, punto, uv_fijo)

    def toro(self, centro, mayor, menor, seg1=28, seg2=12, uv_fijo=None):
        """Anillo contenido en el plano XY (su eje es Z)."""
        c = np.asarray(centro, float)

        def punto(i, j):
            al, be = 2 * math.pi * i / seg1, 2 * math.pi * j / seg2
            radial = np.array([math.cos(al), math.sin(al), 0.0])
            d = math.cos(be) * radial + math.sin(be) * np.array([0, 0, 1.0])
            return c + mayor * radial + menor * d, d, (i / seg1, j / seg2)

        self._rejilla(seg2, seg1, punto, uv_fijo)

    def superficie(self, filas, columnas, funcion, uv_fijo=None):
        """Superficie paramétrica: funcion(s, t) -> (punto, uv) con s, t en [0, 1]. Normales por diferencias finitas."""
        e = 1e-3

        def punto(i, j):
            s, t = i / columnas, j / filas
            p, uv = funcion(s, t)
            ds = np.subtract(funcion(min(s + e, 1), t)[0], funcion(max(s - e, 0), t)[0])
            dt = np.subtract(funcion(s, min(t + e, 1))[0], funcion(s, max(t - e, 0))[0])
            return p, np.cross(ds, dt), uv

        self._rejilla(filas, columnas, punto, uv_fijo)

    def revolucion(self, perfil, seg=20, uv_fijo=None):
        """Sólido de revolución alrededor de Y a partir de un perfil [(radio, y), ...] de abajo arriba."""
        n = len(perfil)

        def punto(i, j):
            th = 2 * math.pi * i / seg
            (r0, y0), (r1, y1) = perfil[max(j - 1, 0)], perfil[min(j + 1, n - 1)]
            radial, vertical = (y1 - y0), -(r1 - r0)                 # Normal del perfil.
            r, y = perfil[j]
            d = np.array([math.cos(th), 0.0, math.sin(th)])
            return r * d + (0, y, 0), radial * d + (0, vertical, 0), (i / seg, y / perfil[-1][1])

        self._rejilla(n - 1, seg, punto, uv_fijo)

    def mapear(self, desde, u0, v0, u1, v1):
        """Lleva las UV de los vértices añadidos desde `desde` (en [0, 1]) al rectángulo (u0, v0)-(u1, v1)."""
        for k in range(desde, len(self.uvs)):
            u, v = self.uvs[k]
            self.uvs[k] = (u0 + u * (u1 - u0), v0 + v * (v1 - v0))

    def plano(self, desde, su, sv, ou, ov):
        """Proyección planar en XY de los vértices añadidos desde `desde`: uv = (x * su + ou, y * sv + ov)."""
        for k in range(desde, len(self.uvs)):
            x, y, _ = self.vertices[k]
            self.uvs[k] = (x * su + ou, y * sv + ov)

    def girar_y(self, desde, grados, pivote):
        """Gira alrededor de un eje vertical que pasa por `pivote` los vértices añadidos desde `desde`."""
        s, c = math.sin(math.radians(grados)), math.cos(math.radians(grados))
        rot = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        pivote = np.asarray(pivote, float)
        for k in range(desde, len(self.vertices)):
            self.vertices[k] = tuple(pivote + rot @ (np.asarray(self.vertices[k]) - pivote))
            self.normales[k] = tuple(rot @ np.asarray(self.normales[k]))

    def tubo(self, puntos, radios, uv_fijo, seg=8):
        """Raíz o tallo: troncos de cono entre puntos consecutivos y una esfera en cada unión."""
        for k in range(len(puntos) - 1):
            self.barra(puntos[k], puntos[k + 1], radios[k], radios[k + 1], seg=seg, tapas=False, uv_fijo=uv_fijo)
        for p, r in zip(puntos, radios):
            self.esfera(p, r, seg=seg, anillos=4, uv_fijo=uv_fijo)

    def guardar(self, ruta, comentario):
        with open(ruta, 'w', encoding='utf-8') as f:
            f.write(f'# {comentario}\n')
            for p in self.vertices:
                f.write('v %.5f %.5f %.5f\n' % p)
            for t in self.uvs:
                f.write('vt %.5f %.5f\n' % t)
            for n in self.normales:
                f.write('vn %.5f %.5f %.5f\n' % n)
            for cara in self.caras:
                f.write('f ' + ' '.join(f'{i}/{i}/{i}' for i in cara) + '\n')
        print(f'{ruta.name}: {len(self.vertices)} vértices, {len(self.caras)} triángulos')


# --------------------------------------------------------------------------------------
# Modelos
# --------------------------------------------------------------------------------------
def modelo_llave():
    """Llave vertical de 1 unidad de alto, con el centro en el origen: anilla arriba y paletón a la derecha."""
    m = Malla()
    m.toro((0, 0.29, 0), 0.17, 0.055)                          # Anilla.
    m.barra((0, -0.005, 0), (0, 0.075, 0), 0.085, seg=14)       # Collarín.
    m.barra((0, -0.5, 0), (0, 0.0, 0), 0.045, seg=12)           # Vástago.
    m.caja((0.095, -0.44, 0), (0.19, 0.10, 0.07))               # Dientes.
    m.caja((0.07, -0.30, 0), (0.14, 0.09, 0.07))
    return m


def modelo_armadura():
    """Armadura de museo sobre peana, con escudo y lanza. Mira hacia +Z."""
    m = Malla()
    visor = (0.5, 0.02)                                        # Zona oscura de la textura.
    m.caja((0, 0.03, 0), (0.46, 0.06, 0.46))                   # Peana.
    for lado in (-1, 1):
        m.caja((lado * 0.075, 0.09, 0.03), (0.10, 0.06, 0.18))                         # Pie.
        m.barra((lado * 0.075, 0.12, 0), (lado * 0.075, 0.47, 0), 0.040, 0.050)        # Espinillera.
        m.esfera((lado * 0.075, 0.48, 0), 0.055)                                       # Rodillera.
        m.barra((lado * 0.075, 0.48, 0), (lado * 0.080, 0.68, 0), 0.055, 0.060)        # Muslo.
        m.esfera((lado * 0.19, 1.00, 0), 0.080, 0.060, 0.080)                          # Hombrera.
        m.barra((lado * 0.19, 0.99, 0), (lado * 0.22, 0.82, 0.02), 0.040, 0.036)       # Brazo.
    m.barra((0, 0.62, 0), (0, 0.80, 0), 0.150, 0.115, seg=18)  # Faldón.
    m.barra((0, 0.78, 0), (0, 1.00, 0), 0.115, 0.155, seg=18)  # Peto.
    m.barra((0, 1.00, 0), (0, 1.05, 0), 0.050)                 # Cuello.
    m.esfera((0, 1.12, 0), 0.085, 0.100, 0.095)                # Yelmo.
    m.caja((0, 1.13, 0.085), (0.110, 0.022, 0.025), uv_fijo=visor)
    m.caja((0, 1.22, 0), (0.016, 0.070, 0.150))                # Cimera.
    m.barra((-0.22, 0.82, 0.02), (-0.17, 0.70, 0.11), 0.034, 0.030)   # Antebrazo del escudo.
    m.barra((0.22, 0.82, 0.02), (0.22, 0.76, 0.12), 0.034, 0.030)     # Antebrazo de la lanza.
    m.esfera((0.22, 0.76, 0.12), 0.035)
    m.esfera((-0.31, 0.80, 0.07), 0.028, 0.20, 0.13)           # Escudo.
    m.barra((0.22, 0.06, 0.12), (0.22, 1.55, 0.12), 0.016, seg=10)           # Asta.
    m.barra((0.22, 1.55, 0.12), (0.22, 1.74, 0.12), 0.040, 0.0, seg=4, uv_fijo=(0.5, 0.5))  # Punta de acero.
    return m


def modelo_estatua():
    """Figura de piedra con túnica y una espada clavada, sobre pedestal. Mira hacia +Z."""
    m = Malla()
    m.caja((0, 0.15, 0), (0.46, 0.30, 0.46))                   # Pedestal.
    m.caja((0, 0.325, 0), (0.38, 0.05, 0.38))
    m.barra((0, 0.35, 0), (0, 0.95, 0), 0.170, 0.100, seg=18)  # Túnica.
    m.esfera((0, 0.96, 0), 0.150, 0.060, 0.090)                # Hombros.
    m.esfera((0, 1.07, 0), 0.075)                              # Cabeza.
    for lado in (-1, 1):
        m.barra((lado * 0.14, 0.95, 0.02), (lado * 0.04, 0.84, 0.19), 0.038, 0.032, seg=10)
    m.barra((0, 0.35, 0.20), (0, 0.78, 0.20), 0.020, 0.014, seg=8)         # Hoja.
    m.caja((0, 0.78, 0.20), (0.18, 0.030, 0.035))                          # Guarda.
    m.barra((0, 0.78, 0.20), (0, 0.88, 0.20), 0.015, seg=8)                # Empuñadura.
    m.esfera((0, 0.89, 0.20), 0.026, seg=10, anillos=6)                    # Pomo.
    return m


def modelo_saco():
    """Saco de arpillera atado con una cuerda."""
    m = Malla()
    m.esfera((0, 0.16, 0), 0.20, 0.17, 0.16, seg=18, anillos=10)
    m.barra((0, 0.26, 0), (0, 0.36, 0), 0.14, 0.085, seg=16, tapas=False)
    m.barra((0, 0.345, 0), (0, 0.375, 0), 0.095, seg=16, uv_fijo=(0.5, 0.03))        # Cuerda.
    m.esfera((0, 0.40, 0), 0.11, 0.045, 0.10, seg=14, anillos=6)                      # Boca fruncida.
    return m


def modelo_cofre():
    """Cofre de madera con herrajes. La textura tiene la madera arriba y el hierro en la franja inferior."""
    m = Malla()
    hierro = (0.5, 0.08)

    def madera(forma, *args, **kw):
        desde = len(m.vertices)
        forma(*args, **kw)
        m.mapear(desde, 0, 0.22, 1, 1)

    madera(m.caja, (0, 0.14, 0), (0.56, 0.28, 0.34))
    madera(m.barra, (-0.275, 0.28, 0), (0.275, 0.28, 0), 0.17, seg=20)               # Tapa abombada.
    for lado in (-1, 1):
        m.caja((lado * 0.17, 0.14, 0), (0.045, 0.29, 0.36), uv_fijo=hierro)           # Flejes del cuerpo.
        m.barra((lado * 0.15, 0.28, 0), (lado * 0.195, 0.28, 0), 0.178, seg=20, uv_fijo=hierro)   # Flejes de la tapa.
    m.caja((0, 0.255, 0.18), (0.07, 0.09, 0.03), uv_fijo=hierro)                     # Cerradura.
    m.caja((0, 0.30, 0.175), (0.10, 0.02, 0.02), uv_fijo=hierro)
    return m


def modelo_jarron():
    """Jarrón de barro con dos asas. Altura 0.56."""
    m = Malla()
    perfil = [(0, 0), (0.085, 0), (0.10, 0.02), (0.15, 0.12), (0.18, 0.25), (0.16, 0.34), (0.11, 0.42),
              (0.075, 0.47), (0.08, 0.51), (0.11, 0.55), (0.10, 0.56), (0.07, 0.54)]
    m.revolucion(perfil, seg=22)
    for lado in (-1, 1):
        m.toro((lado * 0.185, 0.33, 0), 0.05, 0.013, seg1=14, seg2=8, uv_fijo=(0.5, 0.15))
    return m


def modelo_vela():
    """Plato con tres velas de distinta altura. Las llamas se dibujan aparte. Textura: cera arriba, latón abajo."""
    m = Malla()
    cera, laton = (0.5, 0.75), (0.5, 0.25)
    m.barra((0, 0, 0), (0, 0.014, 0), 0.13, 0.115, seg=18, uv_fijo=laton)
    for x, z, h, r in ((0, 0, 0.16, 0.030), (0.075, 0.03, 0.11, 0.026), (-0.065, -0.035, 0.08, 0.024)):
        m.barra((x, 0.014, z), (x, 0.014 + h, z), r, seg=12, uv_fijo=cera)
        m.esfera((x, 0.014 + h, z), r * 1.05, r * 0.35, r * 1.05, seg=10, anillos=4, uv_fijo=cera)   # Cera derretida.
        m.barra((x, 0.014 + h, z), (x, 0.014 + h + 0.018, z), 0.004, seg=6, uv_fijo=laton)            # Mecha.
    return m


def modelo_bandera():
    """Estandarte de tela colgado de una barra, con cola en V. El origen está en el centro de la barra."""
    m = Malla()
    dorado = (0.02, 0.5)
    m.barra((-0.36, 0, 0.05), (0.36, 0, 0.05), 0.014, seg=10, uv_fijo=dorado)
    for lado in (-1, 1):
        m.esfera((lado * 0.36, 0, 0.05), 0.026, seg=8, anillos=5, uv_fijo=dorado)
        m.barra((lado * 0.30, 0, 0), (lado * 0.30, 0, 0.05), 0.009, seg=6, uv_fijo=dorado)

    def tela(s, t):
        x = (s - 0.5) * 0.6
        largo = 1.0 - 0.22 * (1 - abs(x) / 0.3)                       # Más corta en el centro.
        y = -0.02 - largo * (1 - t)
        z = 0.058 + 0.02 * math.sin(x * 16 + (1 - t) * 3.0) * (1 - t)
        return (x, y, z), (s, 1 - (1 - t) * largo)

    m.superficie(10, 8, tela)
    return m


def modelo_grilletes():
    """Barra de pared con dos cadenas y esposas. El origen está en la barra; mira hacia +Z."""
    m = Malla()
    hierro = (0.5, 0.5)
    m.caja((0, 0, 0.012), (0.64, 0.05, 0.024), uv_fijo=hierro)
    for lado in (-0.2, 0.2):
        m.toro((lado, -0.045, 0.035), 0.028, 0.008, seg1=14, seg2=8, uv_fijo=hierro)       # Argolla.
        for k in range(5):                                                                  # Cadena.
            centro = (lado, -0.095 - 0.042 * k, 0.035)
            desde = len(m.vertices)
            m.toro(centro, 0.022, 0.006, seg1=12, seg2=6, uv_fijo=hierro)
            if k % 2:
                m.girar_y(desde, 90, centro)
        m.toro((lado, -0.36, 0.035), 0.06, 0.014, seg1=18, seg2=8, uv_fijo=hierro)         # Esposa.
        m.caja((lado, -0.30, 0.035), (0.05, 0.03, 0.03), uv_fijo=hierro)
    return m


def modelo_enredadera():
    """Enredadera que cuelga del borde superior de un muro (y = 0) con hojas. Longitud ~2.8."""
    m = Malla()
    azar = np.random.default_rng(11)
    hoja, tallo = (0.25, 0.5), (0.75, 0.5)

    def rama(x0, y0, largo, radio, fase, amplitud, deriva, prob_hoja):
        n = max(4, int(largo / 0.2))
        puntos = [(x0 + deriva * k / n + amplitud * math.sin(2 * math.pi * 1.3 * k / n + fase) * (0.4 + k / n),
                   y0 - largo * k / n, 0.03 + 0.012 * math.sin(5 * k / n + fase)) for k in range(n + 1)]
        m.tubo(puntos, [radio * (1 - 0.6 * k / n) for k in range(n + 1)], tallo, seg=6)
        for k in range(1, n + 1):
            if azar.random() < prob_hoja:
                lado = 1 if k % 2 else -1
                px, py, pz = puntos[k]
                rx, ry = (0.05, 0.026) if k % 3 else (0.026, 0.05)
                m.esfera((px + lado * 0.045, py, pz + 0.012), rx, ry, 0.006, seg=8, anillos=5, uv_fijo=hoja)
        return puntos

    principal = rama(0, 0, 2.8, 0.018, 0.0, 0.14, 0.0, 0.95)
    for k, deriva, fase in ((4, -0.5, 1.0), (8, 0.55, 2.0), (11, -0.4, 0.5)):
        x, y, _ = principal[k]
        rama(x, y, 0.55 + 0.1 * (k % 3), 0.011, fase, 0.06, deriva, 0.9)
    return m


def modelo_raices():
    """Racimo de raíces que sale del borde superior de un muro (y = 0) y desciende pegado a él."""
    m = Malla()
    corteza = (0.75, 0.5)

    def raiz(x0, largo, radio, fase, ramas):
        n = 10
        puntos = [(x0 + 0.12 * math.sin(2 * math.pi * 1.1 * k / n + fase) * k / n, -largo * k / n,
                   0.04 + 0.05 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        radios = [max(0.008, radio * (1 - k / n)) for k in range(n + 1)]
        m.tubo(puntos, radios, corteza, seg=8)
        for k, lado in ramas:
            x, y, z = puntos[k]
            sub = [(x + lado * 0.16 * j / 5 + 0.03 * math.sin(3 * j), y - 0.45 * j / 5, z + 0.02 * j / 5)
                   for j in range(6)]
            m.tubo(sub, [radios[k] * 0.7 * (1 - 0.8 * j / 5) + 0.005 for j in range(6)], corteza, seg=6)

    raiz(-0.36, 1.7, 0.045, 0.0, ((4, -1), (7, 1)))
    raiz(-0.10, 1.1, 0.040, 1.5, ((5, 1),))
    raiz(0.16, 1.5, 0.045, 3.0, ((3, -1), (6, 1)))
    raiz(0.40, 0.9, 0.035, 4.5, ())
    return m


# --------------------------------------------------------------------------------------
# Texturas
# --------------------------------------------------------------------------------------
def ruido_suave(tam, celdas, azar):
    """Ruido de valor con interpolación bilineal suavizada, de forma (tam, tam) y valores en [0, 1)."""
    g = azar.random((celdas + 1, celdas + 1))
    x = np.linspace(0, celdas, tam, endpoint=False)
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    fx, fy = f[None, :], f[:, None]
    arriba = g[np.ix_(i, i)] * (1 - fx) + g[np.ix_(i, i + 1)] * fx
    abajo = g[np.ix_(i + 1, i)] * (1 - fx) + g[np.ix_(i + 1, i + 1)] * fx
    return arriba * (1 - fy) + abajo * fy


def fbm(tam, azar, octavas=5, base=4):
    total, amplitud, norma = np.zeros((tam, tam)), 1.0, 0.0
    for o in range(octavas):
        total += amplitud * ruido_suave(tam, base * 2 ** o, azar)
        norma += amplitud
        amplitud *= 0.5
    return total / norma


def guardar_png(nombre, rgb):
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    superficie = pygame.surfarray.make_surface(np.transpose(rgb, (1, 0, 2)))
    ruta = PYTHON / 'texturas' / nombre
    pygame.image.save(superficie, str(ruta))
    print(f'{nombre}: {rgb.shape[1]}x{rgb.shape[0]}')


def textura_oro(azar, tam=128):
    ruido = fbm(tam, azar, 4)
    brillo = 0.80 + 0.40 * ruido + 0.05 * azar.random((tam, tam))
    degradado = 0.92 + 0.16 * np.linspace(1, 0, tam)[:, None]
    guardar_png('llave.png', (brillo * degradado)[..., None] * np.array([226, 170, 44]))


def textura_piedra(azar, tam=256):
    ruido = fbm(tam, azar, 6)
    grano = azar.random((tam, tam))
    brillo = 0.70 + 0.50 * (ruido - 0.5) + 0.07 * (grano - 0.5)
    grietas = np.clip(1 - 18 * np.abs(fbm(tam, azar, 3, 3) - 0.5), 0, 1) ** 3
    brillo = brillo * (1 - 0.35 * grietas)
    guardar_png('estatua.png', brillo[..., None] * np.array([158, 156, 160]))


def textura_acero(azar, tam=256):
    cepillado = np.repeat(azar.random((tam, 1)), tam, axis=1)
    cepillado = (cepillado + np.roll(cepillado, 1, axis=0) + np.roll(cepillado, -1, axis=0)) / 3
    ruido = fbm(tam, azar, 4)
    brillo = 0.72 + 0.30 * (ruido - 0.5) + 0.14 * (cepillado - 0.5)
    rgb = brillo[..., None] * np.array([168, 174, 186])
    rgb[-16:] = (22, 22, 27)             # Banda inferior de la imagen (v ~ 0): rendija del visor.
    guardar_png('armadura.png', rgb)


def textura_madera(azar, tam=256):
    rgb = np.zeros((tam, tam, 3))
    marco, tablas = 28, 5
    y, x = np.mgrid[0:tam, 0:tam]
    veta = fbm(tam, azar, 3, 2)
    grano = np.repeat(ruido_suave(tam, 48, azar)[:1], tam, axis=0)   # Vetas verticales.
    tono = 0.78 + 0.30 * (0.6 * grano + 0.4 * veta)
    rgb[:] = tono[..., None] * np.array([150, 104, 58])
    ancho = (tam - 2 * marco) / tablas
    for k in range(1, tablas):                                       # Juntas entre tablas.
        rgb[:, int(marco + k * ancho) - 1:int(marco + k * ancho) + 1] *= 0.45
    dentro = (x >= marco) & (x < tam - marco) & (y >= marco) & (y < tam - marco)
    rgb[~dentro] *= 0.68                                             # Marco más oscuro.
    for a in (marco, tam - marco):                                   # Juntas del marco.
        rgb[a - 1:a + 1, :] *= 0.4
        rgb[:, a - 1:a + 1] *= 0.4
    diagonal = np.abs((x - marco) - (y - marco)) < 9                 # Tabla en diagonal.
    rgb[diagonal & dentro] *= 0.82
    rgb[(np.abs((x - marco) - (y - marco)) < 1) & dentro] *= 0.5
    guardar_png('caja.png', rgb)


def textura_saco(azar, tam=128):
    y, x = np.mgrid[0:tam, 0:tam]
    trama = 0.86 + 0.14 * np.sin(x * 2 * math.pi / 4) * np.sin(y * 2 * math.pi / 4)
    rgb = (trama * (0.92 + 0.16 * azar.random((tam, tam))))[..., None] * np.array([178, 148, 98])
    rgb[-8:] = np.array([70, 48, 28]) * (0.9 + 0.2 * azar.random((8, tam, 1)))      # Cuerda (v ~ 0).
    guardar_png('saco.png', rgb)


def textura_cofre(azar, tam=256):
    cepillado = np.repeat(azar.random((tam, 1)), tam, axis=1)
    cepillado = (cepillado + np.roll(cepillado, 1, axis=0)) / 2
    tono = 0.80 + 0.30 * (cepillado - 0.5) + 0.25 * (fbm(tam, azar, 3, 3) - 0.5)
    rgb = tono[..., None] * np.array([142, 98, 54])
    for k in range(1, 4):                                                          # Juntas entre tablas.
        rgb[k * 50 - 1:k * 50 + 1] *= 0.45
    hierro = 0.85 + 0.3 * azar.random((tam, tam))
    rgb[200:] = hierro[200:, :, None] * np.array([52, 54, 60])                      # Franja de hierro (v < 0.22).
    guardar_png('cofre.png', rgb)


def textura_jarron(azar, tam=128):
    y, x = np.mgrid[0:tam, 0:tam]
    u, v = x / tam, 1 - y / tam
    rgb = (0.90 + 0.18 * azar.random((tam, tam)) + 0.10 * (v - 0.5))[..., None] * np.array([186, 96, 56])
    oscuro = np.zeros((tam, tam), bool)
    for a, b in ((0.27, 0.31), (0.60, 0.64)):
        oscuro |= (v >= a) & (v <= b)
    zig = np.abs(((u * 8) % 1) * 2 - 1)                                            # Dientes de sierra.
    oscuro |= (v >= 0.34) & (v <= 0.48) & ((v - 0.34) / 0.14 < zig)
    rgb[oscuro] = np.array([66, 36, 24]) * (0.9 + 0.2 * azar.random((int(oscuro.sum()), 1)))
    guardar_png('jarron.png', rgb)


def textura_bandera(nombre, color, azar, ancho=128, alto=256):
    y, x = np.mgrid[0:alto, 0:ancho]
    u, v = x / ancho, 1 - y / alto
    trama = 0.88 + 0.12 * np.sin(x * 2 * math.pi / 3) * np.sin(y * 2 * math.pi / 3)
    rgb = (trama * (0.92 + 0.16 * azar.random((alto, ancho))))[..., None] * np.array(color)
    oro = np.array([204, 162, 50])
    marco = (u < 0.07) | (u > 0.93) | (v > 0.96)
    distancia = np.hypot(x - ancho / 2, alto * 0.38 - y)                              # Emblema: anillo y rombo.
    anillo = (distancia > ancho * 0.27) & (distancia < ancho * 0.33)
    rombo = np.abs(x - ancho / 2) + np.abs(alto * 0.38 - y) < ancho * 0.16
    franja = (v > 0.18) & (v < 0.21)
    rgb[marco | anillo | rombo | franja] = oro
    guardar_png(nombre, rgb)


def textura_vegetacion(azar, tam=128):
    ruido = fbm(tam, azar, 4)
    rgb = (0.75 + 0.5 * ruido)[..., None] * np.array([58, 112, 46])                   # Hojas (izquierda).
    veta = np.repeat(azar.random((1, tam)), tam, axis=0)                              # Corteza (derecha).
    rgb[:, tam // 2:] = ((0.8 + 0.3 * veta + 0.2 * (ruido - 0.5))[..., None] * np.array([98, 68, 44]))[:, tam // 2:]
    guardar_png('vegetacion.png', rgb)


def textura_vela(azar, tam=64):
    rgb = np.zeros((tam, tam, 3))
    rgb[:tam // 2] = (0.95 + 0.1 * azar.random((tam // 2, tam)))[..., None] * np.array([232, 222, 194])   # Cera.
    rgb[tam // 2:] = (0.85 + 0.3 * azar.random((tam // 2, tam)))[..., None] * np.array([150, 112, 50])    # Latón.
    guardar_png('vela.png', rgb)


def textura_hierro(azar, tam=64):
    guardar_png('hierro.png', (0.8 + 0.4 * azar.random((tam, tam)))[..., None] * np.array([58, 60, 68]))


def main():
    pygame.init()
    azar = np.random.default_rng(7)
    modelos = PYTHON / 'modelos'
    modelo_llave().guardar(modelos / 'llave.obj', 'Llave generada con primitivas (herramientas/generar_recursos.py).')
    modelo_armadura().guardar(modelos / 'armadura.obj', 'Armadura de museo generada con primitivas.')
    modelo_estatua().guardar(modelos / 'estatua.obj', 'Estatua de piedra generada con primitivas.')
    textura_oro(azar)
    textura_piedra(azar)
    textura_acero(azar)
    textura_madera(azar)
    for nombre, modelo in (('saco', modelo_saco), ('cofre', modelo_cofre), ('jarron', modelo_jarron),
                           ('vela', modelo_vela), ('bandera', modelo_bandera),
                           ('grilletes', modelo_grilletes), ('enredadera', modelo_enredadera),
                           ('raices', modelo_raices)):
        modelo().guardar(modelos / (nombre + '.obj'), f'{nombre.capitalize()} generado con primitivas.')
    textura_saco(azar)
    textura_cofre(azar)
    textura_jarron(azar)
    textura_bandera('bandera_roja.png', (140, 24, 32), azar)
    textura_bandera('bandera_azul.png', (28, 52, 120), azar)
    textura_vegetacion(azar)
    textura_vela(azar)
    textura_hierro(azar)


if __name__ == '__main__':
    main()
