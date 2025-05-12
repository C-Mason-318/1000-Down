# shrine_room.py
from room_types import Room
from OpenGL.GL import *

class ShrineRoom(Room):
    def __init__(self, width, height, floor_textures,  center):
        super().__init__(width, height, floor_textures, center)
        self.type = "shrine"
        self.has_shrine = True  # Logic flag for interaction/FX

    def build_geometry(self, game_map):
        super().build_geometry(game_map)  # Keep base walls/floor
        if self.has_shrine:
            glColor3f(0.4, 0.9, 1.0)  # Cyan glow base
            glBegin(GL_QUADS)
            glVertex3f(self.cx - 0.5, -0.9, self.cz - 0.5)
            glVertex3f(self.cx + 0.5, -0.9, self.cz - 0.5)
            glVertex3f(self.cx + 0.5, -0.9, self.cz + 0.5)
            glVertex3f(self.cx - 0.5, -0.9, self.cz + 0.5)
            glEnd()

            # Shrine pillar
            glColor3f(0.7, 1.0, 1.0)
            glBegin(GL_QUADS)
            height = 2
            size = 0.4
            glVertex3f(self.cx - size, -0.9, self.cz - size)
            glVertex3f(self.cx + size, -0.9, self.cz - size)
            glVertex3f(self.cx + size, height, self.cz - size)
            glVertex3f(self.cx - size, height, self.cz - size)

            glVertex3f(self.cx - size, -0.9, self.cz + size)
            glVertex3f(self.cx + size, -0.9, self.cz + size)
            glVertex3f(self.cx + size, height, self.cz + size)
            glVertex3f(self.cx - size, height, self.cz + size)

            glVertex3f(self.cx - size, -0.9, self.cz - size)
            glVertex3f(self.cx - size, -0.9, self.cz + size)
            glVertex3f(self.cx - size, height, self.cz + size)
            glVertex3f(self.cx - size, height, self.cz - size)

            glVertex3f(self.cx + size, -0.9, self.cz - size)
            glVertex3f(self.cx + size, -0.9, self.cz + size)
            glVertex3f(self.cx + size, height, self.cz + size)
            glVertex3f(self.cx + size, height, self.cz - size)
            glEnd()

    def draw(self):
        super().draw()
        print("Drawing Shrine Room")

        if self.has_shrine:
            glColor3f(0.4, 0.9, 1.0)  # Cyan glow base
            glBegin(GL_QUADS)
            glVertex3f(self.cx - 0.5, -0.9, self.cz - 0.5)
            glVertex3f(self.cx + 0.5, -0.9, self.cz - 0.5)
            glVertex3f(self.cx + 0.5, -0.9, self.cz + 0.5)
            glVertex3f(self.cx - 0.5, -0.9, self.cz + 0.5)
            glEnd()

            # Shrine pillar
            glColor3f(0.7, 1.0, 1.0)
            glBegin(GL_QUADS)
            height = 2
            size = 0.4
            glVertex3f(self.cx - size, -0.9, self.cz - size)
            glVertex3f(self.cx + size, -0.9, self.cz - size)
            glVertex3f(self.cx + size, height, self.cz - size)
            glVertex3f(self.cx - size, height, self.cz - size)

            glVertex3f(self.cx - size, -0.9, self.cz + size)
            glVertex3f(self.cx + size, -0.9, self.cz + size)
            glVertex3f(self.cx + size, height, self.cz + size)
            glVertex3f(self.cx - size, height, self.cz + size)

            glVertex3f(self.cx - size, -0.9, self.cz - size)
            glVertex3f(self.cx - size, -0.9, self.cz + size)
            glVertex3f(self.cx - size, height, self.cz + size)
            glVertex3f(self.cx - size, height, self.cz - size)

            glVertex3f(self.cx + size, -0.9, self.cz - size)
            glVertex3f(self.cx + size, -0.9, self.cz + size)
            glVertex3f(self.cx + size, height, self.cz + size)
            glVertex3f(self.cx + size, height, self.cz - size)
            glEnd()

