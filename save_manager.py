import json
import os
from weapons.weapon_factory import generate_weapon, apply_buff
from rings.ring_factory import generate_ring
from headwear.headwear_factory import generate_headwear
from chestwear.chest_wear_factory import generate_chestwear

def save_game(player, directory="saves"):
    safe_name = player.name.replace(" ", "").replace(":", "").strip()
    filename = f"{safe_name}.json"
    filepath = os.path.join(directory, filename)

    data = {
        "name": player.name,
        "wallet": player.wallet,
        "health": player.health,
        "max_hp": player.max_hp,
        "color": player.color,
        "position": [player.x, player.y, player.z],
        "inventory": []
    }

    for item in player.inventory:
        if item:
            data["inventory"].append({
                "type": item["type"],
                "subtype": item.get("subtype"),
                "rank": item["rank"],
                "buff": item["buff"],
                "color": item.get("color"),
                "equipped": item.get("equipped", False),
                "name": item.get("name")
            })
        else:
            data["inventory"].append(None)

    os.makedirs(directory, exist_ok=True)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=4)
    print(f"✅ Game saved to {filepath}")
    return filepath

def load_game(PlayerClass, joystick, filename="saves/save1.json"):
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Save file {filename} does not exist.")

    with open(filename, "r") as f:
        data = json.load(f)

    color = tuple(data["color"])
    player = PlayerClass(
        joystick=joystick,
        name=data["name"],
        color=color,
        start_pos=tuple(data["position"])
    )

    player.exp = data["exp"]
    player.wallet = data["wallet"]
    player.health = data["health"]
    player.max_hp = data["max_hp"]

    for i, item_data in enumerate(data["inventory"]):
        if item_data:
            item_type = item_data.get("type")
            subtype = item_data.get("subtype")
            rank = item_data.get("rank", 1)
            buff = item_data.get("buff")
            equipped = item_data.get("equipped", False)
            color_data = item_data.get("color")
            if color_data is None:
                item_color = (255, 255, 255)
            else:
                item_color = tuple(color_data)
            item_name = item_data.get("name")

            loaded_item = None

            if item_type == "ring":
                loaded_item = generate_ring(rank, buff=buff, color=item_color, equipped=equipped, name=item_name)
            elif item_type == "headwear":
                loaded_item = generate_headwear(level=rank, buff=buff, color=item_color, equipped=equipped, headwear_type=subtype)
                loaded_item["equipped"] = equipped
            elif item_type == "chestwear":
                loaded_item = generate_chestwear(level=rank, buff=buff, color=item_color, equipped=equipped, chestwear_type=subtype)
                loaded_item["equipped"] = equipped
            else:  # assume weapon
                loaded_item = generate_weapon(item_type, rank, buff=buff, equipped=equipped)

            if loaded_item:
                loaded_item["owner"] = player
                player.inventory[i] = loaded_item

                # ✅ RE-APPLY BUFF SAFELY
                if equipped and buff:
                    stat = buff.get("stat")
                    value = buff.get("value")
                    if stat and value is not None:
                        apply_buff(player, stat, value)
        else:
            player.inventory[i] = None

    print(f"📥 Game loaded from {filename}")
    return player