import pygame
from OpenGL.GL import *
from OpenGL.GLU import *

# --- OpenGL-safe utilities ---

def clear_screen():
    glClearColor(0.05, 0.05, 0.05, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

def render_text(x, y, surface):
    surface = pygame.transform.flip(surface, False, True)
    texture_data = pygame.image.tostring(surface, "RGBA", True)
    width, height = surface.get_size()

    texture_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, int(texture_id))

    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, texture_data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)

    glEnable(GL_TEXTURE_2D)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + width, y)
    glTexCoord2f(1, 1); glVertex2f(x + width, y + height)
    glTexCoord2f(0, 1); glVertex2f(x, y + height)
    glEnd()
    glDisable(GL_TEXTURE_2D)

    glDeleteTextures(int(texture_id))

# --- The pause menu loop ---

def setup_ortho(screen_width, screen_height):
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, screen_width, screen_height, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)

def pause_screen_loop(screen):
    font = pygame.font.SysFont("arial", 40)
    clock = pygame.time.Clock()
    setup_ortho(*screen.get_size())
    glColor4f(1.0, 1.0, 1.0, 1.0)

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

    BUTTON_A = 0
    BUTTON_B = 1
    BUTTON_START = 7
    AXIS_COOLDOWN = 200

    # Wait for button release
    pygame.event.clear()
    waiting = True
    while waiting:
        pygame.event.pump()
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

    last_axis_move = 0

    screen_w, screen_h = screen.get_size()

    while True:
        clear_screen()

        for i, (text, _) in enumerate(menu_items):
            color = (255, 255, 0) if i == selected_index else (180, 180, 180)
            label = font.render(text, True, color)
            render_text(100, 100 + i * 60, label)

        pygame.display.flip()
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == BUTTON_B:
                    return "resume"
                elif event.button == BUTTON_A or event.button == BUTTON_START:
                    return menu_items[selected_index][1]
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return menu_items[selected_index][1]
                elif event.key == pygame.K_ESCAPE:
                    return "resume"
                elif event.key == pygame.K_UP:
                    selected_index = (selected_index - 1) % total_items
                elif event.key == pygame.K_DOWN:
                    selected_index = (selected_index + 1) % total_items

        # Joystick up/down axis movement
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
