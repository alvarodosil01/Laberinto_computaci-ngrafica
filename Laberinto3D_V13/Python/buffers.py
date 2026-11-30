"""VBO estático con posición, normal y UV intercaladas, más un EBO de triángulos."""
import ctypes

import numpy as np
from OpenGL.GL import *

TIPOS_INDICE = {np.dtype(np.uint16): GL_UNSIGNED_SHORT, np.dtype(np.uint32): GL_UNSIGNED_INT}
BYTES_FLOAT = np.dtype(np.float32).itemsize


class MallaGL:
    def __init__(self, vertices, indices):
        self.n_indices = len(indices)
        self.tipo_gl = TIPOS_INDICE[indices.dtype]
        self.vbo = int(glGenBuffers(1))
        self.ebo = int(glGenBuffers(1))
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.nbytes, indices, GL_STATIC_DRAW)
        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0)

    def dibujar(self):
        stride = 8 * BYTES_FLOAT
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glEnableClientState(GL_VERTEX_ARRAY)
        glEnableClientState(GL_NORMAL_ARRAY)
        glEnableClientState(GL_TEXTURE_COORD_ARRAY)
        try:
            glVertexPointer(3, GL_FLOAT, stride, ctypes.c_void_p(0))
            glNormalPointer(GL_FLOAT, stride, ctypes.c_void_p(3 * BYTES_FLOAT))
            glTexCoordPointer(2, GL_FLOAT, stride, ctypes.c_void_p(6 * BYTES_FLOAT))
            glDrawElements(GL_TRIANGLES, self.n_indices, self.tipo_gl, ctypes.c_void_p(0))
        finally:
            glDisableClientState(GL_VERTEX_ARRAY)
            glDisableClientState(GL_NORMAL_ARRAY)
            glDisableClientState(GL_TEXTURE_COORD_ARRAY)
            glBindBuffer(GL_ARRAY_BUFFER, 0)
            glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0)

    def liberar(self):
        if self.vbo:
            glDeleteBuffers(2, [self.vbo, self.ebo])
            self.vbo = self.ebo = 0
