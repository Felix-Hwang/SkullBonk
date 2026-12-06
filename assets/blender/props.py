import math

import lib

GLOW = (0xf2b84b, 0xff7a3a, 0x9a5bd0, 0xc99af0, 0x5fe0ff)
TRUNK, TRUNK_DARK = 0x7a4a3a, 0x5a3a2a
STONE, STONE_DARK = 0x9a96a8, 0x7d7990
BONE = 0xf1e7cf
DIRT = 0x6b4a3a
MOSS = 0x6a9a4a

PROPS = {}


def prop(fn):
    PROPS[fn.__name__] = fn
    return fn


@prop
def tree_round(b):
    b.cyl(0.24, 0.18, 1.7, (0, 0, 0.85), TRUNK, None, segs=7, soft=True)
    b.seg((0.05, 0, 1.2), (0.45, 0.05, 1.65), 0.09, 0.06, TRUNK, None, segs=5, soft=True)
    b.ball(1.2, (0, 0, 2.35), 0x48a046, None, scale=(1, 1, 0.82), segs=10, rings=7)
    b.ball(0.8, (0.15, -0.15, 3.15), 0x5cb44c, None, scale=(1, 1, 0.85), segs=8, rings=6)
    b.ball(0.62, (0.95, 0.35, 2.55), 0x56ac48, None, segs=8, rings=5)
    b.ball(0.55, (-0.85, -0.3, 2.65), 0x52a646, None, segs=8, rings=5)


@prop
def tree_pine(b):
    b.cyl(0.2, 0.16, 1.1, (0, 0, 0.55), TRUNK_DARK, None, segs=7, soft=True)
    tiers = ((1.15, 1.25, 0x358a52), (0.9, 2.05, 0x40985c), (0.65, 2.8, 0x358a52), (0.38, 3.45, 0x40985c))
    for i, (r, z, c) in enumerate(tiers):
        b.cyl(r, 0.06, 1.05, (0, 0, z), c, None, segs=9, rot=(0, 0, i * 0.4))


@prop
def tree_dead(b):
    b.cyl(0.26, 0.12, 2.4, (0, 0, 1.2), 0x6b5a6e, None, segs=7, soft=True)
    b.seg((0, 0, 1.5), (0.8, 0.1, 2.3), 0.1, 0.05, 0x6b5a6e, None, segs=5, soft=True)
    b.seg((0, 0, 1.9), (-0.6, -0.3, 2.7), 0.09, 0.04, 0x6b5a6e, None, segs=5, soft=True)
    b.seg((0.4, 0.05, 1.9), (0.5, 0.5, 2.5), 0.06, 0.03, 0x5a4a5e, None, segs=5, soft=True)
    b.cyl(0.42, 0.3, 0.16, (0, 0, 0.07), 0x5a4a5e, None, segs=7)


@prop
def bush(b):
    b.ball(0.6, (0, 0, 0.42), 0x4ea440, None, scale=(1, 1, 0.8), segs=8, rings=6)
    b.ball(0.45, (0.55, 0.2, 0.33), 0x62b44a, None, scale=(1, 1, 0.8), segs=7, rings=5)
    b.ball(0.4, (-0.45, -0.25, 0.3), 0x46963e, None, scale=(1, 1, 0.8), segs=7, rings=5)
    for x, y, z in ((0.2, -0.5, 0.62), (-0.2, 0.3, 0.86), (0.6, -0.15, 0.62)):
        b.ball(0.07, (x, y, z), 0xf06a84, None, segs=5, rings=3)


@prop
def rock_big(b):
    b.rock(1.1, (0, 0, 0.55), 0x8c8fa3, scale=(1.3, 1.0, 0.9), seed=11)
    b.rock(0.6, (0.9, 0.5, 0.3), 0x7a7d92, scale=(1, 1, 0.8), seed=12)
    b.rock(0.65, (0.1, 0.05, 1.25), MOSS, scale=(1.2, 0.9, 0.35), seed=13, jitter=0.1)


@prop
def rock_small(b):
    b.rock(0.45, (0, 0, 0.25), 0x9ea1b4, scale=(1.2, 1, 0.8), seed=21)
    b.rock(0.3, (0.5, 0.25, 0.15), 0x8c8fa3, seed=22)
    b.rock(0.22, (-0.35, 0.35, 0.12), 0x7a7d92, seed=23)


@prop
def grave_cross(b):
    b.box((0.18, 0.18, 1.3), (0, 0, 0.65), STONE, None, bevel=0.03)
    b.box((0.8, 0.18, 0.18), (0, 0, 0.95), STONE, None, bevel=0.03)
    b.box((0.9, 1.5, 0.12), (0, 0.55, 0.06), DIRT, None, bevel=0.04)
    b.box((0.5, 0.3, 0.2), (0, 0, 0.1), STONE_DARK, None, bevel=0.03)


@prop
def grave_stone(b):
    b.box((0.8, 0.22, 0.8), (0, 0, 0.4), STONE, None, bevel=0.04, rot=(0.08, 0, 0.05))
    b.cyl(0.4, 0.4, 0.22, (0, 0.03, 0.82), STONE, None, rot=(math.pi / 2, 0, 0.05), segs=8)
    b.box((0.4, 0.04, 0.05), (0, -0.13, 0.6), STONE_DARK, None)
    b.box((0.05, 0.04, 0.3), (0, -0.13, 0.6), STONE_DARK, None)
    b.box((0.9, 1.5, 0.12), (0, 0.6, 0.06), DIRT, None, bevel=0.04)
    b.box((0.15, 0.15, 0.25), (0.3, 0.9, 0.2), MOSS, None)


@prop
def pillar_broken(b):
    b.box((1.3, 1.3, 0.3), (0, 0, 0.15), STONE_DARK, None, bevel=0.05)
    b.box((0.9, 0.9, 1.6), (0, 0, 1.1), STONE, None, bevel=0.06)
    b.box((0.9, 0.9, 0.5), (0.05, 0, 2.1), STONE, None, bevel=0.06, rot=(0.15, 0.12, 0.3))
    b.box((0.7, 0.6, 0.5), (1.1, 0.6, 0.25), STONE, None, bevel=0.06, rot=(0.3, 0.5, 0.8))
    b.rock(0.25, (-0.8, 0.5, 0.1), STONE_DARK, seed=31)
    b.box((0.95, 0.95, 0.12), (0, 0, 0.5), MOSS, None)


@prop
def bone_pile(b):
    b.ball(0.2, (0, 0, 0.2), BONE, None, scale=(1, 0.95, 0.9), rot=(0.2, 0, 0.4), segs=7, rings=5)
    for s in (1, -1):
        b.box((0.1, 0.04, 0.09), (s * 0.08 + 0.06, -0.17, 0.24), 0x241a2c, None, rot=(0.2, 0, 0.4))
    bones = (((0.5, 0.2, 0.06), (-0.3, 0.6, 0.08)), ((-0.6, -0.1, 0.05), (0.2, 0.45, 0.15)), ((0.4, -0.5, 0.05), (0.7, 0.1, 0.07)))
    for a, c in bones:
        b.seg(a, c, 0.045, 0.045, BONE, None, segs=5, soft=True)
        b.ball(0.065, a, BONE, None, segs=5, rings=3)
        b.ball(0.065, c, BONE, None, segs=5, rings=3)


@prop
def goblin_tent(b):
    b.cyl(1.7, 0.05, 2.4, (0, 0, 1.2), 0xa8744a, None, segs=4, rot=(0, 0, math.pi / 4))
    b.cyl(1.72, 1.72, 0.15, (0, 0, 0.08), 0x8a5a3a, None, segs=4, rot=(0, 0, math.pi / 4))
    b.box((0.8, 0.1, 1.1), (0, -0.86, 0.55), 0x241a2c, None)
    for x, y in ((0.3, 0.3), (-0.3, -0.2), (0.1, -0.35)):
        b.seg((x * 0.1, y * 0.1, 2.2), (x, y, 3.0), 0.05, 0.04, TRUNK, None, segs=4)
    b.box((1.7, 0.06, 0.12), (0, -0.86, 1.1), 0x4a3226, None)
    b.box((0.5, 0.05, 0.4), (0.5, -0.7, 1.3), 0xe8506b, None, rot=(0.3, 0, 0))


@prop
def goblin_totem(b):
    b.box((0.5, 0.5, 2.6), (0, 0, 1.3), TRUNK, None, bevel=0.04)
    for z, c in ((1.0, 0x6cc04a), (1.9, 0x4a8a34)):
        b.box((0.7, 0.66, 0.6), (0, 0, z), c, None, bevel=0.06)
        for s in (1, -1):
            b.box((0.14, 0.05, 0.1), (s * 0.15, -0.34, z + 0.08), 0xf2b84b, None)
            b.box((0.35, 0.06, 0.16), (s * 0.48, 0, z + 0.12), c, None, rot=(0, s * -0.4, 0))
        b.box((0.36, 0.05, 0.06), (0, -0.34, z - 0.15), 0x241a2c, None)
    b.box((0.6, 0.6, 0.2), (0, 0, 2.7), BONE, None, bevel=0.04)
    for s in (1, -1):
        b.seg((s * 0.25, 0, 2.75), (s * 0.6, 0, 3.3), 0.09, 0.03, BONE, None, segs=5)
    b.box((0.9, 0.9, 0.2), (0, 0, 0.1), STONE_DARK, None, bevel=0.05)


@prop
def campfire(b):
    for i in range(8):
        a = i / 8 * math.tau
        b.rock(0.2, (math.cos(a) * 0.75, math.sin(a) * 0.75, 0.1), STONE, seed=40 + i)
    for i in range(3):
        a = i / 3 * math.tau
        b.seg((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.08), (-math.cos(a) * 0.1, -math.sin(a) * 0.1, 0.45), 0.08, 0.07, TRUNK, None, segs=5)
    b.cyl(0.35, 0.02, 0.9, (0, 0, 0.55), 0xff7a3a, None, segs=5)
    b.cyl(0.2, 0.02, 0.6, (0.05, 0.03, 0.55), 0xf2b84b, None, segs=5, rot=(0, 0, 0.6))


@prop
def mushrooms(b):
    for x, y, h, r in ((0, 0, 0.5, 0.32), (0.4, 0.2, 0.32, 0.22), (-0.3, 0.25, 0.25, 0.18)):
        b.cyl(0.08, 0.07, h, (x, y, h / 2), 0xfff1d6, None, segs=6)
        b.cyl(r, r * 0.4, r * 0.7, (x, y, h + r * 0.25), 0xe8506b, None, segs=8)
        b.box((r * 0.35, r * 0.35, 0.05), (x + r * 0.4, y, h + r * 0.4), 0xfff1d6, None, rot=(0, 0.5, 0))


@prop
def crystal(b):
    b.rock(0.5, (0, 0, 0.15), STONE_DARK, seed=51, scale=(1.3, 1.3, 0.6))
    shards = ((0, 0, 1.6, 0, 0), (0.35, 0.1, 1.0, 0, 0.35), (-0.3, 0.2, 0.9, 0.2, -0.4), (0.05, -0.35, 0.8, -0.4, 0))
    for x, y, h, rx, ry in shards:
        b.cyl(0.22, 0.0, h, (x, y, h / 2), 0x9a5bd0 if h > 1 else 0xc99af0, None, segs=5, rot=(rx, ry, 0))


def build(coll_name="Props"):
    coll = lib.get_coll(coll_name, clear=True)
    out = {}
    for name, fn in PROPS.items():
        b = lib.ColorBuilder(emissive=GLOW)
        fn(b)
        out[name] = b.to_object(name, coll)
    return out
