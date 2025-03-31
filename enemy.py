# enemy.py
from OpenGL.GL import *
import math
import random


class Enemy:
    def __init__(self, pos=(0, 1, 0), color=(1.0, 0.2, 0.2), speed=6):
        self.x, self.y, self.z = pos
        self.color = color
        self.speed = speed

    def update(self, dt, target_pos):
        # Simple chase behavior toward a player
        tx, _, tz = target_pos
        dx = tx - self.x
        dz = tz - self.z
        dist = math.sqrt(dx**2 + dz**2)

        if dist > 0.5:
            dx /= dist
            dz /= dist
            self.x += dx * self.speed * dt
            self.z += dz * self.speed * dt

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glColor3f(*self.color)
        glBegin(GL_QUADS)
        size = 1.5
        glVertex3f(-size, 0, -size)
        glVertex3f(size, 0, -size)
        glVertex3f(size, 0, size)
        glVertex3f(-size, 0, size)
        glEnd()
        glPopMatrix()
