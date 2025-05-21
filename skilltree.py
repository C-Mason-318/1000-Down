import pygame
from OpenGL.GL import *
from utils import load_texture_from_image, draw_texture_quad, resize_image_to_screen_size


def skill_tree_loop(screen):
    clock = pygame.time.Clock()
    screen_width, screen_height = screen.get_size()
    print(f"Screen size for the skill menu: {screen_width}x{screen_height}")

    if not pygame.joystick.get_init():
        pygame.joystick.init()

    if pygame.joystick.get_count() > 0:
        joy = pygame.joystick.Joystick(0)
        joy.init()
        print(f"🎮 Controller detected: {joy.get_name()}")
    else:
        joy = None
        print("⚠️ No controller detected!")

    # Load PNG layer textures (replace with actual paths)
    layer_textures = [
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\Tree_background.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\center_node.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\path1_N1.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\path1_N2.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\path1_N3.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\path1_N4.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\path1_N5.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\path1_N6.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\path1_N7.png"),
        load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\path1_N8.png")
    ]

    layer_index = 0
    running = True

    while running:
        
        
        glClearColor(0.0, 0.0, 0.0, 1.0)  # Light green background
        glClear(GL_COLOR_BUFFER_BIT)
        
        glPushMatrix()
        glTranslatef(50, 0, 0)

        for i in range(min(layer_index, len(layer_textures))):
            draw_texture_quad(layer_textures[i], 0, 0, screen_width, screen_height)
            
        glPopMatrix()
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0:  # A
                    layer_index += 1
                elif event.button == 1 or event.button == 7:  # B or Start
                    return "back"

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    layer_index += 1
                elif event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                    return "back"

        clock.tick(60)
