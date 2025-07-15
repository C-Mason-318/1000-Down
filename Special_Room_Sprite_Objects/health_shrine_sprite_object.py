
from OpenGL.GL import *
import math
from math import sqrt

class HealthShrineSpriteObject:
    def __init__(self, x, z, texture_id, texture_id_2, texture_id_3, frame_count=10):
        self.x = x
        self.z = z
        self.y = -0.8  # slight vertical offset
        self.health_shrine_texture = texture_id
        self.health_shrine_exhausting_texture = texture_id_2
        self.health_shrine_exhausted_texture = texture_id_3
        self.frame_count = frame_count
        self.frame_count_exhausting = 4
        self.current_frame = 0
        self.frame_timer = 0.0
        self.frame_duration = 0.1  # seconds per frame
        self.mass_heal_used = False
        self.end_update = False
        
    def mass_heal(self, players):
        if self.mass_heal_used == False:
            self.mass_heal_used = True
            for player in players:
                if player.health < player.max_hp:
                    player.health = player.max_hp
                

    def update(self, dt):
        if self.mass_heal_used:
            self.exhausting_update(dt)
        else:
            self.frame_timer += dt
            if self.frame_timer >= self.frame_duration:
                self.frame_timer = 0
                self.current_frame = (self.current_frame + 1) % self.frame_count
            
    def exhausting_update(self, dt):
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer = 0
            if self.current_frame >= 2:
                self.end_update = True
            self.current_frame = (self.current_frame + 1) % self.frame_count_exhausting
            

    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dz = self.z - cam_z
        dy = self.y - cam_y
        return sqrt(dx*dx + dy*dy + dz*dz)

    def draw(self):
        glEnable(GL_TEXTURE_2D)
        if self.end_update:
            glBindTexture(GL_TEXTURE_2D, self.health_shrine_exhausted_texture)
        
        self.frame_timer += 0.016  # or whatever timestep you use
        
        if self.mass_heal_used and not self.end_update:
            glBindTexture(GL_TEXTURE_2D, self.health_shrine_exhausting_texture)
            u_per_frame = 1.0 / self.frame_count_exhausting
            u0 = self.current_frame * u_per_frame
            u1 = u0 + u_per_frame
        
        if not self.mass_heal_used and not self.end_update:
            glBindTexture(GL_TEXTURE_2D, self.health_shrine_texture)
            u_per_frame = 1.0 / self.frame_count
            u0 = self.current_frame * u_per_frame
            u1 = u0 + u_per_frame    
        
        if not self.end_update and (self.frame_timer >= self.frame_duration):
            self.frame_timer = 0
            self.current_frame = (self.current_frame + 1) % self.frame_count

        #glEnable(GL_BLEND)
        #glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        #glDepthMask(GL_FALSE)
        glColor3f(1, 1, 1)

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