# world.py
from OpenGL.GL import *
from collections import defaultdict
from room_types import base_room
from room_types import MerchantRoom
from room_types import ShrineRoom
from room_types import TreasureRoom
from room_types import Room
from room_types import HallwayRoom
import random
from room_types.room_factory import RoomFactory
from portal import Portal
from level_tracker import current_level
import time

# Directions for room expansion
DIRS = {
    'north': (0, -1),
    'south': (0, 1),
    'east':  (1, 0),
    'west':  (-1, 0)
}
class Game_Map:
    def __init__(self, floor_textures, wall_textures, level=1):
        self.level = level
        self.rooms = []
        self.room_grid = {}
        self.wall_segments = []
        self.room_centers = set()  # To help with overlap checks
        self.initial_room = None
        self.final_room = None
        self.floor_textures = floor_textures
        self.wall_textures = wall_textures
        
        self.generate(self.floor_textures, self.wall_textures)
        
    def get_spawn_point(self):
        if self.initial_room:
            return (self.initial_room.cx, self.initial_room.cz)
        return (0, 0)  # fallback just in case

    def generate(self, floor_textures, wall_textures):
        RoomFactory.reset_flags()

        grid_x, grid_y = 0, 0  # center of your grid
        # world_cx/world_cz not needed here since Room computes cx/cz

        width = self.random_even_size()
        height = self.random_even_size()

        # Let the factory choose the room type (BossRoom on boss floors)
        initial_room = RoomFactory.spawn_random(
            width, height, floor_textures, wall_textures,
            grid_position=(grid_x, grid_y),
            level=self.level
        )
        initial_room.grid_x = grid_x
        initial_room.grid_y = grid_y

        self.rooms = [initial_room]
        self.room_grid[(grid_x, grid_y)] = initial_room
        self.initial_room = initial_room
        self.final_room = initial_room
        setattr(initial_room, "discovered", True)

        # ---- Boss short-circuit: if this is a boss room, stop here ----
        if getattr(initial_room, "type", None) == "boss":
            # No portal yet — it will appear when the boss dies.
            # Build geometry (if your renderer expects prebuilt walls)
            if hasattr(initial_room, "build_geometry"):
                initial_room.build_geometry(self)

            # Compile wall segments just from this one room so collision works
            self.compile_wall_segments()

            # Rebuild wall_grid from compiled segments
            self.wall_grid = defaultdict(list)
            cell_size = 5  # your existing choice
            for x1, z1, x2, z2 in self.wall_segments:
                mid_x = (x1 + x2) * 0.5
                mid_z = (z1 + z2) * 0.5
                gx = int(mid_x // cell_size)
                gz = int(mid_z // cell_size)
                self.wall_grid[(gx, gz)].append((x1, z1, x2, z2))
            return
        # ---- END boss short-circuit ----

        # ----- Normal multi-room generation below -----
        self.expand_from_room(initial_room, 0.9, floor_textures, wall_textures)

        # Put a portal in the last generated room on normal floors (not boss floors)
        if self.rooms:
            self.rooms[-1].has_portal = True
            self.rooms[-1].set_portal()

        self.carve_doors_to_neighbors()
        self.connect_adjacent_rooms()
        self.compile_wall_segments()

        self.wall_grid = defaultdict(list)
        cell_size = 5
        for x1, z1, x2, z2 in self.wall_segments:
            mid_x = (x1 + x2) * 0.5
            mid_z = (z1 + z2) * 0.5
            gx = int(mid_x // cell_size)
            gz = int(mid_z // cell_size)
            self.wall_grid[(gx, gz)].append((x1, z1, x2, z2))

    def carve_doors_to_neighbors(self):
        opposite = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}
        for (grid_x, grid_y), room in self.room_grid.items():
            neighbors = {
                'N': self.room_grid.get((grid_x, grid_y - 1)),
                'S': self.room_grid.get((grid_x, grid_y + 1)),
                'E': self.room_grid.get((grid_x + 1, grid_y)),
                'W': self.room_grid.get((grid_x - 1, grid_y)),
            }

            for direction, neighbor in neighbors.items():
                if not neighbor:
                    continue  # No neighbor in this direction

                # Room midpoint offsets
                mid_x = (room.width) // 2
                mid_z = (room.height) // 2

                # Determine local wall position to carve door
                if direction == 'N':
                    tile_x = mid_x
                    tile_z = 0
                elif direction == 'S':
                    tile_x = mid_x
                    tile_z = room.height
                elif direction == 'E':
                    tile_x = room.width
                    tile_z = mid_z
                elif direction == 'W':
                    tile_x = 0
                    tile_z = mid_z

                if direction in ['N', 'S']:
                    for dx in [-3, -2, -1, 0, 1, 2]:
                        for dz in [-1, 0, 1]:
                            local_x = tile_x + dx
                            local_z = tile_z + dz
                            world_x = room.cx - ((room.width) // 2) + local_x
                            world_z = room.cz - ((room.height) // 2) + local_z
                            room.wall_tiles.discard((world_x, world_z))

                elif direction in ['E', 'W']:
                    for dx in [-1, 0, 1]:
                        for dz in [-3, -2, -1, 0, 1, 2]:
                            local_x = tile_x + dx
                            local_z = tile_z + dz
                            world_x = room.cx - ((room.width) // 2) + local_x
                            world_z = room.cz - ((room.height) // 2) + local_z
                            room.wall_tiles.discard((world_x, world_z))

                # Compute world coordinates of central door tile
                world_door_x = room.cx - ((room.width) // 2) + tile_x
                world_door_z = room.cz - ((room.height) // 2) + tile_z

                door_info = {
                    'x': world_door_x,
                    'z': world_door_z,
                    'dir': direction,
                    'neighbor': neighbor.grid_position
                }

                                # Compute actual reverse door position on neighbor wall:
                neighbor_mid_x = (neighbor.width) // 2
                neighbor_mid_z = (neighbor.height) // 2

                if direction == 'N':  # then neighbor is south of room
                    n_tile_x = neighbor_mid_x
                    n_tile_z = neighbor.height
                elif direction == 'S':
                    n_tile_x = neighbor_mid_x
                    n_tile_z = 0
                elif direction == 'E':
                    n_tile_x = 0
                    n_tile_z = neighbor_mid_z
                elif direction == 'W':
                    n_tile_x = neighbor.width
                    n_tile_z = neighbor_mid_z

                n_world_x = neighbor.cx - ((neighbor.width) // 2) + n_tile_x
                n_world_z = neighbor.cz - ((neighbor.height) // 2) + n_tile_z

                reverse_door_info = {
                    'x': n_world_x,
                    'z': n_world_z,
                    'dir': opposite[direction],
                    'neighbor': room.grid_position
                }

                room.doors.append(door_info)
                neighbor.doors.append(reverse_door_info)
                
    def random_even_size(self):
        return random.choice(range(24, 62, 2))  # 25, 27, ..., 63
        
    def is_position_walkable(self, x, z):
        for room in self.rooms:
            if room.contains(x, z):
                return True
        return False
    
    def block_tile(self, x, z):
        if not hasattr(self, 'blocked_tiles'):
            self.blocked_tiles = set()
        self.blocked_tiles.add((x, z))
    
    def is_blocked_by_wall(self, x, z, debug= False):
        start = time.perf_counter()  # ⏱️ Start timing

        margin = 1.0
        cell_size = 5
        gx = int(x // cell_size)
        gz = int(z // cell_size)

        # Check current cell and 8 neighbors
        for dx in [-1, 0, 1]:
            for dz in [-1, 0, 1]:
                neighbor_cell = (gx + dx, gz + dz)
                wall_list = self.wall_grid.get(neighbor_cell, [])

                for x1, z1, x2, z2 in wall_list:
                    min_x = min(x1, x2) - margin
                    max_x = max(x1, x2) + margin
                    min_z = min(z1, z2) - margin
                    max_z = max(z1, z2) + margin

                    if min_x <= x <= max_x and min_z <= z <= max_z:
                        if debug:
                            elapsed = (time.perf_counter() - start) * 1000
                            print(f"[is_blocked_by_wall] Blocked ✅ in {elapsed:.3f} ms")
                        return True

        if debug:
            elapsed = (time.perf_counter() - start) * 1000
            print(f"[is_blocked_by_wall] Not blocked ❌ in {elapsed:.3f} ms")
        return False


    
    def compile_wall_segments(self):

        self.wall_segments = []

        for room in self.rooms:
            for x, z in room.wall_tiles:
                # Example: treat each tile as a 1x1 square wall block
                # You can adjust to match your geometry/collision system
                segment = (x, z, x + 1, z + 1)
                self.wall_segments.append(segment)
    
    def connect_adjacent_rooms(self):

        visited_pairs = set()

        for (x, y), room in self.room_grid.items():
            for door in room.doors:
                neighbor_coords = door['neighbor']
                direction = door['dir']
                door_x, door_z = door['x'], door['z']

                # Avoid duplicate hallway creation
                key = tuple(sorted([(x, y), neighbor_coords]))
                if key in visited_pairs:
                    continue
                visited_pairs.add(key)

                if neighbor_coords not in self.room_grid:
                    continue

                neighbor = self.room_grid[neighbor_coords]

                # Find the matching door in the neighbor
                opposite_dir = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}[direction]
                neighbor_door = next(
                    (d for d in neighbor.doors if d['neighbor'] == (x, y) and d['dir'] == opposite_dir),
                    None
                )

                if not neighbor_door:
                    print(f"⚠️ No matching door from {neighbor_coords} to {(x, y)}")
                    continue

                neighbor_x, neighbor_z = neighbor_door['x'], neighbor_door['z']

                # Compute center position between the two doors
                hallway_cx = ((door_x + neighbor_x)) // 2
                hallway_cz = ((door_z + neighbor_z)) // 2

                # Determine hallway dimensions
                if direction in ['E', 'W']:
                    hallway_width = abs(neighbor_x - door_x)
                    hallway_height = 4
                else:
                    hallway_width = 4
                    hallway_height = abs(neighbor_z - door_z)
                    
                hallway_dir = "EW" if direction in ['E', 'W'] else "NS"

                # Instantiate a hallway (grid_position is None or unused)
                hallway = HallwayRoom (
                    width=hallway_width,
                    height=hallway_height,
                    floor_textures=self.floor_textures,
                    wall_textures = self.wall_textures,  # Hallways may not need wall textures
                    world_cx=hallway_cx,
                    world_cz=hallway_cz,
                    direction= hallway_dir
                    )
                
                hallway.type = "hallway"

                self.rooms.append(hallway)

    def expand_from_room(self, room, base_chance, floor_textures, wall_textures):
        directions = list(DIRS.keys())
        random.shuffle(directions)  # Organic layout order

        for direction in directions:
            if random.random() < base_chance:

                dx, dy = DIRS[direction]
                new_grid_x = room.grid_x + dx
                new_grid_y = room.grid_y + dy

                if (new_grid_x, new_grid_y) in self.room_grid:
                    continue  # Already a room here

                result = self.create_connected_room(
                    room, direction, new_grid_x, new_grid_y, floor_textures, wall_textures
                )

                if result:
                    new_room = result

                    self.rooms.append(new_room)
                    self.room_grid[(new_grid_x, new_grid_y)] = new_room

                    # Recursively expand from new room
                    self.expand_from_room(new_room, base_chance - 0.25, floor_textures, wall_textures)


    def create_connected_room(self, base_room, direction, grid_x, grid_y, floor_textures, wall_textures):
        new_width = self.random_even_size()
        new_height = self.random_even_size()

        # Convert grid position to world position
        new_cx = grid_x * 64
        new_cz = grid_y * 64

        new_room = RoomFactory.spawn_random(
            width=new_width,
            height=new_height,
            floor_textures=floor_textures,
            wall_textures= wall_textures,
            grid_position=(grid_x, grid_y),
            level=self.level
        )
        new_room.grid_x = grid_x
        new_room.grid_y = grid_y
        

        return new_room
    
            
    def build_geometry(self):
        for room in self.rooms:
            room.build_geometry_vbo()

    def draw(self, players, visible_rooms):
        for room in visible_rooms:
            if any(room.contains(p.x, p.z) for p in players):
                room.discovered = True
            if room.discovered:
                room.draw()