# enemy_projectiles/projectile_loader.py

from OpenGL.GL import *
from PIL import Image
import os

def load_projectile_texture(path):
    """
    Loads an image as an OpenGL texture and returns its texture ID.
    """
    if not os.path.exists(path):
        print(f"⚠️ Texture not found at path: {path}")
        return None

    img = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM)
    img_data = img.convert("RGBA").tobytes()
    width, height = img.size

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    print(f"✅ Loaded projectile texture from {path} with ID {tex_id}")
    return tex_id