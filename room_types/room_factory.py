# room_factory.py
import random
from room_types.base_room import Room
from room_types.treasure_room import TreasureRoom
from room_types.merchant_room import MerchantRoom
from room_types.shrine_room import ShrineRoom
from room_types.enemy_room import EnemyRoom

class RoomFactory:
    merchant_spawned = False
    shrine_spawned = False
    treasure_spawned = False

    @staticmethod
    def reset_flags():
        RoomFactory.merchant_spawned = False
        RoomFactory.shrine_spawned = False
        TreasureRoom.treasure_spawned = False
        
    # determine if a room is a merchant, shrine, or treasure room
    # Merchant and shrine rooms are spawned only once in the game
    
    @staticmethod
    def spawn_random(width, height, center, level = 1):
        
        width = random.randint(20, 40) if width is None else int(width)
        height = random.randint(20, 40) if height is None else int(height)  
        
        
        if not RoomFactory.merchant_spawned and random.random() < 0.9:
            RoomFactory.merchant_spawned = True
            return MerchantRoom(width, height, center)
        if not RoomFactory.shrine_spawned and random.random() < 0.9:
            RoomFactory.shrine_spawned = True
            return ShrineRoom(width, height, center)
        if not RoomFactory.treasure_spawned and random.random() < 0.9:
            RoomFactory.treasure_spawned = True
            print("Treasure room spawned")
            return TreasureRoom(width, height, center)
        if random.random() < 0.6:
            return EnemyRoom(width, height, center, level)
        else:
            return Room(width, height, center)

