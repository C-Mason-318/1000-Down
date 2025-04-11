import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

# Define a Character class to store selectable character data
class CharacterOption:
    def __init__(self, name, color, description):
        self.name = name
        self.color = color
        self.description = description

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
                self.locked_in = True
                self.state = "locked"
                self.button_cooldown = 300

            elif self.joystick.get_button(1) and self.button_cooldown == 0:
                self.state = "new_or_load"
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

            text_surface = font.render(msg, True, (255, 255, 255))
            text_tex = pygame.image.tostring(text_surface, "RGBA", True)
            glRasterPos2f(box_x + 20, box_y + 20)
            glDrawPixels(text_surface.get_width(), text_surface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, text_tex)

        if all_ready and any(slot.locked_in for slot in slots):
            pygame.time.wait(300)
            selected_characters = [slot.get_selected_character() for slot in slots if slot.locked_in]
            return "character_selected", selected_characters

        pygame.display.flip()