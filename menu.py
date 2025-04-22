import pygame
from OpenGL.GL import *
from OpenGL.GLU import *

def menu_loop(screen):
    setup_ortho(screen.get_width(), screen.get_height())
    font = pygame.font.SysFont(None, 48)
    clock = pygame.time.Clock()
    screen_size = screen.get_size()

    if not pygame.joystick.get_init():
        pygame.joystick.init()

    if pygame.joystick.get_count() > 0:
        joy = pygame.joystick.Joystick(0)
        joy.init()
    else:
        print("⚠️ No controller detected!")

    while True:
        show_menu(screen_size, font)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.JOYBUTTONDOWN and event.button == 7:
                return "start"
            if event.type == pygame.JOYBUTTONDOWN and event.button == 0:
                return "start"

        clock.tick(60)

def render_image(x, y, image_surface):
    image_surface = pygame.transform.flip(image_surface, False, True)

    texture_data = pygame.image.tostring(image_surface, "RGBA", True)
    width, height = image_surface.get_size()

    texture_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture_id)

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

def setup_ortho(screen_width, screen_height):
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, screen_width, screen_height, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)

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

def show_menu(screen_size, font):
    screen_w, screen_h = screen_size
    setup_ortho(screen_w, screen_h)
    glClear(GL_COLOR_BUFFER_BIT)

    # Load and draw PNG background
    bg_surface = pygame.image.load(r"C:\Users\dream\OneDrive\Desktop\1000 Down\menu images\main_menu_temp.png").convert_alpha()
    render_image(0, 0, bg_surface)

    pygame.display.flip()

