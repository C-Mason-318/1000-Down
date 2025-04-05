import pygame

def pause_screen_loop(screen):
    font = pygame.font.SysFont("arial", 40)
    clock = pygame.time.Clock()

    menu_items = [
        ("Resume", "resume"),
        ("Inventory", "inventory"),
        ("Save Game", "save_menu"),
        ("Skill Tree", "skill_tree"),
        ("Main Menu", "menu"),
        ("Quit", "quit")
    ]

    selected_index = 0
    total_items = len(menu_items)

    # Button constants
    BUTTON_A = 0
    BUTTON_B = 1
    BUTTON_START = 7
    AXIS_COOLDOWN = 200  # ms to prevent repeated scrolling
    
    # Wait until all buttons are released before allowing interaction
    pygame.event.clear()
    waiting = True
    while waiting:
        pygame.event.pump()  # Update internal input state
        joystick_ready = True

        for i in range(pygame.joystick.get_count()):
            joy = pygame.joystick.Joystick(i)
            if joy.get_button(0) or joy.get_button(1) or joy.get_button(7):
                joystick_ready = False

        keys = pygame.key.get_pressed()
        if keys[pygame.K_RETURN] or keys[pygame.K_ESCAPE] or keys[pygame.K_SPACE]:
            joystick_ready = False

        if joystick_ready:
            waiting = False

        clock.tick(60)


    while True:
        screen.fill((10, 10, 10))
        print("Drawing pause menu")

        # Draw menu items
        for i, (text, _) in enumerate(menu_items):
            color = (255, 255, 0) if i == selected_index else (180, 180, 180)
            label = font.render(text, True, color)
            screen.blit(label, (100, 100 + i * 60))

        pygame.display.flip()

        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            # Controller buttons
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == BUTTON_B:
                    return "resume"
                elif event.button == BUTTON_A or event.button == BUTTON_START:
                    return menu_items[selected_index][1]

            # Keyboard fallback
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return menu_items[selected_index][1]
                elif event.key == pygame.K_ESCAPE:
                    return "resume"
                elif event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % total_items
                elif event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % total_items

        # Joystick movement for up/down navigation
        if pygame.joystick.get_count() > 0:
            joystick = pygame.joystick.Joystick(0)
            if current_time - last_axis_move > AXIS_COOLDOWN:
                axis_y = joystick.get_axis(1)
                if axis_y < -0.5:
                    selected_index = (selected_index - 1) % total_items
                    last_axis_move = current_time
                elif axis_y > 0.5:
                    selected_index = (selected_index + 1) % total_items
                    last_axis_move = current_time

        clock.tick(60)
