# spatial_hash.py
import math
from collections import defaultdict

class SpatialHash:
    def __init__(self, cell=6.0):
        self.cell = cell
        self.buckets = defaultdict(list)
        self.slot = {}  # ent -> (gx, gz)

    def _key(self, x, z):
        c = self.cell
        return (int(x // c), int(z // c))

    def add(self, ent):
        k = self._key(ent.x, ent.z)
        self.buckets[k].append(ent)
        self.slot[ent] = k

    def move(self, ent):
        k_old = self.slot.get(ent)
        k_new = self._key(ent.x, ent.z)
        if k_old != k_new:
            if k_old:
                lst = self.buckets[k_old]
                lst.remove(ent)
            self.buckets[k_new].append(ent)
            self.slot[ent] = k_new

    def remove(self, ent):
        k = self.slot.pop(ent, None)
        if k:
            lst = self.buckets[k]
            lst.remove(ent)

    def query_circle(self, x, z, r):
        c = self.cell
        minx = int((x - r) // c)
        maxx = int((x + r) // c)
        minz = int((z - r) // c)
        maxz = int((z + r) // c)
        for gx in range(minx, maxx + 1):
            for gz in range(minz, maxz + 1):
                for ent in self.buckets.get((gx, gz), []):
                    yield ent
