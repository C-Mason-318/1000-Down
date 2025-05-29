import math
import time
from OpenGL.GL import *
import random
from sound_manager import play_sound

class DaggersSlashEffect:
    def __init__(self, x, z, direction, source, radius_bonus = 0.0, lifetime=0.1, range=5.0, width=2.5):
        self.x = x
        self.z = z
        self.direction = direction  # in radians
        self.lifetime = lifetime
        self.start_time = time.time()
        self.range = range + radius_bonus
        self.width = width + (0.5 * radius_bonus)
        self.hit_enemies = set()
        self.source = source  # Reference to the player or attacker
        
        play_sound("Dagger Swing")

    def update(self, dt, enemies):
        now = time.time()
        if now - self.start_time > self.lifetime:
            return False

        cos_dir = math.cos(self.direction)
        sin_dir = math.sin(self.direction)

        for enemy in enemies:
            if enemy in self.hit_enemies:
                continue

            dx = enemy.x - self.x
            dz = enemy.z - self.z

            # Projection onto attack axis
            forward_dist = dx * cos_dir + dz * sin_dir
            side_dist = -dx * sin_dir + dz * cos_dir

            if 0 <= forward_dist <= self.range and abs(side_dist) <= self.width / 2:
                base_damage = 10 + int(self.source.attack)
                is_crit = (random.randint(1, 100) < self.source.crit_chance)
                final_damage = base_damage * (self.source.crit_damage if is_crit else 1)
                if is_crit:
                    print(f"Critical hit! Damage: {final_damage}")
                enemy.take_damage(final_damage,
                                  knockback_dir=(dx, dz),
                                  knockback_strength=6,
                                  knockback_duration=0.25)
                self.source.health += self.source.vampirism
                self.source.health = min(self.source.health, self.source.max_hp)
                self.hit_enemies.add(enemy)

        return True

    def draw(self):
        glPushAttrib(GL_ENABLE_BIT | GL_CURRENT_BIT)
        glPushMatrix()

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDisable(GL_TEXTURE_2D)

        glColor4f(0.5, 1.0, 0.5, 0.8)  # Greenish stab

        cos_dir = math.cos(self.direction)
        sin_dir = math.sin(self.direction)

        half_width = self.width / 2

        # Rectangle points
        fx = self.x + cos_dir * self.range
        fz = self.z + sin_dir * self.range
        bx = self.x
        bz = self.z

        dx = sin_dir * half_width
        dz = -cos_dir * half_width

        glBegin(GL_QUADS)
        glVertex3f(bx - dx, 0.2, bz - dz)
        glVertex3f(fx - dx, 0.2, fz - dz)
        glVertex3f(fx + dx, 0.2, fz + dz)
        glVertex3f(bx + dx, 0.2, bz + dz)
        glEnd()

        glPopMatrix()
        glPopAttrib()