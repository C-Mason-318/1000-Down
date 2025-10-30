# room_types/boss_room.py
from room_types.base_room import Room
from enemies.bosses.slime_king import SlimeKing as Boss

class BossRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position, level=1):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "boss"
        self.level = level
        self.boss = None
        self.has_portal = False
        self.spawn_boss()

    def spawn_boss(self):
        # Match MiniBoss spawn logic, just uses self.cx / self.cz
        spawn_x = self.cx
        spawn_z = self.cz
        self.boss = Boss(pos=(spawn_x, 0, spawn_z))

    def draw(self):
        super().draw()
