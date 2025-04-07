from OpenGL.GL import *
from PIL import Image

def load_sprite_sheet(path):
    """
    Loads a sprite sheet texture from the given file path and returns:
    - texture ID
    - width
    - height
    """
    img = Image.open(path)
    img_data = img.convert("RGBA").tobytes()
    width, height = img.size

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)

    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
    glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

    print(f"✅ Loaded texture from: {path}")
    return tex_id, width, height
