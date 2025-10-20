import os
from OpenGL.GL import *
from PIL import Image
from Special_Room_Sprite_Objects import MerchantSpriteObject, ShrineSpriteObject, SkillTreeTerminalSpriteObject, LevelCrystalObject
from room_types import Room

class HomeRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "home"
        self.frame_count = 16
        
        # Flags to track what's in the room
        self.has_merchant = True
        self.has_shrine = True
        self.has_skill_tree = True

        # Load all major features
        self.merchant_texture = self.load_merchant_sprite()
        self.skill_tree_terminal_texture = self.load_terminal_sprite()
        self.shrine_texture = self.load_shrine_sprite()
        self.level_crystal_texture = self.load_level_crystal_sprite()
        
        self.shrine = ShrineSpriteObject(self.cx + 7, self.cz, self.shrine_texture)
        self.skill_tree_terminal = SkillTreeTerminalSpriteObject(self.cx, self.cz + 7, self.skill_tree_terminal_texture)
        self.level_crystal = LevelCrystalObject(self.cx + 9, self.cz - 9, self.level_crystal_texture)

    def load_texture(self, path):
        if not os.path.exists(path):
            print(f"Texture not found at {path}")
            return 0

        img = Image.open(path)
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
        return tex_id

    def load_merchant_sprite(self):
        merchant_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\Merchant.png"
        texture_id = self.load_texture(merchant_path)
        self.merchant = MerchantSpriteObject(self.cx - 7, self.cz, texture_id, frame_count=self.frame_count)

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

    def load_terminal_sprite(self):
        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\The_skill_tree.png"

        if not os.path.exists(path):
            print(f"Skill tree texture not found at {path}")
            return 0

        img = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM)
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, int(tex_id))
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        return tex_id
    
    def load_level_crystal_sprite(self):
        path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\level crystal.png"

        if not os.path.exists(path):
            print(f"Level crystal texture not found at {path}")
            return 0

        img = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM)
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, int(tex_id))
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                    GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        return tex_id

    def draw(self):
        super().draw()