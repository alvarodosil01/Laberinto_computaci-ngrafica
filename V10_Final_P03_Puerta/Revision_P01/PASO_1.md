# Paso 1 · Paredes, suelo y remates

Base: Laberinto3D_v10.1_pulida. Para jugar, instala requirements.txt y ejecuta python Python/main.py desde la raíz del proyecto. Pulsa Intro en el menú. Para reproducir la comparación, usa python Python/main.py --semilla 42 --dificultad normal.

Los seis PNG de esta fase están en Python/texturas: pared, piedra_oscura, piedra_desgastada, musgo, losas y coronacion. Las dos imágenes de origen (mampostería y losa) se generaron con OpenAI para este encargo. Las variantes, ajuste de bordes y color se prepararon antes de empaquetar. Son recursos originales del proyecto, sin fotografías ni paquetes de terceros incorporados. Las referencias conceptuales proporcionadas solo guiaron la dirección estética.

La pared repite una muestra cuadrada cada tres unidades, tanto en horizontal como en vertical. Cada variante mantiene las juntas y converge al color base en los límites entre celdas. El suelo y la coronación repiten cada dos unidades. Las UV se calculan a partir de la posición en el mundo, también en la franja del remate. Los materiales antiguos compartidos por los pórticos y los objetos siguen asignados a esas piezas.

Solo se editaron dos módulos: geometria.py (grupos de caras y UV) y texturas.py (asignaciones de PNG). Se emplean la carga de imágenes y parámetros de textura de CUE5, la asignación de distintos materiales de PLE3 y los VBO estáticos de la sesión 11. Se mantienen filtrado lineal, mipmaps y repetición S/T del cargador existente.

Verificación: compilación Python y render real mediante SDL/EGL y Mesa llvmpipe de la V10.1 y de esta versión, semilla 42, cámara 1, posición (1,5; 1,5), mismo reloj y orientación para cada pareja. Se inspeccionaron el pasillo clásico y terror con linterna, la transición en una esquina, el suelo y la pared cercana. Comparacion.jpg recoge los fotogramas y Materiales.jpg muestra detalles de los seis PNG. Prueba en monitor físico Windows pendiente.
