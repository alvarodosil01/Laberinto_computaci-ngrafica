# V10.1 — Cambios y relación con las prácticas

## Modelado y texturas

- **CUE5 (sesión 10):** se reutilizan `barril.obj`, `barril.png` y `piedra.png` del motor original `Python (4).zip`. El barril mide 3 unidades de alto y se escala a 0,6; se coloca a 0,30 del suelo. La textura del barril mantiene envoltura horizontal limitada y vertical repetida, usando CLAMP_TO_EDGE para evitar el borde artificial.
- **PLE3:** se reutiliza el cilindro del material de iluminación (`Python (3).zip`) y las texturas de arenisca y marrón. Los pórticos siguen el ejercicio de PLE3: basas, fustes, capiteles y dintel, mediante modelos reutilizados y transformaciones. No se añaden escalones que alteren las colisiones del laberinto.
- **Sesión 09:** el modelo `donut.obj` se reutiliza como anillo giratorio de salida. Se omite únicamente la referencia externa a MTL, pues el juego asigna su textura directamente.
- Las paredes alternan entre PNG de piedra, pared y musgo. La selección de musgo usa grupos sencillos de 3×3 celdas, en lugar de ruido suavizado.
- Se han dividido las texturas originales de puerta en dos PNG por estado, una por hoja.
- **Sesión 10 / PLE3:** antorchas decorativas con material emisivo. No se añaden fuentes de luz dinámicas por antorcha ni shaders. Se conserva el modo terror básico.

## Animación y juego

- **Sesiones 09 y 12:** puerta de dos hojas que giran 90 grados alrededor de sus bisagras. La salida permanece bloqueada hasta que termina la apertura. El minimapa diferencia salida cerrada, abriendo y abierta.
- **Sesión 12:** animación del personaje mediante rotaciones locales de hombros y caderas. El movimiento se calcula a partir del desplazamiento real, sin cinemática inversa ni motor de esqueletos.
- Se mantienen las esferas flotantes y giratorias, el portal luminoso y la flecha del minimapa ya existentes en V10.
- Los barriles se colocan en rincones alejados de las esferas y tienen una colisión circular sencilla; la cámara en tercera persona también evita esos puntos.

## Interfaz y sonido

- **Sesiones 05 y 07:** menú inicial, pausa, elección de dificultad y color del personaje, pantalla de victoria con tiempo y mejor marca. Se reutiliza la interfaz de rectángulos y texto Pygame de V10.
- Récord independiente para cada dificultad durante la sesión. Pausar detiene el cronómetro; volver al menú abandona la partida.
- Tres sonidos WAV originales, creados como archivos estáticos durante la preparación de esta entrega (no se sintetizan durante el juego). Se cargan con pygame.mixer.Sound. No requieren paquetes adicionales.

## Organización

- Se mantiene el sistema de VBO y EBO de V10 y la iluminación fija de OpenGL. No se incorporan shaders, sistemas de partículas, física avanzada ni bibliotecas adicionales.
- `decoracion.py` agrupa las nuevas representaciones. La ubicación de barriles y sus colisiones están en la lógica del juego.
- La V10 original se conserva sin modificar. Se retiraron de la nueva carpeta el informe y el programa de pruebas antiguos porque describen la puerta vertical y los controles anteriores; siguen en el ZIP V10 original. No se han ejecutado pruebas ni la aplicación, por petición expresa.

## Aspectos que conviene comprobar manualmente

Al ejecutar en el ordenador: inicio, tres dificultades, sonido, pausa, cámaras, apertura de ambas hojas, colisión con barriles, visibilidad de modelos y pórticos, texturas de puerta, minimapa y F11. Especial atención a la apertura de la puerta y la cámara cerca de elementos decorativos. Los recursos y la implementación se entregan sin validación de ejecución.
