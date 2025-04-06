# treasure_room.py
from room_types import Room
from OpenGL.GL import *

class TreasureRoom(Room):
    def __init__(self, center):
        super().__init__(width=8, height=8, center=center)
        self.type = "treasure"
        self.treasure_opened = False  # Logic flag for later

    def build_geometry(self, game_map):
        super().build_geometry(game_map)

    def draw(self):
        super().draw()

        # Draw a simple glowing chest
        if not self.treasure_opened:
            glColor3f(1.0, 0.84, 0.0)  # Gold color
        else:
            glColor3f(0.4, 0.4, 0.4)  # Opened chest is gray

        glBegin(GL_QUADS)
        glVertex3f(self.cx - 0.6, -0.9, self.cz - 0.4)
        glVertex3f(self.cx + 0.6, -0.9, self.cz - 0.4)
        glVertex3f(self.cx + 0.6, -0.9, self.cz + 0.4)
        glVertex3f(self.cx - 0.6, -0.9, self.cz + 0.4)
        glEnd()
