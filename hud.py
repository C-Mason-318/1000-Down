import pygame
from OpenGL.GL import *
import math

def draw_group_hud(screen, current_level, rooms, players):
    screen_w, screen_h = screen.get_size()
    font = pygame.font.SysFont("Arial", 28, bold=True)

    # Backup OpenGL state
    glPushAttrib(GL_ALL_ATTRIB_BITS)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, screen_w, screen_h, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glDisable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    # Draw semi-transparent HUD background
    glColor4f(0.0, 0.0, 0.0, 0.5)
    hud_w, hud_h = 400 , 180
    hud_x = screen_w // 2 - hud_w // 2
    hud_y = screen_h - hud_h - 20

    glBegin(GL_QUADS)
    glVertex2f(hud_x, hud_y)
    glVertex2f(hud_x + hud_w, hud_y)
    glVertex2f(hud_x + hud_w, hud_y + hud_h)
    glVertex2f(hud_x, hud_y + hud_h)
    glEnd()

    # Dungeon level label
    label = font.render(f"Dungeon Level: {current_level}", True, (255, 255, 255))
    text_data = pygame.image.tostring(label, "RGBA", True)
    glRasterPos2f(hud_x + 20, hud_y + 30)
    glDrawPixels(label.get_width(), label.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, text_data)

    
        
    # === Real geometry-based minimap ===
    minimap_center_x = hud_x + hud_w - 120
    minimap_center_y = hud_y + hud_h - 100
    scale = 0.8  # shrink factor to fit map into HUD box

    # Find bounds to center the map
    discovered_rooms = [room for room in rooms if room.discovered]
    if discovered_rooms:
        min_x = min(r.cx - r.width / 2 for r in discovered_rooms)
        max_x = max(r.cx + r.width / 2 for r in discovered_rooms)
        min_z = min(r.cz - r.height / 2 for r in discovered_rooms)
        max_z = max(r.cz + r.height / 2 for r in discovered_rooms)

        map_w = (max_x - min_x) * scale
        map_h = (max_z - min_z) * scale

        offset_x = minimap_center_x - map_w / 2
        offset_y = minimap_center_y - map_h / 2

        for room in discovered_rooms:
            rx = (room.cx - room.width / 2 - min_x) * scale + offset_x
            ry = (room.cz - room.height / 2 - min_z) * scale + offset_y
            rw = room.width * scale
            rh = room.height * scale

            glColor3f(1.0, 1.0, 1.0)
            glBegin(GL_QUADS)
            glVertex2f(rx, ry)
            glVertex2f(rx + rw, ry)
            glVertex2f(rx + rw, ry + rh)
            glVertex2f(rx, ry + rh)
            glEnd()
            # === Player dots on minimap ===
            for player in players:
                px = (player.x - min_x) * scale + offset_x
                pz = (player.z - min_z) * scale + offset_y

                r, g, b = [c / 255 for c in player.color]  # convert from 0–255 to OpenGL float

                glColor3f(r, g, b)
                dot_radius = 4.0  # in pixels

                glBegin(GL_TRIANGLE_FAN)
                glVertex2f(px, pz)  # center
                for i in range(10):
                    angle = 2 * math.pi * i / 10
                    glVertex2f(px + math.cos(angle) * dot_radius, pz + math.sin(angle) * dot_radius)
                glEnd()

    # 🔙 Restore matrices and GL state
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glPopAttrib()