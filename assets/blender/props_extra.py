"""Variants and extra dressing for the map: colorful houses, richer trees, fences, barrels, cabins, boulders.
Registered into props.PROPS. Cover props (grass, flowers) live in props_cover.py."""
import math

from props import MOSS, STONE, STONE_DARK, TRUNK, TRUNK_DARK, prop
from props_town import GOLD, TIMBER, WINDOW, timber_frame
from props_trim import door_lamp, window_trim

WALLS = {"blue": 0x6fa8d6, "yellow": 0xf0c860, "red": 0xd2574a, "teal": 0x5fb8a8}
ROOFS = {"blue": 0xc8483c, "yellow": 0xc8483c, "red": 0x9a3a34, "teal": 0xd8683c}
PLANK, PLANK_DARK = 0xa87848, 0x7a5232
LEAF_SETS = {
    "round_b": (0x6fbe4a, 0x86d055, 0x5cae42),
    "round_c": (0xe0a23c, 0xf0bc4a, 0xc88a30),
    "round_d": (0x3f9a6a, 0x52ae78, 0x358a5c),
}


def sink(b, w, d, depth=0.6):
    b.box((w, d, depth + 0.3), (0, 0, 0.15 - depth / 2), STONE_DARK, None)


def painted_house(b, wall, roof, w=4.2, d=3.2, h=2.5):
    sink(b, w + 0.3, d + 0.3)
    b.box((w, d, h), (0, 0, 0.3 + h / 2), wall, None)
    b.box((w + 0.12, d + 0.12, 0.25), (0, 0, 0.3 + 0.12), STONE, None)
    gable_roof_colored(b, w, d, 0.3 + h, 1.8, roof, wall)
    b.box((0.9, 0.1, 1.6), (0.6, -d / 2 - 0.04, 1.1), TIMBER, None)
    for x in (-1.2, 0.0):
        b.box((0.55, 0.1, 0.6), (x, -d / 2 - 0.04, 1.7), WINDOW, None)
        window_trim(b, x, -d / 2 - 0.04, 1.7)
    door_lamp(b, 1.4, -d / 2 - 0.08, 1.4)
    b.box((0.6, 0.6, 1.6), (1.3, 0.6, 0.3 + h + 1.4), STONE, None)
    b.box((0.7, 0.7, 0.14), (1.3, 0.6, 0.3 + h + 2.2), STONE_DARK, None)


def gable_roof_colored(b, w, d, z, h, col, wall, overhang=0.35):
    half = w / 2 + overhang
    slope = math.atan2(h, half)
    length = math.hypot(half, h)
    for s in (1, -1):
        b.box((length + 0.1, d + overhang * 2, 0.22), (s * half / 2, 0, z + h / 2), col, None, rot=(0, s * slope, 0))
    b.box((0.3, d + overhang * 2 + 0.05, 0.25), (0, 0, z + h + 0.05), TIMBER, None)
    b.box((w, d, h * 0.95), (0, 0, z + h * 0.475), wall, None, taper=(0.03, 1.0))


def make_house(color):
    def build(b):
        painted_house(b, WALLS[color], ROOFS[color])
    build.__name__ = f"house_{color}"
    return prop(build)


for _color in WALLS:
    make_house(_color)


@prop
def house_tall(b):
    w, d = 3.4, 3.2
    sink(b, w + 0.4, d + 0.4)
    b.box((w, d, 2.4), (0, 0, 1.5), 0xe8dcc0, None)
    b.box((w + 0.5, d + 0.5, 2.2), (0, 0, 3.7), 0x6fa8d6, None)
    timber_frame(b, w + 0.5, d + 0.5, 2.6, 2.2)
    gable_roof_colored(b, w + 0.5, d + 0.5, 4.8, 2.0, 0xc8483c, 0xe8dcc0)
    b.box((0.9, 0.1, 1.7), (0, -d / 2 - 0.04, 1.2), TIMBER, None)
    for x in (-0.9, 0.9):
        b.box((0.55, 0.1, 0.6), (x, -d / 2 - 0.3, 3.8), WINDOW, None)
    b.box((1.4, 0.7, 0.1), (0, -d / 2 - 0.55, 2.7), PLANK, None)
    b.cyl(0.16, 0.16, 0.5, (0, -d / 2 - 0.8, 3.0), 0xf2b84b, None, segs=5)


@prop
def cabin(b):
    w, d = 4.6, 3.6
    sink(b, w + 0.3, d + 0.3, 0.9)
    for i in range(5):
        b.box((w, d, 0.46), (0, 0, 0.4 + i * 0.47), PLANK if i % 2 else PLANK_DARK, None)
    gable_roof_colored(b, w, d, 2.75, 1.6, 0xb8683a, PLANK)
    b.box((0.9, 0.1, 1.6), (0.9, -d / 2 - 0.05, 1.1), TRUNK_DARK, None)
    b.box((0.6, 0.1, 0.6), (-1.2, -d / 2 - 0.05, 1.5), WINDOW, None)
    b.box((0.7, 0.7, 1.5), (-1.4, 0.7, 4.0), STONE, None)
    b.box((1.3, 0.9, 0.2), (0.9, -d / 2 - 0.5, 0.15), PLANK_DARK, None)


@prop
def fence(b):
    for x in (-1.8, 0.0, 1.8):
        b.box((0.16, 0.16, 1.0), (x, 0, 0.5), PLANK_DARK, None)
    for z in (0.35, 0.78):
        b.box((3.9, 0.08, 0.14), (0, -0.1, z), PLANK, None)


@prop
def barrel(b):
    b.cyl(0.42, 0.42, 0.9, (0, 0, 0.45), 0x9a6a3a, None, segs=6)
    for z in (0.22, 0.68):
        b.cyl(0.45, 0.45, 0.07, (0, 0, z), 0x4a4a58, None, segs=6)


@prop
def crate_stack(b):
    b.box((0.9, 0.9, 0.8), (0, 0, 0.4), PLANK, None)
    b.box((0.8, 0.8, 0.7), (0.9, 0.2, 0.35), PLANK_DARK, None, rot=(0, 0, 0.3))
    b.box((0.7, 0.7, 0.7), (0.1, 0.05, 1.15), PLANK, None, rot=(0, 0, 0.6))
    b.cyl(0.35, 0.35, 0.7, (-0.9, -0.5, 0.35), 0x9a6a3a, None, segs=6)


@prop
def log_pile(b):
    for row, n in enumerate((3, 2, 1)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.62
            b.cyl(0.3, 0.3, 2.0, (x, 0, 0.3 + row * 0.5), TRUNK if (i + row) % 2 else TRUNK_DARK, None, rot=(math.pi / 2, 0, 0), segs=6)
    b.box((0.3, 2.0, 0.08), (0, 0, 0.05), PLANK_DARK, None)


@prop
def stump(b):
    b.cyl(0.5, 0.42, 0.55, (0, 0, 0.27), TRUNK, None, segs=6)
    b.cyl(0.42, 0.42, 0.05, (0, 0, 0.56), 0xd8b078, None, segs=6)
    b.rock(0.3, (0.55, 0.2, 0.1), MOSS, seed=7, scale=(1, 1, 0.5))


@prop
def haystack(b):
    b.cyl(1.2, 0.9, 1.4, (0, 0, 0.7), 0xe0c05a, None, segs=6)
    b.cyl(0.9, 0.0, 0.9, (0, 0, 1.85), 0xe8cc68, None, segs=6)
    b.box((1.9, 0.12, 0.12), (0, -1.0, 0.9), 0xb8883a, None)


@prop
def signpost(b):
    b.box((0.16, 0.16, 2.0), (0, 0, 1.0), PLANK_DARK, None)
    b.box((1.2, 0.1, 0.4), (0.4, -0.1, 1.7), PLANK, None, rot=(0, 0, 0.1))
    b.box((1.0, 0.1, 0.4), (-0.3, -0.1, 1.2), PLANK, None, rot=(0, 0, -0.12))
    b.box((0.3, 0.12, 0.1), (0.7, -0.17, 1.72), GOLD, None)


@prop
def cart(b):
    b.box((2.2, 1.2, 0.2), (0, 0, 0.7), PLANK, None)
    for s in (1, -1):
        b.box((2.2, 0.1, 0.5), (0, s * 0.6, 0.95), PLANK_DARK, None)
        b.cyl(0.55, 0.55, 0.1, (0, s * 0.7, 0.55), PLANK_DARK, None, rot=(math.pi / 2, 0, 0), segs=6)
    b.box((1.8, 0.9, 0.45), (0, 0, 1.0), 0xe0c05a, None)
    b.seg((1.1, 0, 0.75), (2.4, 0, 0.5), 0.07, 0.07, PLANK_DARK, None, segs=4)


@prop
def boulder(b):
    b.rock(1.5, (0, 0, 0.7), 0x9a9db0, scale=(1.3, 1.1, 0.85), seed=201, jitter=0.2)
    b.rock(0.9, (1.3, 0.6, 0.4), 0x84879c, scale=(1.1, 1.0, 0.8), seed=202)
    b.rock(0.55, (-1.1, -0.8, 0.25), 0xa9acbe, seed=203)
    b.rock(0.7, (0.1, 0.1, 1.45), 0x6fb04a, scale=(1.3, 1.0, 0.3), seed=204, jitter=0.1)


@prop
def boulder_warm(b):
    b.rock(1.4, (0, 0, 0.65), 0xb6845a, scale=(1.3, 1.1, 0.9), seed=211, jitter=0.2)
    b.rock(0.8, (1.2, 0.5, 0.35), 0xa0704a, seed=212)
    b.rock(0.5, (-1.0, -0.7, 0.2), 0xc49468, seed=213)


@prop
def stepping_stones(b):
    for i, (x, y, r) in enumerate(((0, 0, 0.55), (1.3, 0.3, 0.5), (2.5, -0.1, 0.55), (3.8, 0.35, 0.45))):
        b.cyl(r, r * 0.9, 0.35, (x, y, 0.12), 0x8c8fa3 if i % 2 else 0xa3a6b8, None, segs=6)


@prop
def lily_pads(b):
    for i, (x, y, r) in enumerate(((0, 0, 0.45), (0.8, 0.5, 0.35), (-0.6, 0.6, 0.3))):
        b.cyl(r, r, 0.05, (x, y, 0.03), 0x4e9a46 if i % 2 else 0x5fae52, None, segs=5)
    b.cyl(0.1, 0.1, 0.08, (0.8, 0.5, 0.08), 0xf06a9a, None, segs=5)


@prop
def tree_pine_tall(b):
    b.cyl(0.2, 0.16, 1.2, (0, 0, 0.6), TRUNK_DARK, None, segs=6)
    for i, (r, z) in enumerate(((1.3, 1.3), (1.0, 2.2), (0.75, 3.1), (0.5, 4.0))):
        b.cyl(r, 0.08, 1.3, (0, 0, z), (0x2f8450, 0x3a9660, 0x2f8450, 0x46a46c)[i], None, segs=6, rot=(0, 0, i * 0.5))


@prop
def tree_pine_snow(b):
    b.cyl(0.2, 0.16, 1.1, (0, 0, 0.55), TRUNK_DARK, None, segs=6)
    for i, (r, z) in enumerate(((1.2, 1.3), (0.9, 2.2), (0.6, 3.1))):
        b.cyl(r, 0.06, 1.05, (0, 0, z), 0x4aa070 if i % 2 else 0x3a8e60, None, segs=6, rot=(0, 0, i * 0.4))
    b.cyl(0.3, 0.02, 0.5, (0, 0, 3.55), 0xf2f6ff, None, segs=6)


def round_tree(b, leaves, trunk=TRUNK):
    a, c, d = leaves
    b.cyl(0.26, 0.18, 1.9, (0, 0, 0.95), trunk, None, segs=6)
    b.ball(1.3, (0, 0, 2.55), a, None, scale=(1, 1, 0.85))
    b.ball(0.9, (0.1, -0.1, 3.4), c, None, scale=(1, 1, 0.85))
    b.ball(0.8, (1.0, 0.35, 2.6), d, None, segs=5, rings=3)


def make_round(key):
    def build(b):
        round_tree(b, LEAF_SETS[key])
    build.__name__ = f"tree_{key}"
    return prop(build)


for _key in LEAF_SETS:
    make_round(_key)


@prop
def bush_flower(b):
    b.ball(0.6, (0, 0, 0.42), 0x4ea440, None, scale=(1, 1, 0.8), segs=6, rings=4)
    b.ball(0.45, (0.55, 0.2, 0.33), 0x62b44a, None, scale=(1, 1, 0.8), segs=6, rings=4)
    for x, y, z, col in ((0.1, -0.45, 0.6, 0xf26a8a), (-0.35, 0.25, 0.8, 0xfff1d6), (0.5, -0.1, 0.62, 0xf2c94a),
                         (0.0, 0.3, 0.9, 0xf26a8a)):
        b.ball(0.12, (x, y, z), col, None, segs=4, rings=3)


@prop
def bush_dry(b):
    b.ball(0.6, (0, 0, 0.4), 0xb8903f, None, scale=(1, 1, 0.75), segs=6, rings=4)
    b.ball(0.45, (0.5, 0.2, 0.3), 0xa07a34, None, scale=(1, 1, 0.75), segs=6, rings=4)
    b.ball(0.35, (-0.4, -0.25, 0.28), 0xc8a24a, None, scale=(1, 1, 0.75), segs=6, rings=4)


@prop
def mesa_rock(b):
    layers = ((2.6, 2.3, 0.9, 0xb4553a), (2.3, 2.0, 0.7, 0xe0b878), (2.1, 1.8, 0.8, 0xa04a34), (1.8, 1.6, 0.6, 0xd8a868),
              (1.5, 1.3, 0.5, 0xb4553a))
    z = 0.0
    for i, (w, d, h, col) in enumerate(layers):
        b.box((w, d, h), (0.06 * i, 0.04 * i, z + h / 2), col, None, taper=(0.92, 0.92), rot=(0, 0, 0.15 * i))
        z += h
    b.box((1.3, 1.1, 0.12), (0.2, 0.1, z + 0.05), 0xa8b84a, None, rot=(0, 0, 0.5))


@prop
def rock_slab(b):
    b.box((2.4, 0.5, 1.9), (0, 0, 0.9), 0xc89a68, None, taper=(0.7, 1.0), rot=(0.12, 0.18, 0.2))
    b.box((1.6, 0.45, 1.3), (1.3, 0.5, 0.6), 0xb4553a, None, taper=(0.8, 1.0), rot=(-0.1, -0.25, 0.9))
    b.rock(0.45, (-1.0, 0.7, 0.2), 0x9a9db0, seed=221)


@prop
def thorn_bush(b):
    b.ball(0.55, (0, 0, 0.38), 0x6a3a38, None, scale=(1, 1, 0.7), segs=6, rings=4)
    for i in range(6):
        a = i / 6 * 6.283
        b.cyl(0.06, 0.0, 0.5, (math.cos(a) * 0.4, math.sin(a) * 0.4, 0.55), 0xd8c070 if i % 2 else 0x8a4a3a, None,
              rot=(math.sin(a) * 0.7, -math.cos(a) * 0.7, 0), segs=4)
