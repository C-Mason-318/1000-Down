from OpenGL.GL import *
import pygame

def draw_texture_quad(surface, x, y, width=None, height=None):
    """Draws a Pygame surface as a textured quad in OpenGL at 2D position (x, y) in ortho space."""

    # Scale surface if needed
    if width and height:
        surface = pygame.transform.scale(surface, (width, height))
        surface = pygame.transform.flip(surface, False, True)  # Flip Y-axis for OpenGL

    image_data = pygame.image.tostring(surface, "RGBA", True)
    w, h = surface.get_size()

    # Generate OpenGL texture
    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, int(tex_id))
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, image_data)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    glEnable(GL_TEXTURE_2D)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    # Draw quad
    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + w, y)
    glTexCoord2f(1, 1); glVertex2f(x + w, y + h)
    glTexCoord2f(0, 1); glVertex2f(x, y + h)
    glEnd()

    glDisable(GL_TEXTURE_2D)
    glDeleteTextures([tex_id])
