from weapons.base_weapon import BaseWeapon

class Sword(BaseWeapon):
    def __init__(self):
        super().__init__(name="Sword", damage=10, subtype="sword", icon_path=r"C:\Users\dream\OneDrive\Desktop\1000 Down\icons_for_items\sword_icon.png")