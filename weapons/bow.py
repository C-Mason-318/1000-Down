from weapons.base_weapon import BaseWeapon

class Bow(BaseWeapon):
    def __init__(self):
        super().__init__(name="bow", damage=7, subtype="bow", icon_path=r"C:\Users\dream\OneDrive\Desktop\1000 Down\icons_for_items\bow_icon.png")