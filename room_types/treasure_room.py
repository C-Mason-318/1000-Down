# treasure_room.py
from room_types import Room
from OpenGL.GL import *
from PIL import Image
import os
from Special_Room_Sprite_Objects.treasure_sprite_object import TreasureSpriteObject

class TreasureRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "treasure"
        self.treasure_opened = False  # Logic flag for later
        unopened_texture = self.load_treasure_sprite()
        opened_texture = self.load_glow_sprite()
        self.treasure_sprite = TreasureSpriteObject(self.cx, self.cz, unopened_texture, opened_texture)
        
    def load_glow_sprite(self):
        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\treasure-2.png"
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
        
    def load_treasure_sprite(self):
        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\treasure-1.png"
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
        if self.treasure_sprite:
            self.treasure_sprite.open_treasure()
        
    def draw(self):
        super().draw()
