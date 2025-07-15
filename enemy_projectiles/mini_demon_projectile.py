import math
from OpenGL.GL import *
from enemy_projectiles import enemy_globals

class MiniDemonProjectile:
    def __init__(self, x, y, z, target_pos, speed=8.0):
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
        
        texture_id = enemy_globals.MINIDEMON_PROJECTILE_TEXTURE

    def update(self, dt):
        if not self.active:
            return
        self.x += self.dir_x * self.speed * dt
        self.z += self.dir_z * self.speed * dt

    def draw(self):
        if not self.active:
            return

        texture = enemy_globals.MINIDEMON_PROJECTILE_TEXTURE
        if texture is None:
            return  # no texture loaded, skip draw

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture)
        glColor4f(1, 1, 1, 1)

        size = 0.7
        x, y, z = self.x, self.y - 0.5, self.z

        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex3f(x - size, y, z - size)
        glTexCoord2f(1.0, 0.0); glVertex3f(x + size, y, z - size)
        glTexCoord2f(1.0, 1.0); glVertex3f(x + size, y + size * 2, z - size)
        glTexCoord2f(0.0, 1.0); glVertex3f(x - size, y + size * 2, z - size)
        glEnd()

        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)