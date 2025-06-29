import random
from utils import swap_color, load_texture_from_image
from headwear.head_wear import BaseHeadwear
from rings.ring_factory import BUFF_POOL  # reuse same buffs

HEADWEAR_TYPES = {
    "noa_bow": {
        "display_name": "Noa's Bow",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Noa's Bow\Noa's_Bow_Icon.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Noa's Bow\Noasbowstanding.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Noa's Bow\Noasbowrolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Noa's Bow\Noasbowwalking.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Noa's Bow\Noa's_Bow_sword_attack.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Noa's Bow\Noasbowaxing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Noa's Bow\Noasbowsaggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Noa's Bow\Noasbowshooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Noa's Bow\Noasbowstaffing (1).png"
            }
        },
    },
    "Plauge Mask": {
        "display_name": "Plague Mask",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Plauge Mask\Plaugemaskstanding .png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Plauge Mask\Plaugemaskstanding .png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Plauge Mask\Plaguemaskrolling .png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Plauge Mask\Plaugemaskwalking.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Plauge Mask\Plaugemaskswording (1).png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Plauge Mask\Plaugemaskaxing (1).png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Plauge Mask\Plaugemaskdaggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Plauge Mask\Plaugemaskshooting (1).png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\Plauge Mask\Plaugemaskstaffing.png"
            }
        }
    },
    "The Crown": {
        "display_name": "The Crown",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\the crown\Thecrownstanding.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\the crown\Thecrownstanding.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\the crown\Thecrownrolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\the crown\Thecrownwalking.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\the crown\Thecrownswording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\the crown\Thecrownaxing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\the crown\Thecrowndaggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\the crown\Thecrownshooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\the crown\Thecrownstaffing.png"
            }
        }
    },
    "The Hood": {
        "display_name": "The Hood",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Hood\Thehoodstanding.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Hood\Thehoodstanding.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Hood\Thehoodrolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Hood\Thehoodwalking.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Hood\Thehoodswording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Hood\Thehoodaxing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Hood\Thehooddaggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Hood\Thehoodshooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Hood\Thehoodstaffing.png"
            }
        }
    },
    "The Flower": {
        "display_name": "The Flower",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Flower\Theflowerstandingactual.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Flower\Theflowerstandingactual.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Flower\Theflowerrollingactual.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Flower\Theflowerwalking.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Flower\Theflowerswording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Flower\Thefloweraxing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Flower\Theflowerdaggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Flower\Theflowershooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Flower\Theflowerstaffingactual.png"
            }
        }
    },
    "The Pirate Hat": {
        "display_name": "The Pirate Hat",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Pirate Hat\Piratehat_standing.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Pirate Hat\Piratehat_standing.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Pirate Hat\Piratehat_rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Pirate Hat\Piratehat_walking (1).png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Pirate Hat\Piratehat_swording_actual.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Pirate Hat\Piratehat_axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Pirate Hat\Piratehat_daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Pirate Hat\Piratehat_shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Pirate Hat\Piratehat_staffing_actual.png"
            }
        }
    },
    "The Wiazrd Hat": {
        "display_name": "The Wizard Hat",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Wizard\the wizard standing actual final.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Wizard\the wizard standing actual final.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Wizard\the wizard rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Wizard\the wizard running actual.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Wizard\the wizard swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Wizard\the wizard axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Wizard\the wizard daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Wizard\the wizard shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Wizard\the wizard staffing.png"
            }
        }
    },
    "The Knight Helmet": {
        "display_name": "The Knight Helmet",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Knight Helmet\The knight helmet.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Knight Helmet\The knight helmet.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Knight Helmet\The knight helmet rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Knight Helmet\The knight helmet running.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Knight Helmet\The knight helmet swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Knight Helmet\The knight helmet axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Knight Helmet\The knight helmet daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Knight Helmet\The knight helmet shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Knight Helmet\The knight helmet staffing.png"
            }
        }
    },
    "The Bear Head": {
        "display_name": "The Bear Head",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Bear Head\The Bead Head.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Bear Head\The Bead Head.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Bear Head\The Bear Head rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Bear Head\The Bear Head running.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Bear Head\The Bear Head swording actual.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Bear Head\The Bear Head axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Bear Head\The Bear Head daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Bear Head\The Bear Head shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Bear Head\The Bear Head staffing.png"
            }
        }
    },
    "The Shades": {
        "display_name": "The Shades",
        "icon_path": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Shades\The Shades.png",
        "textures": {
            "idle": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Shades\The Shades.png",
            "roll": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Shades\The Shades rolling.png",
            "walk": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Shades\The Shades running.png",
            "attack": {  # ✅ attack is now a dictionary by weapon
                "sword": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Shades\The Shades swording.png",
                "axe": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Shades\The Shades axing.png",
                "daggers": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Shades\The Shades daggering.png",
                "bow": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Shades\The Shades shooting.png",
                "staff": r"C:\Users\dream\OneDrive\Desktop\1000 Down\head_wear_sprites\The Shades\The Shades staffing.png"
            }
        }
    }
}

def generate_headwear(level=1, buff=None, color=None, equipped=False, headwear_type=None):
    if headwear_type is None:
        headwear_type = random.choice(list(HEADWEAR_TYPES.keys()))

    type_data = HEADWEAR_TYPES[headwear_type]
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
        "type": "headwear",
        "subtype": headwear_type,
        "rank": level,
        "buff": buff,
        "description": f"[{buff['name']}] (-${10 * level})",
        "cost": 10 * level,
        "equipped": False,
        "permanent": False,
        "icon": icon_texture,
        "textures": loaded_textures  # ✅ return all preloaded textures
    }