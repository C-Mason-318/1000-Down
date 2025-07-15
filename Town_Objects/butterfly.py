from utils import load_texture_from_image
from utils import swap_color  # adjust import as needed
from OpenGL.GL import *
import random
import math

class Butterfly:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.base_y = 0.2  # Baseline height
        self.y = self.base_y

        # 🔁 Randomize color
        original_color=(210, 117, 218)  # replace this with the pixel color you want to swap

        new_color = tuple(random.randint(60, 255) for _ in range(3))  # random pastel-ish RGB

        sprite_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\pinkButterfly3.png"
        swapped_path = swap_color(sprite_path, original_color, new_color)

        self.texture = load_texture_from_image(swapped_path)

        self.frame = random.randint(2, 14)
        self.frame_duration = 0.08
        self.frame_timer = random.uniform(0.0, self.frame_duration)
        self.total_frames = 15
        self.size = 2.0
        
        # 🧭 Movement variables
        self.vx = 0.0
        self.vz = 0.0
        self.move_timer = 0.0
        self.move_duration = random.uniform(1.0, 5.0)
        self.change_direction()

        # For sinusoidal bobbing
        self.bob_timer = random.uniform(0, math.pi * 2)  # random phase offset
        self.facing_angle = 0.0 
        
    def change_direction(self):
        angle = random.uniform(0, 2 * math.pi)
        speed = 1.0 + random.uniform(-0.5, 0.5)  # Random speed variation
        self.vx = math.cos(angle) * speed
        self.vz = math.sin(angle) * speed
        self.facing_angle = angle  # 🧭 store angle for rendering
        self.move_duration = random.uniform(1.0, 5.0)
        self.move_timer = 0.0

    def update(self, dt):
        # Animation
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer = 0
            self.frame = (self.frame + 1) % self.total_frames

        # Movement
        self.x += self.vx * dt
        self.z += self.vz * dt
        self.move_timer += dt
        if self.move_timer >= self.move_duration:
            self.change_direction()

        # Y-axis bobbing
        self.bob_timer += dt * 2  # controls speed of bobbing
        self.y = self.base_y + 0.15 * math.sin(self.bob_timer)

    def draw(self):
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBindTexture(GL_TEXTURE_2D, self.texture)

        tex_w = 1.0 / self.total_frames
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