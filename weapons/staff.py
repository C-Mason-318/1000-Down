from weapons.base_weapon import BaseWeapon

class Staff(BaseWeapon):
    def __init__(self):
        super().__init__(name="staff", damage=15, subtype="staff", icon_path=r"C:\Users\dream\OneDrive\Desktop\1000 Down\icons_for_items\staff_icon.png")