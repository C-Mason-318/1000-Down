import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from player_obj import Player
import os
import json
from save_manager import load_game
from input_devices import clear_mappings

# Define a Character class to store selectable character data
class CharacterOption:
    def __init__(self, name, color, description):
        self.name = name
        self.color = color
        self.description = description
        
COLOR_GRID = [
    [(1, 0, 0), (1, 0.5, 0.5), (1, 1, 0), (1, 0.6, 0), (0.5, 0.3, 0), (1, 1, 1)],
    [(0, 1, 0), (0.5, 1, 0.5), (0.3, 1, 0.3), (0.1, 0.8, 0.1), (0.4, 0.7, 0.2), (0.9, 1, 0.8)],
    [(0, 0, 1), (0.3, 0.3, 1), (0.5, 0.5, 1), (0.6, 0.6, 1), (0.2, 0.2, 0.8), (0.8, 0.8, 1)],
    [(1, 0, 1), (0.9, 0.6, 1), (0.8, 0.2, 0.8), (0.7, 0.4, 0.7), (0.6, 0.3, 0.6), (0.5, 0, 0.5)],
    [(0, 1, 1), (0.5, 1, 1), (0.2, 0.8, 0.8), (0.4, 0.7, 0.7), (0.6, 1, 1), (0.8, 1, 1)],
    [(0.3, 0.3, 0.3), (0.5, 0.5, 0.5), (0.6, 0.4, 0.2), (0.9, 0.9, 0.9), (0.7, 0.3, 0.1), (0.1, 0.1, 0.1)]
]
        
KEYBOARD_ROWS = [
    list("ABCDEF"),
    list("GHIJKL"),
    list("MNOPQR"),
    list("STUVWX"),
    ['Y', 'Z', '_', '<', 'OK']]

def list_save_files(directory="saves"):
    if not os.path.exists(directory):
        return []

    save_entries = []
    for filename in os.listdir(directory):
        if filename.endswith(".json"):
            filepath = os.path.join(directory, filename)
            try:
                with open(filepath, "r") as f:
                    data = json.load(f)
                    player_name = data.get("name", "Unknown")
                    save_entries.append((player_name, filename))
            except Exception as e:
                print(f"⚠ Failed to read {filename}: {e}")
                save_entries.append(("Corrupted", filename))
    return save_entries
    
class PlayerSelectSlot:
    def __init__(self, joystick=None):
        self.active = False
        self.joystick = joystick
        self.name = None
        self.name_input = ""
        self.joined_time = 0
        self.axis_timer = 0
        self.button_cooldown = 0 
        self.state = "waiting"  # waiting, new_or_load, selecting, locked
        self.selected_index = 0
        self.locked_in = False
        self.color_row = 0
        self.color_col = 0
        self.selected_color = (1.0, 1.0, 1.0)
        self.loaded_player = None
        self.save_files = list_save_files()
        self.selected_save_index = 0
        self.load_confirmation = None

    def update(self, dt):
        if not self.joystick:
            return

        now = pygame.time.get_ticks()
        self.button_cooldown = max(0, self.button_cooldown - dt)

        if self.state == "waiting":
            if self.joystick.get_button(0) and self.button_cooldown <= 0:  # A button
                self.active = True
                self.joined_time = now
                self.state = "new_or_load"
                self.button_cooldown = 300  # Cooldown for button press

        elif self.state == "new_or_load" and self.button_cooldown == 0:
            self.axis_timer += dt

            axis_y = self.joystick.get_axis(1)  # 🟢 switch from axis_x to axis_y for vertical
            num_options = len(self.save_files) + 1  # +1 for "Create New Character" option

            if self.axis_timer >= 200:
                if axis_y > 0.5:
                    self.selected_save_index = (self.selected_save_index + 1) % num_options
                    self.axis_timer = 0
                elif axis_y < -0.5:
                    self.selected_save_index = (self.selected_save_index - 1) % num_options
                    self.axis_timer = 0

            if self.joystick.get_button(0):  # ✅ A button confirms selection
                if self.selected_save_index == 0:
                    # → Player chose "Create New Character"
                    self.state = "selecting"
                    self.axis_timer = 0
                    self.button_cooldown = 300
                else:
                    # → Player chose an existing save
                    selected_file = os.path.join("saves", self.save_files[self.selected_save_index - 1][1])
                    try:
                        self.loaded_player = load_game(Player, self.joystick, filename=selected_file)
                        self.selected_color = self.loaded_player.color
                        self.locked_in = True
                        self.state = "locked"
                        self.load_confirmation = f"✔ Loaded {self.loaded_player.name}"
                    except Exception as e:
                        self.load_confirmation = f"⚠ {e}"
                    self.button_cooldown = 300

            elif self.joystick.get_button(1):  # 🟢 B = back to waiting
                self.active = False
                self.state = "waiting"
                self.button_cooldown = 300

        elif self.state == "selecting":
            self.axis_timer += dt
            if self.axis_timer >= 200:
                axis_x = self.joystick.get_axis(0)
                axis_y = self.joystick.get_axis(1)

                if axis_x > 0.5:
                    self.color_col = (self.color_col + 1) % len(COLOR_GRID[0])
                    self.axis_timer = 0
                elif axis_x < -0.5:
                    self.color_col = (self.color_col - 1) % len(COLOR_GRID[0])
                    self.axis_timer = 0
                elif axis_y > 0.5:
                    self.color_row = (self.color_row + 1) % len(COLOR_GRID)
                    self.axis_timer = 0
                elif axis_y < -0.5:
                    self.color_row = (self.color_row - 1) % len(COLOR_GRID)
                    self.axis_timer = 0

            if self.joystick.get_button(0) and self.button_cooldown == 0:
                float_color = COLOR_GRID[self.color_row][self.color_col]
                self.selected_color = tuple(int(c * 255) for c in float_color)
                self.state = "naming"
                self.kb_row, self.kb_col = 0, 0
                self.button_cooldown = 300
            elif self.joystick.get_button(1) and self.button_cooldown == 0:
                self.state = "new_or_load"
                self.button_cooldown = 300              
                
        elif self.state == "naming":
            self.axis_timer += dt
            axis_x = self.joystick.get_axis(0)
            axis_y = self.joystick.get_axis(1)
            if self.axis_timer >= 200:
                if axis_x > 0.5:
                    self.kb_col = (self.kb_col + 1) % len(KEYBOARD_ROWS[self.kb_row])
                    self.axis_timer = 0
                elif axis_x < -0.5:
                    self.kb_col = (self.kb_col - 1) % len(KEYBOARD_ROWS[self.kb_row])
                    self.axis_timer = 0
                elif axis_y > 0.5:
                    self.kb_row = (self.kb_row + 1) % len(KEYBOARD_ROWS)
                    self.kb_col = min(self.kb_col, len(KEYBOARD_ROWS[self.kb_row]) - 1)
                    self.axis_timer = 0
                elif axis_y < -0.5:
                    self.kb_row = (self.kb_row - 1) % len(KEYBOARD_ROWS)
                    self.kb_col = min(self.kb_col, len(KEYBOARD_ROWS[self.kb_row]) - 1)
                    self.axis_timer = 0

            if self.joystick.get_button(0) and self.button_cooldown == 0:  # A button
                key = KEYBOARD_ROWS[self.kb_row][self.kb_col]
                if key == "<":
                    self.name_input = self.name_input[:-1]
                elif key == "OK":
                    self.name = self.name_input if self.name_input.strip() else "Player"
                    self.state = "locked"
                    self.locked_in = True
                    self.button_cooldown = 300
                else:
                    self.name_input += key
                    self.button_cooldown = 300
                    
            if self.joystick.get_button(2) and self.button_cooldown == 0:  # X button also deletes
                self.name_input = self.name_input[:-1]
                self.button_cooldown = 300
                
            if self.joystick.get_button(1) and self.button_cooldown == 0:  # B button cancels naming
                self.state = "selecting"
                self.button_cooldown = 300

        elif self.joystick.get_button(1) and self.button_cooldown == 0:
            self.state = "selecting"
            self.button_cooldown = 300
        
        elif self.state == "locked" and self.button_cooldown == 0:
            if self.joystick.get_button(1):
                self.state = "selecting"
                self.locked_in = False
                self.button_cooldown = 300

    def get_selected_character(self):
        return self.selected_color if self.locked_in else None
    
    def is_ready(self):
        return self.locked_in

    def get_player_instance(self):
        if self.loaded_player:
            return self.loaded_player
        return Player(
        name=self.name,
        joystick=self.joystick,
        color=self.selected_color
        )

def character_selection_loop(screen):
    pygame.joystick.init()
    joysticks = [pygame.joystick.Joystick(i) for i in range(pygame.joystick.get_count())]
    for joy in joysticks:
        joy.init()

    width, height = screen.get_width(), screen.get_height()
    font = pygame.font.SysFont('Arial', 24)
    large_font = pygame.font.SysFont('Arial', 32, bold=True)

    slots = [PlayerSelectSlot(joy) for joy in joysticks[:4]]
    clock = pygame.time.Clock()
    
    clear_mappings()  # Clear previous controller-to-player mappings

    running = True
    while running:
        dt = clock.tick(60)

        for event in pygame.event.get():
            if event.type == QUIT:
                return "quit", []

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        glOrtho(0, width, height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_TEXTURE_2D)

        all_ready = True
        for i, slot in enumerate(slots):
            slot.update(dt)
            if not slot.locked_in:
                all_ready = False

            box_w = width // 2
            box_h = height // 2
            box_x = (i % 2) * box_w
            box_y = (i // 2) * box_h

            glColor3f(0.1, 0.1, 0.1)
            glBegin(GL_QUADS)
            glVertex2f(box_x, box_y)
            glVertex2f(box_x + box_w, box_y)
            glVertex2f(box_x + box_w, box_y + box_h)
            glVertex2f(box_x, box_y + box_h)
            glEnd()

            if slot.state == "waiting":
                msg = "Press A to Join!"
                
            elif slot.state == "new_or_load":
                msg = "Press A To Select!     Press B to go Back!"

                # ✅ PREPEND "Create New Character" as a special entry
                entries = [("Create New Character", None)] + slot.save_files

                for idx, entry in enumerate(entries):
                    is_selected = (idx == slot.selected_save_index)
                    prefix = "→ " if is_selected else "   "
                    color = (255, 255, 0) if is_selected else (200, 200, 200)

                    display_name = f"{prefix}{entry[0]}"  # entry[0] is name string

                    name_surface = font.render(display_name, True, color)
                    name_tex = pygame.image.tostring(name_surface, "RGBA", True)

                    name_x = box_x + 40
                    name_y = box_y + 80 + idx * 30  # keeps same vertical spacing

                    glRasterPos2f(name_x, name_y)
                    glDrawPixels(name_surface.get_width(), name_surface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, name_tex)
            
            elif slot.state == "selecting":
                box_cx = box_x + box_w // 2
                box_cy = box_y + box_h // 2
                cell_size = 30
                spacing = 8

                for r, row in enumerate(COLOR_GRID):
                    for c, color in enumerate(row):
                        x = box_cx + (c - len(row)//2) * (cell_size + spacing)
                        y = box_cy + (r - len(COLOR_GRID)//2) * (cell_size + spacing)
                        glColor3f(*color)
                        glBegin(GL_QUADS)
                        glVertex2f(x, y)
                        glVertex2f(x + cell_size, y)
                        glVertex2f(x + cell_size, y + cell_size)
                        glVertex2f(x, y + cell_size)
                        glEnd()

                        if slot.color_row == r and slot.color_col == c:
                            glColor3f(1, 1, 0)
                            glBegin(GL_LINE_LOOP)
                            glVertex2f(x - 2, y - 2)
                            glVertex2f(x + cell_size + 2, y - 2)
                            glVertex2f(x + cell_size + 2, y + cell_size + 2)
                            glVertex2f(x - 2, y + cell_size + 2)
                            glEnd()

                msg = "Choose your player color"
            
            elif slot.state == "locked":
                glColor3f(*slot.selected_color)
                glBegin(GL_QUADS)
                glVertex2f(box_x + box_w//2 - 40, box_y + box_h//2 - 40)
                glVertex2f(box_x + box_w//2 + 40, box_y + box_h//2 - 40)
                glVertex2f(box_x + box_w//2 + 40, box_y + box_h//2 + 40)
                glVertex2f(box_x + box_w//2 - 40, box_y + box_h//2 + 40)
                glEnd()
                msg = "Locked In"
            
                
            elif slot.state == "naming":
                glColor3f(*slot.selected_color)
                glBegin(GL_QUADS)
                glVertex2f(box_x + box_w//2 - 40, box_y + box_h//2 - 40)
                glVertex2f(box_x + box_w//2 + 40, box_y + box_h//2 - 40)
                glVertex2f(box_x + box_w//2 + 40, box_y + box_h//2 + 40)
                glVertex2f(box_x + box_w//2 - 40, box_y + box_h//2 + 40)
                glEnd()

                # display current name input
                input_surface = large_font.render(f"Name: {slot.name_input}", True, (255, 255, 255))
                tex_data = pygame.image.tostring(input_surface, "RGBA", True)
                glRasterPos2f(box_x + 20, box_y + 60)
                glDrawPixels(input_surface.get_width(), input_surface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, tex_data)

                # draw the keyboard
                for r, row in enumerate(KEYBOARD_ROWS):
                    for c, char in enumerate(row):
                        is_selected = (r == slot.kb_row and c == slot.kb_col)
                        color = (255, 255, 0) if is_selected else (200, 200, 200)
                        key_surface = font.render(char, True, color)
                        key_tex = pygame.image.tostring(key_surface, "RGBA", True)
                        key_x = box_x + 40 + c * 30
                        key_y = box_y + 100 + r * 30
                        glRasterPos2f(key_x, key_y)
                        glDrawPixels(key_surface.get_width(), key_surface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, key_tex)

            text_surface = font.render(msg, True, (255, 255, 255))
            text_tex = pygame.image.tostring(text_surface, "RGBA", True)
            glRasterPos2f(box_x + 20, box_y + 20)
            glDrawPixels(text_surface.get_width(), text_surface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, text_tex)
                        

        if all_ready and any(slot.locked_in for slot in slots):
            pygame.time.wait(300)
            players = [slot.get_player_instance() for slot in slots if slot.locked_in]
            return "character_selected", players

        pygame.display.flip()