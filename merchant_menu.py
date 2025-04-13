import pygame
from OpenGL.GL import *
from PIL import Image
import time



def show_merchant_menu(screen, player, font):
    running = True
    selected_index = 0
    options = [("Refill Health - 5 coins", "health", 5), 
               ("Increase Max Health - 10 coins", "max_health", 10),]
    
    last_input_time = 0
    input_cooldown = 0.2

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

        # Text options
        for i, (text, _, _) in enumerate(options):
            color = (255, 215, 0) if i == selected_index else (255, 255, 255)
            text_surf = font.render(text, True, color)
            text_tex = pygame.image.tostring(text_surf, "RGBA", True)
            glRasterPos2f(140, 160 + i * 40)
            glDrawPixels(text_surf.get_width(), text_surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, text_tex)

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
                        selected_index = (selected_index - 1) % len(options)
                    elif event.value == (0, -1):  # Down
                        selected_index = (selected_index + 1) % len(options)

                elif event.type == pygame.JOYBUTTONDOWN and event.joy == player.joystick.get_id():
                    if event.button == 0:  # A button
                        text, action, cost = options[selected_index]

                    elif event.button == 1:  # B button
                        return "playing"

                        if player.wallet >= cost:
                            player.wallet -= cost
                            if action == "health":
                                player.health = min(player.health + 5, getattr(player, 'max_health', 15))
                            elif action == "max_health":
                                player.max_health = getattr(player, 'max_health', 15) + 5
                                player.health = player.max_health
                        else:
                            print("Not enough coins!")
