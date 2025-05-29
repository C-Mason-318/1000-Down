import math
import time
from OpenGL.GL import *
import random
from sound_manager import play_sound

class BowShotEffect:
    def __init__(self, x, z, angle, source, radius_bonus = 0.0, speed=10.0, lifetime=1.0):
        self.x = x
        self.z = z
        self.y = 1.0  # Fixed vertical height for the arrow
        self.angle = angle  # direction in radians
        self.speed = speed + radius_bonus  # speed of the arrow, can be modified by radius bonus
        self.lifetime = lifetime
        self.start_time = time.time()
        self.active = True
        self.source = source
        self.hit_enemies = set()
        
        play_sound("Bow & Arrow 1")

    def update(self, dt, enemies, walls=None):
        if not self.active:
            return False

        now = time.time()
        if now - self.start_time > self.lifetime:
            return False

        # Move forward
        dx = math.cos(self.angle) * self.speed * dt
        dz = math.sin(self.angle) * self.speed * dt
        self.x += dx
        self.z += dz

        # Optional: wall collision
        if walls:
            for wall in walls:
                if wall.collides_with_point(self.x, self.z):
                    self.active = False
                    return False

        # Check collision with enemies
        for enemy in enemies:
            if enemy in self.hit_enemies:
                continue

            dist = math.sqrt((enemy.x - self.x)**2 + (enemy.z - self.z)**2)
            if dist < 1.0:  # Hitbox radius
                # 🧠 Crit logic
                base_damage = 10 + int(self.source.attack)
                is_crit = (random.randint(1, 100) < self.source.crit_chance)
                final_damage = base_damage * (self.source.crit_damage if is_crit else 1)

                if is_crit:
                    print(f"Critical hit! Damage: {final_damage}")
                enemy.take_damage(final_damage,
                                  knockback_dir=(dx, dz),
                                  knockback_strength=8,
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

        glColor4f(1.0, 1.0, 0.3, 0.9)  # yellowish arrow glow

        length = 1.5
        width = 0.1

        dir_x = math.cos(self.angle)
        dir_z = math.sin(self.angle)

        perp_x = -dir_z
        perp_z = dir_x

        glBegin(GL_QUADS)
        glVertex3f(self.x - perp_x * width, self.y, self.z - perp_z * width)
        glVertex3f(self.x + perp_x * width, self.y, self.z + perp_z * width)
        glVertex3f(self.x + perp_x * width + dir_x * length, self.y, self.z + perp_z * width + dir_z * length)
        glVertex3f(self.x - perp_x * width + dir_x * length, self.y, self.z - perp_z * width + dir_z * length)
        glEnd()

        glPopMatrix()
        glPopAttrib()