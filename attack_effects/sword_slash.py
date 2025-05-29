# sword_slash.py
from .base_attack_effect import BaseAttackEffect
from OpenGL.GL import *
import math
import time
import random
from sound_manager import play_sound

class SwordSlashEffect(BaseAttackEffect):
    def __init__(self, x, z, direction, source, radius_bonus=0.0):
        super().__init__(x, z, direction, source, lifetime=0.15)
        self.range = 6
        self.width = 3
        self.range_buff = radius_bonus
        self.source = source  # Reference to the player or attacker
        
        play_sound("Sword swing")

    def update(self, dt, enemies):
        if self.is_expired():
            return False

        inner_radius = self.range * 0.6
        outer_radius = self.range + self.range_buff
        angle_span = math.radians(60)
        half_span = angle_span / 2

        for enemy in enemies:
            if enemy in self.hit_enemies:
                continue

            dx = enemy.x - self.x
            dz = enemy.z - self.z
            dist = math.sqrt(dx ** 2 + dz ** 2)
            if not (inner_radius <= dist <= outer_radius):
                continue

            angle_to_enemy = math.atan2(dz, dx)
            angle_diff = (angle_to_enemy - self.direction + math.pi) % (2 * math.pi) - math.pi

            if abs(angle_diff) <= half_span:
                base_damage = 10 + int(self.source.attack)
                is_crit = (random.randint(1, 100) < self.source.crit_chance)
                final_damage = base_damage * (self.source.crit_damage if is_crit else 1)
                if is_crit:
                    print(f"Critical hit! Damage: {final_damage}")
                enemy.take_damage(final_damage, knockback_dir=(dx, dz),
                                  knockback_strength=6, knockback_duration=0.25)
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

        glColor4f(1.0, 0.8, 0.2, 1.0)  # Yellow-orange

        num_segments = 24
        angle_span = math.radians(60)
        half_span = angle_span / 2
        start_angle = self.direction - half_span

        inner_radius = self.range * 0.6
        outer_radius = self.range + self.range_buff

        glBegin(GL_QUAD_STRIP)
        for i in range(num_segments + 1):
            angle = start_angle + i * (angle_span / num_segments)
            cos_a = math.cos(angle)
            sin_a = math.sin(angle)

            px_inner = self.x + cos_a * inner_radius
            pz_inner = self.z + sin_a * inner_radius
            px_outer = self.x + cos_a * outer_radius
            pz_outer = self.z + sin_a * outer_radius

            glVertex3f(px_inner, 0.2, pz_inner)
            glVertex3f(px_outer, 0.2, pz_outer)
        glEnd()

        glPopMatrix()
        glPopAttrib()