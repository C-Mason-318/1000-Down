import time
from weapons.sword import Sword
from weapons.axe import Axe
from weapons.bow import Bow
from weapons.staff import Staff
from weapons.dagger import Daggers
from weapons.weapon_factory import generate_weapon
from rings.ring_factory import generate_ring 
from headwear.headwear_factory import generate_headwear
from chestwear.chest_wear_factory import generate_chestwear

from utils import draw_texture_quad
from utils import load_texture_from_image
import pygame
from OpenGL.GL import *
import random
from level_tracker import get_current_level
from PIL import Image
from utils import swap_color

def draw_texture_quad_uv(tex_id, x, y, w, h, u0, v0, u1, v1):
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glColor4f(1.0, 1.0, 1.0, 1.0)

    glBegin(GL_QUADS)
    glTexCoord2f(u0, v0); glVertex2f(x,     y)
    glTexCoord2f(u1, v0); glVertex2f(x + w, y)
    glTexCoord2f(u1, v1); glVertex2f(x + w, y + h)
    glTexCoord2f(u0, v1); glVertex2f(x,     y + h)
    glEnd()

    glBindTexture(GL_TEXTURE_2D, 0)
    glDisable(GL_TEXTURE_2D)

SHOP_ITEMS_BY_LEVEL = {}


def reset_shop_items_for_level(level):
    if level in SHOP_ITEMS_BY_LEVEL:
        del SHOP_ITEMS_BY_LEVEL[level]

class ConfirmationSystem:
    def __init__(self):
        self.messages = {}  # {player_obj: (message, expiry_time)}

    def add_message(self, player, text, duration=5):
        self.messages[player] = (text, time.time() + duration)

    def get_message(self, player):
        if player in self.messages:
            msg, expiry = self.messages[player]
            if time.time() < expiry:
                return msg
        return None

def show_merchant_menu(screen, players, font, town_mode=False):
    
    REVIVE_ICON = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\icons_for_items\revive.png")
    
    # 6-frame, single-row spritesheet
    ARROW_SHEET_PATH = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\merchant arrow.png"
    ARROW_TEX = load_texture_from_image(ARROW_SHEET_PATH)

    ARROW_COLS = 6
    ARROW_ROWS = 1
    ARROW_FPS  = 10  # adjust speed

    arrow_frame = 0
    arrow_accum = 0.0
    
    clock = pygame.time.Clock()

    
    selected_indices = {p: 0 for p in players}
    running = True
    last_input_times = {p: {"axis": 0, "hat": 0, "button": 0} for p in players}
    input_cooldown = 0.1
    confirmations = ConfirmationSystem()
    level = get_current_level()
    
    if town_mode:
    
        # 💡 Generate 15 rank 1 weapons (3 of each type)
        weapon_types = ["sword", "daggers", "axe", "bow", "staff"]
        items_for_sale = []

        for wtype in weapon_types:
            for _ in range(3):
                items_for_sale.append(generate_weapon(wtype, rank=1))
                
    elif level not in SHOP_ITEMS_BY_LEVEL and not town_mode:
        available_types = ["sword", "daggers", "axe", "bow", "staff"]
        random.shuffle(available_types)
        items_for_sale = [generate_weapon(wtype, rank=1) for wtype in available_types[:3]]
        available_headwear_items = [generate_headwear(1) for _ in range(3)]
        items_for_sale.extend(available_headwear_items)
        available_chestwear_items = [generate_chestwear(1) for _ in range(3)]
        items_for_sale.extend(available_chestwear_items)
        available_ring_items = [generate_ring(1) for _ in range(3)]
        items_for_sale.extend(available_ring_items)

        items_for_sale.append({
        "name": "Revive All Players",
        "type": "function",
        "cost": 25,
        "description": "Resurrect the homies! -$25",
        "function": lambda players: [
            setattr(p, "dead", False) or setattr(p, "health", p.max_hp)
            for p in players if p.dead
        ],
        "icon": REVIVE_ICON
        })
        SHOP_ITEMS_BY_LEVEL[level] = items_for_sale
    else:
        items_for_sale = SHOP_ITEMS_BY_LEVEL[level]

    while running:
        
        dt = clock.tick(60) / 1000.0  # you already have a clock in this file
        arrow_accum += dt
        frame_time = 1.0 / ARROW_FPS
        while arrow_accum >= frame_time:
            arrow_accum -= frame_time
            arrow_frame = (arrow_frame + 1) % (ARROW_COLS * ARROW_ROWS)
        
        screen_width, screen_height = screen.get_width(), screen.get_height()
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, screen_width, screen_height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_TEXTURE_2D)

        # Background
        glColor4f(8.0, 8.0, 8.0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(100, 100)
        glVertex2f(screen_width - 100, 100)
        glVertex2f(screen_width - 100, screen_height - 100)
        glVertex2f(100, screen_height - 100)
        glEnd()
        
        columns = 4
        rows = 4
        slot_width = 150
        slot_height = 100
        spacing_x = 40
        spacing_y = 40

        grid_start_x = (screen_width - (columns * slot_width + (columns - 1) * spacing_x)) // 2
        grid_start_y = 140  # Y-offset from top of screen

        for i, entry in enumerate(items_for_sale):
            col = i % columns
            row = i // columns

            slot_x = grid_start_x + col * (slot_width + spacing_x)
            slot_y = grid_start_y + row * (slot_height + spacing_y)


            if entry["icon"]:
                draw_texture_quad(entry["icon"], slot_x + 30, slot_y - 8, 64, 64)
                
            # Draw name
            label = font.render(entry["name"], True, (0, 0, 0))
            tex_data = pygame.image.tostring(label, "RGBA", True)
            glRasterPos2f(slot_x, slot_y + 68)
            glDrawPixels(label.get_width(), label.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, tex_data)
            
            # Draw description or cost
            desc_label = font.render(entry["description"], True, (0, 0, 0))
            desc_data = pygame.image.tostring(desc_label, "RGBA", True)
            glRasterPos2f(slot_x, slot_y + 88)
            glDrawPixels(desc_label.get_width(), desc_label.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, desc_data)


            # Show player indicators & confirmations
            for player_offset, p in enumerate(players):
                if selected_indices[p] == i:
                    pointer_text = f"[{p.name} | Money: {p.wallet}]"
                    pointer_label = font.render(pointer_text, True, (255, 0, 0))
                    pointer_data = pygame.image.tostring(pointer_label, "RGBA", True)
                    glRasterPos2f(slot_x, slot_y - 20 - player_offset * 18)
                    glDrawPixels(pointer_label.get_width(), pointer_label.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, pointer_data)
                    
                    ARROW_W, ARROW_H = 48, 36
                    ARROW_MARGIN = -20

                    # current frame UVs (single-row sheet)
                    u_step = 1.0 / ARROW_COLS
                    v_step = 1.0 / ARROW_ROWS
                    col_f = arrow_frame % ARROW_COLS
                    row_f = arrow_frame // ARROW_COLS
                    u0 = col_f * u_step
                    u1 = u0 + u_step
                    v0 = row_f * v_step
                    v1 = v0 + v_step   # swap v0/v1 if flipped
                    
                    FLIP_ARROW_X = True
                    if FLIP_ARROW_X:
                        u0, u1 = u1, u0

                    # place the arrow to the right of the text, baseline aligned
                    pointer_x = slot_x
                    pointer_y = slot_y - 20 - player_offset * 18
                    arrow_x = pointer_x + pointer_label.get_width() + ARROW_MARGIN
                    arrow_y = pointer_y + pointer_label.get_height() - ARROW_H

                    draw_texture_quad_uv(ARROW_TEX, arrow_x, arrow_y, ARROW_W, ARROW_H, u0, v0, u1, v1)

                    confirmation = confirmations.get_message(p)
                    if confirmation:
                        confirm_surf = font.render(confirmation, True, (0, 0, 0))
                        confirm_data = pygame.image.tostring(confirm_surf, "RGBA", True)
                        glRasterPos2f(slot_x, slot_y + slot_height + 10 + player_offset * 18)
                        glDrawPixels(confirm_surf.get_width(), confirm_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, confirm_data)


        glEnable(GL_DEPTH_TEST)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        pygame.display.flip()

        
        current_time = time.time()
        for event in pygame.event.get():
            if event.type == pygame.JOYHATMOTION:
                for p in players:
                    if event.joy == p.joystick.get_id():
                        if current_time - last_input_times[p]["hat"] >= input_cooldown:

                                # D-Pad support
                            if event.type == pygame.JOYHATMOTION:
                                dx, dy = event.value
                                rows = 4
                                cols = 4
                                total_items = len(items_for_sale)

                                current_index = selected_indices[p]
                                row = current_index // cols
                                col = current_index % cols

                                if dy == 1:  # Up
                                    row = (row - 1) % rows
                                elif dy == -1:  # Down
                                    row = (row + 1) % rows
                                elif dx == -1:  # Left
                                    col = (col - 1) % cols
                                elif dx == 1:  # Right
                                    col = (col + 1) % cols

                                new_index = row * cols + col
                                if new_index < total_items:
                                    selected_indices[p] = new_index
                                    last_input_times[p]["hat"] = current_time

            elif event.type == pygame.JOYAXISMOTION:
                for p in players:
                    if event.joy == p.joystick.get_id():
                        if current_time - last_input_times[p]["axis"] >= input_cooldown:
                            cols = 4
                            rows = 4
                            total_items = len(items_for_sale)

                            index = selected_indices[p]
                            row = index // cols
                            col = index % cols

                            threshold = 0.9  # Analog sticks need a higher deadzone

                            if event.axis == 0:  # Left stick horizontal
                                if event.value < -threshold:
                                    col = (col - 1) % cols
                                    last_input_times[p]["axis"] = current_time
                                elif event.value > threshold:
                                    col = (col + 1) % cols
                                    last_input_times[p]["axis"] = current_time

                            elif event.axis == 1:  # Left stick vertical
                                if event.value < -threshold:
                                    row = (row - 1) % rows
                                    last_input_times[p]["axis"] = current_time
                                elif event.value > threshold:
                                    row = (row + 1) % rows
                                    last_input_times[p]["axis"] = current_time

                            new_index = row * cols + col
                            if new_index < total_items:
                                selected_indices[p] = new_index
                                
                                    
            elif event.type == pygame.JOYBUTTONDOWN:
                for p in players:
                    if event.joy == p.joystick.get_id():
                        if current_time - last_input_times[p]["button"] >= input_cooldown:
                            if event.button == 0:  # A button = Buy
                                        
                                idx = selected_indices[p]
                                        
                                if idx >= len(items_for_sale):
                                    confirmations.add_message(p, "This slot is empty!")
                                    continue  # skip this input cycle
                                entry = items_for_sale[idx]
                                if entry["type"] == "function":
                                    if p.wallet >= entry["cost"]:
                                        entry["function"](players)
                                        p.wallet -= entry["cost"]
                                        confirmations.add_message(p, f"{p.name} revived the team!")
                                        del items_for_sale[idx]
                                        selected_indices[p] = max(0, min(selected_indices[p], len(items_for_sale) - 1))
                                        continue  # Skip the rest of the button logic
                                    else:
                                        confirmations.add_message(p, "Not enough coins!")
                                        continue  # Skip the rest of the button logic
                                                
                                idx = selected_indices[p]
                                if not items_for_sale:
                                    confirmations.add_message(p, "🛒 The shop is empty!")
                                    continue  # Skip the rest of the button logic
                                else:
                                    entry = items_for_sale[idx]
                                    if p.wallet >= entry["cost"]:
                                        for i in range(len(p.inventory)):
                                            if p.inventory[i] is None:
                                                p.inventory[i] = entry
                                                entry["owner"] = p
                                                p.wallet -= entry["cost"]
                                                confirmations.add_message(p, f"{p.name} bought {entry['name']}!")
                                                success = True
                                                break
                                        if success == True:
                                            del items_for_sale[idx]
                                            # Clamp the selected index to stay within the new length
                                            if len(items_for_sale) == 0:
                                                selected_indices[p] = 0
                                            else:
                                                selected_indices[p] = max(0, min(selected_indices[p], len(items_for_sale) - 1))
                                        else:
                                            confirmations.add_message(p, f"{p.name}'s inventory is full!")
                                    else:
                                        confirmations.add_message(p, f"{p.name} doesn't have enough gold!")

                            elif event.button == 1:  # B = Exit
                                return "playing"

                            last_input_times[p]["button"] = current_time
                                