from OpenGL.GL import *
import os
from PIL import Image
from math import sqrt

class TreasureSpriteObject:
    def __init__(self, x, z, unopened_texture, opened_texture):
        self.x = x
        self.z = z
        self.y = 0
        self.unopened_texture = unopened_texture
        self.opened_texture = opened_texture
        print("Unopened texture ID:", self.unopened_texture)
        print("Opened texture ID:", self.opened_texture)
        self.treasure_opened = False

    def open_treasure(self):
        self.treasure_opened = True

    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dz = self.z - cam_z
        dy = self.y - cam_y
        return (dx*dx + dy*dy + dz*dz)

    def draw(self):
        texture = self.opened_texture if self.treasure_opened else self.unopened_texture
        if not texture:
            return

        #glEnable(GL_BLEND)
        #glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        #glDepthMask(GL_FALSE)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture)
        glColor4f(1, 1, 1, 1)

        size = 2.0
        x, y, z = self.x, 0.1, self.z

        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex3f(x - size, y, z - size)
        glTexCoord2f(1.0, 0.0); glVertex3f(x + size, y, z - size)
        glTexCoord2f(1.0, 1.0); glVertex3f(x + size, y + 3.0, z - size)
        glTexCoord2f(0.0, 1.0); glVertex3f(x - size, y + 3.0, z - size)
        glEnd()

        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)
        #glDisable(GL_BLEND)
        #glDepthMask(GL_TRUE)
