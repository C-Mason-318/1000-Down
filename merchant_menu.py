import time
from weapons.sword import Sword
from weapons.axe import Axe
from weapons.bow import Bow
from weapons.staff import Staff
from weapons.dagger import Daggers
from weapons.weapon_factory import generate_weapon

import pygame
from OpenGL.GL import *

import time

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

def show_merchant_menu(screen, players, font):
    selected_indices = {p: 0 for p in players}
    running = True
    last_input_time = 0
    input_cooldown = 0.2
    confirmations = ConfirmationSystem()

    items_for_sale = [
        generate_weapon("sword", 1),
        generate_weapon("daggers", 1),
        generate_weapon("axe", 1),
        generate_weapon("bow", 1),
        generate_weapon("staff", 1),
    ]

    while running:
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
        glColor4f(0.0, 0.0, 0.0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(100, 100)
        glVertex2f(screen_width - 100, 100)
        glVertex2f(screen_width - 100, screen_height - 100)
        glVertex2f(100, screen_height - 100)
        glEnd()

        # Render all shop items
        for i, entry in enumerate(items_for_sale):
            text_x = 140
            text_y = 160 + i * 60
            label = font.render(entry["name"], True, (255, 255, 255))
            desc_label = font.render(entry["description"], True, (255, 255, 255))
            tex_data = pygame.image.tostring(label, "RGBA", True)
            desc_data = pygame.image.tostring(desc_label, "RGBA", True)
           


            glRasterPos2f(text_x, text_y)
            glDrawPixels(label.get_width(), label.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, tex_data)

            glRasterPos2f(text_x, text_y + 25)
            glDrawPixels(desc_label.get_width(), desc_label.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, desc_data)

            if entry["icon"]:
                from utils import draw_texture_quad
                draw_texture_quad(entry["icon"], 100, text_y, 48, 48)

            # 🧍 Show which players are pointing at this item
            for player_offset, p in enumerate (players):
                if selected_indices[p] == i:
                    x_offset = player_offset * 200
                    pointer_label = font.render(f"[Player: {p.name}]", True, (0, 255, 0))
                    pointer_data = pygame.image.tostring(pointer_label, "RGBA", True)
                    glRasterPos2f(text_x + 200 + player_offset, text_y)
                    glDrawPixels(pointer_label.get_width(), pointer_label.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, pointer_data)
                    confirmation = confirmations.get_message(p)
                    if confirmation:
                        confirm_surf = font.render(confirmation, True, (255, 255, 255))
                        confirm_data = pygame.image.tostring(confirm_surf, "RGBA", True)
                        glRasterPos2f(text_x + 200 + player_offset, text_y + 20)
                        glDrawPixels(confirm_surf.get_width(), confirm_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, confirm_data)

        glEnable(GL_DEPTH_TEST)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        pygame.display.flip()

        current_time = time.time()
        for event in pygame.event.get():
            if current_time - last_input_time >= input_cooldown:
                if event.type == pygame.JOYHATMOTION:
                    for p in players:
                        if event.joy == p.joystick.get_id():
                            dx, dy = event.value
                            if dy == 1:
                                selected_indices[p] = (selected_indices[p] - 1) % len(items_for_sale)
                            elif dy == -1:
                                selected_indices[p] = (selected_indices[p] + 1) % len(items_for_sale)
                            last_input_time = current_time

                elif event.type == pygame.JOYBUTTONDOWN:
                    for p in players:
                        if event.joy == p.joystick.get_id():
                            if event.button == 0:  # A button = Buy
                                idx = selected_indices[p]
                                entry = items_for_sale[idx]
                                if p.wallet >= entry["cost"]:
                                    for i in range(len(p.inventory)):
                                        if p.inventory[i] is None:
                                            p.inventory[i] = entry
                                            entry["owner"] = p
                                            p.wallet -= entry["cost"]
                                            confirmations.add_message(p, f"{p.name} bought {entry['name']}!")
                                            break
                                    else:
                                        confirmations.add_message(p, f"{p.name}'s inventory is full!")
                                else:
                                    confirmations.add_message(p, f"{p.name} doesn't have enough gold!")

                            elif event.button == 1:  # B = Exit
                                return "playing"

                            last_input_time = current_time
                            