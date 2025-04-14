# slash_effect.py
from OpenGL.GL import *
import math
import time


class SlashEffect:
    def __init__(self, x, z, direction, source, lifetime=0.1, range=6, width=3):
        self.x = x
        self.z = z
        self.direction = direction  # in radians
        self.lifetime = lifetime
        self.start_time = time.time()
        self.range = range
        self.width = width
        self.hit_enemies = set()
        self.source = source  # Reference to the player or source of the effect

    def update(self, dt, enemies):
        now = time.time()
        if now - self.start_time > self.lifetime:
            return False  # Remove this effect
        
        inner_radius = self.range * 0.6
        outer_radius = self.range
        angle_span = math.radians(60)  # Total angle of the arc
        half_span = angle_span / 2


        for enemy in enemies:
            if enemy in self.hit_enemies:
                continue

            dx = enemy.x - self.x
            dz = enemy.z - self.z
            dist = math.sqrt(dx ** 2 + dz ** 2)

            if not (inner_radius <= dist <= outer_radius):
                continue  # Too close or too far

            angle_to_enemy = math.atan2(dz, dx)
            angle_diff = (angle_to_enemy - self.direction + math.pi) % (2 * math.pi) - math.pi

            if abs(angle_diff) <= half_span:
                # ✅ Within arc AND within distance
                enemy.take_damage(1 + int(self.source.attack), knockback_dir=(dx, dz), knockback_strength=5, knockback_duration=0.2)
                self.hit_enemies.add(enemy)  # Mark this enemy as hit
                

        return True  # Still active

    def draw(self):
        glPushAttrib(GL_ENABLE_BIT | GL_CURRENT_BIT)
        glPushMatrix()

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDisable(GL_TEXTURE_2D)

        glColor4f(1.0, 0.8, 0.2, 1.0)  # Bright yellow-orange color

        num_segments = 24
        angle_span = math.radians(60)  # 60° fan
        half_span = angle_span / 2
        start_angle = self.direction - half_span

        inner_radius = self.range * 0.6  # Adjust how far from player the arc starts
        outer_radius = self.range

        glBegin(GL_QUAD_STRIP)
        for i in range(num_segments + 1):
            angle = start_angle + i * (angle_span / num_segments)
            cos_a = math.cos(angle)
            sin_a = math.sin(angle)

            # Inner point
            px_inner = self.x + cos_a * inner_radius
            pz_inner = self.z + sin_a * inner_radius
            glVertex3f(px_inner, 0.2, pz_inner)

            # Outer point
            px_outer = self.x + cos_a * outer_radius
            pz_outer = self.z + sin_a * outer_radius
            glVertex3f(px_outer, 0.2, pz_outer)

        glEnd()

        glPopMatrix()
        glPopAttrib()



