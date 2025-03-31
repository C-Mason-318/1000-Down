# room.py
from OpenGL.GL import *

class Room:
    def __init__(self, width, height, center=(0, 0)):
        self.width = width
        self.height = height
        self.cx, self.cz = center
        self.doors = []  # list of (x, z) tuples
        
    def build_geometry(self, game_map):

        # --- Floor ---
        glColor3f(0.1, 0.1, 0.1)
        glBegin(GL_QUADS)
        glVertex3f(self.cx - self.width/2, -1, self.cz - self.height/2)
        glVertex3f(self.cx + self.width/2, -1, self.cz - self.height/2)
        glVertex3f(self.cx + self.width/2, -1, self.cz + self.height/2)
        glVertex3f(self.cx - self.width/2, -1, self.cz + self.height/2)
        glEnd()

        # --- Walls (skip door gaps) ---
        glColor3f(0.3, 0.3, 0.3)
        height = 3
        segment_size = 2
        half_w = self.width / 2
        half_h = self.height / 2

        def wall_segment(x1, z1, x2, z2):
            glBegin(GL_QUADS)
            glVertex3f(x1, -1, z1)
            glVertex3f(x2, -1, z2)
            glVertex3f(x2, height - 1, z2)
            glVertex3f(x1, height - 1, z1)
            glEnd()

        # Top wall
        z = self.cz - half_h
        for x in range(int(self.cx - half_w), int(self.cx + half_w), segment_size):
            mx = (x + x + segment_size) / 2
            if not any(abs(mx - dx) < segment_size and abs(z - dz) < 1 for dx, dz in self.doors):
                wall_segment(x, z, x + segment_size, z)
                game_map.wall_segments.append((x, z, x + segment_size, z))
                

        # Bottom wall
        z = self.cz + half_h
        for x in range(int(self.cx - half_w), int(self.cx + half_w), segment_size):
            mx = (x + x + segment_size) / 2
            if not any(abs(mx - dx) < segment_size and abs(z - dz) < 1 for dx, dz in self.doors):
                wall_segment(x, z, x + segment_size, z)
                game_map.wall_segments.append((x, z, x + segment_size, z))

        # Left wall
        x = self.cx - half_w
        for z in range(int(self.cz - half_h), int(self.cz + half_h), segment_size):
            mz = (z + z + segment_size) / 2
            if not any(abs(x - dx) < 1 and abs(mz - dz) < segment_size for dx, dz in self.doors):
                wall_segment(x, z, x, z + segment_size)
                game_map.wall_segments.append((x, z, x, z + segment_size))

        # Right wall
        x = self.cx + half_w
        for z in range(int(self.cz - half_h), int(self.cz + half_h), segment_size):
            mz = (z + z + segment_size) / 2
            if not any(abs(x - dx) < 1 and abs(mz - dz) < segment_size for dx, dz in self.doors):
                wall_segment(x, z, x, z + segment_size)
                game_map.wall_segments.append((x, z, x, z + segment_size))
                
    def contains(self, x, z):
        return (
            self.cx - self.width / 2 <= x <= self.cx + self.width / 2 and
            self.cz - self.height / 2 <= z <= self.cz + self.height / 2
        )

    def draw(self):
        # Draw floor
        glColor3f(0.1, 0.1, 0.1)
        glBegin(GL_QUADS)
        glVertex3f(self.cx - self.width/2, -1, self.cz - self.height/2)
        glVertex3f(self.cx + self.width/2, -1, self.cz - self.height/2)
        glVertex3f(self.cx + self.width/2, -1, self.cz + self.height/2)
        glVertex3f(self.cx - self.width/2, -1, self.cz + self.height/2)
        glEnd()

        # Draw walls as thick vertical planes
        glColor3f(1.0, 0.3, 0.3)
        height = 3

        def wall(x1, z1, x2, z2):
            glBegin(GL_QUADS)
            glVertex3f(x1, -1, z1)
            glVertex3f(x2, -1, z2)
            glVertex3f(x2, height - 1, z2)
            glVertex3f(x1, height - 1, z1)
            glEnd()

        # Left wall
        wall(self.cx - self.width/2, self.cz - self.height/2, self.cx - self.width/2, self.cz + self.height/2)
        # Right wall
        wall(self.cx + self.width/2, self.cz - self.height/2, self.cx + self.width/2, self.cz + self.height/2)
        # Top wall
        wall(self.cx - self.width/2, self.cz - self.height/2, self.cx + self.width/2, self.cz - self.height/2)
        # Bottom wall
        wall(self.cx - self.width/2, self.cz + self.height/2, self.cx + self.width/2, self.cz + self.height/2)
        
        