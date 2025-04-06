# room_factory.py
import random
from room_types.base_room import Room
from room_types.treasure_room import TreasureRoom
from room_types.merchant_room import MerchantRoom
from room_types.shrine_room import ShrineRoom

class RoomFactory:
    merchant_spawned = False
    shrine_spawned = False

    @staticmethod
    def reset_flags():
        RoomFactory.merchant_spawned = False
        RoomFactory.shrine_spawned = False
        TreasureRoom.treasure_spawned = False

    @staticmethod
    def spawn_random(width, height, center):
        if not RoomFactory.merchant_spawned and random.random() < 0.5:
            RoomFactory.merchant_spawned = True
            return MerchantRoom(center)

        if not RoomFactory.shrine_spawned and random.random() < 0.5:
            RoomFactory.shrine_spawned = True
            return ShrineRoom(center)

        if not TreasureRoom.treasure_spawned and random.random() < 0.5:
            TreasureRoom.treasure_spawned = True
            return TreasureRoom(center)

        return Room(width=width, height=height, center=center)
