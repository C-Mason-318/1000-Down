# room_types.py
from room_types import Room
from OpenGL.GL import *
import time
from PIL import Image
import math

class MerchantRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "merchant"
        self.has_merchant = True
        self.load_merchant_sprite()
        self.frame_count = 16
        self.current_frame = 0
        self.frame_timer = 0.0
        self.frame_duration = 0.1
        self.dt = 0.016  # Assuming ~60 FPS for now

    def build_geometry(self, game_map):
        super().build_geometry(game_map)  # same as base for now
        # Add merchant logic: chest, stall, NPC placement, etc.

    def draw(self):
        super().draw()            # ✅ draw the VBO geometry
        self.draw_merchant(self.dt) 
    
    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.cx - cam_x
        dy = 0
        dz = self.cz - cam_z
        return math.sqrt(dx*dx + dy*dy + dz*dz)
        
    def load_merchant_sprite(self):
        img = Image.open(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Merchant.png")
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        self.merchant_texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, self.merchant_texture)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

        self.sprite_sheet_width = width
        self.sprite_sheet_height = height
        
    def draw_merchant(self, dt):
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer = 0
            self.current_frame = (self.current_frame + 1) % self.frame_count

        # ✅ ENABLE BLENDING
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        # ✅ DISABLE DEPTH WRITES so transparent parts don’t block future draws
        glDepthMask(GL_FALSE)

        # (optional depending on your scene)
        # glDisable(GL_DEPTH_TEST)  # ← only if you want it to render "on top" regardless of Z
        # glDisable(GL_LIGHTING)    # ← in case lighting messes up flat sprites
        # glDisable(GL_CULL_FACE)   # ← if backface culling hides quad

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.merchant_texture)

        u_per_frame = 1.0 / self.frame_count
        u0 = self.current_frame * u_per_frame
        u1 = u0 + u_per_frame
        v0, v1 = 0.0, 1.0

        x, y, z = self.cx, -0.8, self.cz

        size = 2.0
        glColor4f(1, 1, 1, 1)

        glBegin(GL_QUADS)
        glTexCoord2f(u0, v1); glVertex3f(x - size, y, z)
        glTexCoord2f(u1, v1); glVertex3f(x + size, y, z)
        glTexCoord2f(u1, v0); glVertex3f(x + size, y + size * 2, z)
        glTexCoord2f(u0, v0); glVertex3f(x - size, y + size * 2, z)
        glEnd()

        glDisable(GL_TEXTURE_2D)

        # ✅ RESTORE depth write state
        glDepthMask(GL_TRUE)

        # ✅ OPTIONAL: restore states you disabled earlier
        # glEnable(GL_DEPTH_TEST)
        # glEnable(GL_LIGHTING)
        # glEnable(GL_CULL_FACE)

        glDisable(GL_BLEND)  # optional: cleanup blending

