# === Import enemy classes ===
from enemies.enemies_teir1.slime import Slime
from enemies.enemies_teir1.bat import Bat
from enemies.enemies_teir1.goblin import Goblin
import random

# Add additional imports for other tiers as they are created
# from enemies.level_11_20.enemy_a import EnemyA
# from enemies.level_11_20.enemy_b import EnemyB
# from enemies.level_11_20.enemy_c import EnemyC

class EnemyFactory:
    tier_map = {
        range(1, 11): [Slime, Bat, Goblin],
        # range(11, 21): [EnemyA, EnemyB, EnemyC],
        # Add more tiers as needed
    }

    @staticmethod
    def get_enemy_for_level(level, pos=(0, 1, 0)):
        for level_range, enemy_classes in EnemyFactory.tier_map.items():
            if level in level_range:
                enemy_cls = random.choice(enemy_classes)
                return enemy_cls(pos)

        # Default fallback if level doesn't match any range
        print("⚠️ No enemy tier defined for level", level)
        return Slime(pos)  # Fallback to Slime