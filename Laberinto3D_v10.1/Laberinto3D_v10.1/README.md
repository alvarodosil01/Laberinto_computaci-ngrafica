# Laberinto 3D · V10.1

Videojuego de Computación Gráfica desarrollado con Python, Pygame, NumPy y PyOpenGL. Recoge todas las esferas del laberinto para desbloquear la salida. Incluye tres perspectivas, tres dificultades, modo clásico y terror básico.

## Instalación y ejecución

En la terminal de PyCharm, dentro de esta carpeta:

```sh
python -m pip install -r requirements.txt
python Python/main.py
```

También puedes abrir `Python/main.py` en PyCharm y ejecutarlo directamente. Necesitas un intérprete Python con las dependencias instaladas y un controlador gráfico compatible con OpenGL 2.1. En Linux, GLU debe estar instalado en el sistema. El audio es opcional: si no hay un dispositivo disponible, el juego continúa sin sonido.

El menú inicial permite elegir dificultad antes de comenzar. Para utilizar una semilla concreta en la primera partida:

```sh
python Python/main.py --dificultad normal --semilla 42
```

## Controles

| Tecla | Acción |
|---|---|
| ENTER | Iniciar partida desde el menú |
| F1 / F2 / F3 (o 4 / 5 / 6) | Fácil, normal, difícil. En juego inicia una nueva partida |
| WASD | Moverse |
| Ratón / flechas | Orientación |
| 1 / 2 / 3 | Primera persona, cenital, tercera persona |
| TAB mantenido | Minimapa |
| R | Alternar clásico y terror |
| E | Linterna en terror |
| I | Iluminación general/local en clásico |
| L | Tono de iluminación |
| P | Pausar / continuar (el tiempo se detiene) |
| C | Alternar color del personaje: azul, rojo o verde |
| V | Activar o desactivar sonidos |
| H | Mostrar / ocultar ayuda |
| N | Nueva partida |
| M | Volver al menú (abandona la partida actual) |
| F11 | Pantalla completa / ventana |
| ESC | Cerrar |

Los récords se conservan por dificultad mientras la aplicación esté abierta. No se escriben en disco.

## Organización

- `main.py`: entrada del programa.
- `juego.py`: ventana, eventos, cámaras y representación de objetos dinámicos.
- `partida.py`, `laberinto.py`, `objetos.py`, `dificultad.py`, `exploracion.py`: reglas, mapa, colisiones y animaciones.
- `decoracion.py`: pórticos, barriles, anillo y antorchas.
- `geometria.py`, `escena.py`, `buffers.py`, `modelo.py`, `obj.py`: geometría y modelos.
- `luces.py`, `texturas.py`, `transformaciones.py`, `camara_tercera.py`, `hud.py`: funciones de representación.
- `modelos/`, `texturas/`, `sonidos/`: recursos estáticos.

Consulta `CAMBIOS_V10.1.md` para conocer las diferencias respecto a V10 y la procedencia del material docente.

**Estado de entrega:** implementación pendiente de pruebas por el usuario. No se ha ejecutado el juego ni se han realizado pruebas de esta versión. Se conserva la versión V10 original por separado.
