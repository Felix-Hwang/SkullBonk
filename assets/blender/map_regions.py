"""Hand-placed landmarks and scattered dressing for the plaza and the four regions."""
import math

from map_layout import along, facing
from map_terrain import CASTLE, GRAVE_HILL, RAMPS, STREAM, TIERS, TOWN, WATER

SHRINES = [
    {"x": -90, "z": -92, "kind": "bless"},
    {"x": -52, "z": -44, "kind": "spring"},
    {"x": 115, "z": -125, "kind": "spring"},
    {"x": 76, "z": -52, "kind": "bless"},
    {"x": -84, "z": 106, "kind": "challenge"},
    {"x": 104, "z": 103, "kind": "challenge"},
]
DIAGONALS = [math.atan2(sx, sz) for sx in (-1, 1) for sz in (-1, 1)]


def angle_gap(a, b):
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))


def reserve_paths(L):
    for s in SHRINES:
        L.reserve(s["x"], s["z"], 5)
    for x0, z0, dx, dz, length, width, _, _ in RAMPS:
        for k in range(int(length) + 4):
            L.reserve(x0 + dx * (k - 2), z0 + dz * (k - 2), width / 2 + 1)


def plaza(L):
    rnd = L.rnd
    for k in range(12):
        a = k / 12 * math.tau
        if min(angle_gap(a, d) for d in DIAGONALS) < 0.3:
            continue
        L.put("pillar_broken", math.sin(a) * 12.5, math.cos(a) * 12.5, rot=-a + rnd.uniform(-.3, .3), s=rnd.uniform(0.85, 1.1))
    for d in DIAGONALS:
        for off in (-0.22, 0.22):
            x, z = math.sin(d + off) * 17, math.cos(d + off) * 17
            L.put("banner", x, z, rot=facing(x, z, 0, 0), force=True)
    for _ in range(6):
        a = rnd.random() * math.tau
        L.put("bone_pile", math.sin(a) * rnd.uniform(4, 10), math.cos(a) * rnd.uniform(4, 10))


def castle_walls(L):
    cx, cz, half, _ = CASTLE
    inset = half - 2
    sides = (  # (fixed axis, sign, rot outward, gate offset or None)
        ("z", 1, 0.0, -12), ("x", 1, math.pi / 2, 12), ("z", -1, math.pi, None), ("x", -1, -math.pi / 2, None))
    for axis, sign, rot, gate in sides:
        for k in range(8):
            off = -21 + k * 6
            if gate is not None and abs(off - gate) < 4:
                continue
            x, z = (cx + off, cz + sign * inset) if axis == "z" else (cx + sign * inset, cz + off)
            L.put("castle_wall", x, z, rot=rot, force=True)
        if gate is not None:
            x, z = (cx + gate, cz + sign * inset) if axis == "z" else (cx + sign * inset, cz + gate)
            L.put("castle_gate", x, z, rot=rot, force=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            L.put("castle_tower", cx + sx * inset, cz + sz * inset, rot=0, force=True)


def castle(L):
    rnd = L.rnd
    cx, cz, half, _ = CASTLE
    castle_walls(L)
    L.put("castle_keep", cx - 6, cz - 6, rot=math.pi / 4, force=True)
    for x, z in ((-84, -104), (-104, -84), (-80, -96), (-96, -80), (-112, -90), (-90, -112)):
        L.put("banner", x, z, rot=facing(x, z, -90, -92))
    L.put("well", -96, -118)
    for x, z in ((-82, -116), (-116, -82)):
        L.put("market_stall", x, z, rot=facing(x, z, cx, cz))
    for x, z in ((-118, -110), (-110, -118), (-118, -96)):
        L.put("house_b", x, z, rot=facing(x, z, cx, cz))
    L.reserve(cx, cz, half * 1.3)


def town(L):
    rnd = L.rnd
    sx, sz = -52, -44
    for k in range(7):
        a = k / 7 * math.tau + 0.3
        x, z = sx + math.sin(a) * 8.5, sz + math.cos(a) * 8.5
        L.put("market_stall", x, z, rot=facing(x, z, sx, sz))

    def house_pair(x, z, dx, dz):
        n = math.hypot(dx, dz)
        px, pz = -dz / n, dx / n
        for side in (1, -1):
            hx, hz = x + px * side * rnd.uniform(6.5, 8), z + pz * side * rnd.uniform(6.5, 8)
            if L.open_ground(hx, hz, 1.0):
                L.put(rnd.choice(["house_a", "house_a", "house_b"]), hx, hz, rot=facing(hx, hz, x, z))
            if rnd.random() < 0.3:
                L.put("banner", x + px * side * 3.8, z + pz * side * 3.8, rot=facing(x, z, 0, 0))

    L.along_roads([0, 1], 8, house_pair)
    tx, tz, tr = TOWN
    L.scatter("castle", [("house_a", 3), ("house_b", 2), ("well", 0.3), ("tree_round", 1.2)], 26,
              ((tx - tr, tx + tr), (tz - tr, tz + tr)), max_slope=1.0, scale=(0.95, 1.1))
    L.scatter("castle", [("tree_round", 5), ("bush", 2), ("rock_small", 1), ("tree_pine", 2), ("house_a", 0.4),
                         ("banner", 0.2), ("mushrooms", 0.5)], 270, ((-150, -18), (-150, -18)), max_slope=1.6)


def forest(L):
    rnd = L.rnd
    for (cx, cz), n, r in (((115, -125), 8, 7.5), ((58, -136), 6, 5.0)):
        for k in range(n):
            a = k / n * math.tau
            x, z = cx + math.sin(a) * r, cz + math.cos(a) * r
            L.put("menhir", x, z, rot=facing(x, z, cx, cz), force=True)
    for (ax, az), (bx, bz) in zip(STREAM, STREAM[1:]):
        n = int(math.hypot(bx - ax, bz - az) / 2)
        for k in range(n):
            t = k / n
            x, z = ax + (bx - ax) * t + rnd.uniform(-6, 6), az + (bz - az) * t + rnd.uniform(-6, 6)
            g = L.ground(x, z)
            if WATER["stream"] - 0.3 < g < WATER["stream"] + 0.6 and not L.near_path(x, z, 2):
                L.put("reeds", x, z, s=rnd.uniform(0.8, 1.2))
    table = [("tree_round", 30), ("tree_pine", 34), ("bush", 12), ("giant_mushroom", 6), ("glow_mushroom", 5),
             ("mushrooms", 6), ("crystal_blue", 3), ("rock_small", 3), ("rock_big", 1)]
    L.scatter("forest", table, 640, ((18, 150), (-150, -18)), max_slope=1.8)


def swamp(L):
    rnd = L.rnd
    hx, hz, hr, _ = GRAVE_HILL
    L.put("chapel_ruin", hx - 4, hz - 3, rot=math.atan2(1, -1), force=True)
    for row in range(-3, 4):
        for col in range(-3, 4):
            x, z = hx + col * 3.3 + rnd.uniform(-.4, .4) + 3, hz + row * 3.2 + rnd.uniform(-.4, .4) + 4
            if rnd.random() < 0.8 and math.hypot(x - hx, z - hz) < hr * 0.6:
                L.put(rnd.choice(["grave_cross", "grave_stone", "grave_stone"]), x, z, rot=math.atan2(1, -1) + rnd.uniform(-.3, .3))
    L.along_roads([3], 11, lambda x, z, dx, dz: L.put("lantern", x - dz / math.hypot(dx, dz) * 3.5,
                                                       z + dx / math.hypot(dx, dz) * 3.5, rot=facing(x, z, 0, 0)))
    for _ in range(2600):
        x, z = rnd.uniform(-150, -15), rnd.uniform(15, 150)
        g = L.ground(x, z)
        if WATER["swamp"] - 0.35 < g < WATER["swamp"] + 0.5 and not L.near_path(x, z, 2):
            L.put("reeds", x, z, s=rnd.uniform(0.8, 1.3))
    table = [("tree_dead", 26), ("bush", 6), ("mushrooms", 14), ("rock_small", 10), ("bone_pile", 10),
             ("grave_stone", 4), ("grave_cross", 3), ("lantern", 2), ("tree_pine", 4)]
    L.scatter("swamp", table, 340, ((-150, -18), (18, 150)), max_slope=1.6)


def camp(L):
    cx, cz, r, _ = TIERS[2]
    west = math.pi
    for k in range(18):
        a = k / 18 * math.tau
        if angle_gap(a, west) < 0.42:
            continue
        x, z = cx + math.cos(a) * (r - 1.5), cz + math.sin(a) * (r - 1.5)
        L.put("palisade", x, z, rot=along(-math.sin(a), math.cos(a)), force=True)
    L.put("campfire", cx + 3, cz + 3, rot=0, force=True)
    for k in range(7):
        a = k / 7 * math.tau + 0.5
        x, z = cx + math.cos(a) * 10, cz + math.sin(a) * 10
        L.put("goblin_tent", x, z, rot=facing(x, z, cx, cz))
    for x, z in ((cx - 13, cz - 4), (cx - 13, cz + 4)):
        L.put("goblin_totem", x, z, rot=facing(x, z, 0, 0))
    for x, z in ((cx + 4, cz + 13), (cx + 12, cz - 7)):
        L.put("watchtower", x, z, rot=facing(x, z, cx, cz))


def highlands(L):
    camp(L)
    for x, z in ((60, 104), (104, 56), (140, 132)):
        L.put("rock_arch", x, z, rot=L.rnd.random() * math.pi)
    for x, z in ((62, 78), (130, 70), (78, 132)):
        L.put("watchtower", x, z, rot=facing(x, z, 0, 0))
    table = [("rock_big", 24), ("rock_small", 24), ("rock_spire", 10), ("tree_dead", 10), ("bush", 6),
             ("crystal", 4), ("bone_pile", 10), ("goblin_totem", 2)]
    L.scatter("highlands", table, 480, ((18, 150), (18, 150)), max_slope=1.4)


def place_all(L):
    reserve_paths(L)
    plaza(L)
    castle(L)
    town(L)
    forest(L)
    swamp(L)
    highlands(L)
