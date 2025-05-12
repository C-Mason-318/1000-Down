# world.py
from OpenGL.GL import *
from room_types import base_room
from room_types import MerchantRoom
from room_types import ShrineRoom
from room_types import TreasureRoom
from room_types import Room
import random
from room_types.room_factory import RoomFactory
from portal import Portal
from level_tracker import current_level




class Game_Map:
    def __init__(self, floor_textures, level=1):
        self.level = level
        self.rooms = []
        self.wall_segments = []
        self.room_centers = set()  # To help with overlap checks
        self.initial_room = None
        self.final_room = None
        self.floor_textures = floor_textures
        
        self.generate(self.floor_textures)
        
    def get_spawn_point(self):
        if self.initial_room:
            return (self.initial_room.cx, self.initial_room.cz)
        return (0, 0)  # fallback just in case

    def generate(self, floor_textures):
        RoomFactory.reset_flags()  # So we allow a shrine and merchant again
        width = random.randint(20, 40)
        height = random.randint(20, 40)
        initial_room = RoomFactory.spawn_random(width, height, floor_textures, center=(0, 0), level=self.level)
        self.rooms.append(initial_room)
        self.room_centers.add((0, 0))
        self.expand_from_room(initial_room, 0.9, floor_textures)
        #self.connect_nearby_rooms()  //  This needs some work to function as intended
        if self.rooms:
            self.rooms[-1].has_portal = True
            print("🌀 Portal added to final room!")
        
    def is_position_walkable(self, x, z):
        for room in self.rooms:
            if room.contains(x, z):
                return True
        return False
    
    def is_blocked_by_wall(self, x, z):
        margin = 1.0  # Player "radius" for buffer
        for x1, z1, x2, z2 in self.wall_segments:
            # Simple bounding box check for wall segment
            min_x = min(x1, x2) - margin
            max_x = max(x1, x2) + margin
            min_z = min(z1, z2) - margin
            max_z = max(z1, z2) + margin
            if min_x <= x <= max_x and min_z <= z <= max_z:
                return True
        return False
    
    def connect_nearby_rooms(self, min_gap=5, max_gap=50):
        threshold = 1.0  # how close they must be to be "aligned" in Z or X
        for i, room_a in enumerate(self.rooms):
            for room_b in self.rooms[i+1:]:
                if room_a == room_b:
                    continue

                dx = abs(room_a.cx - room_b.cx)
                dz = abs(room_a.cz - room_b.cz)

                # Horizontal alignment: same Z, X distance is close
                if abs(room_a.cz - room_b.cz) < threshold and min_gap < dx < max_gap:
                    shared_z = (room_a.cz + room_b.cz) / 2
                    door_x = (room_a.cx + room_b.cx) / 2
                    print(f"🚪 HALLWAY HORIZONTAL at x={door_x}, z={shared_z}")
                    self.create_hallway(door_x, shared_z)

                # Vertical alignment: same X, Z distance is close
                elif abs(room_a.cx - room_b.cx) < threshold and min_gap < dz < max_gap:
                    shared_x = (room_a.cx + room_b.cx) / 2
                    door_z = (room_a.cz + room_b.cz) / 2
                    print(f"🚪 HALLWAY VERTICAL at x={shared_x}, z={door_z}")
                    self.create_hallway(shared_x, door_z)
                    
    def create_hallway(self, x, z):
        hallway_width = 3
        hallway_height = 3

        from room_types.base_room import Room  # Avoid circular import at top

        # Create the hallway room at the given center
        hallway = Room(width=hallway_width, height=hallway_height, center=(x, z))
        hallway.type = "hallway"  # Optional for special styling if desired

        # Add a small marker so it's not treated as a "main" room
        hallway.doors.append((x, z))

        # Check for overlap just in case
        
        self.rooms.append(hallway)
        self.room_centers.add((round(x), round(z)))
        print(f"🧩 Created hallway between rooms at ({x:.1f}, {z:.1f})")
        


    def expand_from_room(self, room, base_chance, floor_textures):
        directions = ['north', 'south', 'east', 'west']
        random.shuffle(directions)  # For organic layout

        for direction in directions:
            if random.random() < base_chance:
                new_room_data = self.create_connected_room(room, direction, floor_textures)

                if new_room_data:
                    new_room, door_pos = new_room_data

                    # Track doors in both rooms
                    room.doors.append(door_pos)
                    new_room.doors.append(door_pos)

                    self.rooms.append(new_room)
                    self.room_centers.add((round(new_room.cx), round(new_room.cz)))

                    # Recursively expand
                    self.expand_from_room(new_room, base_chance - 0.15, floor_textures)


    def create_connected_room(self, base_room, direction, floor_textures):
        new_width = random.randint(20, 40)
        new_height = random.randint(20, 40)
        spacing = 0  # ensure perfect fit

        if direction == 'north':
            new_cx = base_room.cx
            new_cz = base_room.cz - (base_room.height / 2 + new_height / 2 + spacing)
            door_x = base_room.cx
            door_z = base_room.cz - base_room.height / 2
        elif direction == 'south':
            new_cx = base_room.cx
            new_cz = base_room.cz + (base_room.height / 2 + new_height / 2 + spacing)
            door_x = base_room.cx
            door_z = base_room.cz + base_room.height / 2
        elif direction == 'east':
            new_cx = base_room.cx + (base_room.width / 2 + new_width / 2 + spacing)
            new_cz = base_room.cz
            door_x = base_room.cx + base_room.width / 2
            door_z = base_room.cz
        elif direction == 'west':
            new_cx = base_room.cx - (base_room.width / 2 + new_width / 2 + spacing)
            new_cz = base_room.cz
            door_x = base_room.cx - base_room.width / 2
            door_z = base_room.cz
        else:
            return None

        new_room = RoomFactory.spawn_random(width=new_width, height=new_height, floor_textures = floor_textures, center=(new_cx, new_cz), level=self.level)


        if self.rooms_overlap(new_room):
            return None

        return new_room, (door_x, door_z)

    
    def rooms_overlap(self, new_room):
        nx1 = new_room.cx - new_room.width / 2
        nx2 = new_room.cx + new_room.width / 2
        nz1 = new_room.cz - new_room.height / 2
        nz2 = new_room.cz + new_room.height / 2

        for other in self.rooms:
            ox1 = other.cx - other.width / 2
            ox2 = other.cx + other.width / 2
            oz1 = other.cz - other.height / 2
            oz2 = other.cz + other.height / 2

            if (nx1 < ox2 and nx2 > ox1 and
                nz1 < oz2 and nz2 > oz1):
                return True
        return False
    
    def build_geometry(self):
        for room in self.rooms:
            room.display_list = glGenLists(1)
            glNewList(room.display_list, GL_COMPILE)
            room.build_geometry(self)
            glEndList()

    def draw(self, players):
        for room in self.rooms:
            if any(room.contains(p.x, p.z) for p in players):
                room.discovered = True
            if any(room.contains(p.x, p.z) for p in players) or room.discovered:
                glCallList(room.display_list)