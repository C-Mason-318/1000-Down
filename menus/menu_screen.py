import pygame
from OpenGL.GL import *
from utils import load_texture_from_image, draw_texture_quad
import time

def menu_loop(screen):
    clock = pygame.time.Clock()
    screen_width, screen_height = screen.get_size()
    print(f"Screen size for main menu: {screen_width}x{screen_height}")

    # --- joystick setup ---
    if not pygame.joystick.get_init():
        pygame.joystick.init()

    controllers = {}  # instance_id -> Joystick

    def scan_controllers():
        controllers.clear()
        for i in range(pygame.joystick.get_count()):
            js = pygame.joystick.Joystick(i)
            js.init()
            controllers[js.get_instance_id()] = js
        if controllers:
            names = ", ".join(js.get_name() for js in controllers.values())
            print(f"🎮 Controllers: {names}")
        else:
            print("⚠️ No controller detected!")

    scan_controllers()

    # Load textures once
    menu_textures = [
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\start_menu_start_actual.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\start_menu_options_actual.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\start_menu_exit_actual.png")
    ]

    selected_index = 0
    input_cooldown = 0.20   # seconds between nav steps
    last_input_time = 0.0
    DEADZONE = 0.55         # friendlier than 0.9; sticks vary

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        now = time.time()

        # --- DRAW ---
        glClear(GL_COLOR_BUFFER_BIT)
        draw_texture_quad(menu_textures[selected_index], 0, 0, screen_width, screen_height)
        pygame.display.flip()

        # --- EVENT HANDLING (incl. hot-plug) ---
        nav_up = nav_down = confirm = back = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            # hot-plug add/remove
            if event.type == pygame.JOYDEVICEADDED:
                js = pygame.joystick.Joystick(event.device_index)
                js.init()
                controllers[js.get_instance_id()] = js

            elif event.type == pygame.JOYDEVICEREMOVED:
                controllers.pop(event.instance_id, None)

            # button downs (any controller)
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0:  # A / Cross
                    confirm = True
                if event.button == 7:  # Start
                    confirm = True
                if event.button in (1, 2, 3):  # B/Circle or others
                    back = True

        # keyboard fallback
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]: nav_up = True
        if keys[pygame.K_DOWN]: nav_down = True
        if keys[pygame.K_RETURN] or keys[pygame.K_SPACE]: confirm = True
        if keys[pygame.K_ESCAPE]: back = True

        # --- POLL ALL CONTROLLERS EACH FRAME ---
        for js in list(controllers.values()):
            # hats (D-pad)
            for h in range(js.get_numhats()):
                hatx, haty = js.get_hat(h)
                if haty > 0: nav_up = True
                if haty < 0: nav_down = True

            # left stick vertical
            if js.get_numaxes() >= 2:
                y = js.get_axis(1)
                if y < -DEADZONE: nav_up = True
                if y >  DEADZONE: nav_down = True

            # buttons for confirm/back in case JOYBUTTONDOWN missed
            if js.get_numbuttons() >= 1 and js.get_button(0):
                confirm = True
            if js.get_numbuttons() >= 8 and js.get_button(7):
                confirm = True

        # --- NAVIGATION with debounce ---
        if (nav_up or nav_down) and (now - last_input_time) >= input_cooldown:
            if nav_up:
                selected_index = (selected_index - 1) % 3
                # print(f"↑ index {selected_index}")
            if nav_down:
                selected_index = (selected_index + 1) % 3
                # print(f"↓ index {selected_index}")
            last_input_time = now

        # --- CONFIRM/BACK ---
        if confirm:
            if selected_index == 0:
                return "start"
            elif selected_index == 1:
                return "options"
            elif selected_index == 2:
                return "quit"

        if back:
            return "quit"
