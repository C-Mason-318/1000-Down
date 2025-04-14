import pygame

class BaseWeapon:
    def __init__(self, name, damage, subtype="generic", icon_path=None):
        print(f"📦 BaseWeapon init | name: {name}, icon_path: {icon_path}")
        self.name = name
        self.damage = damage
        self.subtype = subtype
        self.owner = None  # Will be set to a Player later
        self.icon = None
        self.icon_path = icon_path
        self.equipped = False
        
        if icon_path:
            try:
                self.icon = pygame.image.load(icon_path).convert_alpha()
                print(f"🖼️ Loaded icon for {self.name}: {icon_path}")
            except Exception as e:
                print(f"❌ Failed to load icon at {icon_path}: {e}")

    def assign_owner(self, player):
        self.owner = player

    def __str__(self):
        return f"{self.name} ({self.subtype}, {self.damage} dmg)"