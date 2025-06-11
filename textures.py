from OpenGL.GL import *
from PIL import Image

def load_texture(path):
    image = Image.open(path).convert("RGBA")
    width, height = image.size
    img_data = image.tobytes()

    texture_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, img_data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    return texture_id

def load_floor_textures():
    return [
        load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\floor tiles\dungeon tiles\Dungeon tile1.png"),
        load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\floor tiles\dungeon tiles\Dungeon tile2.png"),
        load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\floor tiles\dungeon tiles\Dungeon tile3.png"),
        load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\floor tiles\dungeon tiles\Dungeon tile4.png"),
    ]
    
def load_wall_textures():
    return [
        load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\wall tiles\walls_actual_1.png"),
        load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\wall tiles\walls_actual_2.png"),
        load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\wall tiles\walls_actual_3.png"),
        load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\wall tiles\walls_actual_4.png"),
        load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\wall tiles\walls_actual_5.png"),
    ]