class BaseWeapon:
    def __init__(self, name, damage, speed, range_, owner=None):
        self.name = name
        self.damage = damage
        self.speed = speed
        self.range = range_
        self.owner = owner  # Can be a player or merchant

    def set_owner(self, owner):
        self.owner = owner
        if hasattr(owner, 'inventory'):
            owner.inventory.append(self)

    def attack(self):
        raise NotImplementedError("Attack behavior must be defined in the subclass.")

    def get_info(self):
        return {
            "name": self.name,
            "damage": self.damage,
            "speed": self.speed,
            "range": self.range,
            "owner": type(self.owner).__name__ if self.owner else None
        }
