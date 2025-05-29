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
        {"name": "+1 Attack", "stat": "attack", "value": 5},
        {"name": "+1 Speed", "stat": "speed", "value": 1},
        {"name": "+1 Max HP", "stat": "max_hp", "value": 10},
        {"name": "+1 Health Regen", "stat": "regen_rate", "value": 2},
        {"name": "+1 Range", "stat": "range", "value": 0.5},
        {"name": "+1 Armor", "stat": "armor", "value": 2},
        {"name": "+1 Crit Chance", "stat": "crit_chance", "value": 3},
        {"name": "+1 Crit Damage", "stat": "crit_damage", "value": 1},
        {"name": "+1 Attack Speed", "stat": "attack_speed", "value": 0.05},
        {"name": "+1 Vampirism", "stat": "vampirism", "value": 2},    
    ],
    
    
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
    elif stat == "range":
        player.range_bonus += value
    elif stat == "armor":
        player.armor += value
    elif stat == "crit_chance":
        player.crit_chance += value
    elif stat == "crit_damage":
        player.crit_damage += value
    elif stat == "attack_speed":
        player.attack_speed_bonus += value
    elif stat == "vampirism":
        player.vampirism += value
        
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
        "description": f"[{buff['name']}] (-${5 * rank})",
        "cost": 5 * rank,
        "equipped": equipped,
        "permanent": False,
        "icon": texture_id,
    }