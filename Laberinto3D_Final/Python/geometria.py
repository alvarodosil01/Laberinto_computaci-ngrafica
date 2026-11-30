"""Generación de geometría en CPU (NumPy), sin ninguna llamada a OpenGL.

Todo lo que sale de aquí es un par (vertices, indices):
  * vertices: array float32 de forma (N, 8) con [x, y, z, nx, ny, nz, u, v] por fila
              (posición, normal y coordenadas de textura intercaladas, como en el VBO de referencia);
  * indices:  array entero (uint16 o uint32 según el número de vértices) con triángulos.

Los vértices se comparten (EBO) únicamente cuando coinciden *todos* sus atributos: posición,
normal y UV. Dos esquinas en la misma posición pero con normal o UV distintos siguen siendo
vértices distintos, así que la iluminación y la textura no se ven afectadas.
"""
import numpy as np

from configuracion import ANCHO_PASILLO, ALTURA_PARED, ALTURA_REMATE, DIVISION_CARA, DIVISION_ALTURA_PARED

# Direcciones de las caras laterales: (nx, nz) de la normal exterior. Vecino de (f, c) = (f+nz, c+nx).
NORMALES_LATERALES = ((0, -1), (0, 1), (-1, 0), (1, 0))


# --------------------------------------------------------------------------------------
# Utilidades de buffers
# --------------------------------------------------------------------------------------
def tipo_indice(n_vertices):
    """Tipo entero más pequeño compatible con OpenGL que puede direccionar `n_vertices`."""
    return np.uint16 if n_vertices <= 65535 else np.uint32


def compartir_vertices(vertices_sueltos, indices_sueltos):
    """Elimina vértices repetidos (iguales en posición + normal + UV) y reindexa.

    vertices_sueltos: (K, 8) con una fila por esquina de triángulo (o referenciada por indices_sueltos).
    indices_sueltos:  (M,) índices sobre `vertices_sueltos`.
    Devuelve (vertices float32 (N, 8), indices uint16/uint32 (M,)) con N <= K.
    """
    v = np.asarray(vertices_sueltos, dtype=np.float64)
    v = np.round(v, 6) + 0.0                      # +0.0 convierte -0.0 en 0.0
    unicos, inverso = np.unique(v, axis=0, return_inverse=True)
    inverso = np.asarray(inverso).reshape(-1)
    indices = inverso[np.asarray(indices_sueltos, dtype=np.int64)]
    return (np.ascontiguousarray(unicos, dtype=np.float32),
            np.ascontiguousarray(indices, dtype=tipo_indice(len(unicos))))


class ConstructorMalla:
    """Acumula quads con mapeado planar en unidades de mundo y los convierte en (vértices, índices)."""

    def __init__(self):
        self._filas = []      # filas de 8 floats, 4 por quad
        self._indices = []    # triángulos sueltos

    def quad(self, p0, a, b, eu, ev, su=1.0, sv=1.0, ou=0.0, ov=0.0, divisiones=(1, 1)):
        """Añade una cara plana antihoraria con UV continuas en coordenadas de mundo.

        Una cuadrícula conserva la normal de la cara y añade puntos donde OpenGL
        calcula la intensidad de la linterna antes de interpolarla.
        """
        p0, a, b = (np.asarray(x, dtype=np.float64) for x in (p0, a, b))
        n = np.cross(a, b)
        n /= np.linalg.norm(n)
        na, nb = divisiones
        base = len(self._filas)
        paso_fila = na + 1
        for j in range(nb + 1):
            for i in range(na + 1):
                p = p0 + (i / na) * a + (j / nb) * b
                self._filas.append((*p, *n, float(p @ eu) * su + ou, float(p @ ev) * sv + ov))
        for j in range(nb):
            for i in range(na):
                k = base + j * paso_fila + i
                self._indices.extend((k, k + 1, k + paso_fila + 1, k, k + paso_fila + 1, k + paso_fila))

    def construir(self):
        if not self._filas:
            return np.zeros((0, 8), np.float32), np.zeros(0, np.uint16)
        return compartir_vertices(self._filas, self._indices)


# --------------------------------------------------------------------------------------
# Geometría estática del laberinto
# --------------------------------------------------------------------------------------
def caras_expuestas(mapa):
    """Lista de (f, c, nx, nz): caras laterales de pared que dan a una celda de suelo.

    Una cara entre dos paredes contiguas nunca se genera (queda oculta). Tampoco las caras que
    miran fuera del mapa: ninguna cámara puede situarse allí (la colisión lo impide) y la cenital
    es una vista desde arriba.
    """
    alto, ancho = len(mapa), len(mapa[0])
    caras = []
    for f in range(alto):
        for c in range(ancho):
            if not mapa[f][c]:
                continue
            for nx, nz in NORMALES_LATERALES:
                vf, vc = f + nz, c + nx
                if 0 <= vf < alto and 0 <= vc < ancho and not mapa[vf][vc]:
                    caras.append((f, c, nx, nz))
    return caras


def _cara_vertical(constructor, q, n, y0, alto, divisiones, escala):
    """Cara vertical de una unidad de ancho, con UV en unidades de mundo."""
    nx, nz = n
    tangente = np.array([nz, 0.0, -nx])  # El producto cruzado con Y da la normal exterior.
    p0 = np.array([q[0], y0, q[2]]) - 0.5 * tangente
    constructor.quad(p0, tangente, (0, alto, 0), tangente, (0, 1, 0),
                     su=escala, sv=escala, ou=0.5 * escala, divisiones=divisiones)


def construir_geometria_estatica(mapa, salida, entrada, musgo):
    """Genera cada grupo de textura como un par (vértices, índices)."""
    h, cuerpo = ALTURA_PARED, ALTURA_PARED - ALTURA_REMATE
    grupos = {nombre: ConstructorMalla() for nombre in
              ('losas', 'pared', 'piedra_oscura', 'piedra_desgastada', 'musgo', 'coronacion', 'entrada', 'umbral', 'techo')}
    for f, c, nx, nz in caras_expuestas(mapa):
        q = (c + 0.5 * nx, 0, f + 0.5 * nz)
        # Las cuatro variantes comparten las juntas y la misma escala. Predomina la piedra base.
        variante = (f * 17 + c * 7 + f * c) % 13
        nombre = 'pared'
        if (f, c) in musgo:
            nombre = 'musgo'
        elif variante == 0:
            nombre = 'piedra_oscura'
        elif variante == 1:
            nombre = 'piedra_desgastada'
        destino = grupos[nombre]
        _cara_vertical(destino, q, (nx, nz), 0.0, cuerpo, (DIVISION_CARA, DIVISION_ALTURA_PARED), 1 / 3)
        _cara_vertical(grupos['coronacion'], q, (nx, nz), cuerpo, ALTURA_REMATE, (DIVISION_CARA, 1), 0.5)

    fila_salida, columna_salida = salida
    for f, fila in enumerate(mapa):
        for c, pared in enumerate(fila):
            nombre = 'coronacion' if pared else 'losas'
            if f == fila_salida and columna_salida <= c < columna_salida + ANCHO_PASILLO:
                nombre = 'umbral'
            divisiones = (1, 1) if pared else (DIVISION_CARA, DIVISION_CARA)
            grupos[nombre].quad((c - 0.5, h if pared else 0, f - 0.5), (0, 0, 1), (1, 0, 0),
                               eu=(1, 0, 0), ev=(0, 0, 1), su=0.5, sv=0.5, divisiones=divisiones)
            if not pared:   # Techo sobre cada celda de suelo, mirando hacia abajo y con el mismo mapeado que los muros.
                grupos['techo'].quad((c - 0.5, h, f - 0.5), (1, 0, 0), (0, 0, 1),
                                     eu=(1, 0, 0), ev=(0, 0, 1), su=1 / 3, sv=1 / 3, divisiones=divisiones)

    # Prolongación visual de las losas bajo las hojas cuando se abren al exterior.
    for c in range(columna_salida, columna_salida + ANCHO_PASILLO):
        grupos['umbral'].quad((c - 0.5, 0, fila_salida + 0.5), (0, 0, 0.65), (1, 0, 0),
                              eu=(1, 0, 0), ev=(0, 0, 1), su=0.5, sv=0.5)

    # Marca de entrada, ligeramente elevada sobre las losas.
    f, c = entrada
    lado = 0.72
    x0, z0 = c - lado / 2, f - lado / 2
    grupos['entrada'].quad((x0, 0.004, z0), (0, 0, lado), (lado, 0, 0),
                           eu=(1, 0, 0), ev=(0, 0, 1),
                           su=1 / lado, sv=1 / lado, ou=-x0 / lado, ov=-z0 / lado)
    return {nombre: malla.construir() for nombre, malla in grupos.items()}
