# base_room.py
from OpenGL.GL import *
import math
import random


class Room:
    def __init__(self, width, height, floor_textures, center=(0, 0)):
        self.floor_textures = floor_textures
        self.wall_texture = None
        self.type = "normal"

        self.width = width
        self.height = height
        self.cx, self.cz = center
        self.doors = []  # list of (x, z) tuples
        self.display_list = None  # Add this to store individual display list
        self.has_portal = False
        self.discovered = False
        
    def contains_player(self, player):
        return self.x1 <= player.x <= self.x2 and self.z1 <= player.z <= self.z2

        
    def build_geometry(self, game_map):
        glColor3f(1.0, 1.0, 1.0)

        tile_size = 10.0
    
        half_w = self.width / 2
        half_h = self.height / 2

        x_start = self.cx - half_w
        x_end = self.cx + half_w
        z_start = self.cz - half_h
        z_end = self.cz + half_h

        # Calculate how many tiles in each direction
        x_count = int(math.ceil((x_end - x_start) / tile_size))
        z_count = int(math.ceil((z_end - z_start) / tile_size))

        for ix in range(x_count):
            for iz in range(z_count):
                x = x_start + ix * tile_size
                z = z_start + iz * tile_size

                # Shrink final tile if it would overshoot
                actual_tile_width = min(tile_size, x_end - x)
                actual_tile_height = min(tile_size, z_end - z)

                tex = random.choice(self.floor_textures)
                glBindTexture(GL_TEXTURE_2D, tex)

                glEnable(GL_TEXTURE_2D)
                glBegin(GL_QUADS)

                # Texture coordinates mapped to actual tile size (assuming 1:1 aspect)
                glTexCoord2f(0, 0); glVertex3f(x, -1, z)
                glTexCoord2f(actual_tile_width / tile_size, 0); glVertex3f(x + actual_tile_width, -1, z)
                glTexCoord2f(actual_tile_width / tile_size, actual_tile_height / tile_size); glVertex3f(x + actual_tile_width, -1, z + actual_tile_height)
                glTexCoord2f(0, actual_tile_height / tile_size); glVertex3f(x, -1, z + actual_tile_height)

                glEnd()
                glDisable(GL_TEXTURE_2D)

        # --- Walls (skip door gaps) ---
        glColor3f(0.3, 0.3, 0.3)
        height = 3
        segment_size = 3
        half_w = self.width / 2
        half_h = self.height / 2

        def draw_wall_block(x1, z1, x2, z2, wall_height=3, thickness=1.0):
            dx = z2 - z1
            dz = x1 - x2
            length = (dx**2 + dz**2)**0.5
            if length == 0: return  # Skip degenerate walls

            dx *= thickness / length
            dz *= thickness / length

            glBegin(GL_QUADS)
    
            # Front
            glVertex3f(x1 - dx, -1, z1 - dz)
            glVertex3f(x2 - dx, -1, z2 - dz)
            glVertex3f(x2 - dx, wall_height - 1, z2 - dz)
            glVertex3f(x1 - dx, wall_height - 1, z1 - dz)

            # Back
            glVertex3f(x1 + dx, -1, z1 + dz)
            glVertex3f(x2 + dx, -1, z2 + dz)
            glVertex3f(x2 + dx, wall_height - 1, z2 + dz)
            glVertex3f(x1 + dx, wall_height - 1, z1 + dz)

            # Left end cap
            glVertex3f(x1 - dx, -1, z1 - dz)
            glVertex3f(x1 + dx, -1, z1 + dz)
            glVertex3f(x1 + dx, wall_height - 1, z1 + dz)
            glVertex3f(x1 - dx, wall_height - 1, z1 - dz)

            # Right end cap
            glVertex3f(x2 - dx, -1, z2 - dz)
            glVertex3f(x2 + dx, -1, z2 + dz)
            glVertex3f(x2 + dx, wall_height - 1, z2 + dz)
            glVertex3f(x2 - dx, wall_height - 1, z2 - dz)

            # Top
            glVertex3f(x1 - dx, wall_height - 1, z1 - dz)
            glVertex3f(x2 - dx, wall_height - 1, z2 - dz)
            glVertex3f(x2 + dx, wall_height - 1, z2 + dz)
            glVertex3f(x1 + dx, wall_height - 1, z1 + dz)

            # Bottom
            glVertex3f(x1 - dx, -1, z1 - dz)
            glVertex3f(x2 - dx, -1, z2 - dz)
            glVertex3f(x2 + dx, -1, z2 + dz)
            glVertex3f(x1 + dx, -1, z1 + dz)

            glEnd()

        # Top wall
        z = self.cz - half_h
        for x in range(int(self.cx - half_w), int(self.cx + half_w), segment_size):
            mx = (x + x + segment_size) / 2
            if not any(abs(mx - dx) < segment_size and abs(z - dz) < 1 for dx, dz in self.doors):
                draw_wall_block(x, z, x + segment_size, z)
                game_map.wall_segments.append((x, z, x + segment_size, z))
                

        # Bottom wall
        z = self.cz + half_h
        for x in range(int(self.cx - half_w), int(self.cx + half_w), segment_size):
            mx = (x + x + segment_size) / 2
            if not any(abs(mx - dx) < segment_size and abs(z - dz) < 1 for dx, dz in self.doors):
                draw_wall_block(x, z, x + segment_size, z)
                game_map.wall_segments.append((x, z, x + segment_size, z))

        # Left wall
        x = self.cx - half_w
        for z in range(int(self.cz - half_h), int(self.cz + half_h), segment_size):
            mz = (z + z + segment_size) / 2
            if not any(abs(x - dx) < 1 and abs(mz - dz) < segment_size for dx, dz in self.doors):
                draw_wall_block(x, z, x, z + segment_size)
                game_map.wall_segments.append((x, z, x, z + segment_size))

        # Right wall
        x = self.cx + half_w
        for z in range(int(self.cz - half_h), int(self.cz + half_h), segment_size):
            mz = (z + z + segment_size) / 2
            if not any(abs(x - dx) < 1 and abs(mz - dz) < segment_size for dx, dz in self.doors):
                draw_wall_block(x, z, x, z + segment_size)
                game_map.wall_segments.append((x, z, x, z + segment_size))
                
    def contains(self, x, z):
        return (
            self.cx - self.width / 2 <= x <= self.cx + self.width / 2 and
            self.cz - self.height / 2 <= z <= self.cz + self.height / 2
        )
    
    def draw_portal(self):
        if not self.has_portal:
            return  # No portal in this room

        glPushAttrib(GL_ALL_ATTRIB_BITS)
        glPushMatrix()

        glColor3f(0.5, 0.8, 1.0)  # Light blue color
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(self.cx, 0.05, self.cz)
        radius = 1.5
        for i in range(32):
            angle = 2 * math.pi * i / 32
            x = self.cx + math.cos(angle) * radius
            z = self.cz + math.sin(angle) * radius
            glVertex3f(x, 0.05, z)
        glEnd()

        glPopMatrix()
        glPopAttrib()