# room_types.py
from room_types import Room
from OpenGL.GL import *
import time
from PIL import Image
import math

from Special_Room_Sprite_Objects import MerchantSpriteObject

class MerchantRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "merchant"
        self.has_merchant = True
        self.frame_count = 16
        self.load_merchant_sprite()

    def load_merchant_sprite(self):
        img = Image.open(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\Merchant.png")
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

        # 🧠 Center of the room
        self.merchant = MerchantSpriteObject(self.cx, self.cz, texture_id, frame_count=self.frame_count)

    def draw(self):
        super().draw() 
        

