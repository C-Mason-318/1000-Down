import pygame

def show_menu(screen, font):
    screen.fill((0, 0, 0))
    title = font.render("1000 DEEP", True, (255, 255, 255))
    play = font.render("Press Start to Begin", True, (200, 200, 200))

    screen.blit(title, (screen.get_width() // 2 - title.get_width() // 2, 150))
    screen.blit(play, (screen.get_width() // 2 - play.get_width() // 2, 300))
    pygame.display.flip()

def menu_loop(screen):
    font = pygame.font.SysFont(None, 48)
    clock = pygame.time.Clock()

    # Optional: Init controllers here if not done in main
    if not pygame.joystick.get_init():
        pygame.joystick.init()

    if pygame.joystick.get_count() > 0:
        joy = pygame.joystick.Joystick(0)
        joy.init()
    else:
        print("⚠️ No controller detected!")

    while True:
        show_menu(screen, font)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 7:  # Usually 'Start' on Xbox controller
                    return "start"

        clock.tick(60)

