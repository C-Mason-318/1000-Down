# room_types/enemy_room.py
from room_types.base_room import Room
from enemies.enemy_factory import EnemyFactory
import random

class EnemyRoom(Room):
    def __init__(self, width, height, floor_textures , wall_textures, grid_position, level=1):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "enemy"
        self.enemies = []
        self.level = level
        self.spawn_enemies()

    def spawn_enemies(self):
        for _ in range(random.randint(1,7)):  # You can randomize this number later
            spawn_x = self.cx + (4 - 8 * random.random())  # Random offset around center
            spawn_z = self.cz + (4 - 8 * random.random())
            enemy = EnemyFactory.get_enemy_for_level(self.level, pos=(spawn_x, 1, spawn_z))
            self.enemies.append(enemy)

    def build_geometry(self, game_map):
        super().build_geometry(game_map)
        # Add decorations or gameplay elements later

    def draw(self):
        super().draw()
        for enemy in self.enemies:
            enemy.draw()
            enemy.draw_shadow_circle()