# treasure_room.py
from room_types import Room
from OpenGL.GL import *
from PIL import Image
import os

class TreasureRoom(Room):
    def __init__(self, width, height, floor_textures, center):
        super().__init__(width, height, floor_textures, center)
        self.type = "treasure"
        self.treasure_opened = False  # Logic flag for later
        self.sprite_texture = self.load_treasure_sprite()
        
    def load_treasure_sprite(self):
        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\treasure-1.png"
        if not os.path.exists(path):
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

    def build_geometry(self, game_map):
        super().build_geometry(game_map)
        
    def open_treasure(self):
        self.treasure_opened = True
        print("treasure opened!")

    def draw_treasure(self, dt):
        if not self.sprite_texture:
            return

        glPushAttrib(GL_ALL_ATTRIB_BITS)
        glPushMatrix()

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.sprite_texture)
        glColor4f(1.0, 1.0, 1.0, 1.0)

        size = 2.0
        x, z = self.cx, self.cz

        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex3f(x - size, 0.1, z - size)
        glTexCoord2f(1.0, 0.0); glVertex3f(x + size, 0.1, z - size)
        glTexCoord2f(1.0, 1.0); glVertex3f(x + size, 3.0, z - size)
        glTexCoord2f(0.0, 1.0); glVertex3f(x - size, 3.0, z - size)
        glEnd()

        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)

        glPopMatrix()
        glPopAttrib()

        
