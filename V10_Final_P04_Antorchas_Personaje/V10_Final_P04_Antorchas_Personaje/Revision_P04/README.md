# P04 · Antorchas de pared

La antorcha se monta sobre la cara del muro, orientada por su normal. Su distribución reserva el entorno inmediato de la puerta y deja un mínimo de cuatro celdas de distancia Manhattan entre soportes.

El soporte y la llama son dos modelos OBJ que se cargan una sola vez. Como en las sesiones 09 a 11, se reutilizan con transformaciones, texturas PNG y buffers. La llama utiliza el material emisivo del pipeline fijo y una variación sinusoidal del 6 % en altura. Las luces de la partida mantienen su configuración.

## Procedencia

- Malla de la antorcha adaptada de [Wall torch](https://opengameart.org/content/wall-torch), de Savino, bajo [CC0](https://creativecommons.org/publicdomain/zero/1.0/). La adaptación conserva el mango y el anclaje e incorpora una placa, una copa y coordenadas UV.
- La malla de la llama y las texturas PNG de la antorcha y la llama se crearon para esta versión.

## Comprobaciones

Se renderizaron las cuatro orientaciones de pared en modo clásico y modo terror con y sin linterna. Las capturas incluidas son del juego en Pygame y OpenGL.
