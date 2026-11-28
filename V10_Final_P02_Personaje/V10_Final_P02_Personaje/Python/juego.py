"""Ventana, controles y dibujo de una partida de Laberinto 3D."""
import math
import time

import numpy as np
import pygame
from pygame._sdl2 import Window
from pygame._sdl2.sdl2 import error as ErrorSDL
from OpenGL.GL import *
from OpenGL.GLU import gluLookAt, gluPerspective

from camara_tercera import direccion_mirada, vista_tercera
from configuracion import (
    ALTURA_OJOS, ALTURA_PARED, ANCHO_PASILLO, BASE, ESFERA_ESCALA, FAR_PLANE, FONDO_CLASICO,
    FONDO_TERROR, FOV, FPS, NEAR_PLANE, SCREEN_HEIGHT, SCREEN_WIDTH, SENSIBILIDAD_RATON_X,
    SENSIBILIDAD_RATON_Y, TERCERA_DIST_PERSONAJE, TERROR_ACTIVO_AL_INICIO, TITULO, TONOS,
    VELOCIDAD_ROTACION,
)
from decoracion import Decoracion
from dificultad import DIFICULTAD_INICIAL, DIFICULTADES, por_clave
from escena import EscenaEstatica
from hud import Interfaz
from luces import aplicar_luces
from modelo import Modelo
from objetos import Puerta
from partida import Partida
from texturas import cargar_texturas

BANDERAS = pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE


class Juego:
    def __init__(self, dificultad=DIFICULTAD_INICIAL, semilla=None,
                 tam_ventana=(SCREEN_WIDTH, SCREEN_HEIGHT), reloj=time.perf_counter):
        self.reloj = reloj
        self.dificultad = por_clave(dificultad) if isinstance(dificultad, str) else dificultad
        self.camara = 1
        self.yaw = self.pitch = self.yaw_personaje = 0.0
        self.terror, self.linterna = TERROR_ACTIVO_AL_INICIO, True
        self.luz_local, self.tono = False, 0
        self.mostrar_mapa, self.mostrar_ayuda = False, False
        self.pantalla_completa = False
        self.menu, self.pausa = True, False
        self.dificultad_menu = self.dificultad
        self.primera_partida = True
        self.records = {}
        self.nuevo_record = False
        self.aspectos = ('personaje', 'personaje_rojo', 'personaje_verde')
        self.aspecto = 0
        self.fase_pasos = self.balanceo = 0.0
        self.sonidos = {}
        self.sonido_activo = True
        try:
            pygame.mixer.init()
            for nombre in ('esfera', 'puerta', 'salida'):
                self.sonidos[nombre] = pygame.mixer.Sound(str(BASE / 'sonidos' / (nombre + '.wav')))
                self.sonidos[nombre].set_volume(.45)
        except pygame.error:
            self.sonidos.clear()  # El juego también funciona sin dispositivo de audio.
        self._tam_ventana = tuple(tam_ventana)

        pygame.font.init()
        self._abrir_ventana(BANDERAS, self._tam_ventana)
        self._pos_ventana = self._ventana.position
        self.partida = Partida(self.dificultad, semilla, reloj=self.reloj)
        self._crear_recursos()
        self._reiniciar_vista()

    def _abrir_ventana(self, banderas, tamano):
        pygame.display.init()
        # Perfil clásico: iluminación fija, pilas de matrices y arrays de vértices.
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 2)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 1)
        pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
        pygame.display.set_mode(tamano, banderas)
        # SDL puede dejar GL_INVALID_ENUM al consultar el perfil en un contexto 2.1.
        glGetError()
        self._ventana = Window.from_display_module()
        pygame.display.set_caption(TITULO)

    def _crear_recursos(self):
        """Vincula todos los objetos de dibujo al contexto activo."""
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_NORMALIZE)
        glEnable(GL_CULL_FACE)
        glCullFace(GL_BACK)
        glFrontFace(GL_CCW)
        glShadeModel(GL_SMOOTH)
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, (0.85, 0.85, 0.85, 1))
        glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, (1, 1, 1, 1))
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.35, 0.35, 0.35, 1))
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 18)
        self.texturas = cargar_texturas()
        self.cubo = Modelo(BASE / 'modelos' / 'cubo.obj')
        self.esfera = Modelo(BASE / 'modelos' / 'esfera_lr.obj')
        self.hud = Interfaz()
        self.escena = EscenaEstatica(self.texturas)
        self.escena.construir(self.partida)
        self.decoracion = Decoracion(self.cubo, self.esfera, self.texturas)
        self.decoracion.construir(self.partida)
        self._ajustar_tamano()

    def liberar_recursos(self):
        """Borra los recursos mientras el contexto que los creó sigue activo."""
        self.escena.liberar()
        self.decoracion.liberar()
        self.cubo.liberar()
        self.esfera.liberar()
        self.hud.liberar()
        if self.texturas:
            glDeleteTextures(list(self.texturas.values()))
            self.texturas.clear()

    def _ajustar_tamano(self):
        self.ancho, self.alto = (max(1, int(v)) for v in self._ventana.size)
        glViewport(0, 0, self.ancho, self.alto)

    def _recrear_ventana(self, completa):
        """Alternativa para controladores que requieran renegociar el contexto al cambiar de modo."""
        self.liberar_recursos()
        pygame.display.quit()
        banderas = BANDERAS | (pygame.FULLSCREEN if completa else 0)
        self._abrir_ventana(banderas, (0, 0) if completa else self._tam_ventana)
        if not completa:
            self._ventana.position = self._pos_ventana
        self._crear_recursos()

    def _alternar_pantalla_completa(self):
        completa = not self.pantalla_completa
        try:
            if completa:
                self._tam_ventana = self._ventana.size
                self._pos_ventana = self._ventana.position
                self._ventana.set_fullscreen(desktop=True)
            else:
                self._ventana.set_windowed()
                self._ventana.size = self._tam_ventana
                self._ventana.position = self._pos_ventana
        except (pygame.error, ErrorSDL):
            self._recrear_ventana(completa)
        self.pantalla_completa = completa
        self._actualizar_contexto()
        self._capturar_raton()

    def _actualizar_contexto(self):
        # Si SDL sustituyó el contexto, los nombres de textura antiguos ya no son válidos.
        if not glIsTexture(self.texturas['pared']):
            self._crear_recursos()
        else:
            self._ajustar_tamano()

    def nueva_partida(self, dificultad=None, semilla=None):
        if dificultad is not None:
            self.dificultad = por_clave(dificultad) if isinstance(dificultad, str) else dificultad
        self.partida = Partida(self.dificultad, semilla, reloj=self.reloj)
        self.escena.construir(self.partida)
        self.decoracion.construir(self.partida)
        self.nuevo_record = False
        self.fase_pasos = self.balanceo = 0.0
        self.pausa = False
        self.mostrar_mapa = False
        self._reiniciar_vista()

    def _reiniciar_vista(self):
        self.yaw = self.yaw_personaje = self.partida.yaw_inicial
        self.pitch = 10.0 if self.camara == 3 else 0.0
        # El tiempo jugable comienza cuando el mapa y sus buffers están preparados.
        self.partida.t_inicio = self.reloj()
        self._capturar_raton()

    def _capturar_raton(self):
        capturar = self.camara in (1, 3) and not (self.menu or self.pausa or self.partida.terminada)
        pygame.event.set_grab(capturar)
        pygame.mouse.set_visible(not capturar)
        pygame.mouse.get_rel()

    def _limitar_pitch(self):
        minimo, maximo = (-70, 70) if self.camara == 1 else (-8, 30)
        self.pitch = min(maximo, max(minimo, self.pitch))

    def procesar_evento(self, evento):
        """Devuelve False cuando se cierra la ventana o se pulsa Escape."""
        if evento.type == pygame.QUIT:
            return False
        if evento.type in (pygame.WINDOWRESIZED, pygame.WINDOWSIZECHANGED):
            self._actualizar_contexto()
        elif (evento.type == pygame.MOUSEMOTION and self.camara in (1, 3)
              and not (self.menu or self.pausa or self.partida.terminada)):
            self.yaw += evento.rel[0] * SENSIBILIDAD_RATON_X
            self.pitch -= evento.rel[1] * SENSIBILIDAD_RATON_Y
            self._limitar_pitch()
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                return False
            self._tecla(evento.key)
        elif (evento.type == pygame.KEYUP and evento.key == pygame.K_TAB) or evento.type == pygame.WINDOWFOCUSLOST:
            self.mostrar_mapa = False
        return True

    def _tecla(self, tecla):
        if tecla == pygame.K_F11:
            self._alternar_pantalla_completa()
            return
        if tecla == pygame.K_c:
            self.aspecto = (self.aspecto + 1) % len(self.aspectos)
            return
        if tecla == pygame.K_m:
            self.menu = True
            self.primera_partida = False
            self.dificultad_menu = self.dificultad
            self.mostrar_mapa = False
            self._capturar_raton()
            return
        if tecla == pygame.K_v:
            self.sonido_activo = not self.sonido_activo
            return
        if self.menu:
            if tecla in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.menu = False
                if self.primera_partida and self.dificultad == self.dificultad_menu:
                    self._reiniciar_vista()
                else:
                    self.nueva_partida(self.dificultad_menu)
                self.primera_partida = False
            else:
                nombre = pygame.key.name(tecla).upper()
                for dificultad in DIFICULTADES:
                    if nombre in dificultad.teclas:
                        self.dificultad_menu = dificultad
            return
        if tecla == pygame.K_p and not self.partida.terminada:
            self.pausa = not self.pausa
            if self.pausa:
                self.partida.pausar()
                self.mostrar_mapa = False
            else:
                self.partida.continuar()
            self._capturar_raton()
            return
        if self.pausa and tecla != pygame.K_n:
            return
        camaras = (pygame.K_1, pygame.K_2, pygame.K_3)
        if tecla in camaras:
            self.camara = camaras.index(tecla) + 1
            self.pitch = 10.0 if self.camara == 3 else 0.0
            self._capturar_raton()
        elif tecla == pygame.K_TAB:
            self.mostrar_mapa = True
        elif tecla == pygame.K_r:
            self.terror = not self.terror
        elif tecla == pygame.K_e and self.terror:
            self.linterna = not self.linterna
        elif tecla == pygame.K_i and not self.terror:
            self.luz_local = not self.luz_local
        elif tecla == pygame.K_l:
            self.tono = (self.tono + 1) % len(TONOS)
        elif tecla == pygame.K_h:
            self.mostrar_ayuda = not self.mostrar_ayuda
        elif tecla == pygame.K_n:
            self.nueva_partida()
        else:
            nombre = pygame.key.name(tecla).upper()
            for dificultad in DIFICULTADES:
                if nombre in dificultad.teclas:
                    self.nueva_partida(dificultad)
                    break

    def actualizar(self, dt, teclas=None):
        if self.menu or self.pausa:
            return
        teclas = pygame.key.get_pressed() if teclas is None else teclas
        p = self.partida
        self.balanceo = 0.0
        if not p.terminada:
            self.yaw += (int(teclas[pygame.K_RIGHT]) - int(teclas[pygame.K_LEFT])) * VELOCIDAD_ROTACION * dt
            if self.camara in (1, 3):
                self.pitch += (int(teclas[pygame.K_UP]) - int(teclas[pygame.K_DOWN])) * VELOCIDAD_ROTACION * dt
                self._limitar_pitch()
            avance = int(teclas[pygame.K_w]) - int(teclas[pygame.K_s])
            lateral = int(teclas[pygame.K_d]) - int(teclas[pygame.K_a])
            x, z = p.x, p.z
            p.mover_en_direccion(self.yaw, avance, lateral, dt)
            if (p.x, p.z) != (x, z):
                self.yaw_personaje = math.degrees(math.atan2(p.x - x, z - p.z))
                self.fase_pasos += math.hypot(p.x - x, p.z - z) * 10
                self.balanceo = 28 * math.sin(self.fase_pasos)
            elif not (avance or lateral):
                self.yaw_personaje = self.yaw
        for evento in p.actualizar(dt):
            if self.sonido_activo and evento in self.sonidos:
                self.sonidos[evento].play()
            if evento == 'salida':
                clave = p.dificultad.clave
                self.nuevo_record = clave not in self.records or p.tiempo() < self.records[clave]
                if self.nuevo_record:
                    self.records[clave] = p.tiempo()
                self._capturar_raton()

    def dibujar(self):
        p = self.partida
        glClearColor(*(FONDO_TERROR if self.terror else FONDO_CLASICO))
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        if self.menu:
            self.hud.dibujar(p, self.ancho, self.alto, self.yaw, '', '', False, False,
                             menu=self.dificultad_menu, records=self.records, aspecto=self.aspecto,
                             sonido=self.sonido_activo)
            return
        distancia = self._aplicar_camara()
        nombre_tono, color = TONOS[self.tono]
        aplicar_luces((p.x, p.z), direccion_mirada(self.yaw, self.pitch), color,
                      self.terror, self.linterna, self.luz_local, self.camara == 2)
        self.escena.dibujar(p.puerta.desbloqueada)
        self.decoracion.dibujar(p, p.tiempo())
        self._dibujar_dinamicos()
        if self.camara == 3 and distancia >= TERCERA_DIST_PERSONAJE:
            self._dibujar_personaje()
        if self.camara == 2:
            self._dibujar_cenital()

        if self.terror:
            modo = 'Terror · Linterna ' + ('sí' if self.linterna else 'no')
        else:
            modo = 'Clásico · Luz ' + ('local' if self.luz_local else 'general')
        self.hud.dibujar(p, self.ancho, self.alto, self.yaw, modo, nombre_tono,
                         self.mostrar_mapa, self.mostrar_ayuda, pausa=self.pausa,
                         records=self.records, nuevo_record=self.nuevo_record)

    def _aplicar_camara(self):
        p = self.partida
        aspecto = self.ancho / self.alto
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        if self.camara == 2:
            # Conservar todo el laberinto también al estrechar la ventana.
            mitad = (len(p.mapa) + 2) / 2
            mitad_y = mitad / min(1, aspecto)
            mitad_x = mitad_y * aspecto
            glOrtho(-mitad_x, mitad_x, -mitad_y, mitad_y, NEAR_PLANE, FAR_PLANE)
        else:
            gluPerspective(FOV, aspecto, NEAR_PLANE, FAR_PLANE)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        distancia = 0
        arriba = (0, 1, 0)
        if self.camara == 2:
            centro = (len(p.mapa) - 1) / 2
            ojo, objetivo, arriba = (centro, 35, centro), (centro, 0, centro), (0, 0, -1)
        elif self.camara == 3:
            ojo, objetivo, distancia = vista_tercera(p.mapa, p.x, p.z, self.yaw, self.pitch, p.bloqueadas(), p.barriles)
        else:
            ojo = (p.x, ALTURA_OJOS, p.z)
            objetivo = tuple(v + d for v, d in zip(ojo, direccion_mirada(self.yaw, self.pitch)))
        gluLookAt(*ojo, *objetivo, *arriba)
        return distancia

    def _dibujar_dinamicos(self):
        p = self.partida
        # Dos hojas de madera reforzada, con apertura lateral desde las bisagras exteriores.
        f, c = p.salida
        abierta = p.puerta.desbloqueada
        estado = 'abierta' if abierta else 'cerrada'
        for lado, nombre in ((-1, 'izq'), (1, 'der')):
            glPushMatrix()
            glTranslatef(c + .5 + lado * .98, 0, f)
            glRotatef(-lado * p.puerta.angulo, 0, 1, 0)
            self.cubo.dibujar(self.texturas[f'puerta_{estado}_{nombre}'],
                              -lado * .49, Puerta.ALTURA / 2, 0,
                              sx=.98, sy=Puerta.ALTURA, sz=.16)
            # Refuerzo pétreo junto a la bisagra para dar más presencia a la salida.
            self.cubo.dibujar(self.texturas['remate'], 0, Puerta.ALTURA / 2, 0,
                              sx=.05, sy=Puerta.ALTURA, sz=.18)
            glPopMatrix()

        # El material emisivo hace legibles las esferas incluso con la linterna apagada.
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0.72, 0.54, 0.18, 1))
        t = p.tiempo()
        for esfera in p.esferas:
            if not esfera.recogida:
                y, angulo = esfera.pose(t)
                self.esfera.dibujar(self.texturas['esfera'], t_x=esfera.x, t_y=y, t_z=esfera.z,
                                    angulo=angulo, eje_y=1, sx=ESFERA_ESCALA, sy=ESFERA_ESCALA, sz=ESFERA_ESCALA)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0, 0, 0, 1))

    def _dibujar_personaje(self):
        # Explorador con capucha, túnica corta y botas de cuero.
        p = self.partida
        glPushMatrix()
        glTranslatef(p.x, 0, p.z)
        glRotatef(-self.yaw_personaje, 0, 1, 0)
        try:
            ropa = self.texturas[self.aspectos[self.aspecto]]
            piel = self.texturas['cabeza']
            balanceo = 0.70 * self.balanceo

            cuero = self.texturas['madera']
            # La abertura de la capucha mira hacia el frente local (-Z).
            self.cubo.dibujar(ropa, 0, .76, 0, sx=.38, sy=.40, sz=.21)
            self.cubo.dibujar(ropa, 0, .52, 0, sx=.34, sy=.17, sz=.22)
            self.cubo.dibujar(cuero, 0, .60, 0, sx=.385, sy=.045, sz=.225)
            self.esfera.dibujar(ropa, 0, 1.075, .008, sx=.15, sy=.17, sz=.145)
            self.esfera.dibujar(piel, 0, 1.065, -.067, sx=.107, sy=.119, sz=.095)
            # Mochila con solapa visible desde la cámara de seguimiento.
            self.cubo.dibujar(cuero, 0, .75, .14, sx=.24, sy=.24, sz=.12)
            self.cubo.dibujar(cuero, 0, .84, .16, sx=.26, sy=.085, sz=.11)

            for lado in (-1, 1):
                # Brazos: pivote en los hombros.
                glPushMatrix()
                glTranslatef(lado * 0.24, 0.90, 0)
                glRotatef(lado * balanceo, 1, 0, 0)
                self.esfera.dibujar(ropa, 0, -.07, 0, sx=.088, sy=.13, sz=.09)
                self.cubo.dibujar(cuero, 0, -.23, 0, sx=.095, sy=.18, sz=.105)
                self.esfera.dibujar(piel, 0, -0.34, 0, sx=0.06, sy=0.06, sz=0.06)
                glPopMatrix()

                # Piernas: pivote en las caderas.
                glPushMatrix()
                glTranslatef(lado * 0.10, 0.46, 0)
                glRotatef(-lado * balanceo, 1, 0, 0)
                self.cubo.dibujar(ropa, 0, -.12, 0, sx=.14, sy=.25, sz=.14)
                self.cubo.dibujar(cuero, 0, -.33, 0, sx=.13, sy=.21, sz=.14)
                self.cubo.dibujar(cuero, 0, -.425, -.035, sx=.14, sy=.07, sz=.21)
                glPopMatrix()
        finally:
            glPopMatrix()

    def _dibujar_cenital(self):
        p = self.partida
        glDisable(GL_LIGHTING)
        glColor3f(1, 0.8, 0.1)
        glLineWidth(2)
        glBegin(GL_LINE_STRIP)
        for x, z in p.ruta:
            glVertex3f(x, 0.06, z)
        glVertex3f(p.x, 0.06, p.z)
        glEnd()
        glLineWidth(1)

        # Máscara de exploración sobre los muros. Se dibuja con quads de una celda.
        glColor3f(0.024, 0.028, 0.043)
        altura = ALTURA_PARED + 0.01
        glBegin(GL_QUADS)
        for f, c in zip(*np.nonzero(~p.exploracion.descubierto)):
            glVertex3f(c - 0.5, altura, f - 0.5)
            glVertex3f(c - 0.5, altura, f + 0.5)
            glVertex3f(c + 0.5, altura, f + 0.5)
            glVertex3f(c + 0.5, altura, f - 0.5)
        glEnd()

        glColor3f(0.28, 0.92, 1)
        glPointSize(9)
        glBegin(GL_POINTS)
        glVertex3f(p.x, altura + 0.01, p.z)
        glEnd()
        glPointSize(1)
        glEnable(GL_LIGHTING)

    def ejecutar(self):
        reloj = pygame.time.Clock()
        try:
            while True:
                dt = min(reloj.tick(FPS) / 1000, 0.05)
                for evento in pygame.event.get():
                    if not self.procesar_evento(evento):
                        return
                self.actualizar(dt)
                self.dibujar()
                pygame.display.flip()
        finally:
            self.cerrar()

    def cerrar(self):
        self.liberar_recursos()
        pygame.event.set_grab(False)
        pygame.mouse.set_visible(True)
        pygame.quit()
