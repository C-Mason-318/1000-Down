from OpenGL.GL import *
import math
from math import sqrt

class TrapGateSpriteObject:
    def __init__(self, x, z, orientation, up_texture, static_texture, down_texture, frame_count=8):
        self.x = x
        self.z = z
        self.y = 0  # adjust vertical offset as needed
        self.orientation = orientation  # default orientation, can be "NS" or "EW"
        
        # Textures for each state
        self.gate_up_texture = up_texture
        self.gate_static_texture = static_texture
        self.gate_down_texture = down_texture

        self.frame_count = frame_count
        self.current_frame = 0
        self.frame_timer = 0.0
        self.frame_duration = 0.1  # seconds per frame

        # Possible states: "void", "up", "static", "down"
        self.gate_state = "void"
        self.set_end_flag = False  # Flag to indicate if the gate has reached the end of its animation

    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dz = self.z - cam_z
        dy = self.y - cam_y
        return sqrt(dx*dx + dy*dy + dz*dz)

    def update(self, dt):
        if self.gate_state in ["up", "down"]:
            self.frame_timer += dt
            if self.frame_timer >= self.frame_duration:
                self.frame_timer = 0
                self.current_frame += 1
                if self.current_frame >= self.frame_count:
                    if self.gate_state == "up":
                        self.gate_state = "static"  # reached top
                    elif self.gate_state == "down":
                        self.gate_state = "void"  # finished descending
                        self.set_end_flag == True
                    self.current_frame = 0

    def draw(self):
        
        if self.gate_state == "void":
            return

        # Select texture and calculate UVs appropriately
        if self.gate_state == "static":
            texture = self.gate_static_texture
            u0 = 0.0
            u1 = 1.0
        elif self.gate_state == "up":
            texture = self.gate_up_texture
            frame_width = 1.0 / self.frame_count
            u0 = self.current_frame * frame_width
            u1 = u0 + frame_width
        elif self.gate_state == "down":
            texture = self.gate_down_texture
            frame_width = 1.0 / self.frame_count
            u0 = self.current_frame * frame_width
            u1 = u0 + frame_width
        else:
            return

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture)
        glColor4f(1, 1, 1, 1)

        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)

        if self.orientation == "EW":
            glRotatef(90, 0, 1, 0)

        size = 4
        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1.0); glVertex3f(-size/2, 0, 0)
        glTexCoord2f(u1, 1.0); glVertex3f(size/2, 0, 0)
        glTexCoord2f(u1, 0.0); glVertex3f(size/2, size * 2, 0)
        glTexCoord2f(u0, 0.0); glVertex3f(-size/2, size * 2, 0)
        glEnd()

        glPopMatrix()
        glDisable(GL_TEXTURE_2D)

    def trigger_up(self):
        self.gate_state = "up"
        self.current_frame = 0
        self.frame_timer = 0

    def trigger_down(self):
        self.gate_state = "down"
        self.current_frame = 0
        self.frame_timer = 0

    def set_static(self):
        self.gate_state = "static"

    def clear(self):
        self.gate_state = "void"