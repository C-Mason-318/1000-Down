import json
import os
from weapons.weapon_factory import generate_weapon  # Adjust path as needed
from rings.ring_factory import generate_ring  # Adjust path as needed

def save_game(player, directory="saves"):
    # Sanitize name for filename
    safe_name = player.name.replace(" ", "").replace(":", "").strip()
    filename = f"{safe_name}.json"
    filepath = os.path.join(directory, filename)

    data = {
        "name": player.name,
        "wallet": player.wallet,
        "health": player.health,
        "max_hp": player.max_hp,
        "color": player.color,  # assumed to be [R, G, B] integers
        "position": [player.x, player.y, player.z],
        "inventory": [
            {
                "type": item["type"],
                "rank": item["rank"],
                "buff": item["buff"],
                "equipped": item.get("equipped", False)
            } if item else None for item in player.inventory
        ]
    }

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

    player.wallet = data["wallet"]
    player.health = data["health"]
    player.max_hp = data["max_hp"]

    for i, item_data in enumerate(data["inventory"]):
        if item_data:
            item_type = item_data.get("type", "")
            rank = item_data.get("rank", 1)
            buff = item_data.get("buff")
            equipped = item_data.get("equipped", False)

            # Weapon or ring handling
            if item_type == "ring":
                color = tuple(item_data.get("color", (255, 255, 255)))
                name = item_data.get("name", f"Rank {rank} Ring")
                ring = generate_ring(rank, buff=buff, color=color, equipped=equipped, name=name)
                ring["owner"] = player
                player.inventory[i] = ring
            else:
                weapon = generate_weapon(item_type, rank, buff=buff, equipped=equipped)
                weapon["owner"] = player
                player.inventory[i] = weapon

    print(f"📥 Game loaded from {filename}")
    return player