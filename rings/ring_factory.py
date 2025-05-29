import random
import os
from utils import swap_color, load_texture_from_image
from .base_ring import BaseRing

BUFF_POOL = {
    1: [  # Rank 1 buffs
        {"name": "+1 Attack", "stat": "attack", "value": 5},
        {"name": "+1 Speed", "stat": "speed", "value": 1},
        {"name": "+10 Max HP", "stat": "max_hp", "value": 10},
        {"name": "+1 Health Regen", "stat": "regen_rate", "value": 2},
        {"name": "+1 Range", "stat": "range", "value": 0.5},
        {"name": "+1 Armor", "stat": "armor", "value": 2},
        {"name": "+1 Crit Chance", "stat": "crit_chance", "value": 3},
        {"name": "+1 Crit Damage", "stat": "crit_damage", "value": 1},
        {"name": "+1 Attack Speed", "stat": "attack_speed", "value": 0.05},
        {"name": "+1 Vampirism", "stat": "vampirism", "value": 2},
    ]
}

def random_color():
    return (
        random.randint(50, 255),  # Avoid very dark colors
        random.randint(50, 255),
        random.randint(50, 255)
    )

def generate_ring(level=1, buff=None, color=None, equipped=False, name=None):
    # Use provided buff or pick a random one
    if buff is None:
        buff = random.choice(BUFF_POOL[level])

    # Use provided color or generate random
    if color is None:
        color = (
            random.randint(50, 255),
            random.randint(50, 255),
            random.randint(50, 255)
        )

    # Use provided name or build one from buff
    if name is None:
        name = f"Ring of {buff['name'].split('+')[-1]}"  # e.g., "Ring of Speed"

    icon_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\rings\ring_icon.png"
    swapped_icon_path = swap_color(icon_path, original_color=(210, 117, 218), new_color=color)
    icon_texture = load_texture_from_image(swapped_icon_path)

    return {
        "name": name,
        "rank": level,
        "buff": buff,
        "description": f"[{buff['name']}] (-${20 * level})",
        "cost": 20 * level,
        "equipped": equipped,
        "permanent": False,
        "icon": icon_texture,
        "color": color,
        "type": "ring"
    }