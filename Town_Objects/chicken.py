from utils import load_texture_from_image
from utils import swap_color  # adjust import as needed
from OpenGL.GL import *
import random
import math

class Chicken:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.base_y = 0.2  # Baseline height
        self.y = self.base_y

        # 🔁 Randomize color
       

        walking_sprite_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\chicken_walking.png"
        standing_sprite_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\chicken-1.png.png"
        

        self.walking_texture = load_texture_from_image(walking_sprite_path)
        self.standing_texture = load_texture_from_image(standing_sprite_path)

        self.frame = 0
        self.frame_duration = 0.08
        self.frame_timer = random.uniform(0.0, self.frame_duration)
        self.total_walking_frames = 5
        self.size = 5.0
        
        # 🐔 Movement variables
        self.vx = 0.0
        self.vz = 0.0
        self.move_timer = 0.0
        self.move_duration = random.uniform(1.0, 5.0)
        self.change_direction()

    def change_direction(self):
        angle = random.uniform(0, 2 * math.pi)
        speed = 4.0 + random.uniform(-2, 4)  # Random speed variation
        self.vx = math.cos(angle) * speed
        self.vz = math.sin(angle) * speed
        self.move_duration = random.uniform(1.0, 5.0)
        self.move_timer = 0.0

    def update(self, game_map, dt):
        # 🐔 Animate walking
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer = 0
            self.frame = (self.frame + 1) % self.total_walking_frames

        # 🐔 Attempt movement
        new_x = self.x + self.vx * dt
        new_z = self.z + self.vz * dt
        self.move_timer += dt

        if not game_map.is_blocked_by_wall(new_x, new_z):
            self.x = new_x
            self.z = new_z
        else:
            # Try sliding along X axis
            if not game_map.is_blocked_by_wall(self.x + self.vx * dt, self.z):
                self.x += self.vx * dt
            # Try sliding along Z axis
            elif not game_map.is_blocked_by_wall(self.x, self.z + self.vz * dt):
                self.z += self.vz * dt
            else:
                # Soft bounce back
                self.x -= self.vx * 0.2
                self.z -= self.vz * 0.2

        # 🧭 Time to change direction?
        if self.move_timer >= self.move_duration:
            self.change_direction()
            
    def draw(self):
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBindTexture(GL_TEXTURE_2D, self.walking_texture)
        
        tex_w = 1.0 / self.total_walking_frames
        u0 = self.frame * tex_w
        u1 = u0 + tex_w

        # Flip texture horizontally if moving left
        if self.vx < 0:
            u0, u1 = u1, u0

        w = self.size
        h = self.size
        y = self.y

        glColor4f(1, 1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1); glVertex3f(self.x - w / 2, y, self.z)
        glTexCoord2f(u1, 1); glVertex3f(self.x + w / 2, y, self.z)
        glTexCoord2f(u1, 0); glVertex3f(self.x + w / 2, y + h, self.z)
        glTexCoord2f(u0, 0); glVertex3f(self.x - w / 2, y + h, self.z)
        glEnd()

        glDisable(GL_BLEND)
        glDisable(GL_TEXTURE_2D)