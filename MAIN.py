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
from hud import draw_group_hud
from level_tracker import reset_level, get_current_level


# Enemy imports
from enemies.enemies_teir1.goblin import Goblin
from enemies.enemies_teir1.bat import Bat



# Importing the menus
from menu import menu_loop
from pausescreen import pause_screen_loop
from savemenu import save_menu_loop
from skilltree import skill_tree_loop
from inventory import inventory_loop
from character_selection import character_selection_loop
from merchant_menu import show_merchant_menu
from town import town_loop


# Collision checks
from collision import check_player_enemy_collision, check_goblin_attack_arc
from collision import check_bat_projectiles

# Importing the music and sound effects
pygame.mixer.init()

pygame.font.init()
font = pygame.font.SysFont('Arial', 20)


def play_music(track_path):
    pygame.mixer.music.stop()
    pygame.mixer.music.load(track_path)
    pygame.mixer.music.play(-1)  # -1 means loop forever


def init_display():
    info = pygame.display.Info()
    width, height = info.current_w, info.current_h

    screen = pygame.display.set_mode((width, height), pygame.FULLSCREEN | pygame.DOUBLEBUF | pygame.OPENGL)

    glViewport(0, 0, width, height)  # <-- Also useful to ensure OpenGL uses the full area
    glMatrixMode(GL_PROJECTION)
    gluPerspective(50, (width / height), 0.1, 500.0)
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
        MERCHANT_MENU = 10
        TOWN = 11
        
    current_state = GameState.MENU

    while current_state != GameState.QUIT:
        if current_state == GameState.MENU:
            players = []  # Reset players for new game
            set_menu_render_state(screen.get_width(), screen.get_height())
            result = menu_loop(screen)
            if result == "start":
                # Now reinitialize screen for OpenGL
                screen = init_display()
                current_state = GameState.CHARACTER_SELECT
            elif result == "quit":
                current_state = GameState.QUIT
                
        elif current_state == GameState.CHARACTER_SELECT:
            play_music(r"C:\Users\dream\OneDrive\Desktop\1000 Down\music\Tuesday Is Bluesday mp3.ogg")
            set_menu_render_state(screen.get_width(), screen.get_height())
            result, players = character_selection_loop(screen)
            if result == "character_selected":
                current_state = GameState.TOWN
            elif result == "menu":
                current_state = GameState.MENU
                
        elif current_state == GameState.TOWN:
            set_perspective(screen.get_width(), screen.get_height())
            result = town_loop(screen, players)
            if result == "enter_dungeon":
                current_state = GameState.SETUP_GAME
            elif result == "menu":
                current_state = GameState.MENU
                
        elif current_state == GameState.SETUP_GAME:
            game_map = Game_Map(level=get_current_level())  # create the map first!
            game_map.build_geometry()  # Build the geometry for the map
            spawn_x, spawn_z = game_map.get_spawn_point()
            for i, player in enumerate(players):
            # Offset each player in a circle around the spawn point
                angle = (i / max(1, len(players))) * 2 * math.pi
                offset_x = math.cos(angle) * 2
                offset_z = math.sin(angle) * 2
                player.x = spawn_x + offset_x
                player.y = 1
                player.z = spawn_z + offset_z
            current_state = GameState.PLAYING

        elif current_state == GameState.PLAYING:
            play_music(r"C:\Users\dream\OneDrive\Desktop\1000 Down\music\dont keep me in the dark.ogg")
            result = start_game(screen, GameState, players, game_map)
            if result == "pause":
                current_state = GameState.PAUSED
                
            elif result == "town":
                current_state = GameState.TOWN
                
            elif result == "merchant_menu":
                # Show merchant menu
                set_ortho(screen.get_width(), screen.get_height())
                result = show_merchant_menu(screen, players, font)
                
                if result == "playing":
                    current_state = GameState.PLAYING
            elif result == "next_level":
            # Recreate a fresh map with the new level
                current_level = get_current_level()
                print(f"🌀 Generating Level {current_level}")
                game_map = Game_Map(level=current_level)
                game_map.build_geometry()
                current_state = GameState.PLAYING
            if result == "menu":
                # Revert to 2D menu screen
                set_ortho(screen.get_width(), screen.get_height())
                current_state = GameState.MENU
            elif result == "quit":
                current_state = GameState.QUIT
                
        elif current_state == GameState.PAUSED:
            set_menu_render_state(screen.get_width(), screen.get_height())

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
            result = save_menu_loop(screen, players)
            if result == "back":
                current_state = GameState.PAUSED

        elif current_state == GameState.SKILL_TREE:
            set_ortho(screen.get_width(), screen.get_height())
            result = skill_tree_loop(screen)
            if result == "back":
                current_state = GameState.PAUSED

        elif current_state == GameState.INVENTORY:
            set_ortho(screen.get_width(), screen.get_height())
            result = inventory_loop(players, screen)
            if result == "back":
                current_state = GameState.PAUSED
                
# MAIN GAME LOOP
# This function is called when the game is in the PLAYING state
    
def start_game(screen, GameState, players, game_map):
    
    set_perspective(screen.get_width(), screen.get_height())
    
    def all_players_dead(players):
        if all(p.dead for p in players):
            print("💀 All players are dead! Returning to town...")
        
            # Clear player inventories and wallets
            for player in players:
                player.inventory = [None] * len(player.inventory)
                player.wallet = 0
                player.health = player.max_hp  # Optional: restore full health
                player.dead = False
                player.exploding = False
                player.explode_frame = 0
                player.invulnerable_timer = 2.0  # brief invulnerability on respawn
            reset_level()  # Reset the level tracker

            # Change game state to town
            return "town"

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
        
        game_map.draw(players)
        
        result = all_players_dead(players)
        if result:
            return result
        
        
        visible_enemies = []
        for room in game_map.rooms:
            if not getattr(room, 'discovered', False):
                continue  # 🚫 Skip rooms not yet discovered
            if hasattr(room, 'enemies'):
                visible_enemies.extend([enemy for enemy in room.enemies if not enemy.dead])
                for enemy in room.enemies[:]:  # Make a shallow copy to allow safe removal
                    closest_player = min(
                    (p for p in players if not p.dead),
                    key=lambda p: math.sqrt((enemy.x - p.x)**2 + (enemy.z - p.z)**2),
                    default=None
                    )

                    if closest_player:
                        enemy.update(dt, (closest_player.x, closest_player.y, closest_player.z))
                
                    
                    if enemy.pending_coin:
                        coin_drops.append(enemy.pending_coin)
                        enemy.pending_coin = None

                    room.enemies = [enemy for enemy in room.enemies if not enemy.dead]
                    
                    for player in players:

                        # Collision and attacks with players
                        check_player_enemy_collision(player, enemy)

                        if isinstance(enemy, Goblin):
                            check_goblin_attack_arc(player, enemy)
                            
                        if isinstance(enemy, Bat):
                            check_bat_projectiles(player, enemy)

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
                        for p in players:
                            p.x = 0
                            p.z = 0
                        
                        return "next_level"
                
                if hasattr(room, 'has_merchant') and room.has_merchant:
                    dx = player.x - room.cx
                    dz = player.z - room.cz
                    dist = math.sqrt(dx**2 + dz**2)

                    if dist < 2.0 and player.joystick.get_button(0):
                        return "merchant_menu"
                    
                if hasattr(room, 'treasure_opened') and room.treasure_opened == False:
                    dx = player.x - room.cx
                    dz = player.z - room.cz
                    dist = math.sqrt(dx**2 + dz**2)

                    if dist < 2.0 and player.joystick.get_button(0):
                        room.open_treasure()
                    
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
            if not getattr(room, 'discovered', False):
                continue  # 🚫 Skip rooms not yet discovered
            if hasattr(room, 'draw_merchant'):
                room.draw_merchant(dt)
                
            elif hasattr(room, 'draw_treasure'):
                if not getattr(room, 'discovered', False):
                    continue  # 🚫 Skip rooms not yet discovered
                if room.treasure_opened == False:
                    room.draw_treasure(dt)
                elif room.treasure_opened == True:
                    room.draw_treasure(dt)
             
            elif room.has_portal:
                if not getattr(room, 'discovered', False):
                    continue
                room.draw_portal()
        # 🎯 Check if player picks up any coins
        for coin in coin_drops:
            for player in players:
                if not player.dead:
                    coin.check_pickup(player)
        
            coin.draw()
        # 🧹 Remove collected coins
        coin_drops[:] = [coin for coin in coin_drops if not coin.collected]
        
        # 🏷️ Draw HUD
        draw_group_hud(screen, get_current_level(), game_map.rooms, players)
        
        pygame.display.flip()

    pygame.quit()
    
 
if __name__ == "__main__":
    main()