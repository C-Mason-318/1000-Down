class BaseWeapon:
    def __init__(self, name, damage, subtype="generic"):
        self.name = name
        self.damage = damage
        self.subtype = subtype
        self.owner = None  # Will be set to a Player later

    def assign_owner(self, player):
        self.owner = player

    def __str__(self):
        return f"{self.name} ({self.subtype}, {self.damage} dmg)"