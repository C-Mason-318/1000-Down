from OpenGL.GL import *
import os
from PIL import Image
from math import sqrt

class SkillTreeTerminalSpriteObject:
    def __init__(self, x, z, texture_id):
        self.x = x
        self.z = z
        self.y = 0
        self.texture_id = texture_id

    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dy = self.y - cam_y  # assuming you want the midpoint
        dz = self.z - cam_z
        return sqrt(dx*dx + dy*dy + dz*dz)

    def draw(self):
        if not self.texture_id:
            return

        glPushAttrib(GL_ALL_ATTRIB_BITS)
        glPushMatrix()

        #glEnable(GL_BLEND)
        #glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        #glDepthMask(GL_FALSE)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texture_id)

        glColor4f(1.0, 1.0, 1.0, 1.0)

        size = 2.0
        x, y, z = self.x, 0, self.z - 1

        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex3f(x - size, y, z)
        glTexCoord2f(1.0, 0.0); glVertex3f(x + size, y, z)
        glTexCoord2f(1.0, 1.0); glVertex3f(x + size, y + size * 2, z)
        glTexCoord2f(0.0, 1.0); glVertex3f(x - size, y + size * 2, z)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        #glDisable(GL_BLEND)
        #glDepthMask(GL_TRUE)

        glPopMatrix()
        glPopAttrib()