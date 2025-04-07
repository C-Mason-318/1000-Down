from enemies.base_enemy import BaseEnemy

class Slime(BaseEnemy):
    def __init__(self, pos=(0, 1, 0)):
        super().__init__(
            pos=pos,
            texture_path=r"C:\Users\dream\OneDrive\Desktop\1000 Down\Slime.png",
            health=3,
            speed=6,
            frame_count=3,
            frame_duration=0.2,
            size=1.5
        )
