"""Parámetros del juego y rutas de los recursos."""
from pathlib import Path

BASE = Path(__file__).resolve().parent
if not (BASE / 'modelos').is_dir():
    BASE = BASE.parents[1] / 'Laberinto3D_V11.1' / 'Python'
TITULO = 'Laberinto 3D V12'
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
FPS = 60
FOV = 60
NEAR_PLANE, FAR_PLANE = 0.1, 100.0
SENSIBILIDAD_RATON_X, SENSIBILIDAD_RATON_Y = 0.16, 0.12
VELOCIDAD_ROTACION = 110.0

# Cada celda mide una unidad. El remate está incluido en la altura total del muro.
ANCHO_PASILLO = 2
ALTURA_PARED = 3.5   # También es la altura del techo. Más alta que el jugador para que no se vea el borde de los muros.
ALTURA_PUERTA = 2.5  # Altura aproximada de una hoja; se apilan hojas hasta alcanzar la altura del muro.
ALTURA_REMATE = 0.08
FRACCION_MUSGO = 0.35
# Subdivisión para la luz focal: intervalos de 0,5 unidades aproximadamente.
DIVISION_CARA = 2
DIVISION_ALTURA_PARED = round(ALTURA_PARED / 0.5)

LLAVE_ESCALA = 0.65
ESFERA_Y_BASE = 0.55
ESFERA_AMPLITUD = 0.10
ESFERA_FRECUENCIA = 0.55
ESFERA_VEL_ROTACION = 110.0
ESFERA_RADIO_RECOGIDA = 0.50

# La decoración solo se dibuja a menos de esta distancia del jugador (los muros y el techo tapan el resto).
RADIO_DECORACION = 12.0

# Antorchas: el pipeline fijo solo dispone de 8 luces; cada fotograma se encienden las más cercanas.
ANTORCHA_LUCES = 5                    # GL_LIGHT3 a GL_LIGHT7.
ANTORCHA_COLOR = (1.0, 0.55, 0.20)
ANTORCHA_INTENSIDAD = 0.9             # Tenue: una llama no ilumina como una lámpara.
ANTORCHA_ATENUACION = (0.5, 0.5)      # Lineal y cuadrática.

PUERTA_VELOCIDAD = 90 / 3.5  # Grados por segundo: 3,5 s para abrir las hojas.
VELOCIDAD_JUGADOR = 2.8
RADIO_JUGADOR = 0.18

ALTURA_OJOS = 0.85
TERCERA_DIST_MAX = 2.4
TERCERA_MARGEN = 0.16
TERCERA_PASO = 0.04
TERCERA_DIST_PERSONAJE = 0.65

TERROR_ACTIVO_AL_INICIO = True
FONDO_CLASICO = (0.08, 0.09, 0.12, 1.0)
FONDO_TERROR = (0.010, 0.014, 0.026, 1.0)
AMBIENTE_TERROR = 0.13
LINTERNA_ANGULO = 39
LINTERNA_EXPONENTE = 8
TONOS = (
    ('blanco', (1.0, 1.0, 1.0)),
    ('cálido', (1.0, 0.72, 0.43)),
    ('frío', (0.55, 0.77, 1.0)),
    ('verde', (0.55, 1.0, 0.65)),
    ('violeta', (0.85, 0.58, 1.0)),
)
