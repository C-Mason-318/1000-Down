# enemies/tier_1/goblin.py
from enemies.base_enemy import BaseEnemy
from OpenGL.GL import *

class Goblin(BaseEnemy):
    def __init__(self, pos):
        super().__init__(pos, color=(0.2, 0.8, 1.0))  # Light blue square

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