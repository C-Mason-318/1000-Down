from OpenGL.GL import *
import pygame

def fade_screen(screen, fade_in=False, speed=5):
    width, height = screen.get_size()
    alpha = 255 if fade_in else 0
    step = -speed if fade_in else speed

    clock = pygame.time.Clock()

    while (fade_in and alpha > 0) or (not fade_in and alpha < 255):
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBegin(GL_QUADS)
        glColor4f(0, 0, 0, alpha / 255.0)
        glVertex2f(0, 0)
        glVertex2f(width, 0)
        glVertex2f(width, height)
        glVertex2f(0, height)
        glEnd()
        glDisable(GL_BLEND)

        pygame.display.flip()
        clock.tick(60)
        alpha += step