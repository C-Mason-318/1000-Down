import pygame
from OpenGL.GL import *

def draw_health_hud(players, screen, font, coin_image, exp_image):
    screen_width, screen_height = screen.get_width(), screen.get_height()

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, screen_width, screen_height, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glDisable(GL_DEPTH_TEST)
    glDisable(GL_TEXTURE_2D)

    bar_width = screen_width // 6
    bar_height = screen_height // 30
    padding = 10
    name_height = 20

    for i, player in enumerate(players):
        name = player.name
        current = int(player.health)
        maximum = int(getattr(player, "max_hp", 0))
        ratio = max(0, min(current / maximum, 1.0))

        if i == 0:
            x, y = padding, padding
        elif i == 1:
            x, y = screen_width - bar_width - padding - 30, padding
        elif i == 2:
            x, y = padding, screen_height - bar_height - name_height - padding
        elif i == 3:
            x, y = screen_width - bar_width - padding - 30, screen_height - bar_height - name_height - padding
        else:
            continue

        # Draw background bar
        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + bar_width, y)
        glVertex2f(x + bar_width, y + bar_height)
        glVertex2f(x, y + bar_height)
        glEnd()

        # Draw health bar
        glColor3f(0.8, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + bar_width * ratio, y)
        glVertex2f(x + bar_width * ratio, y + bar_height)
        glVertex2f(x, y + bar_height)
        glEnd()

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        # Name and HP
        name_surf = font.render(name, True, (255, 255, 255))
        name_tex = pygame.image.tostring(name_surf, "RGBA", True)
        glRasterPos2f(x, y - 5)
        glDrawPixels(name_surf.get_width(), name_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, name_tex)

        hp_surf = font.render(f"{current} / {maximum}", True, (255, 255, 255))
        hp_tex = pygame.image.tostring(hp_surf, "RGBA", True)
        glRasterPos2f(x + 4, y + bar_height + 2)
        glDrawPixels(hp_surf.get_width(), hp_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, hp_tex)

        # Coin + wallet
        wallet_surf = font.render(f"{player.wallet}", True, (255, 255, 0))
        wallet_tex = pygame.image.tostring(wallet_surf, "RGBA", True)
        coin_tex = pygame.image.tostring(coin_image, "RGBA", True)

        wallet_x = x + bar_width + 30
        wallet_y = y + bar_height // 2 - 10

        glRasterPos2f(wallet_x - 28, wallet_y)
        glDrawPixels(24, 24, GL_RGBA, GL_UNSIGNED_BYTE, coin_tex)

        glRasterPos2f(wallet_x, wallet_y + 4)
        glDrawPixels(wallet_surf.get_width(), wallet_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, wallet_tex)

        # EXP + orb
        exp_surf = font.render(f"{player.exp}", True, (204, 102, 255))
        exp_tex = pygame.image.tostring(exp_surf, "RGBA", True)
        exp_icon_tex = pygame.image.tostring(exp_image, "RGBA", True)

        exp_x = wallet_x
        exp_y = wallet_y + 28

        glRasterPos2f(exp_x - 28, exp_y)
        glDrawPixels(24, 24, GL_RGBA, GL_UNSIGNED_BYTE, exp_icon_tex)

        glRasterPos2f(exp_x, exp_y + 4)
        glDrawPixels(exp_surf.get_width(), exp_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, exp_tex)

    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
