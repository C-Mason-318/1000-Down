from enemies.base_enemy import BaseEnemy
import math
from OpenGL.GL import glPushMatrix, glPopMatrix, glTranslatef, glEnable, glBindTexture, glColor4f, glBegin, glEnd, glTexCoord2f, glVertex3f, glDisable
from OpenGL.GL import GL_TEXTURE_2D, GL_QUADS
from OpenGL.GL import GL_BLEND, GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA
from OpenGL.GL import *

class Slime(BaseEnemy):
    def __init__(self, pos=(0, 1, 0)):
        super().__init__(
            pos=pos,
            texture_path=r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\Slime.png",
            health=70,
            speed=12.0,
            frame_count=3,
            frame_duration=0.2,
            size= 3.0
            )
      
    def draw(self):
        self.draw_shadow_circle()
        if not self.sprite_texture:
            return

        glPushMatrix()
        # 🟢 Shift slime down slightly (e.g., sitting on the ground)
        glTranslatef(self.x, self.y - 3.0, self.z)  # Adjust this offset as needed
        #glEnable(GL_BLEND)
        #glDisable(GL_DEPTH_TEST)
        #glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.sprite_texture)
        glColor3f(1, 1, 1)

        frame_width = 1.0 / self.frame_count
        u0 = self.current_frame * frame_width
        u1 = u0 + frame_width

        size = self.size
        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1.0); glVertex3f(-size, 0, 0)
        glTexCoord2f(u1, 1.0); glVertex3f(size, 0, 0)
        glTexCoord2f(u1, 0.0); glVertex3f(size, size * 2, 0)
        glTexCoord2f(u0, 0.0); glVertex3f(-size, size * 2, 0)
        glEnd()

        #glEnable(GL_DEPTH_TEST)
        #glDisable(GL_BLEND)
        glDisable(GL_TEXTURE_2D)
        glPopMatrix()
