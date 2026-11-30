# V11.1 · Revisión final

Base: `Laberinto3D_v11/` del commit `dcef656093b9aa91b476f4f627a95820ee9fb478`.

| Variante | Piezas que definen el rincón |
| --- | --- |
| A · Almacenamiento | Tres barriles y dos cajas apiladas |
| B · Provisiones | Cajas apiladas, saco, dos jarrones y velas |
| C · Tesoro | Cofre, jarrón, dos grupos de velas y enredadera |
| D · Ornamental | Armadura, bandera, jarrón y dos grupos de velas |
| E · Abandonado | Barril, caja, saco, grilletes, raíces y enredadera |
| F · Santuario | Estatua, dos jarrones, velas, bandera y enredadera |

Las piezas de pared ceden su cara a las antorchas. Cada grupo ocupa una celda de una zona libre de 2 × 2 y queda separado de la entrada, la salida y las llaves. Se utilizan rincones de dos paredes ya presentes en el mapa. No se crean habitaciones. En las pruebas se colocaron seis grupos en fácil, ocho en normal y once en difícil. En normal se dibujaron entre 43 y 45 piezas o grupos de velas, además de las 27 antorchas.

## Código

| Métrica | V11 | V11.1 |
| --- | ---: | ---: |
| Módulos Python | 20 | 20 |
| Líneas del motor | 2.177 | 2.105 |
| Líneas con contenido, salvo comentarios | 1.844 | 1.783 |
| Funciones y métodos | 123 | 120 |
| Líneas de sentencias de control | 257 | 236 |
| Dependencias | 3 | 3 |
| Líneas de la herramienta de generación | 570 | 570 |

`laberinto.py` elige los rincones y convierte las posiciones de cada pieza a coordenadas del mapa. `partida.py` entrega a las colisiones y a la cámara los centros reales de las bases sólidas. `decoracion.py` reutiliza `Modelo.dibujar` y reserva de forma independiente las antorchas, que conservan sus cinco luces cercanas. La limpieza final eliminó parámetros que habían quedado sin uso en la reserva de antorchas. Se conservan los modelos OBJ, las texturas PNG y la herramienta de generación de V11.

## Verificación

- 36 partidas automatizadas en fácil, normal y difícil, con semillas 0 a 7, 21, 42, 121 y 2026. Las rutas se recorrieron con las colisiones y el método de movimiento del juego, recogieron todas las llaves y cruzaron la salida.
- Se midieron las huellas a partir de los OBJ. Se comprobó la separación entre piezas de suelo y la correspondencia entre posiciones dibujadas y obstáculos. Se comprobó el centro del giro y el retroceso de la cámara en cuatro orientaciones por rincón.
- Capturas del juego con la semilla 42 en normal. Incluyen los seis rincones, las tres vistas y los modos clásico y terror con y sin linterna. El entorno gráfico usó Linux, Pygame y OpenGL, con audio simulado.
