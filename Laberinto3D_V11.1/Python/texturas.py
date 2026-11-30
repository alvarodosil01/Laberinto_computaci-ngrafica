"""Carga de PNG y superficies de texto en un contexto OpenGL activo."""
import pygame
from OpenGL.GL import *

from configuracion import BASE

# nombre de grupo/modelo: (PNG, repetición, mipmaps)
ARCHIVOS = {
    'barril': ('barril.png', False, True),
    'puerta_izq': ('puerta_cerrada_izq.png', False, True),
    'puerta_der': ('puerta_cerrada_der.png', False, True),
    'pared': ('pared.png', True, True),
    'piedra_oscura': ('piedra_oscura.png', True, True),
    'piedra_desgastada': ('piedra_desgastada.png', True, True),
    'losas': ('losas.png', True, True),
    'coronacion': ('coronacion.png', True, True),
    'musgo': ('musgo.png', True, True),
    'entrada': ('verde.png', False, False),
    'llave': ('llave.png', False, True),
    'estatua': ('estatua.png', True, True),
    'armadura': ('armadura.png', True, True),
    'caja': ('caja.png', False, True),
    'saco': ('saco.png', False, True),
    'cofre': ('cofre.png', False, True),
    'jarron': ('jarron.png', False, True),
    'vela': ('vela.png', False, True),
    'bandera_roja': ('bandera_roja.png', False, True),
    'bandera_azul': ('bandera_azul.png', False, True),
    'hierro': ('hierro.png', False, True),
    'vegetacion': ('vegetacion.png', False, True),
    'antorcha': ('antorcha.png', False, False),
    'llama': ('llama.png', False, True),
}


def textura_desde_superficie(superficie, repetir=False, mipmaps=False, alfa=False, textura=None, repetir_t=None):
    """Sube la imagen con el origen vertical de OpenGL. Puede reutilizar un ID del HUD."""
    formato = GL_RGBA if alfa else GL_RGB
    datos = pygame.image.tobytes(superficie, 'RGBA' if alfa else 'RGB', True)
    textura = int(glGenTextures(1)) if textura is None else textura
    envoltura = GL_REPEAT if repetir else GL_CLAMP_TO_EDGE
    glBindTexture(GL_TEXTURE_2D, textura)
    # Las filas de una imagen RGB no siempre ocupan un múltiplo de cuatro bytes.
    alineacion = int(glGetIntegerv(GL_UNPACK_ALIGNMENT))
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    try:
        if mipmaps:
            # En OpenGL 2.1 se generan los niveles al definir la imagen base.
            glTexParameteri(GL_TEXTURE_2D, GL_GENERATE_MIPMAP, GL_TRUE)
        glTexImage2D(GL_TEXTURE_2D, 0, formato, *superficie.get_size(), 0, formato, GL_UNSIGNED_BYTE, datos)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, envoltura)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T,
                        envoltura if repetir_t is None else (GL_REPEAT if repetir_t else GL_CLAMP_TO_EDGE))
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR if mipmaps else GL_LINEAR)
    finally:
        glPixelStorei(GL_UNPACK_ALIGNMENT, alineacion)
        glBindTexture(GL_TEXTURE_2D, 0)
    return textura


def cargar_textura(ruta, repetir=False, mipmaps=False, repetir_t=None):
    superficie = pygame.image.load(str(ruta))
    return textura_desde_superficie(superficie, repetir, mipmaps, repetir_t=repetir_t)


def cargar_texturas():
    return {
        nombre: cargar_textura(BASE / 'texturas' / archivo, repetir, mipmaps,
                               repetir_t=True if nombre == 'barril' else None)
        for nombre, (archivo, repetir, mipmaps) in ARCHIVOS.items()
    }
