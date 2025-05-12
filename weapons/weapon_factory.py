import random
from weapons.sword import Sword
from weapons.axe import Axe
from weapons.bow import Bow
from weapons.staff import Staff
from weapons.dagger import Daggers
from weapons.base_weapon import BaseWeapon
from utils import draw_texture_quad
from utils import load_texture_from_image

buff_pool = {
    1: [  # Rank 1 buffs
        {"name": "+1 Attack", "stat": "attack", "value": 1},
        {"name": "+1 Speed", "stat": "speed", "value": 2},
        {"name": "+5 Max HP", "stat": "max_hp", "value": 5},
        {"name": "+1 Health Regen", "stat": "regen_rate", "value": 1},
    ],
    # buffs to add // armor // critical chance // AOE // 
    
    2: [  # Rank 2 buffs (stronger versions or new ones)
        {"name": "+2 Attack", "stat": "attack", "value": 2},
        {"name": "+2 Speed", "stat": "speed", "value": 10},
        {"name": "+2 Health Regen", "stat": "regen", "value": 2},
        {"name": "+2 Range", "stat": "range", "value": 2},
        {"name": "+10 Max HP", "stat": "max_hp", "value": 10},
    ],
    # Add more ranks as needed...
}

def apply_buff(player, stat, value):
    if stat == "attack":
        player.attack += value
    elif stat == "speed":
        player.speed += value
    elif stat == "max_hp":
        player.max_hp += value
    elif stat == "regen_rate":
        player.regen_rate += value
    # Add more buffs as needed...
def remove_buff(player, stat, value):
    apply_buff(player, stat, -value)

def generate_weapon(weapon_type, rank, icon_path=None, buff=None, equipped=False):
    if not buff:
        buff = random.choice(buff_pool[rank])
    
    icon_path = f"icons_for_items/{weapon_type.lower()}_icon.png"
    texture_id = load_texture_from_image(icon_path)

    return {
        "name": f"Rank {rank} {weapon_type.capitalize()}",
        "type": weapon_type,
        "rank": rank,
        "buff": buff,
        "description": f"[{buff['name']}]",
        "cost": 10 * rank,
        "equipped": equipped,
        "icon": texture_id,
    }