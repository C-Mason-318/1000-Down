# enemy.py
from OpenGL.GL import *
import math
import random
from PIL import Image
import pygame

def load_sprite_sheet(path):
        img = Image.open(path)
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)

        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

        return tex_id, width, height
    
class Enemy:
    def __init__(self, pos=(0, 1, 0), color=(1.0, 0.2, 0.2), speed=6):
        self.x, self.y, self.z = pos
        self.color = color
        self.speed = speed
        self.sprite_texture, self.sheet_width, self.sheet_height = load_sprite_sheet(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Slime.png")
        self.frame_count = 3
        self.current_frame = 0
        self.frame_timer = 0.0
        self.frame_duration = 0.2  # 0.2 seconds per frame

        
    

    def update(self, dt, target_pos):
        
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer -= self.frame_duration
            self.current_frame = (self.current_frame + 1) % self.frame_count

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
        glTranslatef(self.x, self.y - 5, self.z)

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.sprite_texture)
        glColor4f(1.0, 1.0, 1.0, 1.0)  # Full brightness

        # Horizontal frame slicing (3 columns, 1 row)
        frame_width = 1.0 / self.frame_count
        u0 = self.current_frame * frame_width
        u1 = u0 + frame_width

        v0 = 0.0
        v1 = 1.0

        size = 1.5
        glBegin(GL_QUADS)
        glTexCoord2f(u0, v1)
        glVertex3f(-size, 0, 0)  # Bottom left

        glTexCoord2f(u1, v1)
        glVertex3f(size, 0, 0)   # Bottom right

        glTexCoord2f(u1, v0)
        glVertex3f(size, size * 2, 0)  # Top right

        glTexCoord2f(u0, v0)
        glVertex3f(-size, size * 2, 0) # Top left
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glPopMatrix()


