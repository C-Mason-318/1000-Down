# level_crystal_menu.py
import pygame
from OpenGL.GL import *
from menus.inventory import render_text as render_text_util
import level_tracker as LT

# Keep your numeric button style
BUTTON_A = 0
BUTTON_B = 1
BUTTON_Y = 3
BUTTON_START = 7

def level_crystal_menu(screen, players):
    """
    Lightweight menu loop. Assumes caller already switched to 2D (ortho) state.
    Returns:
      - ("level_set", target_level) on A confirm
      - "back" on B/START
      - "quit" on window close
    """
    w, h = screen.get_width(), screen.get_height()

    font = pygame.font.SysFont("arial", 22)
    title_surf  = font.render("Level Crystal", True, (255, 255, 220))
    hint_surf   = font.render("←/→: ±1   ↑/↓: ±5   A: Confirm   B/Start: Cancel", True, (220, 220, 220))

    target_level = LT.get_current_level()
    cur_level_surf = font.render(f"Current: {target_level}", True, (255, 240, 160))

    axis_cd = {p: 0.0 for p in players}
    hat_cd  = {p: 0.0 for p in players}
    cooldown = 0.12

    clock = pygame.time.Clock()

    # simple panel rect
    px, py, pw, ph = w * 0.15, h * 0.2, w * 0.7, h * 0.6

    def draw_panel():
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glColor4f(0.05, 0.05, 0.05, 0.85)
        glBegin(GL_QUADS)
        glVertex2f(px,     py)
        glVertex2f(px+pw,  py)
        glVertex2f(px+pw,  py+ph)
        glVertex2f(px,     py+ph)
        glEnd()

        render_text_util(px + 24, py + 20, title_surf)
        render_text_util(px + 24, py + 60, cur_level_surf)
        tgt_surf = font.render(f"Target: {target_level}", True, (180, 255, 180))
        render_text_util(px + 24, py + 100, tgt_surf)
        render_text_util(px + 24, py + ph - 40, hint_surf)

    while True:
        dt = clock.tick(60) / 1000.0
        for p in players:
            if axis_cd[p] > 0: axis_cd[p] -= dt
            if hat_cd[p]  > 0: hat_cd[p]  -= dt

        glClear(GL_COLOR_BUFFER_BIT)  # depth already disabled by caller’s 2D state
        draw_panel()
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            # Confirm / cancel
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == BUTTON_A:
                    return (target_level)
                if event.button in (BUTTON_B, BUTTON_START):
                    return "back"

            # D-pad (hat) nudge
            if event.type == pygame.JOYHATMOTION:
                p = next((pl for pl in players if pl.joystick.get_id() == event.joy), None)
                if not p: continue
                if hat_cd[p] > 0: continue
                dx, dy = event.value
                changed = False
                if dx < 0: target_level = max(1, target_level - 1); changed = True
                if dx > 0: target_level = target_level + 1;        changed = True
                if dy > 0: target_level = target_level + 5;        changed = True
                if dy < 0: target_level = max(1, target_level - 5); changed = True
                if changed: hat_cd[p] = cooldown

            # Analog LR (axis 0) nudge
            if event.type == pygame.JOYAXISMOTION and event.axis == 0:
                p = next((pl for pl in players if pl.joystick.get_id() == event.joy), None)
                if not p: continue
                if axis_cd[p] > 0: continue
                if event.value < -0.6:
                    target_level = max(1, target_level - 1); axis_cd[p] = cooldown
                elif event.value > 0.6:
                    target_level = target_level + 1;        axis_cd[p] = cooldown

            # Optional keyboard fallback for testing
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_LEFT, pygame.K_a):   target_level = max(1, target_level - 1)
                if event.key in (pygame.K_RIGHT, pygame.K_d):  target_level = target_level + 1
                if event.key in (pygame.K_UP, pygame.K_w):     target_level = target_level + 5
                if event.key in (pygame.K_DOWN, pygame.K_s):   target_level = max(1, target_level - 5)
                if event.key == pygame.K_RETURN:               return ("level_set", target_level)
                if event.key == pygame.K_ESCAPE:               return "back"
