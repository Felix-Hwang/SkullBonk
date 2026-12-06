"""Second layout pass: swaps props for colorful variants and adds fences, barrels, cabins, stumps and water dressing.
Uses its own random stream and runs after map_regions.place_all, so the main layout never shifts."""
import math
import random

import map_layout
from map_shapes import polyline_distance
from map_terrain import CASTLE, PLAZA_R, STREAM, WATER, region_at

HOUSES = ("house_a", "house_b", "house_blue", "house_yellow", "house_red", "house_teal", "house_tall")
CLUTTER = ("barrel", "barrel", "crate_stack", "crate_stack", "haystack", "log_pile", "cart")


def pick(rnd, table):
    return rnd.choices([n for n, _ in table], [w for _, w in table])[0]


def variant_for(rnd, name, region):
    if name == "house_a":
        return pick(rnd, [("house_a", 3), ("house_blue", 2), ("house_yellow", 2), ("house_red", 2), ("house_teal", 1.5)])
    if name == "house_b":
        return pick(rnd, [("house_b", 2), ("house_tall", 1)])
    if name == "tree_round" and region in ("castle", "plaza"):
        return pick(rnd, [("tree_round", 3), ("tree_round_b", 4), ("tree_round_c", 2)])
    if name == "tree_round" and region == "forest":
        return pick(rnd, [("tree_round", 3), ("tree_round_b", 3), ("tree_round_d", 4)])
    if name == "tree_pine":
        return pick(rnd, [("tree_pine", 3), ("tree_pine_tall", 2), ("tree_pine_snow", 0.6)])
    if name == "bush" and region == "highlands":
        return "bush_dry"
    if name == "bush" and region in ("castle", "forest", "plaza"):
        return pick(rnd, [("bush", 3), ("bush_flower", 1.4)])
    if name == "rock_big":
        if region == "highlands":
            return pick(rnd, [("rock_big", 1), ("boulder_warm", 1.4)])
        return pick(rnd, [("rock_big", 1), ("boulder", 1.4)])
    return name


def swap_variants(L, rnd):
    L.items = [(variant_for(rnd, n, region_at(x, z)), x, z, rot, s) for n, x, z, rot, s in L.items]
    L.cells = {}
    for item in L.items:
        L.cells.setdefault((int(item[1] // map_layout.CELL), int(item[2] // map_layout.CELL)), []).append(item)


def try_put(L, name, x, z, rot, s=1.0, probe=0.6, slope=1.0):
    if abs(x) > map_layout.LIMIT or abs(z) > map_layout.LIMIT or not L.open_ground(x, z, slope):
        return False
    if not L.free(x, z, probe):
        return False
    return L.put(name, x, z, rot=rot, s=s, force=True)


def house_yards(L, rnd):
    for name, x, z, rot, s in [it for it in L.items if it[0] in HOUSES]:
        fx, fz, sx, sz = math.sin(rot), math.cos(rot), math.cos(rot), -math.sin(rot)
        for k in (-1, 1):
            try_put(L, "fence", x + fx * 4.3 * s + sx * k * 2.0, z + fz * 4.3 * s + sz * k * 2.0, rot, probe=0.5)
        if rnd.random() < 0.6:
            side = rnd.choice((-1, 1))
            cx, cz = x + sx * side * 3.6 * s - fx * 0.6, z + sz * side * 3.6 * s - fz * 0.6
            try_put(L, rnd.choice(CLUTTER), cx, cz, rnd.random() * math.tau, s=rnd.uniform(0.9, 1.1))


def stall_clutter(L, rnd):
    for name, x, z, rot, s in [it for it in L.items if it[0] == "market_stall"]:
        fx, fz, sx, sz = math.sin(rot), math.cos(rot), math.cos(rot), -math.sin(rot)
        for k in (-1, 1):
            if rnd.random() < 0.6:
                try_put(L, rnd.choice(("barrel", "crate_stack", "barrel")), x + sx * k * 2.6 + fx * 0.6, z + sz * k * 2.6 + fz * 0.6,
                        rnd.random() * math.tau, probe=0.4)


def signposts(L):
    for k in range(4):
        a = k * math.pi / 2
        x, z = math.sin(a) * (PLAZA_R + 5), math.cos(a) * (PLAZA_R + 5)
        try_put(L, "signpost", x, z, map_layout.facing(x, z, 0, 0) + 0.4, probe=0.5, slope=2.0)


def castle_yard(L, rnd):
    cx, cz, half, _ = CASTLE
    for _ in range(36):
        a, r = rnd.random() * math.tau, rnd.uniform(11, half - 5)
        try_put(L, rnd.choice(("barrel", "crate_stack", "barrel", "haystack")), cx + math.cos(a) * r, cz + math.sin(a) * r,
                rnd.random() * math.tau, probe=0.6, slope=2.0)


def scatter_one(L, rnd, name, region, count, bounds, probe=1.0, slope=1.0, scale=(0.9, 1.15), accept=None):
    placed = 0
    (x0, x1), (z0, z1) = bounds
    for _ in range(count * 25):
        if placed >= count:
            break
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        if region_at(x, z) != region or (accept and not accept(x, z)):
            continue
        placed += try_put(L, name, x, z, rnd.random() * math.tau, rnd.uniform(*scale), probe, slope)
    return placed


def forest_extras(L, rnd):
    box = ((18, 150), (-150, -18))
    stream_d = lambda x, z: float(polyline_distance(x, z, STREAM))
    scatter_one(L, rnd, "cabin", "forest", 3, box, probe=3.4, slope=0.7, accept=lambda x, z: 10 < stream_d(x, z) < 26)
    for name, n in (("stump", 36), ("log_pile", 10), ("bush_flower", 40), ("boulder", 14)):
        scatter_one(L, rnd, name, "forest", n, box, probe=0.8)
    for name, x, z, rot, s in [it for it in L.items if it[0] == "cabin"]:
        for k, off in enumerate((-1, 1)):
            try_put(L, "fence", x + math.cos(rot) * off * 2.2 + math.sin(rot) * 4.2, z - math.sin(rot) * off * 2.2 + math.cos(rot) * 4.2, rot, probe=0.5)
        try_put(L, "log_pile", x + math.cos(rot) * 4.2, z - math.sin(rot) * 4.2, rot + 1.5, probe=0.6)
        try_put(L, "barrel", x - math.cos(rot) * 3.6 + math.sin(rot) * 1.2, z + math.sin(rot) * 3.6 + math.cos(rot) * 1.2, 0.0, probe=0.5)


def float_on_water(L, rnd, name, count, level, region, lo, hi):
    placed = 0
    for _ in range(count * 40):
        if placed >= count:
            break
        x, z = rnd.uniform(-150, 150), rnd.uniform(-150, 150)
        if region_at(x, z) != region or not (level - hi < L.ground(x, z) < level - lo) or abs(x) > 148 or abs(z) > 148:
            continue
        if L.free(x, z, 0.7):
            placed += L.put(name, x, z, rot=rnd.random() * math.tau, s=rnd.uniform(0.8, 1.3), force=True)
    return placed


def water_dressing(L, rnd):
    float_on_water(L, rnd, "lily_pads", 70, WATER["swamp"], "swamp", 0.15, 1.2)
    float_on_water(L, rnd, "lily_pads", 28, WATER["stream"], "forest", 0.2, 0.9)
    float_on_water(L, rnd, "stepping_stones", 7, WATER["stream"], "forest", 0.1, 0.6)


def swamp_extras(L, rnd):
    box = ((-150, -18), (18, 150))
    for name, n in (("stump", 30), ("boulder", 8), ("log_pile", 4), ("glow_mushroom", 34), ("crystal", 10), ("mushrooms", 40)):
        scatter_one(L, rnd, name, "swamp", n, box, probe=0.8, slope=1.4)


def highland_extras(L, rnd):
    box = ((18, 150), (18, 150))
    for name, n in (("signpost", 5), ("cart", 4), ("boulder_warm", 18), ("stump", 8), ("bush_dry", 44), ("tree_dead", 18),
                    ("mesa_rock", 16), ("rock_slab", 14), ("thorn_bush", 46), ("crystal", 8)):
        scatter_one(L, rnd, name, "highlands", n, box, probe=1.0, slope=1.2)


def dress(L):
    rnd = random.Random(99)
    swap_variants(L, rnd)
    house_yards(L, rnd)
    stall_clutter(L, rnd)
    signposts(L)
    castle_yard(L, rnd)
    forest_extras(L, rnd)
    swamp_extras(L, rnd)
    highland_extras(L, rnd)
    water_dressing(L, rnd)
    return L.items
