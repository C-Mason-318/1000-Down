import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from player_obj import Player

# Define a Character class to store selectable character data
class CharacterOption:
    def __init__(self, name, color, description):
        self.name = name
        self.color = color
        self.description = description
        
KEYBOARD_ROWS = [
    list("ABCDEF"),
    list("GHIJKL"),
    list("MNOPQR"),
    list("STUVWX"),
    ['Y', 'Z', '_', '<', 'OK']]

# Sample list of available characters
CHARACTER_OPTIONS = [
    CharacterOption("Red Monkey", (1.0, 0.2, 0.2), "Balanced fighter with fast punches."),
    CharacterOption("Blue Mage", (0.2, 0.4, 1.0), "Long-range spells and utility magic."),
    CharacterOption("Green Tank", (0.2, 1.0, 0.2), "High health and powerful melee swings."),
]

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
            if self.joystick.get_button(0):
                self.state = "selecting"
                self.axis_timer = 0
                self.button_cooldown = 300
            elif self.joystick.get_button(1):
                self.active = False
                self.state = "waiting"
                self.button_cooldown = 300

        elif self.state == "selecting":
            self.axis_timer += dt
            axis_x = self.joystick.get_axis(0)
            if self.axis_timer >= 200:
                if axis_x > 0.5:
                    self.selected_index = (self.selected_index + 1) % len(CHARACTER_OPTIONS)
                    self.axis_timer = 0
                elif axis_x < -0.5:
                    self.selected_index = (self.selected_index - 1) % len(CHARACTER_OPTIONS)
                    self.axis_timer = 0
                    
                    

            if self.joystick.get_button(0) and self.button_cooldown == 0:
                self.state = "naming"  # ⬅️ Go to naming instead of locked directly
                self.name_input = ""
                self.kb_row, self.kb_col = 0, 0  # Virtual keyboard cursor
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

        elif self.joystick.get_button(1) and self.button_cooldown == 0:
            self.state = "selecting"
            self.button_cooldown = 300
        
        elif self.state == "locked" and self.button_cooldown == 0:
            if self.joystick.get_button(1):
                self.state = "selecting"
                self.locked_in = False
                self.button_cooldown = 300

    def get_selected_character(self):
        return CHARACTER_OPTIONS[self.selected_index] if self.locked_in else None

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
                msg = "Press A to Join"
            elif slot.state == "new_or_load":
                msg = "A: New Game  |  B: Back"
            elif slot.state == "selecting":
                character = CHARACTER_OPTIONS[slot.selected_index]
                glColor3f(*character.color)
                glBegin(GL_QUADS)
                glVertex2f(box_x + box_w//2 - 40, box_y + box_h//2 - 40)
                glVertex2f(box_x + box_w//2 + 40, box_y + box_h//2 - 40)
                glVertex2f(box_x + box_w//2 + 40, box_y + box_h//2 + 40)
                glVertex2f(box_x + box_w//2 - 40, box_y + box_h//2 + 40)
                glEnd()
                msg = f"{character.name}: {character.description}"
            elif slot.state == "locked":
                character = CHARACTER_OPTIONS[slot.selected_index]
                glColor3f(*character.color)
                glBegin(GL_QUADS)
                glVertex2f(box_x + box_w//2 - 40, box_y + box_h//2 - 40)
                glVertex2f(box_x + box_w//2 + 40, box_y + box_h//2 - 40)
                glVertex2f(box_x + box_w//2 + 40, box_y + box_h//2 + 40)
                glVertex2f(box_x + box_w//2 - 40, box_y + box_h//2 + 40)
                glEnd()
                msg = "Locked In"
            
                
            elif slot.state == "naming":
                
                # draw a little box around the character still
                character = CHARACTER_OPTIONS[slot.selected_index]
                glColor3f(*character.color)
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
            pygame.time.wait(300)  # Wait a moment for transition
            players = []
            for slot in slots:
                if slot.locked_in:
                    char = slot.get_selected_character()
                    new_player = Player(
                    name=slot.name,  # This comes from the naming keyboard
                    joystick=slot.joystick,
                    
                )
                players.append(new_player)

            return "character_selected", players

        pygame.display.flip()