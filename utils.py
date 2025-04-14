from OpenGL.GL import *
import pygame
from PIL import Image

def draw_texture_quad(texture_id, x, y, width, height):
    """Draws a persistent OpenGL texture (ID) at position (x, y) in ortho space."""
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture_id)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + width, y)
    glTexCoord2f(1, 1); glVertex2f(x + width, y + height)
    glTexCoord2f(0, 1); glVertex2f(x, y + height)
    glEnd()

    glDisable(GL_TEXTURE_2D)

def load_texture_from_image(path):
    """Loads an image file and returns an OpenGL texture ID."""
    image = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM).convert("RGBA")
    image = image.transpose(Image.FLIP_TOP_BOTTOM)  # Flip the image vertically for OpenGL
    image_data = image.tobytes()
    width, height = image.size

    texture_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, image_data)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    return texture_id  # ✅ This is what you'll store as entry["icon"]