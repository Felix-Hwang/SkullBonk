"""Scatters ground cover (grass tufts, flower patches, pebbles). Cover stays out of Layout so it never blocks big props,
has no collision, and is exported as separate Cover_* meshes."""
import math
import random

import numpy as np

import map_layout
from map_regions import SHRINES
from map_terrain import CASTLE, HALF, PLAZA_R, SIZE, TOWN, WATER, region_at

RECIPES = {
    "castle": (0.065, [("tuft_a", 14), ("flowers_mixed", 1.8), ("flowers_white", 0.8), ("flowers_yellow", 0.8),
                       ("flowers_red", 0.6), ("flowers_pink", 0.6)]),
    "forest": (0.065, [("tuft_dark", 12), ("tuft_a", 4), ("flowers_blue", 1.1), ("flowers_violet", 0.8),
                       ("flowers_white", 0.7), ("flowers_mixed", 0.5), ("pebbles", 0.8)]),
    "swamp": (0.04, [("tuft_swamp", 12), ("flowers_violet", 0.6), ("pebbles", 0.9)]),
    "highlands": (0.045, [("tuft_dry", 8), ("pebbles", 3), ("flowers_yellow", 0.5), ("flowers_orange", 0.8),
                          ("flowers_violet", 0.45), ("tuft_a", 1.2)]),
}
BOUNDS = ((-148, 148), (-148, 148))


def occupancy(items):
    occ = np.zeros((SIZE, SIZE), bool)
    for name, x, z, _, s in items:
        r = map_layout.spacing(name) * s
        if r < 0.7:
            continue
        r = r * 0.9
        i0, i1 = int(x + HALF - r - 1), int(x + HALF + r + 2)
        j0, j1 = int(z + HALF - r - 1), int(z + HALF + r + 2)
        i0, j0 = max(0, i0), max(0, j0)
        xs = np.arange(i0, min(SIZE, i1)) + 0.5 - HALF - x
        zs = np.arange(j0, min(SIZE, j1)) + 0.5 - HALF - z
        occ[j0:j0 + len(zs), i0:i0 + len(xs)] |= np.hypot(xs[None, :], zs[:, None]) < r
    return occ


def allowed(L, t, occ, x, z, region):
    i, j = int(x + HALF), int(z + HALF)
    if occ[j, i] or t.pd[j, i] < 3.2 or region == "plaza":
        return False
    if math.hypot(x, z) < PLAZA_R + 4 or any(math.hypot(x - s["x"], z - s["z"]) < 7 for s in SHRINES):
        return False
    if region == "castle" and (math.hypot(x - TOWN[0], z - TOWN[1]) < TOWN[2] - 7 or max(abs(x - CASTLE[0]), abs(z - CASTLE[1])) < CASTLE[2] + 1):
        return False
    level = WATER["swamp"] if region == "swamp" else WATER["stream"] if region == "forest" else None
    if level is not None and L.ground(x, z) < level + 0.35:
        return False
    return L.slope(x, z) < 1.0


def scatter(L, t, items, seed=5):
    rnd = random.Random(seed)
    occ = occupancy(items)
    out = []
    for region, (density, table) in RECIPES.items():
        names, weights = [n for n, _ in table], [w for _, w in table]
        area = (BOUNDS[0][1] - BOUNDS[0][0]) ** 2 / 4
        want = int(area * density)
        placed = 0
        for _ in range(want * 8):
            if placed >= want:
                break
            x, z = rnd.uniform(*BOUNDS[0]), rnd.uniform(*BOUNDS[1])
            if region_at(x, z) != region or not allowed(L, t, occ, x, z, region):
                continue
            out.append((rnd.choices(names, weights)[0], x, z, rnd.random() * math.tau, rnd.uniform(0.8, 1.3)))
            placed += 1
    return out
