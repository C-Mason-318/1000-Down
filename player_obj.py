from OpenGL.GL import *
from PIL import Image
import os
import math

class Player:
    def __init__(self, joystick, color=(1.0, 0.0, 0.0), start_pos=(0, 1, 0), texture_path=None):
        self.joystick = joystick
        self.color = color
        self.x, self.y, self.z = start_pos
        self.speed = 20
        self.facing_left = False
        self.health = 100
        self.invulnerable_timer = 0  # prevents instant repeat hits

        # ✅ Default texture path if none provided
        if texture_path is None:
            texture_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\Monkey_player-removebg-preview.png"

        self.texture = self.load_texture(texture_path)

    def load_texture(self, path):
        if not os.path.exists(path):
            print(f"⚠️ Texture file not found: {path}")
            return 0

        texture_surface = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM)
        img_data = texture_surface.convert("RGBA").tobytes()
        width, height = texture_surface.size

        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        print(f"✅ Loaded texture from: {path}")
        return texture_id

    def update(self, dt, game_map):
        move_x = self.joystick.get_axis(0)
        if move_x < -0.1:
            self.facing_left = True
        elif move_x > 0.1:
            self.facing_left = False
        move_z = self.joystick.get_axis(1)

        dx = move_x * self.speed * dt
        dz = move_z * self.speed * dt

        new_x = self.x + dx
        new_z = self.z + dz

        if not game_map.is_blocked_by_wall(new_x, new_z):
            self.x = new_x
            self.z = new_z
        else:
            # Try sliding along individual axes
            if not game_map.is_blocked_by_wall(self.x + dx, self.z):
                self.x += dx
            elif not game_map.is_blocked_by_wall(self.x, self.z + dz):
                self.z += dz
            else:
                # Optional soft bounce back (feels like "bump")
                self.x -= dx * 0.2
                self.z -= dz * 0.2

    def draw_circle(self, radius=1.5, segments=32):
        glPushMatrix()
        glTranslatef(self.x, 0.01, self.z)  # Slightly above floor to avoid z-fighting
        glBegin(GL_LINE_LOOP)
        glColor3f(*self.color)  # Use player color
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            glVertex3f(math.cos(angle) * radius, 0, math.sin(angle) * radius)
        glEnd()
        glPopMatrix()


    def draw(self):
        if not hasattr(self, "texture") or self.texture == 0:
            return  # Skip drawing if no texture loaded
        
        self.draw_circle()

        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texture)
        glColor3f(1, 1, 1)

        size = 1.5
        glBegin(GL_QUADS)
        if self.facing_left:
            glTexCoord2f(1, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(0, 0); glVertex3f( size, 0, 0)
            glTexCoord2f(0, 1); glVertex3f( size, size * 2, 0)
            glTexCoord2f(1, 1); glVertex3f(-size, size * 2, 0)
        else:
            glTexCoord2f(0, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(1, 0); glVertex3f( size, 0, 0)
            glTexCoord2f(1, 1); glVertex3f( size, size * 2, 0)
            glTexCoord2f(0, 1); glVertex3f(-size, size * 2, 0)
            
        glEnd()
        glDisable(GL_TEXTURE_2D)
        glPopMatrix()



