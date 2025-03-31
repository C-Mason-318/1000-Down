try:
    from player_obj import Player
    print("✅ Player imported successfully!")
except Exception as e:
    print("❌ Failed to import Player:", e)

try:
    from world import Game_Map
    print("✅ Map imported successfully!")
except Exception as e:
    print("❌ Failed to import Map:", e)
