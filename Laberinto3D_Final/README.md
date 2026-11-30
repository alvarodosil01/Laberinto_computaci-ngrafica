# Laberinto 3D

Videojuego de Computación Gráfica desarrollado con Python, Pygame, NumPy y PyOpenGL. Recoge todas las llaves para desbloquear la salida; acércate a la puerta para que se abra progresivamente. Incluye tres perspectivas, tres dificultades, modo clásico y terror básico.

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
- `decoracion.py`: barriles, cajas, sacos, cofres, jarrones, estatuas, armaduras, velas, banderas, grilletes, raíces, enredaderas y antorchas de pared (cada una con su luz). Solo dibuja lo que está cerca del jugador.
- `personaje.py`: modelos y animación del aventurero en tercera persona.
- `geometria.py`, `escena.py`, `buffers.py`, `modelo.py`, `obj.py`: geometría y modelos.
- `luces.py` (incluye las luces de las antorchas), `texturas.py`, `transformaciones.py`, `camara_tercera.py`, `hud.py`: funciones de representación.
- `modelos/`, `texturas/`, `sonidos/`: recursos estáticos.

## Técnicas de Computación Gráfica

- Sesiones 05 y 07: primitivas 2D, interfaz, eventos de Pygame y movimiento dependiente del tiempo.
- Sesión 09: modelos OBJ, cámaras y transformaciones geométricas.
- Sesión 10, PLE3 y CUE5: texturas PNG, materiales e iluminación fija de OpenGL.
- Luces de antorcha: hasta cinco luces puntuales cálidas (GL_LIGHT3 a GL_LIGHT7), elegidas cada fotograma entre las más cercanas al jugador, con atenuación y parpadeo leve (el pipeline fijo solo ofrece ocho luces).
- Sesión 11: VBO y geometría indexada mediante EBO.
- Sesiones 12 y 14 (PLE4): transformaciones locales y animación jerárquica del personaje mediante articulaciones padre-hijo, límites angulares y pelvis como raíz. Las hojas de la puerta giran respecto a sus bisagras.

## Procedencia de los recursos

- El barril y su textura proceden del motor gráfico del Cuestionario 5 proporcionado en la asignatura.
- La malla de la antorcha es una adaptación de [Wall torch](https://opengameart.org/content/wall-torch), de Savino, con licencia [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Se añadió una placa, una copa y coordenadas UV.
- La llave, la armadura de museo, la estatua, el saco, el cofre, el jarrón, las velas, las banderas, los grilletes, la enredadera y las raíces se generaron con primitivas (caja, cilindro, esfera, toro, superficies paramétricas y sólidos de revolución) mediante el generador de recursos conservado en la carpeta V11.1 del repositorio, igual que sus texturas y la de las cajas.
- El techo reutiliza la textura de las paredes y no se dibuja en la vista cenital.
- La malla de la llama, sus texturas, las texturas de la antorcha y los modelos y atlas del personaje se prepararon para el proyecto.
- Las imágenes base de mampostería y losas se generaron con OpenAI; sus variantes y ajustes se realizaron antes de empaquetar. Los demás materiales del escenario y los sonidos WAV se prepararon o reutilizaron durante el desarrollo del laberinto.

## Estado de comprobación

Paquete autónomo preparado a partir de V13, con rutas relativas y recursos incluidos. Pendiente de comprobar una partida completa en un equipo con OpenGL y audio. La asistencia de IA utilizada durante el desarrollo debe declararse de acuerdo con las normas del proyecto.
