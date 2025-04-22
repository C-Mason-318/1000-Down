import json
import os

def save_game(player, filename="saves/save1.json"):
    data = {
        "name": player.name,
        "wallet": player.wallet,
        "health": player.health,
        "max_hp": player.max_hp,
        "color": [int(c * 255) for c in player.color],
        "position": [player.x, player.y, player.z],
        "inventory": [item["name"] if item else None for item in player.inventory],
    }

    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)
    print(f"✅ Game saved to {filename}")

def load_game(PlayerClass, joystick, filename="saves/save1.json"):
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Save file {filename} does not exist.")

    with open(filename, "r") as f:
        data = json.load(f)

    color = tuple(c for c in data["color"])
    player = PlayerClass(
        joystick=joystick,
        name=data["name"],
        color=color,
        start_pos=tuple(data["position"])
    )
    player.wallet = data["wallet"]
    player.health = data["health"]
    player.max_hp = data["max_hp"]

    # Restore inventory placeholder (you can expand this logic later)
    for i, name in enumerate(data["inventory"]):
        if name:
            player.inventory[i] = {"name": name, "equipped": False}  # placeholder format

    print(f"📥 Game loaded from {filename}")
    return player