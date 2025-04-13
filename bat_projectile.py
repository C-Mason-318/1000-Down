import math
from OpenGL.GL import glColor3f, glBegin, glEnd, glVertex3f, GL_QUADS

class BatProjectile:
    def __init__(self, x, y, z, target_pos, speed=10.0):
        self.x = x
        self.y = y
        self.z = z
        self.speed = speed
        self.active = True

        tx, _, tz = target_pos
        dx = tx - x
        dz = tz - z
        dist = math.sqrt(dx**2 + dz**2)
        self.dir_x = dx / dist
        self.dir_z = dz / dist

    def update(self, dt):
        if not self.active:
            return
        self.x += self.dir_x * self.speed * dt
        self.z += self.dir_z * self.speed * dt

    def draw(self):
        size = 0.3
        glColor3f(1.0, 0.0, 0.0)  # Red square

        glBegin(GL_QUADS)
        glVertex3f(self.x - size, self.y, self.z - size)
        glVertex3f(self.x + size, self.y, self.z - size)
        glVertex3f(self.x + size, self.y, self.z + size)
        glVertex3f(self.x - size, self.y, self.z + size)
        glEnd()