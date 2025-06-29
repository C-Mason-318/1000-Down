# base_room.py
from OpenGL.GL import *
import os
import math
import random
import numpy as np
from OpenGL.arrays import vbo
from Special_Room_Sprite_Objects import PortalSpriteObject
from PIL import Image

class Room:
    def __init__(self, width, height, floor_textures, wall_textures, grid_position):
        self.floor_textures = floor_textures
        self.wall_textures = wall_textures
        self.type = "normal"

        self.width = width
        self.height = height
        self.grid_position = grid_position
        self.grid_x, self.grid_y = grid_position 
        self.cx = self.grid_x * 64  # Center x in world coordinates
        self.cz = self.grid_y * 64  # Center z in world coordinates
        self.doors = []  # list of (x, z) tuples
        self.display_list = None  # Add this to store individual display list
        self.has_portal = False
        self.portal = None
        self.discovered = False

        self.wall_tiles = set()  # Maintain compatibility
        self.wall_tile_textures = {}  # New structure for per-tile textures

        self.generate_wall_tiles()

    def set_portal(self):
        
        portal_sprite_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\portal_sprite.png"
        portal_texture = self.load_texture(portal_sprite_path)

        self.portal = PortalSpriteObject(self.cx, self.cz, portal_texture)
        self.has_portal = True
    
    def contains_player(self, player):
        return self.x1 <= player.x <= self.x2 and self.z1 <= player.z <= self.z2

    def load_texture(self, path):
        if not os.path.exists(path):
            print(f"[Room] Texture not found: {path}")
            return 0

        img = Image.open(path)
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

        return tex_id
    
    def generate_wall_tiles(self):
        self.wall_tiles.clear()
        self.wall_tile_textures.clear()

        half_width = (self.width) // 2
        half_height = (self.height) // 2

        left_x = self.cx - half_width
        right_x = self.cx + half_width - 1
        top_z = self.cz - half_height
        bottom_z = self.cz + half_height - 1

        positions = set()
        for x in range(left_x, right_x + 1):
            positions.add((x, top_z))
            positions.add((x, bottom_z))

        for z in range(top_z + 1, bottom_z):
            positions.add((left_x, z))
            positions.add((right_x, z))

        for (x, z) in positions:
            is_south_edge = (z == bottom_z)
            self.wall_tiles.add((x, z))
            self.wall_tile_textures[(x, z)] = {
                'faces': [random.randint(0, 3) for _ in range(4)],
                'top': 4,
                'conditional_invisible': is_south_edge  # ✅ add this flag
            }
            
    def is_any_entity_near_wall(self, wall_x, wall_z, entities, radius=1):
        cell_size = 5
        gx = int(wall_x // cell_size)
        gz = int(wall_z // cell_size)

        for e in entities:
            ex = e.x
            ez = e.z
            egx = int(ex // cell_size)
            egz = int(ez // cell_size)

            if abs(egx - gx) <= radius and abs(egz - gz) <= radius:
                return True
        return False
    
    def build_geometry_vbo(self):
        self.floor_vertex_count = 0
        self.wall_vertex_count = 0

        floor_vertices = []
        floor_indices = []
        wall_vertices = []
        wall_indices = []

        tile_scale = 0.1
        wall_height = 3.0

        x0 = self.cx - (self.width // 2)
        z0 = self.cz - (self.height // 2)

        # 🟫 FLOOR: build vertex and index arrays
        index = 0
        for i in range(self.width):
            for j in range(self.height):
                x = x0 + i
                z = z0 + j

                u0 = i * tile_scale
                v0 = j * tile_scale
                u1 = (i + 1) * tile_scale
                v1 = (j + 1) * tile_scale

                floor_vertices.extend([
                    [x, 0, z, u0, v0],
                    [x + 1, 0, z, u1, v0],
                    [x + 1, 0, z + 1, u1, v1],
                    [x, 0, z + 1, u0, v1]
                ])

                # Two triangles per quad (6 indices)
                floor_indices.extend([
                    index, index + 1, index + 2,
                    index, index + 2, index + 3
                ])
                index += 4
                
                floor_depth = -1.5  # or -1.0 if you want deeper

                # Bottom face
                floor_vertices.extend([
                    [x, floor_depth, z, 0, 0],
                    [x + 1, floor_depth, z, 1, 0],
                    [x + 1, floor_depth, z + 1, 1, 1],
                    [x, floor_depth, z + 1, 0, 1]
                ])
                floor_indices.extend([
                    index, index + 1, index + 2,
                    index, index + 2, index + 3
                ])
                index += 4

                # Front face (Z)
                floor_vertices.extend([
                    [x, floor_depth, z, 0, 0],
                    [x + 1, floor_depth, z, 1, 0],
                    [x + 1, 0, z, 1, 1],
                    [x, 0, z, 0, 1]
                ])
                floor_indices.extend([
                    index, index + 1, index + 2,
                    index, index + 2, index + 3
                ])
                index += 4

                # Back face (Z + 1)
                floor_vertices.extend([
                    [x, floor_depth, z + 1, 0, 0],
                    [x + 1, floor_depth, z + 1, 1, 0],
                    [x + 1, 0, z + 1, 1, 1],
                    [x, 0, z + 1, 0, 1]
                ])
                floor_indices.extend([
                    index, index + 1, index + 2,
                    index, index + 2, index + 3
                ])
                index += 4

                # Left face (X)
                floor_vertices.extend([
                    [x, floor_depth, z, 0, 0],
                    [x, floor_depth, z + 1, 1, 0],
                    [x, 0, z + 1, 1, 1],
                    [x, 0, z, 0, 1]
                ])
                floor_indices.extend([
                    index, index + 1, index + 2,
                    index, index + 2, index + 3
                ])
                index += 4

                # Right face (X + 1)
                floor_vertices.extend([
                    [x + 1, floor_depth, z, 0, 0],
                    [x + 1, floor_depth, z + 1, 1, 0],
                    [x + 1, 0, z + 1, 1, 1],
                    [x + 1, 0, z, 0, 1]
                ])
                floor_indices.extend([
                    index, index + 1, index + 2,
                    index, index + 2, index + 3
                ])
                index += 4

        '''
        # 🧱 WALLS: build wall faces per tile (just front/back/left/right/top quads)
        index = 0
        for (x, z) in self.wall_tiles:
            #if self.wall_tile_textures.get((x, z), {}).get('invisible', False):
               #continue  # ✅ Skip rendering south walls
            # 5 faces → 20 vertices total (4 per face)
            # Front (+Z)
            wall_vertices.extend([
                [x, 0, z, 0, 0],
                [x + 1, 0, z, 1, 0],
                [x + 1, wall_height, z, 1, 1],
                [x, wall_height, z, 0, 1]
            ])
            wall_indices.extend([
                index, index + 1, index + 2,
                index, index + 2, index + 3
            ])
            index += 4

            # Back (-Z)
            wall_vertices.extend([
                [x, 0, z + 1, 0, 0],
                [x + 1, 0, z + 1, 1, 0],
                [x + 1, wall_height, z + 1, 1, 1],
                [x, wall_height, z + 1, 0, 1]
            ])
            wall_indices.extend([
                index, index + 1, index + 2,
                index, index + 2, index + 3
            ])
            index += 4

            # Left (-X)
            wall_vertices.extend([
                [x, 0, z, 0, 0],
                [x, 0, z + 1, 1, 0],
                [x, wall_height, z + 1, 1, 1],
                [x, wall_height, z, 0, 1]
            ])
            wall_indices.extend([
                index, index + 1, index + 2,
                index, index + 2, index + 3
            ])
            index += 4

            # Right (+X)
            wall_vertices.extend([
                [x + 1, 0, z, 0, 0],
                [x + 1, 0, z + 1, 1, 0],
                [x + 1, wall_height, z + 1, 1, 1],
                [x + 1, wall_height, z, 0, 1]
            ])
            wall_indices.extend([
                index, index + 1, index + 2,
                index, index + 2, index + 3
            ])
            index += 4

            # Top face
            wall_vertices.extend([
                [x, wall_height, z, 0, 0],
                [x + 1, wall_height, z, 1, 0],
                [x + 1, wall_height, z + 1, 1, 1],
                [x, wall_height, z + 1, 0, 1]
            ])
            wall_indices.extend([
                index, index + 1, index + 2,
                index, index + 2, index + 3
            ])
            index += 4
            '''
        floor_vertices_np = np.array(floor_vertices, dtype=np.float32)
        floor_indices_np = np.array(floor_indices, dtype=np.uint32)
        wall_vertices_np = np.array(wall_vertices, dtype=np.float32)
        wall_indices_np = np.array(wall_indices, dtype=np.uint32)

        # FLOOR VBO + EBO
        self.floor_vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.floor_vbo)
        glBufferData(GL_ARRAY_BUFFER, floor_vertices_np.nbytes, floor_vertices_np, GL_STATIC_DRAW)

        self.floor_ebo = glGenBuffers(1)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.floor_ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, floor_indices_np.nbytes, floor_indices_np, GL_STATIC_DRAW)
        self.floor_index_count = len(floor_indices_np)

        # WALL VBO + EBO
        self.wall_vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.wall_vbo)
        glBufferData(GL_ARRAY_BUFFER, wall_vertices_np.nbytes, wall_vertices_np, GL_STATIC_DRAW)

        self.wall_ebo = glGenBuffers(1)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.wall_ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, wall_indices_np.nbytes, wall_indices_np, GL_STATIC_DRAW)
        self.wall_index_count = len(wall_indices_np)

        # Unbind
        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0)

    def contains(self, x, z):
        return (
            self.cx - self.width / 2 <= x <= self.cx + self.width / 2 and
            self.cz - self.height / 2 <= z <= self.cz + self.height / 2
        )
        
    def draw(self):
        # ================= FLOOR PASS =================
        glColor3f(1.0, 1.0, 1.0)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.floor_textures[0])

        glBindBuffer(GL_ARRAY_BUFFER, self.floor_vbo)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.floor_ebo)

        glEnableClientState(GL_VERTEX_ARRAY)
        glEnableClientState(GL_TEXTURE_COORD_ARRAY)

        stride = 5 * 4  # 5 floats (x, y, z, u, v)
        glVertexPointer(3, GL_FLOAT, stride, ctypes.c_void_p(0))
        glTexCoordPointer(2, GL_FLOAT, stride, ctypes.c_void_p(12))

        glDrawElements(GL_TRIANGLES, self.floor_index_count, GL_UNSIGNED_INT, ctypes.c_void_p(0))

        glDisableClientState(GL_TEXTURE_COORD_ARRAY)
        glDisableClientState(GL_VERTEX_ARRAY)

        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0)

        # ================= WALL PASS =================
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.3, 0.3, 0.3)

        glBindBuffer(GL_ARRAY_BUFFER, self.wall_vbo)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.wall_ebo)

        glEnableClientState(GL_VERTEX_ARRAY)

        glVertexPointer(3, GL_FLOAT, stride, ctypes.c_void_p(0))

        glDrawElements(GL_TRIANGLES, self.wall_index_count, GL_UNSIGNED_INT, ctypes.c_void_p(0))

        glDisableClientState(GL_VERTEX_ARRAY)
        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0)
