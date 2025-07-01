
from OpenGL.GL import *
import math
from math import sqrt

class HealthShrineSpriteObject:
    def __init__(self, x, z, texture_id, frame_count=10):
        self.x = x
        self.z = z
        self.y = -0.8  # slight vertical offset
        self.health_shrine_texture = texture_id
        self.frame_count = frame_count
        self.current_frame = 0
        self.frame_timer = 0.0
        self.frame_duration = 0.1  # seconds per frame
        self.mass_heal_used = False
        
    def mass_heal(self, players):
        if self.mass_heal_used == False:
            self.mass_heal_used = True
            for player in players:
                if player.health < player.max_hp:
                    player.health = player.max_hp
                

    def update(self, dt):
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer = 0
            self.current_frame = (self.current_frame + 1) % self.frame_count

    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dz = self.z - cam_z
        dy = self.y - cam_y
        return sqrt(dx*dx + dy*dy + dz*dz)

    def draw(self):
        self.frame_timer += 0.016  # or whatever timestep you use
        if self.frame_timer >= self.frame_duration:
            self.frame_timer = 0
            self.current_frame = (self.current_frame + 1) % self.frame_count

        #glEnable(GL_BLEND)
        #glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        #glDepthMask(GL_FALSE)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.health_shrine_texture)
        glColor3f(1, 1, 1)

        u_per_frame = 1.0 / self.frame_count
        u0 = self.current_frame * u_per_frame
        u1 = u0 + u_per_frame

        size = 2.0
        x, y, z = self.x, 0, self.z

        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1.0); glVertex3f(x - size, y, z)
        glTexCoord2f(u1, 1.0); glVertex3f(x + size, y, z)
        glTexCoord2f(u1, 0.0); glVertex3f(x + size, y + size * 2, z)
        glTexCoord2f(u0, 0.0); glVertex3f(x - size, y + size * 2, z)
        glEnd()

        #glDepthMask(GL_TRUE)
        glDisable(GL_TEXTURE_2D)
        #glDisable(GL_BLEND)