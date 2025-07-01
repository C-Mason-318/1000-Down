import random
from utils import swap_color, load_texture_from_image
from chestwear.chest_wear import BaseChestwear
from rings.ring_factory import BUFF_POOL  # reuse same buffs

CHESTWEAR_TYPES = {
    "The Cape": {
        "display_name": "The Cape",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Cape\The Cape.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Cape\The Cape.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Cape\Thecaperolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Cape\Thecapewalking.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Cape\Thecapeswording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Cape\Thecapeaxing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Cape\Thecapedaggeringactual.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Cape\Thecapeshootingactual.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Cape\Thecapestaffing.png"
            }
        },
    },
    "The Knight Armor": {
        "display_name": "The Knight Armor",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\Knight Armor\Knightarmorstanding.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\Knight Armor\Knightarmorstanding.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\Knight Armor\Knightarmorrolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\Knight Armor\Knightarmorwalking.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\Knight Armor\Knightarmorswording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\Knight Armor\Knightarmoraxingactual.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\Knight Armor\Knightarmordagger.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\Knight Armor\Knightarmorshootingactual.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\Knight Armor\Knightarmorstaffing.png"
            }
        },
    },
    "The Tux": {
        "display_name": "The Tux",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Tux\Tux_standing_actual_FINAL.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Tux\Tux_standing_actual_FINAL.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Tux\Tux_rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Tux\Tux_running (1).png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Tux\Tux_swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Tux\Tux_standing_axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Tux\Tux_daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Tux\Tux_standing_shooting_actual.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Tux\Tux_staffing.png"
            }
        },
    },
    "The Ninja": {
        "display_name": "The Ninja",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Ninja\ninja_standing.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Ninja\ninja_standing.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Ninja\ninja_rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Ninja\ninja_running.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Ninja\ninja_swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Ninja\ninja_axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Ninja\ninja_daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Ninja\ninja_shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Ninja\ninja_staffing.png"
            }
        },
    },
    "The Overalls": {
        "display_name": "The Overalls",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Overalls\The overalls.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Overalls\The overalls.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Overalls\The overalls rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Overalls\The overalls running.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Overalls\The overalls swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Overalls\The overalls axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Overalls\The overalls daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Overalls\The overalls shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Overalls\The overalls staffing.png"
            }
        },
    },
    "The Wizard Robes": {
        "display_name": "The Wizard Robes",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wizard\the wizard.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wizard\the wizard.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wizard\the wizard rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wizard\the wizard running.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wizard\the wizard swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wizard\the wizard axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wizard\the wizard daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wizard\the wizard shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wizard\the wizard staffing.png"
            }
        },
    },
    "The Bear": {
        "display_name": "The Bear",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bear\The Bear.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bear\The Bear.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bear\The Bear rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bear\The Bear running actual.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bear\The Bear swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bear\The Bear axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bear\The Bear daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bear\The Bear shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bear\The Bear staffing.png"
            }
        },
    },
    "The Wings": {
        "display_name": "The Wings",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wings\The Wings.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wings\The Wings.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wings\The Wings rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wings\The Wings running.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wings\The Wings swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wings\The Wings axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wings\The Wings daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wings\The Wings shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Wings\The Wings staffing.png"
            }
        },
    },
    "The Bling": {
        "display_name": "The Bling",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bling\The Bling.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bling\The Bling.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bling\The Bling rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bling\The Bling running actual.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bling\The Bling swording actual.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bling\The Bling axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bling\The Bling daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bling\The Bling shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Bling\The Bling staffing.png"
            }
        },
    },
    "The Backpack": {
        "display_name": "The Backpack",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Backpack\The Backpack.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Backpack\The Backpack.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Backpack\The Backpack rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Backpack\The Backpack running.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Backpack\The Backpack swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Backpack\The Backpack axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Backpack\The Backpack daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Backpack\The Backpack shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\chest_wear_sprites\The Backpack\The Backpack staffing.png"
            }
        },
    }
}

def generate_chestwear(level=1, buff=None, color=None, equipped=False, chestwear_type=None):
    if chestwear_type is None:
        chestwear_type = random.choice(list(CHESTWEAR_TYPES.keys()))

    type_data = CHESTWEAR_TYPES[chestwear_type]
    name = type_data["display_name"]
    icon_path = type_data["icon_path"]

    textures_paths = type_data["textures"]  # 🏗️ get the texture paths dictionary

    buff = random.choice(BUFF_POOL[level])
    color = (
        random.randint(50, 255),
        random.randint(50, 255),
        random.randint(50, 255)
    )

    # Color swap icon
    swapped_icon_path = swap_color(icon_path, original_color=(210, 117, 218), new_color=color)
    icon_texture = load_texture_from_image(swapped_icon_path)

    # --- 🖼️ Load all textures for animations ---
    loaded_textures = {}
    for key, path in textures_paths.items():
        if key == "attack":
            # attack is a sub-dictionary per weapon
            loaded_textures["attack"] = {}
            for weapon_type, attack_path in path.items():
                swapped_attack_path = swap_color(attack_path, original_color=(210, 117, 218), new_color=color)
                loaded_textures["attack"][weapon_type] = load_texture_from_image(swapped_attack_path)
        else:
            swapped_path = swap_color(path, original_color=(210, 117, 218), new_color=color)
            loaded_textures[key] = load_texture_from_image(swapped_path)

    return {
        "name": name,
        "type": "chestwear",
        "subtype": chestwear_type,
        "rank": level,
        "buff": buff,
        "description": f"[{buff['name']}] (-${15 * level})",
        "cost": 15 * level,
        "equipped": False,
        "permanent": False, 
        "icon": icon_texture,
        "textures": loaded_textures  # ✅ return all preloaded textures
    }