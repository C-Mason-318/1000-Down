import math
from math import sqrt
from OpenGL.GL import *
from utils import load_texture_from_image

class ExpOrb:
    def __init__(self, x, z, exp_amount=1):
        self.x = x
        self.z = z
        self.y = 0.00
        self.exp_amount = exp_amount
        self.collected = False
        self.texture_id = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\exp orb in game.png")

    def check_pickup(self, player):
        dist = ((player.x - self.x)**2 + (player.z - self.z)**2)**0.5
        if dist < 1.5 and not player.dead:
            player.exp = getattr(player, 'exp', 0) + self.exp_amount  # fallback if 'exp' isn't initialized
            self.collected = True
            return True
        return False
    
    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dz = self.z - cam_z
        dy = self.y - cam_y
        return sqrt(dx*dx + dy*dy + dz*dz)

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, 2.05, self.z)

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texture_id)  # make sure you assigned self.texture_id earlier

        glColor3f(1, 1, 1)  # set to white to show true texture color

        size = 2.0  # adjust size as needed

        glBegin(GL_QUADS)
        glTexCoord2f(0, 1)
        glVertex3f(-size, -size, 0)  # left bottom

        glTexCoord2f(1, 1)
        glVertex3f(size, -size, 0)   # right bottom

        glTexCoord2f(1, 0)
        glVertex3f(size, size, 0)    # right top

        glTexCoord2f(0, 0)
        glVertex3f(-size, size, 0)   # left top
        glEnd()

        glDisable(GL_TEXTURE_2D)

        glPopMatrix()