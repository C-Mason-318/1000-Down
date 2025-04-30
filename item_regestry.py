# item_registry.py

from weapons.staff import Staff
from weapons.sword import Sword
from weapons.axe import Axe
from weapons.dagger import Daggers
from weapons.bow import Bow

# Map string names to item classes or creation functions
ITEM_REGISTRY = {
    "staff": Staff,
    "sword": Sword,
    "axe": Axe,
    "daggers": Daggers,
    "bow": Bow,
}