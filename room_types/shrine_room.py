# shrine_room.py
from room_types import Room
from OpenGL.GL import *

class ShrineRoom(Room):
    def __init__(self, center):
        super().__init__(width=10, height=10, center=center)
        self.type = "shrine"

    def build_geometry(self, game_map):
        super().build_geometry(game_map)  # Keep base walls/floor

        # Optionally: Add a glowing center shrine tile or decorative object
        self.has_shrine = True  # Logic flag for interaction/FX

    def draw(self):
        super().draw()

        if self.has_shrine:
            glColor3f(0.4, 0.9, 1.0)  # Cyan glow
            glBegin(GL_QUADS)
            glVertex3f(self.cx - 0.5, -0.9, self.cz - 0.5)
            glVertex3f(self.cx + 0.5, -0.9, self.cz - 0.5)
            glVertex3f(self.cx + 0.5, -0.9, self.cz + 0.5)
            glVertex3f(self.cx - 0.5, -0.9, self.cz + 0.5)
            glEnd()
