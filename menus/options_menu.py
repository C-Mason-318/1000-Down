# options_menu.py
import pygame
from typing import Dict, Any
from OpenGL.GL import *

class OptionsMenu:
    def __init__(self, initial_settings: Dict[str, Any] = None):
        pygame.init()
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 28)
        self.title_font = pygame.font.SysFont(None, 40, bold=True)

        # --- Controller setup ---
        pygame.joystick.init()
        self.joysticks = []
        for i in range(pygame.joystick.get_count()):
            joy = pygame.joystick.Joystick(i)
            joy.init()
            self.joysticks.append(joy)

        # Analog stick repeat config
        self.deadzone = 0.4
        self.nav_initial_delay = 250   # ms before first repeat
        self.nav_repeat_delay  = 120   # ms between repeats while held
        self.adj_initial_delay = 250
        self.adj_repeat_delay  = 120

        # Per-direction timers
        self._next_nav_time_up = 0
        self._next_nav_time_down = 0
        self._next_adj_time_left = 0
        self._next_adj_time_right = 0

        # Track last axis directions to detect fresh presses
        self._axis_y_dir = 0  # -1 up, +1 down, 0 neutral
        self._axis_x_dir = 0  # -1 left, +1 right, 0 neutral

        defaults = {
            "music_volume": 70,
            "sfx_volume": 70,
            "fullscreen": True,
        }
        if initial_settings:
            defaults.update(initial_settings)
        self.settings = defaults

        self.items = ["music_volume", "sfx_volume", "fullscreen", "back", "quit"]
        self.selected = 0

        # visual
        self.bg_color = (30, 30, 30)
        self.fg_color = (230, 230, 230)
        self.highlight_color = (70, 130, 180)

    # -------------- OpenGL helpers --------------
    def _is_opengl(self, screen: pygame.Surface) -> bool:
        return bool(screen.get_flags() & pygame.OPENGL)

    def _gl_begin_2d(self, w: int, h: int):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, w, h, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_TEXTURE_2D)

    def _gl_end_2d(self):
        glEnable(GL_DEPTH_TEST)
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()

    def _gl_fill_rect(self, x, y, w, h, color):
        r, g, b = color
        glColor4f(r/255.0, g/255.0, b/255.0, 1.0)
        glBegin(GL_QUADS)
        glVertex2f(x,   y)
        glVertex2f(x+w, y)
        glVertex2f(x+w, y+h)
        glVertex2f(x,   y+h)
        glEnd()

    def _gl_draw_text_surf(self, surf: pygame.Surface, x: int, y: int):
        data = pygame.image.tostring(surf, "RGBA", True)
        glRasterPos2f(x, y + surf.get_height())
        glDrawPixels(surf.get_width(), surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, data)

    def _gl_draw_text(self, text: str, x: int, y: int, color=(230, 230, 230), use_title=False):
        f = self.title_font if use_title else self.font
        surf = f.render(str(text), True, color)
        self._gl_draw_text_surf(surf, x, y)

    # -------------- Pygame helpers --------------
    def _pg_draw_text(self, surf, text, pos, color, center=False, use_title=False):
        f = self.title_font if use_title else self.font
        rend = f.render(str(text), True, color)
        r = rend.get_rect()
        if center:
            r.center = pos
        else:
            r.topleft = pos
        surf.blit(rend, r)
        return r

    # -------------- Drawing --------------
    def _draw(self, screen: pygame.Surface):
        w, h = screen.get_size()
        is_gl = self._is_opengl(screen)

        title_y = 60
        start_y = 140
        gap = 50
        x_text = 100

        if not is_gl:
            # ----- Pygame 2D path -----
            screen.fill(self.bg_color)
            self._pg_draw_text(screen, "Options", (w // 2, title_y), self.fg_color, center=True, use_title=True)

            for idx, key in enumerate(self.items):
                y = start_y + idx * gap
                selected = (idx == self.selected)
                if selected:
                    pygame.draw.rect(screen, self.highlight_color, (80, y - 8, w - 160, gap - 10), border_radius=6)
                    color = (0, 0, 0)
                else:
                    color = self.fg_color

                if key == "music_volume":
                    label = f"Music Volume: {self.settings['music_volume']}"
                elif key == "sfx_volume":
                    label = f"SFX Volume: {self.settings['sfx_volume']}"
                elif key == "fullscreen":
                    label = f"Fullscreen: {'On' if self.settings['fullscreen'] else 'Off'}"
                elif key == "back":
                    label = "Back (apply)"
                elif key == "quit":
                    label = "Quit to Desktop"
                else:
                    label = key

                self._pg_draw_text(screen, label, (x_text, y), color)

            hint = "↑/↓ or D-pad/Left Stick to move | ←/→ to change | A/Enter select | B/Esc back | LB/RB ±10"
            self._pg_draw_text(screen, hint, (w // 2, h - 40), (170, 170, 170), center=True)
            pygame.display.flip()
            return

        # ----- OpenGL path -----
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        self._gl_begin_2d(w, h)

        self._gl_fill_rect(0, 0, w, h, self.bg_color)

        title_surf = self.title_font.render("Options", True, self.fg_color)
        self._gl_draw_text_surf(title_surf, (w - title_surf.get_width()) // 2, title_y)

        for idx, key in enumerate(self.items):
            y = start_y + idx * gap
            selected = (idx == self.selected)
            if selected:
                self._gl_fill_rect(80, y - 8, w - 160, gap - 10, self.highlight_color)
                text_color = (0, 0, 0)
            else:
                text_color = self.fg_color

            if key == "music_volume":
                label = f"Music Volume: {self.settings['music_volume']}"
            elif key == "sfx_volume":
                label = f"SFX Volume: {self.settings['sfx_volume']}"
            elif key == "fullscreen":
                label = f"Fullscreen: {'On' if self.settings['fullscreen'] else 'Off'}"
            elif key == "back":
                label = "Back (apply)"
            elif key == "quit":
                label = "Quit to Desktop"
            else:
                label = key

            self._gl_draw_text(label, x_text, y, color=text_color)

        self._gl_draw_text("↑/↓ or D-pad/Left Stick to move | ←/→ to change | A/Enter select | B/Esc back | LB/RB ±10",
                           w // 2 - 360, h - 40, color=(170, 170, 170))

        self._gl_end_2d()
        pygame.display.flip()

    # -------------- Input mutators --------------
    def _apply_left(self, step=5):
        key = self.items[self.selected]
        if key == "music_volume":
            self.settings["music_volume"] = max(0, self.settings["music_volume"] - step)
        elif key == "sfx_volume":
            self.settings["sfx_volume"] = max(0, self.settings["sfx_volume"] - step)
        elif key == "fullscreen":
            self.settings["fullscreen"] = False

    def _apply_right(self, step=5):
        key = self.items[self.selected]
        if key == "music_volume":
            self.settings["music_volume"] = min(100, self.settings["music_volume"] + step)
        elif key == "sfx_volume":
            self.settings["sfx_volume"] = min(100, self.settings["sfx_volume"] + step)
        elif key == "fullscreen":
            self.settings["fullscreen"] = True

    # -------------- Gamepad helpers --------------
    def _handle_hat(self, hat_x, hat_y):
        if hat_y > 0:
            self.selected = (self.selected - 1) % len(self.items)
        elif hat_y < 0:
            self.selected = (self.selected + 1) % len(self.items)
        if hat_x < 0:
            self._apply_left()
        elif hat_x > 0:
            self._apply_right()

    def _handle_buttons_select_back(self, btn):
        # Xbox (pygame): A=0, B=1, X=2, Y=3, LB=4, RB=5, BACK=6, START=7
        if btn == 0:   # A -> select
            return "select"
        if btn in (1, 6):  # B or BACK -> back
            return "back"
        if btn == 4:  # LB -> fast left
            self._apply_left(step=10)
        if btn == 5:  # RB -> fast right
            self._apply_right(step=10)
        return None

    def _handle_axes_with_repeat(self):
        t_now = pygame.time.get_ticks()

        # Read first available joystick
        if not self.joysticks:
            return
        joy = self.joysticks[0]

        x = joy.get_axis(0) if joy.get_numaxes() > 0 else 0.0
        y = joy.get_axis(1) if joy.get_numaxes() > 1 else 0.0

        # Vertical navigation (y)
        new_y_dir = -1 if y < -self.deadzone else (1 if y > self.deadzone else 0)
        if new_y_dir != 0:
            if new_y_dir != self._axis_y_dir:
                # Fresh tilt
                if new_y_dir < 0:
                    self.selected = (self.selected - 1) % len(self.items)
                    self._next_nav_time_up = t_now + self.nav_initial_delay
                else:
                    self.selected = (self.selected + 1) % len(self.items)
                    self._next_nav_time_down = t_now + self.nav_initial_delay
                self._axis_y_dir = new_y_dir
            else:
                # Held: check repeat timer
                if new_y_dir < 0 and t_now >= self._next_nav_time_up:
                    self.selected = (self.selected - 1) % len(self.items)
                    self._next_nav_time_up = t_now + self.nav_repeat_delay
                elif new_y_dir > 0 and t_now >= self._next_nav_time_down:
                    self.selected = (self.selected + 1) % len(self.items)
                    self._next_nav_time_down = t_now + self.nav_repeat_delay
        else:
            self._axis_y_dir = 0

        # Horizontal adjust (x)
        new_x_dir = -1 if x < -self.deadzone else (1 if x > self.deadzone else 0)
        if new_x_dir != 0:
            if new_x_dir != self._axis_x_dir:
                if new_x_dir < 0:
                    self._apply_left()
                    self._next_adj_time_left = t_now + self.adj_initial_delay
                else:
                    self._apply_right()
                    self._next_adj_time_right = t_now + self.adj_initial_delay
                self._axis_x_dir = new_x_dir
            else:
                if new_x_dir < 0 and t_now >= self._next_adj_time_left:
                    self._apply_left()
                    self._next_adj_time_left = t_now + self.adj_repeat_delay
                elif new_x_dir > 0 and t_now >= self._next_adj_time_right:
                    self._apply_right()
                    self._next_adj_time_right = t_now + self.adj_repeat_delay
        else:
            self._axis_x_dir = 0

    # -------------- Public API --------------
    def run(self, screen: pygame.Surface) -> Dict[str, Any]:
        """
        Run the options menu loop. Returns:
          {'action': 'back'|'quit', 'music_volume': int, 'sfx_volume': int, 'fullscreen': bool}
        """
        running = True
        result = {"action": "back", **self.settings}

        while running:
            # Poll analog axes for smooth/held navigation
            self._handle_axes_with_repeat()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    result["action"] = "quit"
                    running = False

                # ----- Keyboard -----
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.selected = (self.selected - 1) % len(self.items)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.selected = (self.selected + 1) % len(self.items)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self._apply_left()
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self._apply_right()
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        key = self.items[self.selected]
                        if key == "back":
                            result = {"action": "back", **self.settings}
                            running = False
                        elif key == "quit":
                            result = {"action": "quit", **self.settings}
                            running = False
                        elif key == "fullscreen":
                            self.settings["fullscreen"] = not self.settings["fullscreen"]
                    elif event.key == pygame.K_ESCAPE:
                        result = {"action": "back", **self.settings}
                        running = False

                # ----- Gamepad: D-pad (HAT) -----
                elif event.type == pygame.JOYHATMOTION:
                    hat_x, hat_y = event.value  # (x, y) where y: up=1, down=-1
                    self._handle_hat(hat_x, hat_y)

                # ----- Gamepad: Buttons -----
                elif event.type == pygame.JOYBUTTONDOWN:
                    action = self._handle_buttons_select_back(event.button)
                    if action == "select":
                        key = self.items[self.selected]
                        if key == "back":
                            result = {"action": "back", **self.settings}
                            running = False
                        elif key == "quit":
                            result = {"action": "quit", **self.settings}
                            running = False
                        elif key == "fullscreen":
                            self.settings["fullscreen"] = not self.settings["fullscreen"]
                    elif action == "back":
                        result = {"action": "back", **self.settings}
                        running = False

            self._draw(screen)
            self.clock.tick(60)

        return result


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((960, 540), pygame.OPENGL | pygame.DOUBLEBUF)
    menu = OptionsMenu()
    print(menu.run(screen))
    pygame.quit()
