
import pygame
from menus.inventory import draw_player_inventory, clear_screen, render_text

def shrine_loop(players, screen):
    font = pygame.font.SysFont("arial", 20)
    clock = pygame.time.Clock()

    message = "Shrine of Permanence (press B or ESC to return)"
    text_surface = font.render(message, True, (180, 220, 255))
    
    instruction = "Spend 100 gold to make an item permanent. No refunds!"
    instruction_surface = font.render(instruction, True, (200, 200, 200))

    BUTTON_B = 1
    BUTTON_START = 7
    BUTTON_A = 0

    screen_w, screen_h = screen.get_size()
    
    player_messages = {player: "" for player in players}
    
    GOLD_OFFSET_PX = 60
    
    # ---- Navigation helpers/state ----
    AXIS_DEADZONE = 0.5        # stick must pass this magnitude to count
    MOVE_REPEAT_MS = 160       # repeat delay when holding hat/stick
    hat_next_time  = {p: 0 for p in players}
    axis_next_time = {p: 0 for p in players}

    def handle_inventory_nav(player, dx, dy):
        cols = 5
        rows = 4
        slot = player.selected_slot
        row = slot // cols
        col = slot % cols

        col = (col + dx) % cols
        row = (row - dy) % rows

        player.selected_slot = row * cols + col

    while True:
        clear_screen()
        render_text(20, 20, text_surface)
        render_text(20, 40, instruction_surface)

        section_width = screen_w // 2
        section_height = screen_h // 2

        for i, player in enumerate(players):
            col = i % 2
            row = i // 2
            section_x = col * section_width
            section_y = row * section_height
            gold_text = f"{player.name}: {player.wallet} gold"
            gold_surface = font.render(gold_text, True, (255, 223, 0))

            gold_x = section_x + 10
            gold_y = section_y + GOLD_OFFSET_PX  # ⬅ shifted down
            render_text(gold_x, gold_y, gold_surface)
            draw_player_inventory(player, player_messages, screen, section_x, section_y, section_width, section_height, font)

        pygame.display.flip()
        
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == BUTTON_B or event.button == BUTTON_START:
                    return "back"

                elif event.button == BUTTON_A:
                    for player in players:
                        if event.joy == player.joystick.get_id():
                            selected_item = player.inventory[player.selected_slot]
                            if selected_item:
                                if selected_item.get("permanent"):
                                    player_messages[player] = f"{selected_item['name']} is already permanent."
                                elif player.wallet >= 100:
                                    player.wallet -= 100
                                    selected_item["permanent"] = True
                                    player_messages[player] = f"🔒 {player.name} stored {selected_item['name']} permanently!"
                                else:
                                    player_messages[player] = f"❌ Not enough gold! {player.name} has {player.wallet}"

            elif event.type == pygame.JOYHATMOTION:
                for player in players:
                    if event.joy == player.joystick.get_id():
                        # D-pad as discrete steps
                        dx, dy = event.value  # dy=1 is UP on most controllers
                        if dx or dy:
                            if now >= hat_next_time[player]:
                                handle_inventory_nav(player, dx, dy)
                                hat_next_time[player] = now + MOVE_REPEAT_MS
                        else:
                            # neutral: allow immediate next move
                            hat_next_time[player] = 0

            elif event.type == pygame.JOYAXISMOTION:
                # Left stick navigation (axes 0=X, 1=Y)
                if event.axis in (0, 1):
                    for player in players:
                        if event.joy == player.joystick.get_id():
                            # read current stick state so X/Y combine properly
                            x = player.joystick.get_axis(0)
                            y = player.joystick.get_axis(1)

                            dx = 1 if x >  AXIS_DEADZONE else (-1 if x < -AXIS_DEADZONE else 0)
                            # invert Y: stick up (negative) should move selection "up" (dy=1)
                            dy = 1 if y < -AXIS_DEADZONE else (-1 if y > AXIS_DEADZONE else 0)

                            if dx or dy:
                                if now >= axis_next_time[player]:
                                    handle_inventory_nav(player, dx, dy)
                                    axis_next_time[player] = now + MOVE_REPEAT_MS
                            else:
                                axis_next_time[player] = 0

        clock.tick(60)