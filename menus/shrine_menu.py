
import pygame
from menus.inventory import draw_player_inventory, clear_screen, render_text

def shrine_loop(players, screen):
    font = pygame.font.SysFont("arial", 20)
    clock = pygame.time.Clock()

    message = "Shrine of Permanence (press B or ESC to return)"
    text_surface = font.render(message, True, (180, 220, 255))

    BUTTON_B = 1
    BUTTON_START = 7
    BUTTON_A = 0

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
            draw_player_inventory(player, screen, section_x, section_y, section_width, section_height, font)

        pygame.display.flip()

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
                                    print(f"{selected_item['name']} is already permanent.")
                                elif player.wallet >= 100:
                                    player.wallet -= 100
                                    selected_item["permanent"] = True
                                    print(f"🔒 {player.name} stored {selected_item['name']} permanently!")
                                else:
                                    print(f"❌ Not enough gold! {player.name} has {player.wallet}")

            elif event.type == pygame.JOYHATMOTION:
                for player in players:
                    if event.joy == player.joystick.get_id():
                        dx, dy = event.value
                        handle_inventory_nav(player, dx, dy)

        clock.tick(60)