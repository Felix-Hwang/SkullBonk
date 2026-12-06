"""Trees, bushes, rocks, crystals and mushrooms: the organic props, built as clusters of irregular facets.
Registered into props.PROPS; must be imported before props_detail, which dresses these bases."""
import math

from props import MOSS, STONE_DARK, TRUNK, TRUNK_DARK, prop

LEAF_SETS = {
    "round": (0x48a046, 0x5cb44c, 0x3f9440),
    "round_b": (0x6fbe4a, 0x86d055, 0x5cae42),
    "round_c": (0xe0a23c, 0xf0bc4a, 0xc88a30),
    "round_d": (0x3f9a6a, 0x52ae78, 0x358a5c),
}
SAND, SAND_DARK = 0xc08a5a, 0xa3683f
CYAN, VIOLET, VIOLET_LIGHT = 0x5fe0ff, 0x9a5bd0, 0xc99af0
CANOPY = ((0.0, 0.0, 2.55, 1.2, 0), (-0.85, 0.35, 2.35, 0.8, 2), (0.9, 0.3, 2.45, 0.85, 2), (0.1, -0.9, 2.3, 0.75, 2),
          (0.0, 0.0, 3.4, 0.85, 1), (0.45, -0.3, 3.75, 0.55, 1))


def trunk(b, col, height=2.0, base=0.34):
    b.tube([(0, 0, 0), (0.02, 0, height * 0.25), (0.05, 0.03, height * 0.6), (0.0, 0.0, height)],
           [base, base * 0.7, base * 0.58, base * 0.45], col, None, sides=6, rough=0.12)
    for i, (dx, dy) in enumerate(((0.45, 0.1), (-0.35, 0.3), (0.0, -0.45))):
        b.tube([(dx * 0.5, dy * 0.5, height * 0.8), (dx, dy, height + 0.35)], [0.11, 0.04], col, None, sides=4)


def canopy(b, leaves, scale=1.0, lift=0.0):
    low, high, side = leaves
    for i, (x, y, z, r, tier) in enumerate(CANOPY):
        col = (low, side, high)[tier]
        b.ball(r * scale, (x * scale, y * scale, z * scale + lift), col, None, scale=(1, 1, 0.86), detail=1 if i < 2 else 0, rough=0.24)


def round_tree(b, leaves, trunk_col=TRUNK):
    trunk(b, trunk_col)
    canopy(b, leaves)


def make_round(key):
    def build(b):
        round_tree(b, LEAF_SETS[key])
    build.__name__ = "tree_" + key
    return prop(build)


for _key in LEAF_SETS:
    make_round(_key)


def pine(b, tiers, cols, trunk_height, snow=False):
    b.tube([(0, 0, 0), (0, 0, trunk_height * 0.5), (0.02, 0, trunk_height)], [0.24, 0.18, 0.14], TRUNK_DARK, None, sides=6, rough=0.1)
    for i, (r, z, h) in enumerate(tiers):
        col = cols[i % len(cols)]
        b.lathe([(r, -h * 0.5), (r * 0.62, h * 0.05), (r * 0.08, h * 0.5)], (0, 0, z), col, None, sides=8, rot=(0, 0, i * 0.4), rough=0.16)
        b.lathe([(r * 0.8, -h * 0.5), (r * 0.5, -h * 0.28)], (0, 0, z), cols[(i + 1) % len(cols)], None, sides=8, rot=(0, 0, i * 0.4 + 0.2), rough=0.16)
        if snow:
            b.lathe([(r * 0.62, h * 0.02), (r * 0.08, h * 0.5)], (0, 0, z + 0.05), 0xf2f6ff, None, sides=8, rot=(0, 0, i * 0.4), rough=0.14)


@prop
def tree_pine(b):
    pine(b, ((1.15, 1.35, 1.2), (0.88, 2.2, 1.1), (0.6, 3.05, 1.0)), (0x358a52, 0x40985c, 0x2d7a48), 1.4)


@prop
def tree_pine_tall(b):
    pine(b, ((1.3, 1.4, 1.35), (1.02, 2.3, 1.25), (0.76, 3.2, 1.15), (0.5, 4.1, 1.05)), (0x2f8450, 0x3a9660, 0x46a46c), 1.5)


@prop
def tree_pine_snow(b):
    pine(b, ((1.2, 1.4, 1.2), (0.9, 2.25, 1.1), (0.6, 3.1, 1.0)), (0x3a8e60, 0x4aa070), 1.4, snow=True)
    b.lathe([(0.3, 3.3), (0.02, 3.8)], (0, 0, 0), 0xf2f6ff, None, sides=6)


@prop
def tree_dead(b):
    col, dark = 0x6b5a6e, 0x5a4a5e
    b.tube([(0, 0, 0), (0.04, 0, 0.8), (-0.04, 0.05, 1.6), (0.0, 0.0, 2.4)], [0.34, 0.24, 0.17, 0.08], col, None, sides=5, rough=0.14)
    for a, c, r in (((0, 0, 1.3), (0.85, 0.1, 2.35), 0.1), ((0, 0, 1.8), (-0.65, -0.3, 2.75), 0.09), ((0.3, 0.05, 1.9), (0.5, 0.5, 2.55), 0.06)):
        mid = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2 + 0.08, (a[2] + c[2]) / 2 + 0.1)
        b.tube([a, mid, c], [r, r * 0.7, 0.02], col, None, sides=4)
    b.tube([(0.85, 0.1, 2.35), (1.15, 0.1, 2.6)], [0.04, 0.01], dark, None, sides=3)
    b.cyl(0.46, 0.3, 0.18, (0, 0, 0.07), dark, None, segs=6)


def blob_bush(b, spots, cols, scale=(1, 1, 0.8)):
    for i, (x, y, z, r) in enumerate(spots):
        b.ball(r, (x, y, z), cols[i % len(cols)], None, scale=scale, detail=1 if i == 0 else 0, rough=0.24)


@prop
def bush(b):
    blob_bush(b, ((0, 0, 0.42, 0.62), (0.55, 0.2, 0.33, 0.46), (-0.45, -0.25, 0.3, 0.42), (0.05, 0.1, 0.72, 0.4)),
              (0x4ea440, 0x62b44a, 0x46963e, 0x6cbc50))


@prop
def bush_flower(b):
    blob_bush(b, ((0, 0, 0.42, 0.6), (0.55, 0.2, 0.33, 0.45), (-0.4, -0.2, 0.3, 0.4)), (0x4ea440, 0x62b44a, 0x46963e))
    for x, y, z, col in ((0.1, -0.45, 0.6, 0xf26a8a), (-0.35, 0.25, 0.8, 0xfff1d6), (0.5, -0.1, 0.62, 0xf2c94a), (0.0, 0.3, 0.9, 0xf26a8a)):
        b.ball(0.12, (x, y, z), col, None, detail=0, rough=0.1)


@prop
def bush_dry(b):
    blob_bush(b, ((0, 0, 0.4, 0.6), (0.5, 0.2, 0.3, 0.45), (-0.4, -0.25, 0.28, 0.38)), (0xb8903f, 0xa07a34, 0xc8a24a), (1, 1, 0.75))


@prop
def thorn_bush(b):
    b.ball(0.55, (0, 0, 0.38), 0x6a3a38, None, scale=(1, 1, 0.7), detail=1, rough=0.2)
    for i in range(8):
        a = i / 8 * math.tau
        b.tube([(math.cos(a) * 0.3, math.sin(a) * 0.3, 0.4), (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.85 + (i % 3) * 0.1)], [0.07, 0.0],
               0xd8c070 if i % 2 else 0x8a4a3a, None, sides=4)


def strata_rock(b, r, loc, base, top, seed, scale=(1, 1, 1), moss=False):
    x, y, z = loc
    b.rock(r, loc, base, scale=scale, seed=seed, detail=1, jitter=0.2)
    b.rock(r * 0.72, (x, y, z + r * scale[2] * 0.42), top, scale=(scale[0], scale[1], scale[2] * 0.5), seed=seed + 1, detail=1, jitter=0.18)
    if moss:
        b.rock(r * 0.55, (x + r * 0.1, y, z + r * scale[2] * 0.78), MOSS, scale=(scale[0], scale[1], 0.28), seed=seed + 2, detail=1, jitter=0.1)


@prop
def rock_big(b):
    strata_rock(b, 1.1, (0, 0, 0.55), 0x8c8fa3, 0xa0a3b6, 11, (1.3, 1.0, 0.9), moss=True)
    b.rock(0.6, (0.9, 0.5, 0.3), 0x7a7d92, scale=(1, 1, 0.8), seed=12, detail=1)


@prop
def rock_small(b):
    b.rock(0.45, (0, 0, 0.25), 0x9ea1b4, scale=(1.2, 1, 0.8), seed=21, detail=1)
    b.rock(0.3, (0.5, 0.25, 0.15), 0x8c8fa3, seed=22, detail=0)


@prop
def boulder(b):
    strata_rock(b, 1.5, (0, 0, 0.7), 0x9a9db0, 0xaeb1c4, 201, (1.3, 1.1, 0.85), moss=True)
    b.rock(0.9, (1.3, 0.6, 0.4), 0x84879c, scale=(1.1, 1.0, 0.8), seed=202, detail=1)
    b.rock(0.55, (-1.1, -0.8, 0.25), 0xa9acbe, seed=203, detail=1)


@prop
def boulder_warm(b):
    strata_rock(b, 1.4, (0, 0, 0.65), 0xb6845a, 0xc89a6a, 211, (1.3, 1.1, 0.9))
    b.rock(0.8, (1.2, 0.5, 0.35), 0xa0704a, seed=212, detail=1)
    b.rock(0.5, (-1.0, -0.7, 0.2), 0xc49468, seed=213, detail=1)


@prop
def stump(b):
    b.tube([(0, 0, 0), (0, 0, 0.3), (0, 0, 0.55)], [0.56, 0.44, 0.42], TRUNK, None, sides=7, rough=0.12)
    b.lathe([(0.0, 0.0), (0.4, 0.0)], (0, 0, 0.56), 0xd8b078, None, sides=7)
    b.rock(0.3, (0.55, 0.2, 0.1), MOSS, seed=7, scale=(1, 1, 0.5), detail=1)


def crystal_cluster(b, shards, base, tone_lo, tone_hi):
    b.rock(0.55, (0, 0, 0.15), base, scale=(1.3, 1.3, 0.6), seed=51, detail=1)
    for x, y, h, rx, ry in shards:
        b.gem(0.26, h, (x, y, h / 2), tone_hi if h > 1.0 else tone_lo, None, rot=(rx, ry, 0), sides=6, rough=0.08)


@prop
def crystal(b):
    crystal_cluster(b, ((0, 0, 1.6, 0, 0), (0.35, 0.1, 1.0, 0, 0.35), (-0.3, 0.2, 0.9, 0.2, -0.4), (0.05, -0.35, 0.8, -0.4, 0), (-0.45, -0.3, 0.55, 0.3, 0.3)),
                    STONE_DARK, VIOLET_LIGHT, VIOLET)


@prop
def crystal_blue(b):
    crystal_cluster(b, ((0, 0, 2.0, 0, 0), (0.4, 0.1, 1.2, 0, 0.4), (-0.35, 0.25, 1.1, 0.25, -0.4), (0.05, -0.4, 0.9, -0.45, 0), (-0.5, -0.3, 0.6, 0.3, 0.3)),
                    STONE_DARK, 0x9aeeff, CYAN)


@prop
def mushrooms(b):
    for x, y, h, r in ((0, 0, 0.5, 0.34), (0.42, 0.2, 0.3, 0.22), (-0.3, 0.3, 0.22, 0.16)):
        b.lathe([(0.1, 0), (0.07, h * 0.5), (0.08, h)], (x, y, 0), 0xfff1d6, None, sides=5)
        b.lathe([(r, 0.0), (r * 0.85, r * 0.3), (r * 0.45, r * 0.62), (0.0, r * 0.74)], (x, y, h - 0.02), 0xe8506b, None, sides=7, rough=0.12)
        b.ball(r * 0.17, (x + r * 0.2, y - r * 0.2, h + r * 0.62), 0xfff1d6, None, scale=(1, 1, 0.4), detail=0, rough=0.1)


@prop
def giant_mushroom(b):
    b.tube([(0, 0, 0), (0.05, 0, 1.2), (0.0, 0, 2.2), (0, 0, 3.0)], [0.6, 0.44, 0.42, 0.5], 0xf1e2c4, None, sides=7, rough=0.12)
    b.lathe([(0.78, 0), (0.7, 0.14)], (0, 0, 2.2), 0xe6d2ae, None, sides=8)
    b.lathe([(0.9, 0.0), (2.3, 0.1), (2.2, 0.4), (1.6, 0.85), (0.9, 1.1), (0.0, 1.22)], (0, 0, 3.0), 0xd0484a, None, sides=10, rough=0.1)
    for i in range(8):
        a = i / 8 * math.tau + 0.3
        r = 1.2 + (i % 3) * 0.35
        b.ball(0.2 + (i % 2) * 0.06, (math.cos(a) * r, math.sin(a) * r, 3.0 + 1.1 - r * 0.28), 0xfff1d6, None, scale=(1, 1, 0.35), detail=0, rough=0.1)


@prop
def glow_mushroom(b):
    b.tube([(0, 0, 0), (0.04, 0, 1.0), (0, 0, 2.2)], [0.5, 0.34, 0.4], 0xd8e4f0, None, sides=6, rough=0.1)
    b.lathe([(0.5, 0.0), (1.6, 0.05), (1.45, 0.4), (0.9, 0.7), (0.0, 0.8)], (0, 0, 2.2), 0x4a5fb0, None, sides=9, rough=0.1)
    for i in range(7):
        a = i / 7 * math.tau
        b.ball(0.15, (math.cos(a) * 1.0, math.sin(a) * 1.0, 2.85), CYAN, None, scale=(1, 1, 0.4), detail=0, rough=0.1)
    b.tube([(0.9, 0.4, 0), (0.9, 0.4, 0.5)], [0.1, 0.07], 0xd8e4f0, None, sides=4)
    b.lathe([(0.3, 0.0), (0.2, 0.12), (0.0, 0.2)], (0.9, 0.4, 0.5), CYAN, None, sides=6, rough=0.1)
