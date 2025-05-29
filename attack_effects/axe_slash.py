import time
import math
from OpenGL.GL import *
import random
from sound_manager import play_sound

class AxeSlashEffect:
    def __init__(self, x, z, direction, source, radius=3.0, radius_bonus = 0.0, lifetime=0.2):
        self.x = x
        self.z = z
        self.radius = radius + radius_bonus
        self.source = source
        self.lifetime = lifetime
        self.start_time = time.time()
        self.hit_enemies = set()
        
        play_sound("Axe Swing")

    def update(self, dt, enemies):
        now = time.time()
        if now - self.start_time > self.lifetime:
            return False

        for enemy in enemies:
            if enemy in self.hit_enemies:
                continue

            dx = enemy.x - self.x
            dz = enemy.z - self.z
            dist = math.sqrt(dx**2 + dz**2)

            if dist <= self.radius:
                # 🧠 Crit logic
                base_damage = 10 + int(self.source.attack)
                is_crit = (random.randint(1, 100) < self.source.crit_chance)
                final_damage = base_damage * (self.source.crit_damage if is_crit else 1)

                if is_crit:
                    print(f"Critical hit! Damage: {final_damage}")

                enemy.take_damage(
                    final_damage,
                    knockback_dir=(dx, dz),
                    knockback_strength=12,
                    knockback_duration=0.25
                )
                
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

        elapsed = time.time() - self.start_time
        pulse = 0.1 * math.sin(elapsed * 20)  # Optional pulsing effect
        radius = self.radius + pulse

        glColor4f(1.0, 0.3, 0.3, 0.6)  # Red area

        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(self.x, 0.2, self.z)  # Center
        segments = 32
        for i in range(segments + 1):
            angle = (2 * math.pi / segments) * i
            dx = math.cos(angle) * radius
            dz = math.sin(angle) * radius
            glVertex3f(self.x + dx, 0.2, self.z + dz)
        glEnd()

        glPopMatrix()
        glPopAttrib()