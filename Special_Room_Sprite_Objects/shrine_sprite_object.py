# shrine_sprite_object.py
from OpenGL.GL import *
from PIL import Image
import os
from math import sqrt

class ShrineSpriteObject:
    def __init__(self, cx, cz, texture_id):
        self.cx = cx
        self.cz = cz
        self.cy = 0
        self.texture_id = texture_id

    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.cx - cam_x
        dz = self.cz - cam_z
        dy = self.cy - cam_y
        return sqrt(dx*dx + dy*dy + dz*dz)

    def draw(self):

        #glEnable(GL_BLEND)
        #glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        #glDepthMask(GL_FALSE)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texture_id)

        glColor3f(1, 1, 1)

        size = 2.0
        x, z = self.cx, self.cz

        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex3f(x - size, 0.1, z - size)
        glTexCoord2f(1.0, 0.0); glVertex3f(x + size, 0.1, z - size)
        glTexCoord2f(1.0, 1.0); glVertex3f(x + size, 3.5, z - size)
        glTexCoord2f(0.0, 1.0); glVertex3f(x - size, 3.5, z - size)
        glEnd()

        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)
        #glDepthMask(GL_TRUE)
        #glDisable(GL_BLEND)