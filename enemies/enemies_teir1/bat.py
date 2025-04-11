from enemies.base_enemy import BaseEnemy
from OpenGL.GL import *
from PIL import Image
import os
import time
import math

class Bat(BaseEnemy):
    def __init__(self, pos):
        super().__init__(pos, color=(1.0, 0.1, 0.1))  # Red tint if needed

        self.size = 2.5
        self.frame = 0
        self.anim_timer = 0
        self.anim_speed = 0.1  # Adjust to control wing flap speed
        self.frame_count = 5
        self.facing_left = False

        self.last_update_time = time.time()

        # 👇 Replace this with your actual path to the 5-frame PNG
        self.fly_texture = self.load_texture(
            r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\bat.png"
        )

    def load_texture(self, path):
        if not os.path.exists(path):
            print(f"⚠️ Bat sprite missing: {path}")
            return 0

        image = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM).convert("RGBA")
        img_data = image.tobytes()
        width, height = image.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        return tex_id

    def update_animation(self, dt):
        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            self.frame = (self.frame + 1) % self.frame_count

    def update(self, dt, target_pos):
        if self.dead:
            return

        # Optional: hover animation (like flapping up/down)
        self.y = 1.5 + math.sin(time.time() * 5) * 0.2

        tx, _, tz = target_pos
        dx = tx - self.x
        dz = tz - self.z
        dist = math.sqrt(dx**2 + dz**2)

        self.facing_left = dx < 0

        # Optional aggro logic can go here

        self.update_animation(dt)

    def draw(self):
        self.draw_shadow_circle()

        current_time = time.time()
        dt = current_time - self.last_update_time
        self.last_update_time = current_time
        self.update_animation(dt)

        u_per_frame = 1.0 / self.frame_count
        u0 = self.frame * u_per_frame
        u1 = u0 + u_per_frame

        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.fly_texture)
        glColor3f(1, 1, 1)

        size = self.size
        glBegin(GL_QUADS)
        if self.facing_left:
            glTexCoord2f(u1, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(u0, 0); glVertex3f(size, 0, 0)
            glTexCoord2f(u0, 1); glVertex3f(size, size * 2, 0)
            glTexCoord2f(u1, 1); glVertex3f(-size, size * 2, 0)
        else:
            glTexCoord2f(u0, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(u1, 0); glVertex3f(size, 0, 0)
            glTexCoord2f(u1, 1); glVertex3f(size, size * 2, 0)
            glTexCoord2f(u0, 1); glVertex3f(-size, size * 2, 0)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glPopMatrix()