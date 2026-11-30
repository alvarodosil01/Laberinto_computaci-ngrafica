"""Generación del laberinto, alcanzabilidad, colocación de esferas, musgo y colisiones.

Convenio del mapa: `mapa[f][c]` vale 1 para pared y 0 para suelo, con
`f` = fila (eje Z del mundo) y `c` = columna (eje X). El centro de la celda (f, c) está en el
punto de mundo x = c, z = f, y la celda ocupa [c-0.5, c+0.5] x [f-0.5, f+0.5].

La salida se sitúa en el muro exterior inferior, justo debajo de la celda
(alto-2, ancho-2) del mapa inicial. Así no puede separar dos zonas del laberinto.
"""
import math
import random
from collections import deque

from configuracion import ANCHO_PASILLO
from geometria import caras_expuestas

VECINOS_4 = ((-1, 0), (1, 0), (0, -1), (0, 1))


def generar(ancho=21, alto=21, aperturas=12, semilla=None):
    """Devuelve (mapa, entrada, salida). `salida` es la celda de la puerta (en el muro exterior)."""
    if min(ancho, alto) < 7 or ancho % 2 == 0 or alto % 2 == 0:
        raise ValueError('Las dimensiones deben ser impares y >= 7')
    azar = random.Random(semilla)
    mapa = [[1] * ancho for _ in range(alto)]
    mapa[1][1] = 0
    pila = [(1, 1)]
    while pila:
        f, c = pila[-1]
        vecinos = [(f + df, c + dc, f + df // 2, c + dc // 2)
                   for df, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
                   if 1 <= f + df < alto - 1 and 1 <= c + dc < ancho - 1
                   and mapa[f + df][c + dc]]
        if vecinos:
            nf, nc, mf, mc = azar.choice(vecinos)
            mapa[mf][mc] = mapa[nf][nc] = 0
            pila.append((nf, nc))
        else:
            pila.pop()
    opciones = [(f, c) for f in range(1, alto - 1)
                for c in range(1, ancho - 1) if mapa[f][c] and
                ((not mapa[f][c - 1] and not mapa[f][c + 1]) or
                 (not mapa[f - 1][c] and not mapa[f + 1][c]))]
    azar.shuffle(opciones)
    for f, c in opciones[:aperturas]:
        mapa[f][c] = 0
    entrada = (1, 1)
    salida = (alto - 1, ancho - 2)          # Puerta en el muro exterior inferior.
    mapa[salida[0]][salida[1]] = 0
    # Duplicar solo las bandas de pasillo (índices impares), manteniendo
    # las bandas de muro con grosor 1 y la misma topología del DFS.
    columnas = [c for c in range(ancho) for _ in range(ANCHO_PASILLO if c % 2 else 1)]
    filas = [f for f in range(alto) for _ in range(ANCHO_PASILLO if f % 2 else 1)]
    mapa = [[mapa[f][c] for c in columnas] for f in filas]
    entrada = (filas.index(entrada[0]), columnas.index(entrada[1]))
    salida = (filas.index(salida[0]), columnas.index(salida[1]))
    return mapa, entrada, salida


def celda_de(x, z):
    """Celda (fila, columna) que contiene el punto de mundo (x, z)."""
    return math.floor(z + 0.5), math.floor(x + 0.5)


def transitable(mapa, x, z, radio=0.18, bloqueadas=()):
    """True si un cuadrado de semilado `radio` centrado en (x, z) no toca paredes ni celdas bloqueadas.

    `bloqueadas` es un conjunto de celdas (f, c) sólidas aunque el mapa diga suelo: la puerta cerrada.
    Se usa floor para redondear correctamente las coordenadas negativas.
    """
    for px in (x - radio, x + radio):
        for pz in (z - radio, z + radio):
            f, c = math.floor(pz + 0.5), math.floor(px + 0.5)
            if not (0 <= f < len(mapa) and 0 <= c < len(mapa[0])) or mapa[f][c]:
                return False
            if bloqueadas and (f, c) in bloqueadas:
                return False
    return True


def distancias(mapa, origen, bloqueadas=()):
    """BFS en 4 direcciones. Devuelve un dict {celda: pasos} con las celdas alcanzables."""
    if origen in bloqueadas or mapa[origen[0]][origen[1]]:
        return {}
    dist = {origen: 0}
    cola = deque([origen])
    while cola:
        f, c = cola.popleft()
        for df, dc in VECINOS_4:
            p = (f + df, c + dc)
            if (0 <= p[0] < len(mapa) and 0 <= p[1] < len(mapa[0]) and not mapa[p[0]][p[1]]
                    and p not in dist and p not in bloqueadas):
                dist[p] = dist[(f, c)] + 1
                cola.append(p)
    return dist


def alcanzable(mapa, inicio, fin):
    return fin in distancias(mapa, inicio)


def celdas_puerta(salida):
    """La abertura inferior ocupa todo el ancho del pasillo."""
    f, c = salida
    return frozenset((f, c + i) for i in range(ANCHO_PASILLO))


def celda_previa_a_puerta(salida):
    """Celda de suelo interior que da acceso a la puerta (la puerta está en el muro inferior)."""
    return salida[0] - 1, salida[1]


def colocar_esferas(mapa, entrada, salida, cantidad, azar, separacion):
    """Elige `cantidad` celdas para las esferas.

    Solo se usan celdas transitables y alcanzables desde la entrada *sin atravesar la puerta*
    (que empieza cerrada). Se evitan la entrada y la celda previa a la puerta, y se intenta
    mantener una separación Manhattan mínima entre esferas, relajándola si no cabe.
    """
    if cantidad == 0:
        return []
    alcance = distancias(mapa, entrada, bloqueadas=celdas_puerta(salida))
    prohibidas = {entrada} | set(celdas_puerta(salida)) | {celda_previa_a_puerta(c) for c in celdas_puerta(salida)}
    candidatas = [c for c, d in alcance.items() if c not in prohibidas and d >= 3]
    if len(candidatas) < cantidad:
        candidatas = [c for c in alcance if c not in prohibidas]
    if len(candidatas) < cantidad:
        raise ValueError('No hay celdas suficientes para colocar las esferas')
    for sep in range(separacion, -1, -1):
        azar.shuffle(candidatas)
        elegidas = []
        for celda in candidatas:
            if all(abs(celda[0] - o[0]) + abs(celda[1] - o[1]) >= sep for o in elegidas):
                elegidas.append(celda)
                if len(elegidas) == cantidad:
                    return elegidas
    raise ValueError('No se pudieron colocar las esferas')   # inalcanzable: sep=0 acepta todo


def mascara_musgo(mapa, azar, fraccion):
    """Selecciona grupos de paredes de 3x3 con una textura PNG de musgo."""
    grupos = {(f // 3, c // 3) for f, fila in enumerate(mapa)
              for c, pared in enumerate(fila) if pared}
    elegidos = {grupo for grupo in sorted(grupos) if azar.random() < fraccion}
    return {(f, c) for f, fila in enumerate(mapa) for c, pared in enumerate(fila)
            if pared and (f // 3, c // 3) in elegidos}


def colocar_barriles(mapa, entrada, salida, esferas, cantidad, azar, evitar=()):
    """Busca rincones de pasillos anchos, alejados de los objetivos y entre sí.

    `evitar` son posiciones (x, z) ya ocupadas (por ejemplo los barriles, al colocar las cajas).
    """
    esquinas = []
    puntos = [entrada, salida] + list(esferas) + [(z, x) for x, z in evitar]
    for f in range(1, len(mapa) - 1):
        for c in range(1, len(mapa[0]) - 1):
            if mapa[f][c]:
                continue
            for df in (-1, 1):
                for dc in (-1, 1):
                    if mapa[f+df][c] and mapa[f][c+dc]:
                        x, z = c + dc*.23, f + df*.23
                        if all(math.hypot(x-b, z-a) > 2 for a, b in puntos):
                            esquinas.append((x, z))
    azar.shuffle(esquinas)
    barriles = []
    for x, z in esquinas:
        if all(math.hypot(x-a, z-b) > 3 for a, b in barriles):
            barriles.append((x, z))
        if len(barriles) >= cantidad:
            break
    return barriles


def colocar_adornos(mapa, entrada, salida, esferas, ocupados, cantidad, azar, distancia=2.0):
    """Elige `cantidad` puntos (x, z, nx, nz) junto a un muro, de cara al pasillo, para estatuas, armaduras, cofres y jarrones.

    (nx, nz) es la normal del muro, es decir, hacia donde mira el adorno. Se alejan de la entrada, la
    salida y las llaves, y se separan entre sí y de los demás obstáculos (`ocupados`, posiciones (x, z)),
    de modo que nunca estrechan un pasillo hasta cerrarlo.
    """
    puntos = [(c, f) for f, c in [entrada, salida] + list(esferas)] + list(ocupados)   # Como (x, z).
    caras = caras_expuestas(mapa)
    azar.shuffle(caras)
    elegidos = []
    for f, c, nx, nz in caras:
        x, z = c + .78 * nx, f + .78 * nz       # Pegado al muro: la peana mide ~0.46 de lado.
        if all(math.hypot(x - a, z - b) > distancia for a, b in puntos + [(e[0], e[1]) for e in elegidos]):
            elegidos.append((x, z, nx, nz))
            if len(elegidos) == cantidad:
                break
    return elegidos
