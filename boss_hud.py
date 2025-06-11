#boss_hud.py

import pygame
from OpenGL.GL import *


def draw_boss_bar(screen, name, current_hp, max_hp, font):
    screen_width, screen_height = screen.get_size()
    bar_width = screen_width * 0.4  # 60% of screen width
    bar_height = 30
    x = (screen_width - bar_width) / 2
    y = 40

    ratio = max(0.0, min(current_hp / max_hp, 1.0))

    # OpenGL setup
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, screen_width, screen_height, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glDisable(GL_DEPTH_TEST)
    glDisable(GL_TEXTURE_2D)

    # Background bar (dark gray)
    glColor3f(0.2, 0.2, 0.2)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + bar_width, y)
    glVertex2f(x + bar_width, y + bar_height)
    glVertex2f(x, y + bar_height)
    glEnd()

    # Health fill (deep red)
    glColor3f(0.8, 0.1, 0.1)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + bar_width * ratio, y)
    glVertex2f(x + bar_width * ratio, y + bar_height)
    glVertex2f(x, y + bar_height)
    glEnd()

    # Boss name (centered above bar)
    name_surf = font.render(name, True, (255, 255, 255))
    name_tex = pygame.image.tostring(name_surf, "RGBA", True)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glRasterPos2f((screen_width - name_surf.get_width()) // 2, y - 28)
    glDrawPixels(name_surf.get_width(), name_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, name_tex)

    # Current HP text
    hp_text = f"{int(current_hp)} / {int(max_hp)}"
    hp_surf = font.render(hp_text, True, (255, 255, 255))
    hp_tex = pygame.image.tostring(hp_surf, "RGBA", True)

    glRasterPos2f((screen_width - hp_surf.get_width()) // 2, y + bar_height + 6)
    glDrawPixels(hp_surf.get_width(), hp_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, hp_tex)

    # Restore GL state
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)