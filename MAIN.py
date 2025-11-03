######## Monkey Combat Death Squad ########
######## importing libraries ########

import pygame
import random
import math
import time
import threading
from pygame.locals import *
from pygame import image, transform
from OpenGL.GL import *
from OpenGL.GLU import *
from math import sqrt
from enum import Enum
from coin_drop import CoinDrop
from health_orbs import HealthOrb
from collections import Counter


# Importing the player object
from player_obj import Player
from health_hud import draw_health_hud

# Importing the game map and room types
from world import Game_Map
from level_tracker import get_current_level
from level_tracker import set_level
from room_types import enemy_room
from room_types import TreasureRoom
from hud import draw_group_hud
from level_tracker import reset_level, get_current_level
from textures import load_floor_textures
from textures import load_wall_textures


# Importing the game objects
from room_types.merchant_room import MerchantRoom
from room_types.shrine_room import ShrineRoom
from room_types.miniboss_room import MiniBossRoom
from room_types.enemy_room import EnemyRoom
from room_types.skill_tree_room import SkillTreeRoom
from room_types.hallway_room import HallwayRoom


# Enemy imports
from enemies.enemies_teir1.goblin import Goblin
from enemies.enemies_teir1.bat import Bat
from enemies.enemies_teir1.slime import Slime
from enemies.minibosses.demonmini import DemonMini

from boss_hud import draw_boss_bar

# Importing the menus
from menus.loading_screen import loading_screen
from menus.menu_screen import menu_loop
from menus.pausescreen import pause_screen_loop
from menus.savemenu import save_menu_loop
from menus.skilltree import skill_tree_loop
from menus.character_selection import character_selection_loop
from menus.merchant_menu import show_merchant_menu, reset_shop_items_for_level
from town import town_loop
from menus.shrine_menu import shrine_loop
from menus.inventory import inventory_loop
from visual_utils import fade_screen
from menus.level_crystal_menu import level_crystal_menu
from menus.options_menu import OptionsMenu

# Collision checks
from collision import check_player_enemy_collision, check_goblin_attack_arc
from collision import check_bat_projectiles
from collision import check_demonmini_attack_arc, check_demonmini_projectile_hits

# Importing the music and sound effects
from sound_manager import load_sound_bank, play_music, play_sound, play_random_music_playlist, handle_music_event
from sound_manager import set_music_volume, set_sfx_volume, init_audio

#hardware input imports
from input_devices import (
    init as inputdev_init,
    update_from_events,
    assign_controllers_to_players,
    hotplug_rebind_needed,
    get_player_joystick,
)

# Initialize the mixer for python
pygame.mixer.init()


# set the font for the game
pygame.font.init()
font = pygame.font.SysFont('Arial', 20)

# set the global handle for the background texture
background_texture_id = None


# load in the background texture
def load_background_texture(path):
    from PIL import Image
    image = Image.open(path).convert("RGBA")
    width, height = image.size
    img_data = image.tobytes()

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, img_data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    return tex_id

def draw_background_back_wall_and_floor(tex_id, cam_x, cam_y, bg_width, bg_height):
    background_z = -500   # Z position of the back wall
    floor_y = -1300        # Y position of the floor

    parallax_factor = 0.1
    offset_x = cam_x * parallax_factor
    offset_y = cam_y * parallax_factor

    scale = 1.8
    world_width = bg_width * scale
    world_height = bg_height * scale

    left_x = offset_x - 2300
    right_x = offset_x + world_width
    top_y = offset_y + world_height
    bottom_y = offset_y - 3000

    glDisable(GL_DEPTH_TEST)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glColor3f(1.0, 1.0, 1.0)

    # 🟦 DRAW TEXTURED FLOOR FIRST
    floor_z_start = background_z + 1               # Slightly in front of wall
    floor_z_end = floor_z_start + world_height     # Extend toward camera

    glBegin(GL_QUADS)
    glTexCoord2f(0, 1); glVertex3f(left_x, floor_y, floor_z_start)
    glTexCoord2f(1, 1); glVertex3f(right_x, floor_y, floor_z_start)
    glTexCoord2f(1, 0); glVertex3f(right_x, floor_y, floor_z_end)
    glTexCoord2f(0, 0); glVertex3f(left_x, floor_y, floor_z_end)
    glEnd()

    # 🔵 THEN DRAW BACK WALL
    glBegin(GL_QUADS)
    glTexCoord2f(0, 1); glVertex3f(left_x, bottom_y - 500, background_z)
    glTexCoord2f(1, 1); glVertex3f(right_x, bottom_y - 500, background_z)
    glTexCoord2f(1, 0); glVertex3f(right_x, top_y, background_z - 800)
    glTexCoord2f(0, 0); glVertex3f(left_x, top_y, background_z - 800)
    glEnd()

    glDisable(GL_TEXTURE_2D)
    glEnable(GL_DEPTH_TEST)

# function to initialize the display for the game
def init_display():
    pygame.display.gl_set_attribute(pygame.GL_DOUBLEBUFFER, 1)
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN | pygame.DOUBLEBUF | pygame.OPENGL)
    

    # Get actual OpenGL-renderable size
    viewport = glGetIntegerv(GL_VIEWPORT)
    width = viewport[2]
    height = viewport[3]

    # Set full viewport
    glViewport(0, 0, width, height)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, width / height, 0.1, 2000.0)
    
    info = pygame.display.Info()
    print("pygame.display.Info():", info.current_w, info.current_h)

    viewport = glGetIntegerv(GL_VIEWPORT)
    print("OpenGL viewport:", viewport)

    screen_size = pygame.display.get_surface().get_size()
    print("Pygame surface size:", screen_size)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    return screen


#for 3D rendering
def set_perspective(width, height):
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, (width / height), 0.1, 3000.0)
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

#for 2D rendering in menus    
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

# setting the perspective to follow the players
# This function will be called every frame to update the camera position    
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

# function to calculate the distance from the camera to the player
# used for organizing players in the render queue    
def distance_from_camera(player, cam_x, cam_y, cam_z):
    dx = player.x - cam_x
    dy = player.y - cam_y
    dz = player.z - cam_z
    return (dx*dx + dy*dy + dz*dz)

# function to calculate the distance from the camera to the enemy
# used for organizing enemies in the render queue
def enemy_distance_from_camera(enemy, cam_x, cam_y, cam_z):
    dx = enemy.x - cam_x
    dy = enemy.y - cam_y
    dz = enemy.z - cam_z
    return (dx * dx + dy * dy + dz * dz)
    
############################### prepare to set up assets ##############################
def start_music_with_delay(name, delay=0.5):
    def music_thread():
        time.sleep(delay)  # Small buffer to let pygame.mixer settle
        play_music(name)
    threading.Thread(target=music_thread, daemon=True).start()
    
    

################################# begin the main loop #################################

                        # runs as the program starts
                        
#######################################################################################

def main():
    
    # set the initial state of the game
    # preload assets
    pygame.init()
    pygame.mixer.pre_init(44100, -16, 2, 4096)  # Pre-initialize mixer for better performance
    pygame.mixer.music.set_endevent(pygame.USEREVENT + 1)
    init_audio(32)
    load_sound_bank()
    time.sleep(3.0)
    pygame.joystick.init()
    
    screen = init_display()
    set_ortho(screen.get_width(), screen.get_height())
    
    settings = {
    "music_volume": 70,
    "sfx_volume": 70,
    "fullscreen": True,
    }

    def apply_settings(settings):
        flags = pygame.OPENGL | pygame.DOUBLEBUF
        if settings.get("fullscreen"):
            flags |= pygame.FULLSCREEN

        # Reuse current size; do not manage resolution here
        if pygame.display.get_surface() is not None:
            w, h = pygame.display.get_surface().get_size()
        else:
            w, h = (1280, 720)  # fallback for first call

        screen = pygame.display.set_mode((w, h), flags)

        glViewport(0, 0, w, h)
        set_ortho(w, h)

        set_music_volume(settings.get("music_volume", 70))
        set_sfx_volume(settings.get("sfx_volume", 70))
        
        return screen

    screen = apply_settings(settings)
    
    from enemy_projectiles import enemy_projectile_loader, enemy_globals

    # During main initialization
    bat_projectile_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\bat_projectile.png"
    enemy_globals.BAT_PROJECTILE_TEXTURE = enemy_projectile_loader.load_projectile_texture(bat_projectile_path)
    
    mini_demon_projectile_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\mini projectile.png"
    enemy_globals.MINIDEMON_PROJECTILE_TEXTURE = enemy_projectile_loader.load_projectile_texture(mini_demon_projectile_path)
    
    global background_texture_id
    background_texture_id = load_background_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\background_level_1-10.png")
    #add to loading screen
    
    loading_screen(screen)
    fade_screen(screen, fade_in=False, speed=10)
    
    start_music_with_delay("Sweet-Solstice-Dream", delay=2.0)
    fade_screen(screen, fade_in=True, speed=1)
    players = []
    game_map = None
    
    
    
############################### Game State Management ##############################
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

############################ Manage Game State Loop ############################
# This loop will start at the start menu and pass the players through the first menus to the main game loop #

    while current_state != GameState.QUIT:
        if current_state == GameState.MENU:
            players = []  # Reset players for new game
            set_menu_render_state(screen.get_width(), screen.get_height())
            result = menu_loop(screen)
            if result == "start":
                # Now reinitialize screen for OpenGL rendering
                screen = init_display()
                current_state = GameState.CHARACTER_SELECT
                
            elif result == "options":  # ← fixed '==' here
                set_ortho(screen.get_width(), screen.get_height())
                menu = OptionsMenu(initial_settings=settings)
                out = menu.run(screen)                  # blocks until Back/Quit
                set_menu_render_state(screen.get_width(), screen.get_height())
                # apply returned settings
                settings.update({
                    "music_volume": out["music_volume"],
                    "sfx_volume": out["sfx_volume"],
                    "fullscreen": out["fullscreen"],
                })
                screen = apply_settings(settings)

                if out["action"] == "quit":
                    current_state = GameState.QUIT
                else:  # 'back'
                    current_state = GameState.MENU
                
            elif result == "quit":
                current_state = GameState.QUIT

######################## Character Selection Loop #####################                
        elif current_state == GameState.CHARACTER_SELECT:
            set_menu_render_state(screen.get_width(), screen.get_height())
            result, players = character_selection_loop(screen)
            if result == "character_selected":
                current_state = GameState.TOWN
            elif result == "menu":
                current_state = GameState.MENU

######################## Town Loop #####################                
        elif current_state == GameState.TOWN:
            set_perspective(screen.get_width(), screen.get_height())
            play_random_music_playlist(loop=True)
            result = town_loop(screen, players)
            if result == "enter_dungeon":
                current_state = GameState.SETUP_GAME
                
            elif isinstance(result, tuple) and result[0] == "skill_tree":
                set_ortho(screen.get_width(), screen.get_height())
                active_player = result[1]
                result = skill_tree_loop(screen, active_player, readonly=False)

                if result == "back":
                    current_state = GameState.TOWN
                    
            elif result == "merchant_menu":
                set_ortho(screen.get_width(), screen.get_height())
                result = show_merchant_menu(screen, players, font, town_mode=True)

                if result == "playing":
                    current_state = GameState.TOWN
                
            elif result == "menu":
                current_state = GameState.MENU

######################### Setup Game Loop #####################                
        elif current_state == GameState.SETUP_GAME:
            floor_textures = load_floor_textures()
            wall_textures = load_wall_textures()
            game_map = None
            game_map = Game_Map(floor_textures, wall_textures, level=get_current_level())  # create the map first!
            game_map.build_geometry()  # Build the geometry for the map
            spawn_x, spawn_z = game_map.get_spawn_point()
            for i, player in enumerate(players):
            # Offset each player in a circle around the spawn point
                angle = (i / max(1, len(players))) * 2 * math.pi
                offset_x = math.cos(angle) * 2
                offset_z = math.sin(angle) * 2
                player.x = spawn_x + offset_x
                player.y = 1 #CHECK
                player.z = spawn_z + offset_z
            current_state = GameState.PLAYING

########################## Playing Loop #####################
######################## This is the main game loop where the game will run #####################
        elif current_state == GameState.PLAYING:
            result = start_game(screen, GameState, players, game_map)
            if isinstance(result, tuple) and result[0] == "pause":
                paused_by_player = result[1]
                current_state = GameState.PAUSED
                
            elif result == "shrine_menu":
                # Show shrine menu
                set_ortho(screen.get_width(), screen.get_height())
                result = shrine_loop(players, screen)
                
                if result == "back":
                    current_state = GameState.PLAYING
                
            elif result == "town":
                current_state = GameState.TOWN
                
            elif isinstance(result, tuple) and result[0] == "skill_tree":
                selected_player_tree = result[1]
                # Show skill tree menu
                set_ortho(screen.get_width(), screen.get_height())
                result = skill_tree_loop(screen, selected_player_tree, readonly = False)
                
                if result == "back":
                    current_state = GameState.PLAYING
                
            elif result == "merchant_menu":
                # Show merchant menu
                set_ortho(screen.get_width(), screen.get_height())
                result = show_merchant_menu(screen, players, font)
                
                if result == "playing":
                    current_state = GameState.PLAYING
                    
            elif result == "level_crystal_menu":
                # Switch to 2D and open the crystal menu
                set_ortho(screen.get_width(), screen.get_height())
                lc_res = level_crystal_menu(screen, players)
                
                set_perspective(screen.get_width(), screen.get_height())
                if isinstance(lc_res, int):
                    set_level(lc_res)
                    current_level = get_current_level()
                    game_map = Game_Map(floor_textures, wall_textures, level=current_level)
                    game_map.build_geometry()
                    for p in players:
                        p.x = 0
                        p.z = 0

                    current_state = GameState.PLAYING
                    
                elif result == "back":
                    current_state = GameState.PLAYING

            elif result == "next_level":
                current_level = get_current_level()
                game_map = Game_Map(floor_textures, wall_textures, level=current_level)
                game_map.build_geometry()
                current_state = GameState.PLAYING
            if result == "menu":
                # Revert to 2D menu screen
                set_ortho(screen.get_width(), screen.get_height())
                current_state = GameState.MENU
                
            elif result == "quit":
                current_state = GameState.QUIT

########################### Pause Loop #####################                
        elif current_state == GameState.PAUSED:
            set_menu_render_state(screen.get_width(), screen.get_height())
            set_ortho(screen.get_width(), screen.get_height())
            
            result = pause_screen_loop(screen, controller_index=paused_by_player.joystick)
            if result == "resume":
                current_state = GameState.PLAYING    
            elif result == "inventory":
                current_state = GameState.INVENTORY
            elif result == "save_menu":
                current_state = GameState.SAVE_MENU
            elif result == "skill_tree":
                current_state = GameState.SKILL_TREE
                selected_player = paused_by_player
            elif result == "menu":
                set_ortho(screen.get_width(), screen.get_height())
                current_state = GameState.MENU
            elif result == "quit":
                current_state = GameState.QUIT

############################ Save Menu Loop #####################
        elif current_state == GameState.SAVE_MENU:
            set_ortho(screen.get_width(), screen.get_height())
            result = save_menu_loop(screen, players)
            if result == "back":
                current_state = GameState.PAUSED

############################ Skill Tree Loop #####################
        elif current_state == GameState.SKILL_TREE:
            set_menu_render_state(screen.get_width(), screen.get_height())
            result = skill_tree_loop(screen, selected_player, readonly = True)
            if result == "back":
                current_state = GameState.PAUSED

############################ Inventory Loop #####################
        elif current_state == GameState.INVENTORY:
            set_ortho(screen.get_width(), screen.get_height())
            result = inventory_loop(players, screen)
            if result == "back":
                current_state = GameState.PAUSED

##################################################################                
####################### MAIN GAME LOOP ###########################
# This function is called when the game is in the PLAYING state
    
def start_game(screen, GameState, players, game_map):

    # Set the perspective for 3D rendering   
    set_perspective(screen.get_width(), screen.get_height())

    #function to check if all players are dead   
    def all_players_dead(players):
        if all(p.dead for p in players):
        
            # Clear player inventories and wallets
            for player in players:
                # Keep permanent items, clear others
                new_inventory = []
                for item in player.inventory:
                    if item and item.get("permanent"):
                        item["equipped"] = False  # Unequip on death
                        new_inventory.append(item)
                    else:
                        new_inventory.append(None)
                player.inventory = new_inventory
                player.wallet = 0
                player.health = player.max_hp  # Optional: restore full health
                player.dead = False
                player.exploding = False
                player.explode_frame = 0
                player.invulnerable_timer = 2.0  # brief invulnerability on respawn
                player.clear_equipment_textures()
                player.x = 0  # Reset position
                player.z = 0
            reset_shop_items_for_level(get_current_level())  # Reset shop items for new level
            reset_level()  # Reset the level tracker
            _reset_traps(game_map)  # Reset all traps in the game map

            # Change game state to town
            return "town"
        
    
    def _reset_traps(game_map):
        for room in getattr(game_map, "rooms", []):
            if getattr(room, "type", None) == "trap":
                room.unlock_trap()

################################## Asset loading and initialization ##################################

    COIN_IMAGE = transform.scale(
            image.load(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\money.png").convert_alpha(),
            (24, 24)
            )
    EXP_IMAGE = transform.scale(
            image.load(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\exp_orb.png").convert_alpha(),
            (24, 24)
            )

################################## The main game loop starts here ##################################
    if not pygame.mixer.music.get_busy():
        play_random_music_playlist()
    running = True
    
# Lists for tracking
    exp_drops = []
    coin_drops = []
    health_orbs = []
    enemies_to_process = []
    visible_enemies = []
    render_queue = []  # 🔥 unified draw list
    active_boss = None
    
    clock = pygame.time.Clock()
    while running:
        
        frame_start = time.perf_counter()
        section_timings = {}
        def mark(label):
            section_timings[label] = time.perf_counter()
        mark("start")
        
        
        # Target: ~45–60 FPS
        raw_dt = clock.tick(45) / 1000.0
        if raw_dt > 0.1:  # If dt exceeds 100ms, log and clamp it
            print(f"⚠️ Frame spike! raw_dt = {raw_dt:.3f}s — clamping to 0.033")
            raw_dt = 0.033

        alpha = 0.12  # Less reactive = smoother; tweak between 0.1 and 0.2
        if 'dt_smoothed' not in globals():
            dt_smoothed = raw_dt
        else:
            dt_smoothed = (1 - alpha) * dt_smoothed + alpha * raw_dt

        # Clamp to keep logic in the 16.7–22 ms range (45–60 FPS)
        dt = max(min(dt_smoothed, 1/45), 1/45)
        
        # --- Gather events once ---
        try:
            events = pygame.event.get()
        except Exception as e:
            # extremely defensive: if SDL pumps an error, don’t kill the frame
            print(f"[event] swallowed error: {e}")
            events = []

        # Feed add/remove joystick events to the input manager (safe)
        from input_devices import (
            update_from_events, hotplug_rebind_needed, clear_hotplug_flag,
            assign_controllers_to_players, get_player_joystick
        )
        try:
            update_from_events(events)
        except Exception as e:
            print(f"[hotplug/update] swallowed error: {e}")

        # Handle window close
        for event in events:
            if event.type == pygame.QUIT:
                running = False

        # Throttled rebind on real hotplug
        now = time.time()
        if hotplug_rebind_needed():
            # Optional throttle to avoid bursts; tune as desired
            if not hasattr(start_game, "_last_rebind") or (now - getattr(start_game, "_last_rebind")) > 0.25:
                assign_controllers_to_players(players)
                for p in players:
                    js = get_player_joystick(p)
                    if js is not None:
                        p.joystick = js
                start_game._last_rebind = now
                clear_hotplug_flag()

        mark("event handling")
############# Update the camera and clear the screen #############
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        mark("clear screen")
        cam_x, cam_y, cam_z = update_camera(players)
        mark("camera update")
        glColor3f(1.0, 1.0, 1.0)
        
############## Culling rooms by visibility ######################
        visibility_radius = 36  # radius in units
        visibility_radius_sq = visibility_radius * visibility_radius

        visible_rooms = set()

        for player in players:
            if player.dead:
                continue
            px, pz = player.x, player.z

            for room in game_map.rooms:
                dx = px - room.cx
                dz = pz - room.cz
                dist_sq = dx * dx + dz * dz

                if dist_sq <= visibility_radius_sq:
                    visible_rooms.add(room)
        mark("visibility")
        

################ Check for player deaths ################       
        result = all_players_dead(players)
        if result:
            return result
        
################### enemy checking by room #######################
        enemies_to_process.clear()        
        visible_enemies.clear()
        for room in game_map.rooms:
            if not getattr(room, 'discovered', False):
                continue  # 🚫 Skip undiscovered rooms

            room_enemies = []

            # Collect alive enemies
            if hasattr(room, 'enemies'):
                alive_enemies = [enemy for enemy in room.enemies if not (enemy.dead and enemy.pending_coin is None)]
                enemies_to_process.extend(alive_enemies)
                room_enemies.extend(alive_enemies)

            # Add miniboss if alive
            if hasattr(room, 'miniboss') and room.miniboss:
                if not room.miniboss.dead or room.miniboss.pending_coin:
                    enemies_to_process.append(room.miniboss)
                    room_enemies.append(room.miniboss)
                    
            # --- NEW: handle boss ---
            if hasattr(room, 'boss') and room.boss:
                boss = room.boss
                if not boss.dead or boss.pending_coin:
                    enemies_to_process.append(boss)
                    room_enemies.append(boss)

            # ✅ Add only *this room's* enemies to visible list
            visible_enemies.extend(room_enemies)

        # ✅ --- process each enemy ---
        for enemy in enemies_to_process:
            closest_player = min(
                (p for p in players if not p.dead),
                key=lambda p: math.sqrt((enemy.x - p.x)**2 + (enemy.z - p.z)**2),
                default=None
            )

            # enemy targeting logic
            if closest_player:
                enemy.update(dt, (closest_player.x, closest_player.y, closest_player.z), game_map)

            # ✅ process pending coins before removing enemy
            if enemy.pending_coin:
                if isinstance(enemy.pending_coin, list):
                    for coin in enemy.pending_coin:
                            
                        coin_drops.append(coin)
                else:
                    coin_drops.append(enemy.pending_coin)
                    
                enemy.pending_coin = None
                        
            # process health orbs
            if hasattr(enemy, 'pending_health_orbs') and enemy.pending_health_orbs:
                health_orbs.extend(enemy.pending_health_orbs)
                enemy.pending_health_orbs = []
                    
            # ✅ process regular enemy single orb
            if hasattr(enemy, 'pending_health_orb') and enemy.pending_health_orb:
                health_orbs.append(enemy.pending_health_orb)
                enemy.pending_health_orb = None
                    
            # ✅ process exp orbs
            if hasattr(enemy, 'pending_exp_orbs') and enemy.pending_exp_orbs:
                exp_drops.extend(enemy.pending_exp_orbs)
                enemy.pending_exp_orbs = []

            # ✅ per-player collision checks
            for player in players:
                if isinstance(enemy, Slime):
                    check_player_enemy_collision(player, enemy)
                elif isinstance(enemy, Goblin):
                    check_goblin_attack_arc(player, enemy)
                elif isinstance(enemy, Bat):
                    check_bat_projectiles(player, enemy)
                elif isinstance(enemy, DemonMini):
                    check_demonmini_attack_arc(player, enemy)
                    check_demonmini_projectile_hits(player, enemy)

############### cleanup dead enemies AFTER processing ############### ------------------This must be moved to the for ROOM loop above---------
            if hasattr(room, 'miniboss') and room.miniboss and room.miniboss.dead:
                room.miniboss = None

            if hasattr(room, 'enemies'):
                room.enemies = [e for e in room.enemies if not e.dead]
        mark("enemy logic")
                        
################## pause requesting and player updates #######################

        for player in players:
            player.update(dt, game_map, visible_enemies)
            if player.request_pause == True:
                player.request_pause = False

                return ("pause", player)


############################################### INTERACTIONS ####################################################

                                # each interactable room will be checked for interaction

#################################################################################################################
            
################# portal checks #######################
            for room in visible_rooms:
                if room.has_portal:
                    dx = player.x - room.cx
                    dz = player.z - room.cz
                    dist_squared = (dx**2 + dz**2)

                    if not player.dead and dist_squared < 4.0 and player.joystick.get_button(3):
                        from level_tracker import advance_level
                        advance_level()
                        for p in players:
                            p.x = 0
                            p.z = 0
                        
                        return "next_level"
                    
########################### shrine interaction #######################
                if room.type == "home":
                    dx = player.x - (room.cx + 7)
                    dz = player.z - room.cz
                    dist_squared = (dx**2 + dz**2)

                    if not player.dead and dist_squared < 9.0 and player.joystick.get_button(3):
                        return "shrine_menu"
            
########################### merchant room interaction #######################                           
                if room.type == "home":
                    dx = player.x - (room.cx - 7)
                    dz = player.z - room.cz
                    dist_squared = (dx**2 + dz**2)

                    if not player.dead and dist_squared < 9.0 and player.joystick.get_button(3):
                        return "merchant_menu"
                    
####################### skill tree room interaction #######################

                if room.type == "home":
                    dx = player.x - room.cx
                    dz = player.z - (room.cz + 7)
                    dist_squared = (dx**2 + dz**2)

                    if not player.dead and dist_squared < 9.0 and player.joystick.get_button(3):
                        return ("skill_tree", player)
                    
####################### level crystal interaction #######################
                if room.type == "home":
                    dx = player.x - (room.cx + 9)   # ↘ corner: +X, -Z
                    dz = player.z - (room.cz - 9)
                    dist_squared = (dx*dx + dz*dz)

                    if not player.dead and dist_squared < 9.0 and player.joystick.get_button(3):  # Y
                        return "level_crystal_menu"
                    
####################### health shrine interaction #######################
                if room.type == "health room":
                    dx = player.x - room.cx
                    dz = player.z - room.cz
                    dist_squared = (dx**2 + dz**2)

                    if not player.dead and dist_squared < 25.0 and player.joystick.get_button(3):
                        room.healthshrine.mass_heal(players)
                        
####################### trap room interaction #######################
                if room.type == "trap":
                    room.update_gates(dt)
                    if not player.dead:
                        if room.trap_skip_update:
                            continue
                        elif not room.trap_triggered:
                            trap_result = room.check_and_trigger_trap(player)
                            if trap_result:
                                room.trigger_trap(players)
                        else:
                            if (not player.dead and room.trap_triggered):
                                room.update_trap(dt, level = 1)                  ## WARNING: This is a hardcoded level, change later
                                
                                          
####################### treasure room interaction #######################                    
                if room.type == "treasure" and room.treasure_opened == False:
                    dx = player.x - room.cx
                    dz = player.z - room.cz
                    dist_squared = (dx**2 + dz**2)

                    if not player.dead and dist_squared < 25.0 and player.joystick.get_button(3):
                        room.open_treasure()
                    
################# Append treasure coins directly to main coin_drops ######################
                        num_coins = random.randint(5, 15)
                        for _ in range(num_coins):
                            angle = random.uniform(0, 2 * math.pi)
                            radius = random.uniform(1.0, 5.0)
                            drop_x = room.cx + math.cos(angle) * radius
                            drop_z = room.cz + math.sin(angle) * radius
                            coin_drops.append(CoinDrop(drop_x, drop_z, value = 1))  # reusing CoinDrop for visual
                
        mark("player updates")                 

####################################### DRAWING ###################################################################

                # organize the render queue and apply correct gl functions and states
                
###################################################################################################################
                            
        ############################## Draw / pickup health orbs ##############################

        for orb in health_orbs:
            for player in players:
                if not player.dead:
                    if orb.check_pickup(player):
                        break  # One player picks it up, stop checking
            render_queue.append(orb)  # Add to render queue for drawing

        # 🧹 Remove collected orbs
        health_orbs[:] = [orb for orb in health_orbs if not orb.collected]
        
        ############################## Draw / pickup coins ##############################        
        for coin in coin_drops:
            coin.update()  # Update coin position if needed
            for player in players:
                if not player.dead:
                    coin.check_pickup(player)
        
            render_queue.append(coin)  # Add to render queue for drawing
        # 🧹 Remove collected coins
        coin_drops[:] = [coin for coin in coin_drops if not coin.collected]
        
        ############################## Draw / pickup exp orbs ##############################
        for exp in exp_drops:
            for player in players:
                if not player.dead:
                    if exp.check_pickup(player):
                        break
            render_queue.append(exp)
        # 🧹 Remove collected EXP orbs
        exp_drops[:] = [exp for exp in exp_drops if not exp.collected]
        
        mark("orb and coin pickup")
        
        ############################### room objects ###############################
         
        for room in visible_rooms:
            if room.type == "home" and room.discovered:
                render_queue.append(room.merchant)
                render_queue.append(room.shrine)
                render_queue.append(room.skill_tree_terminal)
                render_queue.append(room.level_crystal)
            
            if room.type == "treasure" and room.discovered:
                render_queue.append(room.treasure_sprite)
                
            if room.type == "health room" and room.discovered:
                render_queue.append(room.healthshrine)
                
            if room.type == "trap" and room.discovered:
                render_queue.extend(room.gates)
                
            if room.has_portal == True and room.discovered:
                render_queue.append(room.portal)
        
        mark("room objects")
        ################## Rendering Queue ######################
        ################## eventually all objects will be drawn here ######################
        ################ Draw the background and the game map ################
        
        draw_background_back_wall_and_floor(background_texture_id, cam_x, cam_y, 1280, 720)
        mark("background")
        game_map.draw(players, visible_rooms)
        mark("map draw")
        draw_health_hud(players, screen, font, COIN_IMAGE, EXP_IMAGE)
        mark("health hud")
        
        
        #glDepthMask(GL_TRUE)
        #glDisable(GL_BLEND)
        #glEnable(GL_DEPTH_TEST)
        
        # Sort render queue by distance from camera
        
        render_queue.extend(players)
        render_queue.extend(visible_enemies)
        render_queue.sort(key=lambda obj: obj.distance_from_camera(cam_x, cam_y, cam_z), reverse=True)
            
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)
        
        # Count types of objects
        #type_counts = Counter(type(obj).__name__ for obj in render_queue)

        #print(f"\n🧮 Render Queue Analysis — Total: {len(render_queue)} objects")
        #for obj_type, count in type_counts.most_common():
            #print(f"• {obj_type}: {count}")
        for obj in render_queue:
            obj.draw()
        
        mark("draw")
        render_queue.clear()  # Clear the render queue after drawing
        
        glDepthMask(GL_TRUE)  # Re-enable depth mask for subsequent draws
        glDisable(GL_BLEND)
        glDisable(GL_DEPTH_TEST)
               
################################ Draw group HUD ###############################
        draw_group_hud(screen, get_current_level(), game_map.rooms, players)
        
############################## Draw the boss health bar ##############################
        # 🩸 Draw miniboss HUD bar if any alive
        # 1) update the active_boss if needed
        if (active_boss is None) or getattr(active_boss, "dead", False):
            active_boss = None
            for room in game_map.rooms:
                if getattr(room, "discovered", False) and hasattr(room, "miniboss") and room.miniboss:
                    if not getattr(room.miniboss, "dead", False):
                        active_boss = room.miniboss
                        break  # pick the first discovered alive miniboss

        # 2) draw the boss bar if we have an active, alive boss
        if active_boss and not active_boss.dead:
            # make sure your miniboss has both .health and .max_hp set in its class init
            draw_boss_bar(
                screen,
                name=getattr(active_boss, "name", "Boss"),
                current_hp=getattr(active_boss, "health", 0),
                max_hp=getattr(active_boss, "max_hp", getattr(active_boss, "health", 1)),
                font=font
            )

############################ flip the display ##############################
        mark("hud")      
        pygame.display.flip()
        mark("display flip")

        frame_end = time.perf_counter()
        labels = list(section_timings.keys())
        #print("📊 Frame Breakdown:")
        #for i in range(1, len(labels)):
        #    delta = (section_timings[labels[i]] - section_timings[labels[i - 1]]) * 1000
        #    print(f"  {labels[i - 1]} → {labels[i]}: {delta:.2f} ms")

        #total = (frame_end - frame_start) * 1000
        #print(f"🕒 Total Frame Time: {total:.2f} ms\n")
        
    pygame.quit()
    
 
if __name__ == "__main__":
    main()