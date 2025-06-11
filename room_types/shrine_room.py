# shrine_room.py
from room_types import Room
from OpenGL.GL import *

class ShrineRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "shrine"
        self.has_shrine = True  # Logic flag for interaction/FX
        self.shrine_texture = self.load_shrine_sprite()
        
    def load_shrine_sprite(self):
        from PIL import Image
        import os

        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\Shrine_image.png"
        if not os.path.exists(path):
            print(f"Shrine texture not found at {path}")
            return 0

        img = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM)
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, int(tex_id))
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        return tex_id

    def draw(self):
        super().draw()
        self.draw_shrine()
        
    def draw_shrine(self):
        
        if self.has_shrine and self.shrine_texture:
            glPushAttrib(GL_ALL_ATTRIB_BITS)
            glPushMatrix()

            glEnable(GL_DEPTH_TEST)
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.shrine_texture)

            glColor4f(1.0, 1.0, 1.0, 1.0)  # Full alpha

            size = 2.0
            x, z = self.cx, self.cz

            glBegin(GL_QUADS)
            glTexCoord2f(0.0, 0.0); glVertex3f(x - size, 0.1, z - size)
            glTexCoord2f(1.0, 0.0); glVertex3f(x + size, 0.1, z - size)
            glTexCoord2f(1.0, 1.0); glVertex3f(x + size, 3.5, z - size)
            glTexCoord2f(0.0, 1.0); glVertex3f(x - size, 3.5, z - size)
            glEnd()

            glBindTexture(GL_TEXTURE_2D, 0)
            glDisable(GL_TEXTURE_2D)
            glDisable(GL_BLEND)

            glPopMatrix()
            glPopAttrib()

