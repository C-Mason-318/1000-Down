# savemenu.py
import pygame
from OpenGL.GL import *

def clear_screen():
    glClearColor(0.08, 0.08, 0.08, 1.0)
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
    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + width, y)
    glTexCoord2f(1, 1); glVertex2f(x + width, y + height)
    glTexCoord2f(0, 1); glVertex2f(x, y + height)
    glEnd()
    glDisable(GL_TEXTURE_2D)

    glDeleteTextures(int(texture_id))

def save_menu_loop(screen, players):
    font = pygame.font.SysFont("arial", 40)
    clock = pygame.time.Clock()

    menu_items = [("Save All Players", "save"), ("Back", "back")]

    selected_index = 0
    total_items = len(menu_items)

    BUTTON_A = 0
    BUTTON_B = 1
    BUTTON_START = 7
    AXIS_COOLDOWN = 200
    last_axis_move = 0

    screen_w, screen_h = screen.get_size()

    while True:
        clear_screen()

        for i, (text, _) in enumerate(menu_items):
            color = (0, 200, 255) if i == selected_index else (200, 200, 200)
            label_surface = font.render(text, True, color)
            render_text(100, 100 + i * 60, label_surface)

        pygame.display.flip()
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == BUTTON_B:
                    return "back"
                elif event.button == BUTTON_A or event.button == BUTTON_START:
                    if menu_items[selected_index][1] == "save":
                        confirmations = []
                        from save_manager import save_game
                        for p in players:
                            try:
                                path = save_game(p)
                                confirmations.append(f"✔ {p.name} saved!")
                            except Exception as e:
                                confirmations.append(f"⚠ Failed to save {p.name}: {e}")
        
                        # Display confirmation for a moment
                        for i, msg in enumerate(confirmations):
                            msg_surface = font.render(msg, True, (0, 255, 0))
                            render_text(100, 300 + i * 50, msg_surface)
                        pygame.display.flip()
                        pygame.time.wait(1500)
                        return "back"
                    else:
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
