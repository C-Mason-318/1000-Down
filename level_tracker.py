# level_tracker.py

current_level = 1

def get_current_level():
    return current_level

def advance_level():
    global current_level
    current_level += 1
    print(f"🚪 Advancing to level {current_level}")

def reset_level():
    global current_level
    current_level = 1

def is_boss_level(level: int) -> bool:
    # For now: level 5 only. Later you can do: return (level % 5 == 0)
    return level == 5

def set_level(level: int) -> int:
    global current_level
    current_level = max(1, int(level))
    return current_level