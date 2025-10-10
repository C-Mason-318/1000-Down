import pygame
from OpenGL.GL import *
from OpenGL.GLU import *
from town_map_generate import TownMap
import math
from Town_Objects.chicken import Chicken


def town_loop(screen, players):
    clock = pygame.time.Clock()
    town_map = TownMap()
    
    chickens = [
            Chicken(-30, 30),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            Chicken(-25, 25),
            
        ]
    
    
    running = True
    while running:
        dt = clock.tick(60) / 1000.0  # ✅ Frame limiting to 60 FPS
        
        for player in players:
            if player.dead:
                    continue

            dx = player.x - 10
            dz = player.z - (-35)
            dist_squared = dx * dx + dz * dz

            if dist_squared < 4.0 and player.joystick.get_button(3):  # Y button
                return "skill_tree", player
            
            dx = player.x - 10
            dz = player.z - (-8)
            dist_squared = dx * dx + dz * dz

            if dist_squared < 4.0 and player.joystick.get_button(3):  # Y button
                return "merchant_menu"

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
        # 🧱 Draw town
        town_map.draw()
        
        # 🚶 Update players
        for player in players:
            player.update(dt, town_map, [])  # Empty enemy list in town
            
        # 🐔 Draw chickens
        for chicken in chickens:
            chicken.update(town_map, dt)
            chicken.draw()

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