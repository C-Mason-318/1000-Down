
from math import sqrt
from utils import load_texture_from_image
from OpenGL.GL import *
import time
class CoinDrop:
    def __init__(self, x, z, value=1):
        self.x = x
        self.z = z
        self.y = 0.00
        self.value = value
        self.collected = False
        
        self.texture_id = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\money rotating.png")
        self.current_frame = 0
        self.total_frames = 8
        self.anim_speed = 0.1  # seconds per frame
        self.last_update_time = time.time()

    def check_pickup(self, player):
        dist = ((player.x - self.x)**2 + (player.z - self.z)**2)**0.5
        if dist < 1.5:  # within range to collect
            player.add_money(self.value)
            self.collected = True
            return True
        return False
    
    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dz = self.z - cam_z
        dy = self.y - cam_y
        return sqrt(dx*dx + dy*dy + dz*dz)
    
    def update(self):
        now = time.time()
        if now - self.last_update_time >= self.anim_speed:
            self.current_frame = (self.current_frame + 1) % self.total_frames
            self.last_update_time = now

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y + 2.05, self.z)

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texture_id)
        glColor3f(1, 1, 1)  # show true texture color

        # Calculate frame UVs
        frame_width = 1.0 / self.total_frames
        u0 = self.current_frame * frame_width
        u1 = u0 + frame_width

        size = 2.0  # adjust for your visual scale

        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1)
        glVertex3f(-size, -size, 0)  # left bottom

        glTexCoord2f(u1, 1)
        glVertex3f(size, -size, 0)   # right bottom

        glTexCoord2f(u1, 0)
        glVertex3f(size, size, 0)    # right top

        glTexCoord2f(u0, 0)
        glVertex3f(-size, size, 0)   # left top
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glPopMatrix()