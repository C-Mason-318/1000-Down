import pygame
from OpenGL.GL import *
from utils import load_texture_from_image, draw_texture_quad

def menu_loop(screen):
    clock = pygame.time.Clock()
    screen_width, screen_height = screen.get_size()
    print(f"Screen size for main menu: {screen_width}x{screen_height}")

    if not pygame.joystick.get_init():
        pygame.joystick.init()

    if pygame.joystick.get_count() > 0:
        joy = pygame.joystick.Joystick(0)
        joy.init()
        print(f"🎮 Controller detected: {joy.get_name()}")
    else:
        joy = None
        print("⚠️ No controller detected!")

    # Load textures once
    menu_textures = [
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\start_menu_start_actual.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\start_menu_options_actual.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\start_menu_exit_actual.png")
    ]

    selected_index = 0
    input_cooldown = 0.2  # 200 ms
    last_input_time = 0

    DEADZONE = 0.9  # joystick movement threshold

    running = True
    while running:
        current_time = pygame.time.get_ticks() / 1000.0  # seconds

        # --- DRAW ---
        glClear(GL_COLOR_BUFFER_BIT)
        draw_texture_quad(menu_textures[selected_index], 0, 0, screen_width, screen_height)
        pygame.display.flip()

        # --- EVENT HANDLING ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0:  # A button
                    if selected_index == 0:
                        return "start"
                    elif selected_index == 1:
                        print("Options selected (no action yet)")
                    elif selected_index == 2:
                        return "quit"
                if event.button == 7:  # Start button = quick start
                    return "start"

        # --- JOYSTICK AXIS MOVEMENT ---
        if joy:
            axis_value = joy.get_axis(1)  # axis 1 = vertical on most controllers

            if axis_value > DEADZONE and (current_time - last_input_time >= input_cooldown):
                selected_index = (selected_index + 1) % 3  # move down
                last_input_time = current_time
                print(f"↓ Moved down to index {selected_index}")

            elif axis_value < -DEADZONE and (current_time - last_input_time >= input_cooldown):
                selected_index = (selected_index - 1) % 3  # move up
                last_input_time = current_time
                print(f"↑ Moved up to index {selected_index}")

        clock.tick(60)