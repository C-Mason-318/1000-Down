# health_room.py
from room_types import Room
from OpenGL.GL import *
from Special_Room_Sprite_Objects import HealthShrineSpriteObject

class HealthRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "health room"
        self.has_health_shrine = True
        self.shrine_texture = self.load_health_shrine_sprite()
        self.shrine_exhausting_texture = self.load_health_shrine_exhausting_sprite()
        self.shrine_exhausted_texture = self.load_health_shrine_exhausted_sprite()
        self.healthshrine = HealthShrineSpriteObject(self.cx, self.cz, self.shrine_texture, self.shrine_exhausting_texture, self.shrine_exhausted_texture)
        
        
    def load_health_shrine_sprite(self):
        from PIL import Image
        import os

        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\health room shrine.png"
        if not os.path.exists(path):
            print(f"Shrine texture not found at {path}")
            return 0

        img = Image.open(path)
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, int(tex_id))
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        return tex_id
    
    def load_health_shrine_exhausting_sprite(self):
        from PIL import Image
        import os

        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\health room shrine exhausted.png"
        if not os.path.exists(path):
            print(f"Shrine exhausting texture not found at {path}")
            return 0

        img = Image.open(path)
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, int(tex_id))
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        return tex_id
    
    def load_health_shrine_exhausted_sprite(self):
        from PIL import Image
        import os

        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\health room shrine exhausted final frame.png"
        if not os.path.exists(path):
            print(f"Shrine exhausted texture not found at {path}")
            return 0

        img = Image.open(path)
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