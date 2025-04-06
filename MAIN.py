import pygame
import random
import math
import time
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from math import sqrt
from enum import Enum


from player_obj import Player
from world import Game_Map
from enemy import Enemy
from menu import menu_loop
from pausescreen import pause_screen_loop
from savemenu import save_menu_loop
from skilltree import skill_tree_loop
from inventory import inventory_loop



def init_display():
    info = pygame.display.Info()
    width, height = info.current_w, info.current_h

    screen = pygame.display.set_mode((width, height), pygame.FULLSCREEN | pygame.DOUBLEBUF | pygame.OPENGL)

    glViewport(0, 0, width, height)  # <-- Also useful to ensure OpenGL uses the full area
    glMatrixMode(GL_PROJECTION)
    gluPerspective(60, (width / height), 0.1, 500.0)
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    return screen

#for 3D rendering
def set_perspective(width, height):
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, (width / height), 0.1, 500.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glEnable(GL_DEPTH_TEST)
    

#for 2D rendering
def set_ortho(width, height):
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, width, height, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)

#for 2D rendering in menu    
def set_menu_render_state(width, height):
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, width, height, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    glDisable(GL_DEPTH_TEST)       # ← You don’t want depth testing in 2D
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    glClearColor(0.05, 0.05, 0.05, 1.0)  # Reset background color if needed

    
def update_camera(players):
    if not players:
        return

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    # --- Calculate centroid ---
    avg_x = sum(p.x for p in players) / len(players)
    avg_z = sum(p.z for p in players) / len(players)

    # --- Calculate spread ---
    max_dist = 0
    for i in range(len(players)):
        for j in range(i + 1, len(players)):
            dx = players[i].x - players[j].x
            dz = players[i].z - players[j].z
            dist = (dx**2 + dz**2)**0.5
            max_dist = max(max_dist, dist)

    # --- Dead zone threshold ---
    threshold = 16  # No zoom unless players are farther than this
    extra_zoom = max(0, max_dist - threshold)
    zoom_out = min(extra_zoom * 1.5, 50)

    base_distance = 20
    camera_distance = base_distance + zoom_out
    camera_height = 15 + zoom_out * 0.5

    eye_x = avg_x
    eye_y = camera_height
    eye_z = avg_z + camera_distance

    target_x = avg_x
    target_y = 0
    target_z = avg_z

    gluLookAt(
        eye_x, eye_y, eye_z,
        target_x, target_y, target_z,
        0, 1, 0
    )
    return (eye_x, eye_y, eye_z)
    
def distance_from_camera(player, cam_x, cam_y, cam_z):
    dx = player.x - cam_x
    dy = player.y - cam_y
    dz = player.z - cam_z
    return sqrt(dx*dx + dy*dy + dz*dz)

def main():
    pygame.init()
    pygame.joystick.init()
    screen = init_display()
    class GameState(Enum):
        MENU = 1
        PLAYING = 2
        PAUSED = 3
        SAVE_MENU = 4
        SKILL_TREE = 5
        INVENTORY = 6
        QUIT = 7
        
    current_state = GameState.MENU

    while current_state != GameState.QUIT:
        if current_state == GameState.MENU:
            set_menu_render_state(screen.get_width(), screen.get_height())
            result = menu_loop(screen)
            if result == "start":
                # Now reinitialize screen for OpenGL
                screen = init_display()
                current_state = GameState.PLAYING
            elif result == "quit":
                current_state = GameState.QUIT

        elif current_state == GameState.PLAYING:
            result = start_game(screen, GameState)
            if result == "pause":
                current_state = GameState.PAUSED
            if result == "menu":
                # Revert to 2D menu screen
                set_ortho(screen.get_width(), screen.get_height())
                current_state = GameState.MENU
            elif result == "quit":
                current_state = GameState.QUIT
                
        elif current_state == GameState.PAUSED:
            set_menu_render_state(screen.get_width(), screen.get_height())

            print("Paused")
            set_ortho(screen.get_width(), screen.get_height())
            result = pause_screen_loop(screen)
            if result == "resume":
                current_state = GameState.PLAYING    
            elif result == "inventory":
                current_state = GameState.INVENTORY
            elif result == "save_menu":
                current_state = GameState.SAVE_MENU
            elif result == "skill_tree":
                current_state = GameState.SKILL_TREE
            elif result == "menu":
                set_ortho(screen.get_width(), screen.get_height())
                current_state = GameState.MENU
            elif result == "quit":
                current_state = GameState.QUIT

        elif current_state == GameState.SAVE_MENU:
            set_ortho(screen.get_width(), screen.get_height())
            result = save_menu_loop(screen)
            if result == "back":
                current_state = GameState.PAUSED

        elif current_state == GameState.SKILL_TREE:
            set_ortho(screen.get_width(), screen.get_height())
            result = skill_tree_loop(screen)
            if result == "back":
                current_state = GameState.PAUSED

        elif current_state == GameState.INVENTORY:
            set_ortho(screen.get_width(), screen.get_height())
            result = inventory_loop(screen)
            if result == "back":
                current_state = GameState.PAUSED


    
    
def start_game(screen, GameState):
    
    # Set up controllers and players
    players = []
    for i in range(pygame.joystick.get_count()):
        joy = pygame.joystick.Joystick(i)
        joy.init()
        color = (i / 3.0, 0.2, 1 - i / 3.0)
        start_pos = (i * 3, 1, 0)
        players.append(Player(joystick=joy, color=color, start_pos=start_pos))
        print(f"Player {i} connected with controller: {joy.get_name()}")
        
    enemies = [
        Enemy(pos=(random.randint(-10, 10), 1, random.randint(-10, 10)))
        for _ in range(5)
    ]
    
    game_map = Game_Map()
    
    set_perspective(screen.get_width(), screen.get_height())

    running = True
    while running:
        clock = pygame.time.Clock()
        dt = clock.tick(60) / 1000  # delta time in seconds

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                    running = False

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        update_camera(players)

        game_map.draw()
        
        
        
        for enemy in enemies:
            target = players[0]  # Just chase Player 0 for now
            enemy.update(dt, (target.x, target.y, target.z))
            
        for enemy in enemies:
            for player in players:
                dx = enemy.x - player.x
                dz = enemy.z - player.z
                dist = math.sqrt(dx**2 + dz**2)

                if dist < 1.5 and player.invulnerable_timer <= 0:
                    player.health -= 1
                    player.invulnerable_timer = 2.5  # 1 second invuln
                    print(f"⚠️ Player hit! Health = {player.health}")

                    # 🌀 Knockback!
                    knockback_strength = 3.0  # Tune this value to your liking
                    if dist != 0:
                        nx = dx / dist  # Normalized direction x
                        nz = dz / dist  # Normalized direction z
                    else:
                        nx, nz = 0, 0  # Just in case they're perfectly overlapped

                    # Apply knockback in the opposite direction
                    player.x += nx * -knockback_strength
                    player.z += nz * -knockback_strength
        
        cam_x, cam_y, cam_z = update_camera(players)

        for player in players:
            player.update(dt, game_map)
            if player.request_pause == True:
                player.request_pause = False
                return "pause"
        players_sorted = sorted(players, key=lambda p: distance_from_camera(p, cam_x, cam_y, cam_z), reverse=True)

        # 🔥 Now draw back-to-front
        glDepthMask(GL_FALSE)
        for player in players_sorted:
            player.draw()
        glDepthMask(GL_TRUE)
        
        for enemy in enemies:
            enemy.draw()
        
        pygame.display.flip()

    pygame.quit()
    
 
if __name__ == "__main__":
    main()