# inventory.py

import pygame
from OpenGL.GL import *
from utils import draw_texture_quad
from weapons.weapon_factory import remove_buff, apply_buff


# --- carry/move state (module scope) ---
moving_item = {}        # player -> carried item or None
moving_from_idx = {}    # player -> origin slot index or None

def clear_screen():
    glClearColor(0.16, 0.12, 0.08, 1.0)  # warm brownish background
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

def render_text(x, y, surface):
    surface = pygame.transform.flip(surface, False, True)
    texture_data = pygame.image.tostring(surface, "RGBA", True)
    width, height = surface.get_size()

    texture_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture_id)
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


def draw_player_inventory(player, player_messages, screen, section_x, section_y, section_width, section_height, font):
    slots_per_row = 5
    rows = 4
    slot_size = 40
    slot_margin = 8
    start_x = section_x + (section_width - (slots_per_row * (slot_size + slot_margin))) // 2
    start_y = section_y + (section_height - (rows * (slot_size + slot_margin))) // 2

    for i in range(len(player.inventory)):
        row = i // slots_per_row
        col = i % slots_per_row
        slot_x = start_x + col * (slot_size + slot_margin)
        slot_y = start_y + row * (slot_size + slot_margin)

        # Draw slot background
        item = player.inventory[i]
        is_selected = (i == player.selected_slot)
        is_equipped = item and item.get("equipped")
        is_move_origin = (moving_item.get(player) is not None and moving_from_idx.get(player) == i)
        
        if is_move_origin:
            glColor3f(0.0, 0.9, 1.0)
        elif is_equipped and is_selected:
            glColor3f(1.0, 0.8, 0.2)
        elif is_equipped:
            glColor3f(0.2, 1.0, 0.2)
        elif is_selected:
            glColor3f(1.0, 1.0, 0.3)
        elif item and item.get("permanent"):
            glColor3f(0.9, 0.0, 0.5)  # purple
        else:
            glColor3f(0.4, 0.4, 0.4)

        glBegin(GL_QUADS)
        glVertex2f(slot_x, slot_y)
        glVertex2f(slot_x + slot_size, slot_y)
        glVertex2f(slot_x + slot_size, slot_y + slot_size)
        glVertex2f(slot_x, slot_y + slot_size)
        glEnd()

        item = player.inventory[i]
        if item and "icon" in item and item["icon"]:
            draw_texture_quad(item["icon"], slot_x + 4, slot_y + 4, 32, 32)

        selected_item = player.inventory[player.selected_slot]
        if selected_item and "description" in selected_item:
            desc_text = selected_item["description"]
            desc_surface = font.render(desc_text, True, (255, 255, 255))
            desc_x = section_x + 10
            desc_y = section_y + section_height - 30
            render_text(desc_x, desc_y, desc_surface)
            
        # Draw player message if any
        msg_text = player_messages.get(player, "")
        if msg_text:
            msg_surface = font.render(msg_text, True, (255, 255, 0))
            msg_x = section_x + 10
            msg_y = section_y + section_height - 60  # Above description
            render_text(msg_x, msg_y, msg_surface)

def inventory_loop(players, screen):
    font = pygame.font.SysFont("arial", 20)
    clock = pygame.time.Clock()

    message = "Inventory | Leave: B, Equip: A, Scrap: Y, Move: X"
    text_surface = font.render(message, True, (255, 255, 150))
    
    input_cooldowns = {}
    cooldown_duration = 0.2  # seconds, adjust for your desired responsiveness
    
    player_messages = {player: "" for player in players}
    scrap_confirmations = {player: False for player in players}
    
    moving_item.clear()
    moving_from_idx.clear()
    for player in players:
        moving_item[player] = None
        moving_from_idx[player] = None

    # Initialize cooldown timers per player
    for player in players:
        input_cooldowns[player] = 0.0

    BUTTON_B = 1
    BUTTON_X = 2
    BUTTON_START = 7

    screen_w, screen_h = screen.get_size()

    def handle_inventory_nav(player, dx, dy):
        cols = 5
        rows = 4
        slot = player.selected_slot
        row = slot // cols
        col = slot % cols

        col = (col + dx) % cols
        row = (row - dy) % rows

        player.selected_slot = row * cols + col
        
    def move_or_swap(inventory, src_idx, dst_idx):
        """Move item from src_idx to dst_idx; if dst occupied, swap. No-ops on bad inputs."""
        if src_idx is None or dst_idx is None:
            return
        if src_idx == dst_idx:
            return
        # Nothing to move
        if inventory[src_idx] is None and inventory[dst_idx] is None:
            return

        if inventory[dst_idx] is None:
            # Simple move
            inventory[dst_idx] = inventory[src_idx]
            inventory[src_idx] = None
        else:
            # Swap
            inventory[src_idx], inventory[dst_idx] = inventory[dst_idx], inventory[src_idx]

    while True:
        clear_screen()
        render_text(20, 20, text_surface)

        section_width = screen_w // 2
        section_height = screen_h // 2

        for i, player in enumerate(players):
            col = i % 2
            row = i // 2
            section_x = col * section_width
            section_y = row * section_height
            draw_player_inventory(player, player_messages, screen, section_x, section_y, section_width, section_height, font)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            elif event.type == pygame.JOYBUTTONDOWN:
                
                if event.button == BUTTON_B or event.button == BUTTON_START:
                    return "back"
                
                elif event.button == 0:
                    for player in players:
                        if event.joy == player.joystick.get_id():
                            selected_item = player.inventory[player.selected_slot]
                            if selected_item:
                                if selected_item.get("equipped"):
                                    selected_item["equipped"] = False
                                    remove_buff(player, selected_item["buff"]["stat"], selected_item["buff"]["value"])
                                    player_messages[player] = (f"{player.name} unequipped {selected_item['name']}")
                                else:
                                    item_type = selected_item.get("type")
                                    
                                    if item_type == "headwear":
                                        for item in player.inventory:
                                            if item and item.get("equipped") and item.get("type") == "headwear":
                                                item["equipped"] = False
                                                remove_buff(player, item["buff"]["stat"], item["buff"]["value"])
                                        
                                        selected_item["equipped"] = True
                                        apply_buff(player, selected_item["buff"]["stat"], selected_item["buff"]["value"])
                                        player.equip_headwear(selected_item)
                                        player_messages[player] = (f"{player.name} equipped headwear: {selected_item['name']}")
                                        
                                    if item_type == "chestwear":
                                        for item in player.inventory:
                                            if item and item.get("equipped") and item.get("type") == "chestwear":
                                                item["equipped"] = False
                                                remove_buff(player, item["buff"]["stat"], item["buff"]["value"])

                                        selected_item["equipped"] = True
                                        apply_buff(player, selected_item["buff"]["stat"], selected_item["buff"]["value"])
                                        player.equip_chestwear(selected_item)
                                        player_messages[player] = (f"{player.name} equipped chestwear: {selected_item['name']}")
                                        
                                    if item_type in {"sword", "axe", "daggers", "bow", "staff"}:
                                        for item in player.inventory:
                                            if item and item.get("type") in {"sword", "axe", "daggers", "bow", "staff"} and item.get("equipped"):
                                                item["equipped"] = False
                                                remove_buff(player, item["buff"]["stat"], item["buff"]["value"])
            
                                        
                                        selected_item["equipped"] = True
                                        player_messages[player] = (f"{player.name} equipped {selected_item['name']}")
                                        apply_buff(player, selected_item["buff"]["stat"], selected_item["buff"]["value"])
                                        player.current_weapon_item = selected_item

                                    elif item_type == "ring":
                                        equipped_rings = [i for i in player.inventory if i and i.get("type") == "ring" and i.get("equipped")]
                                        if len(equipped_rings) < 4:
                                            selected_item["equipped"] = True
                                            apply_buff(player, selected_item["buff"]["stat"], selected_item["buff"]["value"])
                                            player_messages[player] = (f"{player.name} equipped: {selected_item['name']}")
        
                                        else:
                                            player_messages[player] = (f"{player.name} cannot equip more than 4 rings.")
                                            
                # --- Move / Drop (X) ---
                elif event.button == 2:  # X button for move/drop
                    for player in players:
                        if event.joy == player.joystick.get_id():
                            src_idx = moving_from_idx[player]
                            if moving_item[player] is None:
                                # try to pick up from current slot
                                pick = player.inventory[player.selected_slot]
                                if pick:
                                    moving_item[player] = pick
                                    moving_from_idx[player] = player.selected_slot
                                    player_messages[player] = f"{player.name} picked up {pick.get('name', 'item')}."
                                else:
                                    player_messages[player] = f"{player.name} selected an empty slot."
                            else:
                                # drop to current slot (swap if occupied)
                                dst_idx = player.selected_slot
                                move_or_swap(player.inventory, src_idx, dst_idx)
                                player_messages[player] = f"{player.name} moved item to slot {dst_idx+1}."
                                moving_item[player] = None
                                moving_from_idx[player] = None
                                            
                elif event.button == 3:  # Y button for scrap
                    for player in players:
                        if event.joy == player.joystick.get_id():
                            selected_item = player.inventory[player.selected_slot]
                            if selected_item:
                                if not scrap_confirmations[player]:
                                    # First press: show warning
                                    scrap_confirmations[player] = True
                                    player_messages[player] = (f"{player.name}, you are about to scrap your item. Press Y again to confirm.")
                                else:
                                    # Second press: scrap item
                                    player.wallet += 5
                                    player.inventory[player.selected_slot] = None
                                    scrap_confirmations[player] = False
                                    player_messages[player] = (f"{player.name} scrapped the item and received 5 gold.")
                                    
                # Reset scrap confirmations if any other button is pressed
                for p in players:
                    if event.button != 3:
                        scrap_confirmations[p] = False

            elif event.type == pygame.JOYHATMOTION:
                for player in players:
                    if event.joy == player.joystick.get_id():
                        dx, dy = event.value
                        handle_inventory_nav(player, dx, dy)
                        
            elif event.type == pygame.JOYAXISMOTION:
                for player in players:
                    if event.joy == player.joystick.get_id():
                        if input_cooldowns[player] <= 0:
                            triggered = False

                            # Horizontal stick
                            if event.axis == 0:
                                if event.value < -0.5:
                                    handle_inventory_nav(player, -1, 0)
                                    triggered = True
                                elif event.value > 0.5:
                                    handle_inventory_nav(player, 1, 0)
                                    triggered = True

                            # Vertical stick
                            if event.axis == 1:
                                if event.value < -0.5:
                                    handle_inventory_nav(player, 0, 1)
                                    triggered = True
                                elif event.value > 0.5:
                                    handle_inventory_nav(player, 0, -1)
                                    triggered = True

                            if triggered:
                                input_cooldowns[player] = cooldown_duration
                                
            
                                
        dt = clock.tick(60) / 1000.0  # delta time in seconds

        # Update cooldown timers
        for player in players:
            if input_cooldowns[player] > 0:
                input_cooldowns[player] -= dt