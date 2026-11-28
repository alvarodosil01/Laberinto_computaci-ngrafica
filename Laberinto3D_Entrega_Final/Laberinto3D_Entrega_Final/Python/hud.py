"""Texto de Pygame y quads OpenGL en coordenadas de pantalla."""
import math

import numpy as np
import pygame
from OpenGL.GL import *

from exploracion import colores_minimapa
from texturas import textura_desde_superficie

PANEL = (0.034, 0.047, 0.074, 0.91)
BLANCO = (241, 245, 253)
ORO = (255, 217, 128)
CONTROLES = (
    'WASD · Mover   /   Ratón o flechas · Mirar',
    '1 / 2 / 3 · Primera / cenital / tercera',
    'F1 / F2 / F3 · Dificultad   /   N · Nueva partida',
    'R · Modo   /   E · Linterna   /   I · Luz clásica',
    'L · Tono   /   F11 · Pantalla completa   /   Esc · Salir',
    'P · Pausa   /   M · Menú   /   C · Personaje   /   V · Sonido',
)


def quad(x, y, ancho, alto):
    """Emite cuatro vértices entre glBegin y glEnd, con origen arriba a la izquierda."""
    glVertex2f(x, y)
    glVertex2f(x + ancho, y)
    glVertex2f(x + ancho, y + alto)
    glVertex2f(x, y + alto)


def rectangulo(x, y, ancho, alto, color):
    glColor4f(*color)
    glBegin(GL_QUADS)
    quad(x, y, ancho, alto)
    glEnd()


def formato_tiempo(segundos):
    minutos, segundos = divmod(int(segundos), 60)
    return f'{minutos:02d}:{segundos:02d}'


class Interfaz:
    def __init__(self):
        self.fuentes = {}
        self.textos = {}

    def liberar(self):
        if self.textos:
            glDeleteTextures([datos[1] for datos in self.textos.values()])
            self.textos.clear()

    def _texto(self, clave, texto, x, y, tam, color=BLANCO, centro=False, limite=None):
        firma = (texto, tam, color)
        anterior = self.textos.get(clave)
        if anterior is None or anterior[0] != firma:
            if tam not in self.fuentes:
                self.fuentes[tam] = pygame.font.Font(None, tam)
            superficie = self.fuentes[tam].render(texto, True, color)
            textura = textura_desde_superficie(superficie, alfa=True, textura=anterior[1] if anterior else None)
            self.textos[clave] = (firma, textura, *superficie.get_size())

        _, textura, ancho, alto = self.textos[clave]
        escala = min(1, limite / ancho) if limite is not None else 1
        ancho, alto = ancho * escala, alto * escala
        if centro:
            x -= ancho / 2
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, textura)
        glColor4f(1, 1, 1, 1)
        glBegin(GL_QUADS)
        for u, v, px, py in ((0, 1, x, y), (1, 1, x + ancho, y),
                             (1, 0, x + ancho, y + alto), (0, 0, x, y + alto)):
            glTexCoord2f(u, v)
            glVertex2f(px, py)
        glEnd()
        glDisable(GL_TEXTURE_2D)

    def dibujar(self, partida, ancho, alto, yaw, modo, tono, mostrar_mapa, mostrar_ayuda,
                menu=None, pausa=False, records=None, nuevo_record=False, aspecto=0, sonido=True):
        # Guarda atributos y ambas matrices para devolver el control a la escena 3D.
        glPushAttrib(GL_ENABLE_BIT | GL_COLOR_BUFFER_BIT | GL_CURRENT_BIT | GL_TEXTURE_BIT |
                     GL_TRANSFORM_BIT | GL_DEPTH_BUFFER_BIT | GL_POLYGON_BIT)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, ancho, alto, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        try:
            glDisable(GL_LIGHTING)
            glDisable(GL_DEPTH_TEST)
            glDisable(GL_CULL_FACE)
            glDisable(GL_FOG)
            glDisable(GL_TEXTURE_2D)
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            if menu is not None:
                self._menu(ancho, alto, menu, records or {}, aspecto, sonido)
            else:
                self._paneles(partida, ancho, alto, modo, tono, mostrar_ayuda)
                if mostrar_mapa:
                    self._minimapa(partida, ancho, alto, yaw)
                if partida.terminada:
                    self._victoria(partida, ancho, alto, (records or {}).get(partida.dificultad.clave), nuevo_record)
                elif pausa:
                    self._pausa(ancho, alto)
        finally:
            glMatrixMode(GL_MODELVIEW)
            glPopMatrix()
            glMatrixMode(GL_PROJECTION)
            glPopMatrix()
            glPopAttrib()

    def _paneles(self, partida, ancho, alto, modo, tono, mostrar_ayuda):
        margen = max(4, min(16, ancho // 35, alto // 25))
        tam = max(12, min(25, ancho // 25, alto // 22))
        paso = tam + 2
        ancho_datos = min(ancho - 2 * margen, max(165, 12 * tam))
        limite = max(1, ancho_datos - 2 * margen)
        rectangulo(margen, margen, ancho_datos, 3 * paso + margen, PANEL)
        self._texto('esferas', f'Esferas {partida.esferas_recogidas}/{partida.esferas_totales}',
                    1.5 * margen, 1.5 * margen, tam, ORO, limite=limite * 0.57)
        self._texto('tiempo', formato_tiempo(partida.tiempo()), margen + ancho_datos * 0.69,
                    1.5 * margen, tam, centro=True, limite=limite * 0.37)
        self._texto('dificultad', f'{partida.dificultad.nombre}   ·   Puerta {partida.puerta.estado}',
                    1.5 * margen, 1.5 * margen + paso, tam, limite=limite)
        self._texto('modo', f'{modo}   ·   Tono {tono}', 1.5 * margen, 1.5 * margen + paso * 2,
                    tam, limite=limite)

        lineas = (*CONTROLES, 'Mantén TAB · Minimapa   /   H · Ocultar ayuda') if mostrar_ayuda else (
            'H · Ayuda   /   Mantén TAB · Minimapa',)
        ancho_ayuda = min(ancho - 2 * margen, max(260, (24 if mostrar_ayuda else 16) * tam))
        paso_ayuda = max(8, min(tam, (alto - 4 * paso - 3 * margen) // len(lineas)))
        altura_ayuda = len(lineas) * paso_ayuda + margen
        y = alto - margen - altura_ayuda
        rectangulo(margen, y, ancho_ayuda, altura_ayuda, PANEL)
        for i, linea in enumerate(lineas):
            self._texto(f'ayuda{i}', linea, 1.5 * margen, y + 0.5 * margen + i * paso_ayuda, paso_ayuda,
                        limite=max(1, ancho_ayuda - 2 * margen))

    def _minimapa(self, partida, ancho, alto, yaw):
        imagen = colores_minimapa(partida)
        filas, columnas = imagen.shape[:2]
        tam = min(ancho * 0.46, alto * 0.58, 420)
        celda = tam / max(filas, columnas)
        x0, y0 = ancho - columnas * celda - 16, alto * 0.13
        rectangulo(x0 - 3, y0 - 3, columnas * celda + 6, filas * celda + 6, PANEL)
        mapa_ancho, mapa_alto = columnas * celda, filas * celda
        rectangulo(x0, y0, mapa_ancho, mapa_alto, (14 / 255, 15 / 255, 22 / 255, 1))
        # El fondo ya representa lo desconocido. Solo se emiten quads para celdas reveladas.
        glBegin(GL_QUADS)
        for f, c in zip(*np.nonzero(partida.exploracion.descubierto)):
            glColor4ub(*map(int, imagen[f, c]))
            quad(x0 + c * celda, y0 + f * celda, celda, celda)
        glEnd()

        x = x0 + (partida.x + 0.5) * celda
        y = y0 + (partida.z + 0.5) * celda
        angulo = math.radians(yaw)
        dx, dy = math.sin(angulo), -math.cos(angulo)
        radio = max(4, min(9, celda * 0.62))
        glColor3f(0.28, 0.92, 1)
        glBegin(GL_TRIANGLES)
        glVertex2f(x + dx * radio, y + dy * radio)
        glVertex2f(x - dx * radio * 0.6 + dy * radio * 0.7, y - dy * radio * 0.6 - dx * radio * 0.7)
        glVertex2f(x - dx * radio * 0.6 - dy * radio * 0.7, y - dy * radio * 0.6 + dx * radio * 0.7)
        glEnd()

    def _menu(self, ancho, alto, dificultad, records, aspecto, sonido):
        tam = max(12, min(32, alto//17, ancho//18))
        x, y = ancho/2, alto*.13
        rectangulo(ancho*.12, alto*.07, ancho*.76, alto*.86, PANEL)
        self._texto('titulo', 'LABERINTO 3D', x,y, int(tam*1.7), ORO, True, ancho*.68)
        lineas = (
            'Recoge todas las esferas y encuentra la salida.',
            'F1 / F2 / F3 · Fácil / Normal / Difícil',
            'Dificultad: ' + dificultad.nombre,
            'Récord de sesión: ' + (formato_tiempo(records[dificultad.clave]) if dificultad.clave in records else '--:--'),
            'C · Personaje: ' + ('Azul','Rojo','Verde')[aspecto],
            'V · Sonido: ' + ('Sí' if sonido else 'No'),
            'WASD · Mover  /  Ratón · Mirar  /  TAB · Mapa',
            'ENTER · Jugar    |    ESC · Salir',
        )
        paso = alto*.073
        for i,linea in enumerate(lineas):
            self._texto(f'menu{i}',linea,x,y+alto*.13+i*paso,tam,
                        ORO if i in (2,7) else BLANCO,True,ancho*.68)

    def _pausa(self, ancho, alto):
        tam = max(14, min(42, ancho//18, alto//10))
        rectangulo(0,0,ancho,alto,(.015,.02,.035,.72))
        self._texto('pausa','PARTIDA EN PAUSA',ancho/2,alto*.39,tam,ORO,True,ancho*.85)
        self._texto('reanudar','P · Continuar    /    M · Menú',ancho/2,alto*.53,
                    max(12,tam//2),centro=True,limite=ancho*.85)

    def _victoria(self, partida, ancho, alto, record, nuevo_record):
        tam = max(14, min(40, ancho//16, alto//10))
        x,y = ancho/2, alto*.28
        rectangulo(0, 0, ancho, alto, (.015,.02,.035,.72))
        rectangulo(ancho*.12, alto*.22, ancho*.76, alto*.56, PANEL)
        lineas = (
            '¡Laberinto completado!',
            f'{partida.dificultad.nombre} · {partida.esferas_totales} esferas recogidas',
            'Tiempo: ' + formato_tiempo(partida.tiempo()),
            ('¡Nuevo récord! ' if nuevo_record else 'Récord de sesión: ') + (formato_tiempo(record) if record is not None else '--:--'),
            'N · Nueva partida    /    M · Menú',
        )
        for i,linea in enumerate(lineas):
            self._texto('victoria' if i==0 else f'victoria{i}',linea,x,y+i*alto*.09,
                        tam if i==0 else max(12,int(tam*.65)),ORO if i in (0,3) else BLANCO,True,ancho*.68)
