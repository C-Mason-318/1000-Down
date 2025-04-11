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

# Importing the game map and room types
from world import Game_Map
from level_tracker import get_current_level
from room_types import enemy_room
from room_types import TreasureRoom

# Enemy imports
from enemies.enemies_teir1.goblin import Goblin


# Importing the menus
from menu import menu_loop
from pausescreen import pause_screen_loop
from savemenu import save_menu_loop
from skilltree import skill_tree_loop
from inventory import inventory_loop
from character_selection import character_selection_loop

# Collision checks
from collision import check_player_enemy_collision, check_goblin_attack_arc 

pygame.font.init()
font = pygame.font.SysFont('Arial', 20)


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

def enemy_distance_from_camera(enemy, cam_x, cam_y, cam_z):
    dx = enemy.x - cam_x
    dy = enemy.y - cam_y
    dz = enemy.z - cam_z
    return math.sqrt(dx * dx + dy * dy + dz * dz)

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

    bar_width = screen_width // 6
    bar_height = screen_height // 30
    padding = 10
    name_height = 20

    for i, player in enumerate(players):
        name = f"Player {i+1}"
        current = int(player.health)
        maximum = int(getattr(player, 'max_health', 15))
        ratio = max(0, min(current / maximum, 1.0))

        # Positioning by player index
        if i == 0:
            x = padding
            y = padding
        elif i == 1:
            x = screen_width - bar_width - padding
            y = padding
        elif i == 2:
            x = padding
            y = screen_height - bar_height - name_height - padding
        elif i == 3:
            x = screen_width - bar_width - padding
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


    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def main():
    pygame.init()
    pygame.joystick.init()
    screen = init_display()
    
    
    players = []
    game_map = None
    
    class GameState(Enum):
        MENU = 1
        PLAYING = 2
        PAUSED = 3
        SAVE_MENU = 4
        SKILL_TREE = 5
        INVENTORY = 6
        QUIT = 7
        SETUP_GAME = 8
        CHARACTER_SELECT = 9
        
    current_state = GameState.MENU

    while current_state != GameState.QUIT:
        if current_state == GameState.MENU:
            set_menu_render_state(screen.get_width(), screen.get_height())
            result = menu_loop(screen)
            if result == "start":
                # Now reinitialize screen for OpenGL
                screen = init_display()
                current_state = GameState.CHARACTER_SELECT
            elif result == "quit":
                current_state = GameState.QUIT
                
        elif current_state == GameState.CHARACTER_SELECT:
            set_menu_render_state(screen.get_width(), screen.get_height())
            result, chosen_character = character_selection_loop(screen)
            if result == "character_selected":
                # TODO: Create player based on chosen_character
                current_state = GameState.SETUP_GAME
            elif result == "menu":
                current_state = GameState.MENU
                
        elif current_state == GameState.SETUP_GAME:
            players.clear()

            game_map = Game_Map(level=get_current_level())  # create the map first!

            spawn_x, spawn_z = game_map.get_spawn_point()

            for i in range(pygame.joystick.get_count()):
                joy = pygame.joystick.Joystick(i)
                joy.init()
                color = (i / 3.0, 0.2, 1 - i / 3.0)

                # Offset each player in a circle around the spawn point
                angle = (i / max(1, pygame.joystick.get_count())) * 2 * math.pi
                offset_x = math.cos(angle) * 2
                offset_z = math.sin(angle) * 2
                start_pos = (spawn_x + offset_x, 1, spawn_z + offset_z)

                players.append(Player(joystick=joy, color=color, start_pos=start_pos))

            current_state = GameState.PLAYING

        elif current_state == GameState.PLAYING:
            result = start_game(screen, GameState, players, game_map)
            if result == "pause":
                current_state = GameState.PAUSED
            elif result == "merchant_menu":
                # Show merchant menu
                set_ortho(screen.get_width(), screen.get_height())
                result = show_merchant_menu(screen, players[0], font)
                if result == "playing":
                    current_state = GameState.PLAYING
            elif result == "next_level":
            # Recreate a fresh map with the new level
                current_level = get_current_level()
                print(f"🌀 Generating Level {current_level}")
                game_map = Game_Map(level=current_level)
                current_state = GameState.PLAYING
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
                
def show_merchant_menu(screen, player, font):
    running = True
    selected_index = 0
    options = [("Refill Health - 5 coins", "health", 5), 
               ("Increase Max Health - 10 coins", "max_health", 10),
               ("Leave", "exit", 0)]

    while running:
        screen_width, screen_height = screen.get_width(), screen.get_height()
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Setup 2D overlay
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, screen_width, screen_height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_TEXTURE_2D)

        # Draw semi-transparent background
        glColor4f(0.0, 0.0, 0.0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(100, 100)
        glVertex2f(screen_width - 100, 100)
        glVertex2f(screen_width - 100, screen_height - 100)
        glVertex2f(100, screen_height - 100)
        glEnd()

        # Draw options
        for i, (text, action, cost) in enumerate(options):
            color = (255, 255, 255) if i != selected_index else (255, 215, 0)
            text_surf = font.render(text, True, color)
            text_tex = pygame.image.tostring(text_surf, "RGBA", True)
            glRasterPos2f(140, 160 + i * 40)
            glDrawPixels(text_surf.get_width(), text_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, text_tex)
        glEnable(GL_DEPTH_TEST)  # Restore depth state
        glPopMatrix()            # Pop MODELVIEW
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()            # Pop PROJECTION
        glMatrixMode(GL_MODELVIEW)
        pygame.display.flip()

        # Input handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % len(options)
                elif event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    text, action, cost = options[selected_index]
                    if action == "exit":
                        glEnable(GL_DEPTH_TEST)  # Restore depth state
                        glPopMatrix()            # Pop MODELVIEW
                        glMatrixMode(GL_PROJECTION)
                        glPopMatrix()            # Pop PROJECTION
                        glMatrixMode(GL_MODELVIEW)
                        return "playing"
                    elif player.wallet >= cost:
                        player.wallet -= cost
                        if action == "health":
                            player.health = min(player.health + 5, getattr(player, 'max_health', 15))
                        elif action == "max_health":
                            player.max_health = getattr(player, 'max_health', 15) + 5
                            player.health = player.max_health
                    else:
                        print("Not enough coins!")
            # Input handling
            elif event.type == pygame.JOYHATMOTION and event.joy == player.joystick.get_id():
                if event.value == (0, 1):  # D-Pad Up
                    selected_index = (selected_index - 1) % len(options)
                elif event.value == (0, -1):  # D-Pad Down
                    selected_index = (selected_index + 1) % len(options)

            # Controller buttons
            elif event.type == pygame.JOYBUTTONDOWN and event.joy == player.joystick.get_id():
                if event.button == 0:  # A button
                    text, action, cost = options[selected_index]
                if action == "exit":
                    glEnable(GL_DEPTH_TEST)  # Restore depth state
                    glPopMatrix()            # Pop MODELVIEW
                    glMatrixMode(GL_PROJECTION)
                    glPopMatrix()            # Pop PROJECTION
                    glMatrixMode(GL_MODELVIEW)
                    return "playing"
            elif player.wallet >= cost:
                player.wallet -= cost
                if action == "health":
                    player.health = min(player.health + 5, getattr(player, 'max_health', 15))
                elif action == "max_health":
                    player.max_health = getattr(player, 'max_health', 15) + 5
                    player.health = player.max_health
            else:
                print("Not enough coins!")

    glEnable(GL_DEPTH_TEST)  # Restore depth state
    glPopMatrix()            # Pop MODELVIEW
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()            # Pop PROJECTION
    glMatrixMode(GL_MODELVIEW)
    return "playing"
                
# MAIN GAME LOOP
# This function is called when the game is in the PLAYING state
    
def start_game(screen, GameState, players, game_map):
    
    set_perspective(screen.get_width(), screen.get_height())

    running = True
    coin_drops = []
    while running:
        clock = pygame.time.Clock()
        dt = clock.tick(60) / 1000  # delta time in seconds

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                    running = False

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        cam_x, cam_y, cam_z = update_camera(players)
        update_camera(players)

        game_map.draw()
        
        visible_enemies = []
        for room in game_map.rooms:
            if hasattr(room, 'enemies'):
                visible_enemies.extend([enemy for enemy in room.enemies if not enemy.dead])
                for enemy in room.enemies[:]:  # Make a shallow copy to allow safe removal
                    target = players[0]  # Later: Find nearest player instead
                    enemy.update(dt, (target.x, target.y, target.z))
                
                    
                    if enemy.pending_coin:
                        coin_drops.append(enemy.pending_coin)
                        enemy.pending_coin = None

                    room.enemies = [enemy for enemy in room.enemies if not enemy.dead]
                    
                    for player in players:

                        # Collision and attacks with players
                        check_player_enemy_collision(player, enemy)

                        if isinstance(enemy, Goblin):
                            check_goblin_attack_arc(player, enemy)

        for player in players:
            player.update(dt, game_map, visible_enemies)
            if player.request_pause == True:
                player.request_pause = False
                return "pause"
            for room in game_map.rooms:
                if room.has_portal:
                    dx = player.x - room.cx
                    dz = player.z - room.cz
                    dist = math.sqrt(dx**2 + dz**2)

                    if dist < 2.0 and player.joystick.get_button(0):
                        from level_tracker import advance_level
                        advance_level()
                        player.x = 0
                        player.z = 0
                        return "next_level"
                
                if hasattr(room, 'has_merchant') and room.has_merchant:
                    dx = player.x - room.cx
                    dz = player.z - room.cz
                    dist = math.sqrt(dx**2 + dz**2)

                    if dist < 2.0 and player.joystick.get_button(0):
                        return "merchant_menu"
                    
        players_sorted = sorted(players, key=lambda p: distance_from_camera(p, cam_x, cam_y, cam_z), reverse=True)

        # 🔥 Now draw back-to-front
        glDepthMask(GL_FALSE)
        for player in players_sorted:
            player.draw()
        glDepthMask(GL_TRUE)
        
        # Draw all enemy shadows first
        for enemy in visible_enemies:
            enemy.draw_shadow_circle()
            
        # Sort enemies by distance to camera
        enemies_sorted = sorted(visible_enemies, key=lambda e: enemy_distance_from_camera(e, cam_x, cam_y, cam_z), reverse=True)

        # Draw enemies back to front with transparency layering
        glDepthMask(GL_FALSE)
        for enemy in enemies_sorted:
                enemy.draw()
        glDepthMask(GL_TRUE)
        draw_health_hud(players, screen, font)
        
        for room in game_map.rooms:
            if hasattr(room, 'draw_merchant'):
                room.draw_merchant(dt)
                
            elif hasattr(room, 'draw_treasure'):
                room.draw_treasure(dt)
             
        if room.has_portal:
            room.draw_portal()
        # 🎯 Check if player picks up any coins
        for coin in coin_drops:
            coin.check_pickup(player)
        
            coin.draw()
        # 🧹 Remove collected coins
        coin_drops[:] = [coin for coin in coin_drops if not coin.collected]       
        
        pygame.display.flip()

    pygame.quit()
    
 
if __name__ == "__main__":
    main()