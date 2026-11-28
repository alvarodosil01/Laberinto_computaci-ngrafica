# P04 Antorchas + personaje

Base: V10_Final_P04_Antorchas.zip. Único cambio funcional: sustitución del personaje de tercera persona por el aventurero articulado del paquete Personaje_Extra_Laberinto.

- `Python/juego.py`: carga, liberación, reinicio, actualización por desplazamiento real y dibujo del personaje. Se elimina la representación anterior por cubos y esferas.
- `Python/personaje.py`: reutiliza Modelo, texturas PNG, VBO y transformaciones locales de cinemática directa; luz GL_LIGHT2 de relleno exclusiva del personaje, con restauración del estado.
- `Python/modelos/personaje/`: seis OBJ originales.
- `Python/texturas/personaje/`: tres atlas PNG originales. C conserva los tres colores.

Sin cambios en antorchas, paredes, puertas, esferas, HUD, controles, cámaras, sonido, colisiones ni reglas. Las capturas de las revisiones P01/P03/P04 son las originales. No se ha ejecutado el videojuego ni comprobado el resultado gráfico; pendiente de prueba por el usuario, incluida la marcha y F11.
