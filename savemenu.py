# savemenu.py
import pygame

def save_menu_loop(screen):
    font = pygame.font.SysFont("arial", 40)
    clock = pygame.time.Clock()

    menu_items = [
        ("Save Slot 1", "save1"),
        ("Save Slot 2", "save2"),
        ("Save Slot 3", "save3"),
        ("Back", "back")
    ]

    selected_index = 0
    total_items = len(menu_items)

    # Controller buttons
    BUTTON_A = 0
    BUTTON_B = 1
    BUTTON_START = 7
    AXIS_COOLDOWN = 200

    last_axis_move = 0

    while True:
        screen.fill((20, 20, 20))

        # Draw menu items
        for i, (text, _) in enumerate(menu_items):
            color = (0, 200, 255) if i == selected_index else (200, 200, 200)
            label = font.render(text, True, color)
            screen.blit(label, (100, 100 + i * 60))

        pygame.display.flip()

        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == BUTTON_B:
                    return "back"
                elif event.button == BUTTON_A or event.button == BUTTON_START:
                    return menu_items[selected_index][1]

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "back"
                elif event.key == pygame.K_RETURN:
                    return menu_items[selected_index][1]
                elif event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % total_items
                elif event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % total_items

        # Joystick scrolling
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
