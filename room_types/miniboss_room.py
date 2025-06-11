# room_types/miniboss_room.py
from room_types.base_room import Room
from enemies.minibosses.demonmini import DemonMini as MiniBoss

class MiniBossRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position, level=1):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "miniboss"
        self.level = level
        self.miniboss = None
        self.spawn_miniboss()

    def spawn_miniboss(self):
        spawn_x = self.cx
        spawn_z = self.cz
        self.miniboss = MiniBoss(pos=(spawn_x, 1, spawn_z))

    def build_geometry(self, game_map):
        super().build_geometry(game_map)

    def draw(self):
        super().draw()
        if self.miniboss:
            self.miniboss.draw()
            self.miniboss.draw_shadow_circle()