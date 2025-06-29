import pygame
from OpenGL.GL import *
from utils import load_texture_from_image, draw_texture_quad, draw_text_overlay
from skill_tree_data import skill_tree_nodes, skill_textures

def apply_node_effect(player, node_data):
    effect = node_data.get("effect_name")
    value = node_data.get("effect_value", 0)

    if effect == "attack":
        player.attack += value
    elif effect == "speed":
        player.speed += value
    elif effect == "max_hp":
        player.max_hp += value
    elif effect == "regen_rate":
        player.regen_rate += value
    elif effect == "range":
        player.range_bonus += value
    elif effect == "armor":
        player.armor += value
    elif effect == "crit_chance":
        player.crit_chance += value
    elif effect == "crit_damage":
        player.crit_damage += value
    elif effect == "attack_speed":
        player.attack_speed_bonus += value
    elif effect == "vampirism":
        player.vampirism += value

def skill_tree_loop(screen, player, readonly=True):
    clock = pygame.time.Clock()
    screen_width, screen_height = screen.get_size()

    if not pygame.joystick.get_init():
        pygame.joystick.init()
    joy = player.joystick
    purchased_nodes = set(player.purchased_nodes) if hasattr(player, "purchased_nodes") else {"Center Node"}

    unlocked_nodes = set()
    unlocked_nodes.add("Center Node")
    for key in purchased_nodes:
        for neighbor in skill_tree_nodes[key]["unlocks"]:
            if neighbor not in purchased_nodes:
                unlocked_nodes.add(neighbor)

    current_node_key = list(purchased_nodes)[-1] if purchased_nodes else "Center Node"
    input_cooldown = 0

    background_tex = load_texture_from_image(
        r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images\Tree_background.png")
    
    font = pygame.font.SysFont('Arial', 24)

    running = True
    while running:
        glClearColor(0.0, 0.0, 0.0, 1.0)
        glClear(GL_COLOR_BUFFER_BIT)

        glPushMatrix()
        glTranslatef(50, 0, 0)

        draw_texture_quad(background_tex, 0, 0, screen_width, screen_height)

        # Draw all purchased nodes
        for key in purchased_nodes:
            if key != current_node_key:
                tex_id = skill_textures[key]["image"]
                draw_texture_quad(tex_id, 0, 0, screen_width, screen_height)

        # Draw current node as hovered
        hover_tex = skill_textures[current_node_key]["hover"]
        draw_texture_quad(hover_tex, 0, 0, screen_width, screen_height)

        glPopMatrix()
        
        description = skill_tree_nodes.get(current_node_key, {}).get("description", "[No Description]")
        cost = skill_tree_nodes.get(current_node_key, {}).get("exp_cost", "[No Cost]")

        full_text = f"{description}  (Cost: {cost})"
        text_surface = font.render(full_text, True, (255, 255, 255))
        text_width = text_surface.get_width()
        x_pos = (screen_width - text_width) // 2

        draw_text_overlay(full_text, font, x_pos, screen_height - 60, screen_width, screen_height)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0 and not readonly:
                    if current_node_key in unlocked_nodes and current_node_key not in purchased_nodes:
                        node_data = skill_tree_nodes[current_node_key]
                        cost = node_data["exp_cost"]
                        if player.exp >= cost:
                            player.exp -= cost
                            
                            purchased_nodes.add(current_node_key)
                            apply_node_effect(player, node_data)

                            # Unlock neighbors
                            for unlock in node_data["unlocks"]:
                                unlocked_nodes.add(unlock)
                elif event.button in (1, 7):
                    player.purchased_nodes = list(purchased_nodes)
                    return "back"
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                    player.purchased_nodes = list(purchased_nodes)
                    return "back"

        if input_cooldown <= 0:
            axis_x = joy.get_axis(0)
            axis_y = joy.get_axis(1)
            direction = None

            if abs(axis_x) > 0.5 or abs(axis_y) > 0.5:
                if axis_y < -0.5 and abs(axis_x) < 0.5:
                    direction = "up"
                elif axis_y > 0.5 and abs(axis_x) < 0.5:
                    direction = "down"
                elif axis_x < -0.5 and abs(axis_y) < 0.5:
                    direction = "left"
                elif axis_x > 0.5 and abs(axis_y) < 0.5:
                    direction = "right"
                elif axis_x < -0.5 and axis_y < -0.5:
                    direction = "left_up"
                elif axis_x > 0.5 and axis_y < -0.5:
                    direction = "right_up"
                elif axis_x < -0.5 and axis_y > 0.5:
                    direction = "left_down"
                elif axis_x > 0.5 and axis_y > 0.5:
                    direction = "right_down"

                if direction:
                    next_node = skill_tree_nodes[current_node_key].get(direction)
                    if next_node in skill_tree_nodes:
                        current_node_key = next_node
                        input_cooldown = 200

        input_cooldown -= clock.get_time()
        clock.tick(60)