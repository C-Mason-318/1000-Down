# room_types.py

from room_types import Room
from OpenGL.GL import *

class MerchantRoom(Room):
    def __init__(self, width, height, center):
        super().__init__(width, height, center)
        self.type = "merchant"

    def build_geometry(self, game_map):
        super().build_geometry(game_map)  # same as base for now
        # Add merchant logic: chest, stall, NPC placement, etc.

    def draw(self):
        super().draw()
        # Optionally draw merchant counter, item glow, etc.
