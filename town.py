import pygame
from OpenGL.GL import *
from OpenGL.GLU import *
from town_map_generate import TownMap


def town_loop(screen, players):
    clock = pygame.time.Clock()
    town_map = TownMap()
    
    running = True
    while running:
        dt = clock.tick(60) / 1000.0  # ✅ Frame limiting to 60 FPS

        # 🧹 Clear frame
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        # 🎥 Camera - Centered on average player position (or fixed if simpler)
        avg_x = sum(p.x for p in players) / len(players)
        avg_z = sum(p.z for p in players) / len(players)
        gluLookAt(avg_x, 20, avg_z + 25, avg_x, 0, avg_z, 0, 1, 0)

        # 🖱 Handle input
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "menu"

        # 🚶 Update players
        for player in players:
            player.update(dt, town_map, [])  # Empty enemy list in town

        # 🧱 Draw town
        town_map.draw()

        # 🧍 Draw players
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)
        for player in players:
            player.draw()
            
        glDepthMask(GL_TRUE)  # Re-enable depth mask for subsequent draws
        glDisable(GL_BLEND)
        glDepthMask(GL_TRUE)

        # 🔄 Portal transition
        if town_map.is_all_players_in_portal(players):
            return "enter_dungeon"

        pygame.display.flip()