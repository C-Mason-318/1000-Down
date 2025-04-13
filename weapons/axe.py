from weapons.base_weapon import BaseWeapon

class Axe(BaseWeapon):
    def __init__(self):
        super().__init__(name="Axe", damage=15, subtype="axe", icon_path=r"C:\Users\dream\OneDrive\Desktop\1000 Down\icons_for_items\Axe_icon.png")