# portal.py
from OpenGL.GL import *
import math

class Portal:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.radius = 2.0

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, 0.2, self.z)
        glColor4f(0.4, 0.8, 1.0, 0.8)
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0, 0)
        for i in range(33):
            angle = i / 32 * 2 * 3.14159
            glVertex3f(self.radius * math.cos(angle), 0, self.radius * math.sin(angle))
        glEnd()
        glPopMatrix()

    def is_near(self, player):
        dx = self.x - player.x
        dz = self.z - player.z
        return math.sqrt(dx**2 + dz**2) < self.radius
