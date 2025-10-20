# objects/level_crystal.py
from OpenGL.GL import *
import level_tracker as LT

class LevelCrystalObject:
    def __init__(self, x, z, texture_id, width=3, height=6):
        self.x, self.z, self.y = x, z, 0
        self.texture_id = int(texture_id)   # passed in by HomeRoom
        self.width, self.height = width, height
        self.active = False
        self.target_level = LT.get_current_level()
        self._pulse_t = 0.0

    def update(self, dt):
        if self.active:
            self._pulse_t += dt

    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx, dy, dz = self.x - cam_x, self.y - cam_y, self.z - cam_z
        return (dx*dx + dy*dy + dz*dz) ** 0.5

    def draw(self):
        if not self.texture_id:
            return

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texture_id)

        glColor3f(1.0, 1.0, 1.0)

        x, y, z = self.x, self.y, self.z
        w, h = self.width, self.height

        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 1.0); glVertex3f(x - w, y,     z)
        glTexCoord2f(1.0, 1.0); glVertex3f(x + w, y,     z)
        glTexCoord2f(1.0, 0.0); glVertex3f(x + w, y + h, z)
        glTexCoord2f(0.0, 0.0); glVertex3f(x - w, y + h, z)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        