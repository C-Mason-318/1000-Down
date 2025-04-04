# inventory.py
import pygame

def inventory_loop(screen):
    font = pygame.font.SysFont("arial", 40)
    clock = pygame.time.Clock()

    message = "Inventory (press B or ESC to return)"
    text = font.render(message, True, (255, 255, 150))

    # Controller buttons
    BUTTON_B = 1
    BUTTON_START = 7  # Optional return button

    while True:
        screen.fill((40, 30, 20))
        screen.blit(text, (100, 100))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == BUTTON_B or event.button == BUTTON_START:
                    return "back"

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                    return "back"

        clock.tick(60)
