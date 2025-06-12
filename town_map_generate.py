import math
from OpenGL.GL import *
from utils import load_texture_from_image


class TownMap:
    def __init__(self):
        self.rooms = []  # Optional if you want modular town parts
        self.portal_zone = (10, 10)  # Coordinates of dungeon portal
        self.portal_radius = 3.5
        self.ground_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\Town.png")
        
    def is_blocked_by_wall(self, x, z):
    # Later you can add buildings, trees, fences etc.
    # For now, we allow full freedom of movement.
        return False

    def draw(self):
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.ground_texture)

        size = 50  # Width/height of the ground in world units
        glColor3f(1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex3f(-size, 0, -size)
        glTexCoord2f(1, 0); glVertex3f( size, 0, -size)
        glTexCoord2f(1, 1); glVertex3f( size, 0,  size)
        glTexCoord2f(0, 1); glVertex3f(-size, 0,  size)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        self.draw_portal()

    def draw_portal(self):
        glColor4f(0.6, 0.3, 1.0, 0.6)
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(*self.portal_zone, 0.1)
        for i in range(32 + 1):
            angle = 2 * math.pi * i / 32
            x = self.portal_zone[0] + math.cos(angle) * self.portal_radius
            z = self.portal_zone[1] + math.sin(angle) * self.portal_radius
            glVertex3f(x, 0.1, z)
        glEnd()

    def is_all_players_in_portal(self, players):
        count = 0
        for p in players:
            dx = p.x - self.portal_zone[0]
            dz = p.z - self.portal_zone[1]
            if math.sqrt(dx ** 2 + dz ** 2) <= self.portal_radius:
                count += 1
        return count == len([p for p in players if not p.dead])