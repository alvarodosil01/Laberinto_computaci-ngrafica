"""Posición de la cámara tras el jugador y recorte con la colisión del mapa."""
import math

from configuracion import ALTURA_OJOS, ALTURA_PARED, TERCERA_DIST_MAX, TERCERA_MARGEN, TERCERA_PASO
from laberinto import transitable


def direccion_mirada(yaw, pitch):
    """Vector unitario. Con yaw 0 se mira al norte, hacia Z negativa."""
    yaw, pitch = math.radians(yaw), math.radians(pitch)
    return math.sin(yaw) * math.cos(pitch), math.sin(pitch), -math.cos(yaw) * math.cos(pitch)


def vista_tercera(mapa, x, z, yaw, pitch, bloqueadas, barriles=()):
    """Avanza hacia atrás hasta el primer punto que toca una pared o la puerta."""
    dx, _, dz = direccion_mirada(yaw, 0)
    distancia = 0.0
    while distancia < TERCERA_DIST_MAX:
        siguiente = min(distancia + TERCERA_PASO, TERCERA_DIST_MAX)
        cx, cz = x - dx * siguiente, z - dz * siguiente
        if not transitable(mapa, cx, cz, TERCERA_MARGEN, bloqueadas):
            break
        if any(math.hypot(cx-bx, cz-bz) < TERCERA_MARGEN + .23 for bx, bz in barriles):
            break
        distancia = siguiente

    elevacion = 0.65 * min(1.0, distancia / 0.7)
    altura = ALTURA_OJOS + elevacion + distancia * (0.12 + math.sin(math.radians(pitch)))
    altura = min(altura, ALTURA_PARED - TERCERA_MARGEN)
    ojo = (x - dx * distancia, altura, z - dz * distancia)
    # El objetivo queda por delante del personaje para despejar el centro de la vista.
    avance = 0.85
    objetivo = (x + dx * avance, ALTURA_OJOS, z + dz * avance)
    return ojo, objetivo, distancia
