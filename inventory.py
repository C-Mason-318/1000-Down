# inventory.py
import pygame
from OpenGL.GL import *

def clear_screen():
    glClearColor(0.16, 0.12, 0.08, 1.0)  # warm brownish background
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

def render_text(x, y, surface):
    surface = pygame.transform.flip(surface, False, True)
    texture_data = pygame.image.tostring(surface, "RGBA", True)
    width, height = surface.get_size()

    texture_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, int(texture_id))
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, texture_data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)

    glEnable(GL_TEXTURE_2D)
    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + width, y)
    glTexCoord2f(1, 1); glVertex2f(x + width, y + height)
    glTexCoord2f(0, 1); glVertex2f(x, y + height)
    glEnd()
    glDisable(GL_TEXTURE_2D)

    glDeleteTextures(int(texture_id))

def inventory_loop(screen):
    font = pygame.font.SysFont("arial", 40)
    clock = pygame.time.Clock()

    message = "Inventory (press B or ESC to return)"
    text_surface = font.render(message, True, (255, 255, 150))

    BUTTON_B = 1
    BUTTON_START = 7

    screen_w, screen_h = screen.get_size()

    while True:
        clear_screen()
        render_text(100, 100, text_surface)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == BUTTON_B or event.button == BUTTON_START:
                    return "back"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                    return "back"

        clock.tick(60)
