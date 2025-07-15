# enemy_factory.py
import random

class EnemyFactory:
    @staticmethod
    def get_enemy_for_level(level, pos=(0, 1, 0)):
        from enemies.enemies_teir1.slime import Slime
        from enemies.enemies_teir1.bat import Bat
        from enemies.enemies_teir1.goblin import Goblin
                
        tier_map = {
            range(1, 11): [Slime, Bat, Goblin],
            # range(11, 21): [EnemyA, EnemyB, EnemyC],
            # Add more tiers as needed
        }
        
        for level_range, enemy_classes in tier_map.items():
            if level in level_range:
                
                
                enemy_cls = random.choice(enemy_classes)
                return enemy_cls(pos)

        # Default fallback if level doesn't match any range
        print("⚠️ No enemy tier defined for level", level)
        return Slime(pos)  # Fallback to Slime
    
    @staticmethod
    def spawn_random_enemy_for_trap(level, x, z):
        """
        Spawns a random enemy appropriate for the level at (x, z).
        """
        pos = (x, 1, z)  # Use y=1 as default height
        return EnemyFactory.get_enemy_for_level(level, pos)