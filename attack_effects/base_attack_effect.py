# base_attack_effect.py
import time
import math
from OpenGL.GL import *

# Base class for attack effects
class BaseAttackEffect:
    def __init__(self, x, z, direction, source, radius_bonus = 0.0, lifetime=0.2):
        self.x = x
        self.z = z
        self.direction = direction  # Radians
        self.source = source  # Player or caster
        self.start_time = time.time()
        self.lifetime = lifetime
        self.hit_enemies = set()

    def update(self, dt, enemies):
        raise NotImplementedError("Override update in subclass")

    def draw(self):
        raise NotImplementedError("Override draw in subclass")

    def is_expired(self):
        return time.time() - self.start_time > self.lifetime