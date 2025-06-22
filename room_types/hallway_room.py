# hallway_room.py
from room_types.base_room import Room
import random

class HallwayRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, world_cx, world_cz, direction):
        self.floor_textures = floor_textures
        self.wall_textures = wall_textures
        self.type = "hallway"

        self.width = width + 2
        self.height = height + 2
        self.cx = world_cx  # Direct world coordinate
        self.cz = world_cz
        self.direction = direction

        self.doors = []
        self.display_list = None
        self.has_portal = False
        self.discovered = True

        self.wall_tiles = set()
        self.wall_tile_textures = {}  # Same per-tile texture structure

        self.generate_wall_tiles()

    def contains(self, x, z):
        return (
            self.cx - self.width / 2 <= x <= self.cx + self.width / 2 and
            self.cz - self.height / 2 <= z <= self.cz + self.height / 2
        )

    def generate_wall_tiles(self):
        self.wall_tiles.clear()
        self.wall_tile_textures.clear()

        half_width = (self.width) // 2
        half_height = (self.height) // 2

        left_x = self.cx - half_width
        right_x = self.cx + half_width
        top_z = self.cz - half_height
        bottom_z = self.cz + half_height

        positions = set()

        if self.direction == "EW":
            for x in range(left_x, right_x):
                positions.add((x, top_z - 1))
                positions.add((x, bottom_z))

        elif self.direction == "NS":
            for z in range(top_z, bottom_z):
                positions.add((left_x -1, z))
                positions.add((right_x, z))

        for (x, z) in positions:
            self.wall_tiles.add((x, z))
            self.wall_tile_textures[(x, z)] = {
                'faces': [random.randint(0, 3) for _ in range(4)],
                'top': 4
            }
