
import pygame
from OpenGL.GL import *

# function to draw the health HUD
def draw_health_hud(players, screen, font):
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
    
    coin_image = pygame.image.load(r"C:\Users\dream\OneDrive\Desktop\1000 Down\money.png").convert_alpha()
    coin_image = pygame.transform.scale(coin_image, (24, 24))
    
    exp_image = pygame.image.load(r"C:\Users\dream\OneDrive\Desktop\1000 Down\exp_orb.png").convert_alpha()
    exp_image = pygame.transform.scale(exp_image, (24, 24))

    bar_width = screen_width // 6
    bar_height = screen_height // 30
    padding = 10
    name_height = 20

    for i, player in enumerate(players):
        name = player.name
        current = int(player.health)
        maximum = int(getattr(player, "max_hp", 0))
        ratio = max(0, min(current / maximum, 1.0))

        # Positioning by player index
        if i == 0:
            x = padding
            y = padding
        elif i == 1:
            x = screen_width - bar_width - padding - 30
            y = padding
        elif i == 2:
            x = padding
            y = screen_height - bar_height - name_height - padding
        elif i == 3:
            x = screen_width - bar_width - padding - 30
            y = screen_height - bar_height - name_height - padding
        else:
            continue

        # Background bar
        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + bar_width, y)
        glVertex2f(x + bar_width, y + bar_height)
        glVertex2f(x, y + bar_height)
        glEnd()

        # Health bar
        glColor3f(0.8, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + bar_width * ratio, y)
        glVertex2f(x + bar_width * ratio, y + bar_height)
        glVertex2f(x, y + bar_height)
        glEnd()

        # Text overlays via Pygame
        name_surf = font.render(name, True, (255, 255, 255))
        hp_surf = font.render(f"{current} / {maximum}", True, (255, 255, 255))

        # Convert to textures with alpha (pygame -> OpenGL safe)
        name_tex = pygame.image.tostring(name_surf, "RGBA", True)
        hp_tex = pygame.image.tostring(hp_surf, "RGBA", True)

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glRasterPos2f(x, y - 5)
        glDrawPixels(name_surf.get_width(), name_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, name_tex)
        glRasterPos2f(x + 4, y + bar_height + 2)
        glDrawPixels(hp_surf.get_width(), hp_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, hp_tex)
        
        # Wallet amount (bigger font, centered right of the bar)
        wallet_font = pygame.font.SysFont(None, 26)  # slightly bigger than regular font
        wallet_surf = wallet_font.render(f"{player.wallet}", True, (255, 255, 0))  # yellow text
        wallet_tex = pygame.image.tostring(wallet_surf, "RGBA", True)

        # Position for coin + wallet
        wallet_x = x + bar_width + 30
        wallet_y = y + bar_height // 2 - 10

        # Draw coin icon
        coin_tex = pygame.image.tostring(coin_image, "RGBA", True)
        glRasterPos2f(wallet_x - 28, wallet_y)
        glDrawPixels(24, 24, GL_RGBA, GL_UNSIGNED_BYTE, coin_tex)

        # Draw wallet amount
        glRasterPos2f(wallet_x, wallet_y + 4)
        glDrawPixels(wallet_surf.get_width(), wallet_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, wallet_tex)
        
        # EXP amount (purple)
        exp_font = pygame.font.SysFont(None, 24)
        exp_surf = exp_font.render(f"{player.exp}", True, (204, 102, 255))  # light purple
        exp_tex = pygame.image.tostring(exp_surf, "RGBA", True)

        exp_tex_icon = pygame.image.tostring(exp_image, "RGBA", True)
        exp_x = wallet_x
        exp_y = wallet_y + 28  # stacked below coin

        glRasterPos2f(exp_x - 28, exp_y)
        glDrawPixels(24, 24, GL_RGBA, GL_UNSIGNED_BYTE, exp_tex_icon)

        glRasterPos2f(exp_x, exp_y + 4)
        glDrawPixels(exp_surf.get_width(), exp_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, exp_tex)


    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)