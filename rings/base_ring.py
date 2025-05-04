class BaseRing:
    def __init__(self, name, level, color, buffs, icon_path):
        self.name = name
        self.level = level
        self.color = color  # RGB tuple like (r, g, b)
        self.buffs = buffs
        self.icon_path = icon_path
        self.equipped = False
        self.texture = None