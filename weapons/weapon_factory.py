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
        {"name": "+1 Speed", "stat": "speed", "value": 1},
        {"name": "+1 Health Regen", "stat": "regen", "value": 1},
        {"name": "+1 Range", "stat": "range", "value": 1},
        {"name": "+5 Max HP", "stat": "max_hp", "value": 5},
    ],
    2: [  # Rank 2 buffs (stronger versions or new ones)
        {"name": "+2 Attack", "stat": "attack", "value": 2},
        {"name": "+2 Speed", "stat": "speed", "value": 2},
        {"name": "+2 Health Regen", "stat": "regen", "value": 2},
        {"name": "+2 Range", "stat": "range", "value": 2},
        {"name": "+10 Max HP", "stat": "max_hp", "value": 10},
    ],
    # Add more ranks as needed...
}


def generate_weapon(weapon_type, rank, icon_path = None):
    buff = random.choice(buff_pool[rank])
    icon_path = f"icons_for_items/{weapon_type.lower()}_icon.png"
    texture_id = load_texture_from_image(icon_path)
    

    return {
        "name": f"Rank {rank} {weapon_type.capitalize()}",
        "type": weapon_type,
        "rank": rank,
        "buff": buff,
        "description": f"[Rank {rank} {weapon_type.capitalize()}: {buff['name']}]",
        "cost": 1 * rank,  # Or however you scale cost
        "icon": texture_id,
    }