# V11.1 · Fase 1 · Densidad decorativa

Base: `Laberinto3D_v11/` del commit `dcef656093b9aa91b476f4f627a95820ee9fb478`. La carpeta `Laberinto3D_Entrega_Final/Laberinto3D_Entrega_Final/` del mismo commit corresponde a la entrega anterior.

## Cambios

- `Python/partida.py` pide menos barriles, cajas, sacos, jarrones, estatuas, armaduras y cofres. Reutiliza la selección de ubicaciones y la lista de colisiones de V11.
- `Python/decoracion.py` reduce banderas, grilletes, raíces, enredaderas de pared y techo y grupos de velas. La reserva de antorchas sigue teniendo prioridad y conserva su objetivo por dificultad. Sus ubicaciones pueden variar porque la función evita las posiciones de los adornos altos.
- Se reutilizan las mallas OBJ y las texturas PNG del proyecto, dibujadas con `Modelo.dibujar`, como en S09–S11, PLE3 y CUE5. Las composiciones A–F pertenecen a la fase 3.

## Posiciones colocadas en las cinco semillas de cada dificultad

| Dificultad | V11 sin antorchas | Fase 1 sin antorchas | Antorchas en ambas |
| --- | ---: | ---: | ---: |
| Fácil | 124–128 | 29 | 21 |
| Normal | 170 | 38 | 27 |
| Difícil | 232 | 59 | 36 |

Una caja apilada o un conjunto de velas se contabiliza por su posición base. En normal, la vegetación de pared pasó de 48 a 6 posiciones, contando raíces y enredaderas, y la del techo pasó de 27 a 2.

## Métricas del motor

| Métrica | V11 | Fase 1 |
| --- | ---: | ---: |
| Módulos Python | 20 | 20 |
| Líneas totales | 2.177 | 2.177 |
| Líneas con contenido, salvo comentarios | 1.844 | 1.844 |
| Funciones y métodos | 123 | 123 |
| Líneas de sentencias de control | 257 | 257 |
| Dependencias | 3 | 3 |

La herramienta de generación se conserva aparte con 570 líneas. El código de esta fase solo ajusta cantidades y mantiene las técnicas gráficas existentes.

## Comprobaciones

- Semillas 7, 21, 42, 121 y 2026 en fácil, normal y difícil. Se compararon mapa, entrada, salida y posiciones de las llaves con V11.
- En las 15 partidas de prueba, se recorrieron rutas con el método de movimiento y los obstáculos del juego, se recogieron las llaves y se cruzó la puerta hasta la victoria.
- Capturas reales de Pygame y OpenGL con la semilla 42 en dificultad normal. Los pares 01–02 y 03–04 se tomaron desde la misma cámara y posición. También se capturaron los modos clásico y terror y las vistas de primera persona, tercera persona y cenital.
- Pruebas gráficas ejecutadas en Linux con renderizado fuera de pantalla y audio simulado.
