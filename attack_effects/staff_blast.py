import math
import time
from OpenGL.GL import *
import random
from sound_manager import play_sound
class StaffBlastEffect:
    def __init__(self, x, z, angle, source, radius_bonus = 0.0, speed=6.0, lifetime=2.5, radius=1.2):
        self.x = x
        self.z = z
        self.y = 1.0  # fixed height for now
        self.angle = angle  # direction in radians
        self.speed = speed
        self.lifetime = lifetime
        self.radius = radius + (0.4 * radius_bonus)
        self.start_time = time.time()
        self.source = source
        self.active = True
        self.hit_enemies = set()
        
        play_sound("Magic Staff Shooting")

    def update(self, dt, enemies, walls=None):
        if not self.active:
            return False

        now = time.time()
        if now - self.start_time > self.lifetime:
            return False

        dx = math.cos(self.angle) * self.speed * dt
        dz = math.sin(self.angle) * self.speed * dt
        self.x += dx
        self.z += dz

        if walls:
            for wall in walls:
                if wall.collides_with_point(self.x, self.z):
                    self.active = False
                    return False

        for enemy in enemies:
            if enemy in self.hit_enemies:
                continue
            dist = math.sqrt((enemy.x - self.x) ** 2 + (enemy.z - self.z) ** 2)
            if dist <= self.radius:
                base_damage = 10 + int(self.source.attack)
                is_crit = (random.randint(1, 100) < self.source.crit_chance)
                final_damage = base_damage * (self.source.crit_damage if is_crit else 1)
                if is_crit:
                    print(f"Critical hit! Damage: {final_damage}")
                enemy.take_damage(final_damage,
                                  knockback_dir=(dx, dz),
                                  knockback_strength=10,
                                  knockback_duration=0.25)
                self.source.health += self.source.vampirism
                self.source.health = min(self.source.health, self.source.max_hp)
                self.hit_enemies.add(enemy)
                self.active = False
                return False

        return True

    def draw(self):
        if not self.active:
            return

        glPushAttrib(GL_ENABLE_BIT | GL_CURRENT_BIT)
        glPushMatrix()

        glDisable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glColor4f(0.6, 0.2, 1.0, 0.8)  # purplish disk glow

        segments = 24
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(self.x, self.y, self.z)  # center
        for i in range(segments + 1):
            angle = 2 * math.pi * i / segments
            dx = math.cos(angle) * self.radius
            dz = math.sin(angle) * self.radius
            glVertex3f(self.x + dx, self.y, self.z + dz)
        glEnd()

        glPopMatrix()
        glPopAttrib()