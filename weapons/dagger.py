from weapons.base_weapon import BaseWeapon

class Daggers(BaseWeapon):
    def __init__(self):
        super().__init__(name="daggers", damage=7, subtype="daggers", icon_path=r"C:\Users\dream\OneDrive\Desktop\1000 Down\icons_for_items\daggers_icon.png")