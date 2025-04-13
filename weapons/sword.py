from weapons.base_weapon import BaseWeapon

class Sword(BaseWeapon):
    def __init__(self):
        super().__init__(name="Sword", damage=10, subtype="sword")