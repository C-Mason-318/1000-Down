# enemies/tier_1/bug.py
from enemies.base_enemy import BaseEnemy
from OpenGL.GL import *

class Bug(BaseEnemy):
    def __init__(self, pos):
        super().__init__(pos, color=(1.0, 0.1, 0.1))  # Red square

    def draw(self):
        
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glColor3f(*self.color)
        size = 1.5
        glBegin(GL_QUADS)
        glVertex3f(-size, 0, -size)
        glVertex3f(size, 0, -size)
        glVertex3f(size, 0, size)
        glVertex3f(-size, 0, size)
        glEnd()
        glPopMatrix()