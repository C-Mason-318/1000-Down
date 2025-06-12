# shrine_room.py
from room_types import Room
from OpenGL.GL import *
from Special_Room_Sprite_Objects import ShrineSpriteObject

class ShrineRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "shrine"
        self.has_shrine = True
        self.shrine_texture = self.load_shrine_sprite()
        self.shrine = ShrineSpriteObject(self.cx, self.cz, self.shrine_texture)
        
    def load_shrine_sprite(self):
        from PIL import Image
        import os

        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\Shrine_image.png"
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
