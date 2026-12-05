"""Decides where every prop goes. Returns (prop, x, z, rotY, scale) in game coordinates.

rotY follows three.js: the prop's front (Blender -Y, glTF +Z) points along (sin rotY, cos rotY).
"""
import math
import random

from map_terrain import AREAS, HALF, ground

# Blocking radius (m) at scale 1, exported for collision. Props missing here are walk-through.
BLOCK = {"tree_round": 0.6, "tree_pine": 0.5, "tree_dead": 0.4, "rock_big": 1.3, "rock_small": 0.6,
         "pillar_broken": 0.8, "goblin_tent": 1.5, "goblin_totem": 0.5, "campfire": 0.9,
         "grave_cross": 0.35, "grave_stone": 0.4, "crystal": 0.7}
SPACING = dict(BLOCK, bush=0.8, mushrooms=0.5, bone_pile=0.6)
PATH_DIRS = [math.atan2(-22, 24), math.atan2(24, 26), math.atan2(4, -30)]


def angle_gap(a, b):
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))


def facing(x, z, tx, tz):
    return math.atan2(tx - x, tz - z)


class Layout:
    def __init__(self, h, pathmask, seed=7):
        self.h, self.pathmask = h, pathmask
        self.rnd = random.Random(seed)
        self.items = []

    def free(self, x, z, r):
        return all(math.hypot(x - p[1], z - p[2]) > r + SPACING[p[0]] * p[4] for p in self.items)

    def put(self, prop, x, z, rot=None, s=1.0):
        if not self.free(x, z, SPACING[prop] * s):
            return False
        rot = self.rnd.random() * math.tau if rot is None else rot
        self.items.append((prop, x, z, rot, s))
        return True

    def slope(self, x, z):
        g = ground(self.h, x, z)
        return sum(abs(ground(self.h, x + dx, z + dz) - g) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    def near_path(self, x, z, r=3):
        i, j = int(x + HALF), int(z + HALF)
        return self.pathmask[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1].any()

    def ring_point(self, cx, cz, r0, r1):
        a = self.rnd.random() * math.tau
        r = self.rnd.uniform(r0, r1)
        return a, cx + math.sin(a) * r, cz + math.cos(a) * r


def plaza(L):
    rnd = L.rnd
    for k in range(10):
        a = k / 10 * math.tau
        if min(angle_gap(a, p) for p in PATH_DIRS) < 0.35:
            continue
        L.put("pillar_broken", math.sin(a) * 12.5, math.cos(a) * 12.5, rot=-a + rnd.uniform(-.3, .3), s=rnd.uniform(0.85, 1.1))
    graves = 0
    for _ in range(80):
        if graves >= 12:
            break
        a, x, z = L.ring_point(0, 0, 6, 10)
        if min(angle_gap(a, p) for p in PATH_DIRS) < 0.4:
            continue
        graves += L.put(rnd.choice(["grave_cross", "grave_stone"]), x, z, rot=facing(x, z, 0, 0) + rnd.uniform(-.25, .25))
    for _ in range(5):
        _, x, z = L.ring_point(0, 0, 4, 11)
        L.put("bone_pile", x, z)
    for a in (1.2, 4.3):
        L.put("crystal", math.sin(a) * 14.5, math.cos(a) * 14.5, s=1.2)


def camp(L):
    rnd = L.rnd
    cx, cz, _ = AREAS["camp"]
    to_plaza = math.atan2(-cx, -cz)
    L.put("campfire", cx, cz, rot=0)
    for k in range(6):
        a = k / 6 * math.tau + 0.4
        if angle_gap(a, to_plaza) < 0.5:
            continue
        x, z = cx + math.sin(a) * 8.5, cz + math.cos(a) * 8.5
        L.put("goblin_tent", x, z, rot=facing(x, z, cx, cz), s=rnd.uniform(0.95, 1.15))
    for off in (-0.35, 0.35):
        x, z = cx + math.sin(to_plaza + off) * 12, cz + math.cos(to_plaza + off) * 12
        L.put("goblin_totem", x, z, rot=facing(x, z, 0, 0))
    for _ in range(10):
        _, x, z = L.ring_point(cx, cz, 3, 12)
        L.put(rnd.choice(["bone_pile", "rock_small", "bone_pile"]), x, z)


def graveyard(L):
    rnd = L.rnd
    cx, cz, _ = AREAS["graveyard"]
    for row in range(4):
        for col in range(5):
            if rnd.random() < 0.85:
                x = cx - 6.4 + col * 3.2 + rnd.uniform(-.4, .4)
                z = cz - 5 + row * 3.3 + rnd.uniform(-.4, .4)
                L.put(rnd.choice(["grave_cross", "grave_stone", "grave_stone"]), x, z, rot=rnd.uniform(-.3, .3))
    for k in range(7):
        a = k / 7 * math.tau + 0.2
        L.put("tree_dead", cx + math.sin(a) * 11, cz + math.cos(a) * 11, s=rnd.uniform(1.0, 1.4))
    for _ in range(10):
        _, x, z = L.ring_point(cx, cz, 2, 11)
        L.put(rnd.choice(["mushrooms", "bone_pile", "mushrooms"]), x, z)
    L.put("pillar_broken", cx - 8, cz - 8, s=1.2)
    L.put("crystal", cx + 8, cz - 7, s=1.4)


def biome(x, z):
    if z < -35:
        return (("tree_pine", .62), ("rock_small", .12), ("rock_big", .08), ("bush", .1), ("mushrooms", .08))
    if x > 38:
        return (("rock_big", .3), ("rock_small", .22), ("crystal", .12), ("tree_dead", .12), ("tree_pine", .12), ("bush", .12))
    return (("tree_round", .46), ("bush", .2), ("rock_small", .1), ("rock_big", .06), ("tree_pine", .08),
            ("mushrooms", .06), ("tree_dead", .04))


def wilderness(L, total=560, tries=9000):
    rnd = L.rnd
    keep_out = [(cx, cz, r + 4) for cx, cz, r in AREAS.values()]
    for _ in range(tries):
        if len(L.items) >= total:
            break
        x, z = rnd.uniform(-70, 70), rnd.uniform(-70, 70)
        if any(math.hypot(x - cx, z - cz) < r for cx, cz, r in keep_out):
            continue
        if L.near_path(x, z) or L.slope(x, z) > 2.4:
            continue
        t, acc = rnd.random(), 0
        for name, p in biome(x, z):
            acc += p
            if t <= acc:
                break
        L.put(name, x, z, s=rnd.uniform(0.8, 1.25))


def build(h, pathmask):
    L = Layout(h, pathmask)
    plaza(L)
    camp(L)
    graveyard(L)
    wilderness(L)
    return L.items
