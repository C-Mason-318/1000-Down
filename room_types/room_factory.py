# room_factory.py
import random
from room_types.base_room import Room
from room_types.treasure_room import TreasureRoom
from room_types.merchant_room import MerchantRoom
from room_types.shrine_room import ShrineRoom
from room_types.enemy_room import EnemyRoom
from room_types.miniboss_room import MiniBossRoom
from room_types.skill_tree_room import SkillTreeRoom
from room_types.homeroom import HomeRoom
from room_types.health_room import HealthRoom
from room_types.trap_room import TrapRoom
from room_types.boss_room import BossRoom


#helper for the boss level check
def _is_boss_level(level: int) -> bool:
    return level > 0 and (level % 5) == 0

class RoomFactory:
    merchant_spawned = False
    shrine_spawned = False
    treasure_spawned = False
    miniboss_spawned = False
    skill_tree_spawned = False
    home_room_spawned = False
    health_room_spawned = False

    @staticmethod
    def reset_flags():
        RoomFactory.merchant_spawned = False
        RoomFactory.shrine_spawned = False
        RoomFactory.treasure_spawned = False
        RoomFactory.miniboss_spawned = False
        RoomFactory.skill_tree_spawned = False
        RoomFactory.home_room_spawned = False
        RoomFactory.health_room_spawned = False
    
    @staticmethod
    def spawn_random(width, height, floor_textures, wall_textures, grid_position, level = 1):
        
        if _is_boss_level(level):
        # Make it clearly larger than normal/miniboss rooms
            bw = 60 if width  is None else int(width)
            bh = 60 if height is None else int(height)
            cx, cz = grid_position
            return BossRoom(bw, bh, floor_textures, wall_textures, (cx, cz), level=level)
        
        width = random.randint(20, 40) if width is None else int(width)
        height = random.randint(20, 40) if height is None else int(height)  
        
        if not RoomFactory.home_room_spawned and random.random() < 1.0:
            RoomFactory.home_room_spawned = True
            cx = grid_position[0]
            cz = grid_position[1]
            return HomeRoom(width, height, floor_textures, wall_textures, (cx, cz))
        
        if random.random() < 0.1:
            
            cx = grid_position[0]
            cz = grid_position[1]
            return TrapRoom(width, height, floor_textures, wall_textures, (cx, cz))

        if random.random() < 0.1 and not RoomFactory.treasure_spawned:
            RoomFactory.treasure_spawned = True
            cx = grid_position[0]
            cz = grid_position[1]
            return TreasureRoom(width, height, floor_textures, wall_textures, (cx, cz))
        
        if random.random() < 0.9 and not RoomFactory.miniboss_spawned:
            RoomFactory.miniboss_spawned = True
            cx = grid_position[0]
            cz = grid_position[1]
            return MiniBossRoom(width, height, floor_textures, wall_textures, (cx, cz), level = level)
        
        if random.random() < 1.0 and not RoomFactory.health_room_spawned:
            RoomFactory.health_room_spawned = True
            cx = grid_position[0]
            cz = grid_position[1]
            return HealthRoom(width, height, floor_textures, wall_textures, (cx, cz))
            
        if random.random() < 0.9:
            cx = grid_position[0]
            cz = grid_position[1]
            return EnemyRoom(width, height, floor_textures, wall_textures, (cx, cz))
        
        else:
            cx = grid_position[0]
            cz = grid_position[1]
            return Room(width, height, floor_textures, wall_textures, (cx, cz))
            
            

