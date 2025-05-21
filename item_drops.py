import random
from OpenGL.GL import *

class ItemDrop:
    def __init__(self, x, z, category, texture):
        self.x = x
        self.z = z
        self.y = 0.2  # Slightly above ground
        self.category = category
        self.texture = texture
        self.size = 1.0  # visual scale
        self.collected = False

    def draw(self):
        if self.collected:
            return
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glBindTexture(GL_TEXTURE_2D, self.texture)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glColor3f(1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex3f(-self.size, 0, -self.size)
        glTexCoord2f(1, 0); glVertex3f(self.size, 0, -self.size)
        glTexCoord2f(1, 1); glVertex3f(self.size, 0, self.size)
        glTexCoord2f(0, 1); glVertex3f(-self.size, 0, self.size)
        glEnd()

        glPopMatrix()

    def try_pickup(self, player):
        dx = player.x - self.x
        dz = player.z - self.z
        dist = (dx**2 + dz**2)**0.5
        if dist < 2.0 and not self.collected:
            player.inventory.append(self.category)
            self.collected = True
