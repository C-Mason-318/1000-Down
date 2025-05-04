# level_tracker.py

current_level = 1

def get_current_level():
    return current_level

def advance_level():
    global current_level
    current_level += 1
    print(f"🚪 Advancing to level {current_level}")

def reset_level():
    global _current_level
    _current_level = 1
