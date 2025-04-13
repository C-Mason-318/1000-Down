import time
from weapons.sword import Sword
from weapons.axe import Axe
from weapons.bow import Bow
from weapons.staff import Staff
from weapons.dagger import Daggers

import pygame
from OpenGL.GL import *

def show_merchant_menu(screen, player, font):
    running = True
    selected_index = 0
    last_input_time = 0
    input_cooldown = 0.2

    # 🧱 Define what’s for sale — just the sword for now
    sword = Sword()
    axe = Axe()
    bow = Bow()
    staff = Staff()
    daggers = Daggers()
    items_for_sale = [
        {"name": "Sword - 2 coins", "item": sword, "cost": 2},
        {"name": "Axe - 2 coins", "item": axe, "cost": 2},
        {"name": "Bow - 2 coins", "item": bow, "cost": 2},
        {"name": "Staff - 2 coins", "item": staff, "cost": 2},
        {"name": "Daggers - 2 coins", "item": daggers, "cost": 2}
        ]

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

        # Background box
        glColor4f(0.0, 0.0, 0.0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(100, 100)
        glVertex2f(screen_width - 100, 100)
        glVertex2f(screen_width - 100, screen_height - 100)
        glVertex2f(100, screen_height - 100)
        glEnd()

        for i, entry in enumerate(items_for_sale):
            color = (255, 215, 0) if i == selected_index else (255, 255, 255)
            label = font.render(entry["name"], True, color)
            tex_data = pygame.image.tostring(label, "RGBA", True)

            text_x = 140
            text_y = 160 + i * 60
            glRasterPos2f(text_x, text_y)
            glDrawPixels(label.get_width(), label.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, tex_data)

            # 🔧 Icon drawing
            item = entry["item"]
            icon_x = 100  # Adjust this to position the icon nicely
            icon_y = text_y

            if item.icon:
                from utils import draw_texture_quad
                draw_texture_quad(item.icon, icon_x, icon_y, 48, 48)

        # Reset OpenGL
        glEnable(GL_DEPTH_TEST)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        pygame.display.flip()

        current_time = time.time()

        for event in pygame.event.get():
            if current_time - last_input_time >= input_cooldown:
                if event.type == pygame.JOYHATMOTION and event.joy == player.joystick.get_id():
                    if event.value == (0, 1):  # Up
                        selected_index = (selected_index - 1) % len(items_for_sale)
                    elif event.value == (0, -1):  # Down
                        selected_index = (selected_index + 1) % len(items_for_sale)
                    last_input_time = current_time

                elif event.type == pygame.JOYBUTTONDOWN and event.joy == player.joystick.get_id():
                    if event.button == 0:  # A button = Buy
                        entry = items_for_sale[selected_index]
                        if player.wallet >= entry["cost"]:
                            # Place into first empty slot
                            for i in range(len(player.inventory)):
                                if player.inventory[i] is None:
                                    player.inventory[i] = entry["item"]
                                    entry["item"].assign_owner(player)
                                    player.wallet -= entry["cost"]
                                    print(f"🛒 {player} purchased {entry['item'].name}!")
                                    break
                            else:
                                print("❌ Inventory full!")
                        else:
                            print("❌ Not enough coins!")
                        last_input_time = current_time

                    elif event.button == 1:  # B button = Exit
                        return "playing"