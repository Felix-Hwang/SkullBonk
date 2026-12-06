"""Detail layer: wraps the base props with roots, roof tiles, chimney smoke, brick courses, glowing windows and small life.
Must be imported after every other props module; each wrapper builds the original prop first, then adds on top."""
import math

from props import BONE, MOSS, PROPS, STONE, STONE_DARK, TRUNK, TRUNK_DARK
from props_town import GOLD, TIMBER, WALL_DARK, WALL_TOP

LAMP, CYAN, VIOLET, EMBER = 0xf2b84b, 0x5fe0ff, 0x9a5bd0, 0xff7a3a
IRON, DARK, SMOKE = 0x3a3440, 0x2a2236, 0xe9e9f2
PLANK, PLANK_DARK, BARK_LIGHT = 0xa87848, 0x7a5232, 0x8a5a3a
BLOSSOM, APPLE, BERRY = 0xf6a0b8, 0xd0484a, 0xc8323c
ROOF_ROWS = {"house_a": (2.8, 4.2, 3.2, 1.8, 0x8f3029), "house_b": (4.6, 3.7, 3.5, 2.0, 0x384a78),
             "house_blue": (2.8, 4.2, 3.2, 1.8, 0x9a352c), "house_yellow": (2.8, 4.2, 3.2, 1.8, 0x9a352c),
             "house_red": (2.8, 4.2, 3.2, 1.8, 0x74292a), "house_teal": (2.8, 4.2, 3.2, 1.8, 0xa84e2c),
             "house_tall": (4.8, 3.9, 3.7, 2.0, 0x9a3a30), "cabin": (2.75, 4.6, 3.6, 1.6, 0x8f5028)}
CHIMNEYS = {"house_a": (1.3, 0.6, 5.0), "house_blue": (1.3, 0.6, 5.07), "house_yellow": (1.3, 0.6, 5.07),
            "house_red": (1.3, 0.6, 5.07), "house_teal": (1.3, 0.6, 5.07), "cabin": (-1.4, 0.7, 4.75)}
DOOR_STEPS = {"house_a": (0.6, -1.85), "house_b": (0.0, -1.8), "house_tall": (0.0, -1.9), "house_blue": (0.6, -1.85),
              "house_yellow": (0.6, -1.85), "house_red": (0.6, -1.85), "house_teal": (0.6, -1.85)}


def detail(*names):
    def deco(fn):
        for name in names:
            base = getattr(PROPS[name], "base", PROPS[name])

            def wrapped(b, base=base, name=name):
                base(b)
                fn(b, name)
            wrapped.__name__ = name
            wrapped.base = base
            PROPS[name] = wrapped
        return fn
    return deco


def roots(b, r=0.5, col=TRUNK, n=4, phase=0.0):
    for i in range(n):
        a = i / n * math.tau + phase
        b.seg((math.cos(a) * r, math.sin(a) * r, 0.03), (math.cos(a) * r * 0.3, math.sin(a) * r * 0.3, 0.5), 0.1, 0.06, col, None, segs=4)


def studs(b, pts, col, r=0.09):
    for x, y, z in pts:
        b.ball(r, (x, y, z), col, None, segs=4, rings=3)


def tuft(b, x, y, col=MOSS, h=0.38):
    for i in range(3):
        a = i * 2.1
        b.seg((x, y, 0.0), (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, h), 0.045, 0.0, col, None, segs=3)


def smoke(b, x, y, top):
    for r, dx, dz in ((0.2, 0.05, 0.55), (0.27, 0.22, 1.1), (0.34, 0.5, 1.7)):
        b.ball(r, (x + dx, y, top + dz), SMOKE, None, segs=5, rings=4)


@detail("tree_round", "tree_round_b", "tree_round_c", "tree_round_d")
def round_tree_detail(b, name):
    roots(b, 0.5, TRUNK, 3, 0.3)
    pts = ((1.0, -0.8, 2.7), (-1.1, -0.5, 2.9), (0.3, -1.25, 2.4))
    col = {"tree_round": BLOSSOM, "tree_round_b": APPLE, "tree_round_c": 0xc86a2c, "tree_round_d": VIOLET}[name]
    studs(b, pts, col, 0.1 if name != "tree_round_d" else 0.13)
    if name == "tree_round_c":
        for i in range(7):
            a = i * 0.9
            b.cyl(0.14, 0.14, 0.02, (math.cos(a) * (0.9 + i * 0.12), math.sin(a) * (0.9 + i * 0.12), 0.04), 0xe0a23c if i % 2 else 0xc86a2c, None, segs=4)


@detail("tree_pine", "tree_pine_tall", "tree_pine_snow")
def pine_detail(b, name):
    roots(b, 0.4, TRUNK_DARK, 3, 0.5)
    if name == "tree_pine_snow":
        for r, z in ((0.7, 1.55), (0.5, 2.45)):
            b.cyl(r, 0.02, 0.4, (0, 0, z), 0xf2f6ff, None, segs=6)


@detail("tree_dead")
def dead_tree_detail(b, name):
    for a, c in (((-0.5, -0.2, 2.3), (-0.9, 0.1, 2.9)), ((0.1, 0.0, 2.2), (0.0, -0.4, 2.8))):
        b.seg(a, c, 0.05, 0.02, 0x5a4a5e, None, segs=3, soft=True)
    b.box((0.18, 0.06, 0.34), (0, -0.2, 0.9), DARK, None)


@detail("bush")
def bush_detail(b, name):
    studs(b, ((0.3, -0.5, 0.5), (-0.5, -0.1, 0.62), (0.55, 0.35, 0.5)), BERRY, 0.07)


@detail("rock_big", "boulder", "boulder_warm")
def rock_detail(b, name):
    b.box((0.05, 0.9, 0.05), (0.3, -0.8, 0.6), 0x5a5870, None, rot=(0, 0.4, 0.5))
    b.rock(0.16, (1.3, -0.9, 0.07), 0x8c8fa3, seed=300, scale=(1.2, 1, 0.7))
    tuft(b, -0.9, -1.0)


def roof_rows(b, z, w, d, h, col, overhang=0.35, rows=(0.3, 0.55, 0.8)):
    half = w / 2 + overhang
    slope = math.atan2(h, half)
    for s in (1, -1):
        for u in rows:
            b.box((0.16, d + overhang * 2 + 0.02, 0.07), (s * (half * u + 0.05), 0, z + h * (1 - u) + 0.13), col, None, rot=(0, s * slope, 0))


@detail(*ROOF_ROWS)
def house_detail(b, name):
    z, w, d, h, col = ROOF_ROWS[name]
    roof_rows(b, z, w, d, h, col)
    if name in CHIMNEYS:
        x, y, top = CHIMNEYS[name]
        b.box((0.8, 0.8, 0.12), (x, y, top + 0.04), STONE_DARK, None)
        for dx in (-0.12, 0.12):
            b.cyl(0.1, 0.1, 0.26, (x + dx, y, top + 0.23), 0xb8603a, None, segs=5)
        smoke(b, x, y, top + 0.3)
    if name in DOOR_STEPS:
        sx, sy = DOOR_STEPS[name]
        b.box((1.2, 0.5, 0.16), (sx, sy, 0.08), STONE, None)
        b.box((0.9, 0.35, 0.16), (sx, sy - 0.3, 0.04), STONE_DARK, None)


@detail("castle_wall")
def wall_detail(b, name):
    for y in (-0.76, 0.76):
        for z in (1.5, 2.2, 2.9):
            b.box((5.9, 0.03, 0.07), (0, y, z), WALL_DARK, None)
        for x in (-1.0, 1.1):
            b.box((0.07, 0.03, 0.6), (x, y, 1.9), WALL_DARK, None)
        for x in (-1.6, 1.6):
            b.box((0.14, 0.05, 0.6), (x, y * 1.01, 2.6), DARK, None)
    for x in (-2.0, 1.2):
        b.ball(0.35, (x, -0.8, 0.45), MOSS, None, scale=(1.6, 0.5, 0.7), segs=5, rings=3)
    b.box((0.45, 0.35, 3.4), (2.95, -0.86, 1.9), WALL_TOP, None, bevel=0.03)


@detail("castle_tower")
def tower_detail(b, name):
    for z in (1.4, 4.0):
        b.cyl(2.0 - z * 0.06, 2.0 - z * 0.06, 0.14, (0, 0, z), WALL_TOP, None, segs=8)
    b.box((0.9, 0.1, 1.3), (0, -1.9, 0.9), TIMBER, None)
    b.box((0.4, 0.12, 0.6), (0, -1.82, 5.4), LAMP, None)
    b.ball(0.2, (0, 0, 9.6), GOLD, None, segs=5, rings=3)
    for a in (0.8, 2.4, 4.0, 5.5):
        b.box((0.12, 0.12, 0.5), (math.cos(a) * 1.5, math.sin(a) * 1.5, 7.6), DARK, None, rot=(0, 0, a))


@detail("castle_keep")
def keep_detail(b, name):
    for x in (-3.5, 3.5):
        for z in (3.6, 5.8):
            b.box((0.55, 0.1, 0.9), (x, -4.52, z), LAMP, None)
            b.box((0.75, 0.08, 0.14), (x, -4.55, z - 0.55), WALL_TOP, None)
    for y in (-2.4, 2.4):
        for s in (1, -1):
            b.box((0.1, 0.5, 0.9), (s * 4.52, y, 4.2), LAMP, None)
    for x in (-4.5, 4.5):
        for y in (-4.5, 4.5):
            b.cyl(0.5, 0.5, 6.4, (x, y, 3.8), WALL_TOP, None, segs=6)
            b.cyl(0.65, 0.05, 1.2, (x, y, 7.4), 0xb8433a, None, segs=6)
    for z in (2.2, 4.4, 6.6):
        b.box((9.0, 0.04, 0.08), (0, -4.51, z), WALL_DARK, None)


@detail("barrel")
def barrel_detail(b, name):
    b.cyl(0.38, 0.38, 0.03, (0, 0, 0.91), 0xb07a44, None, segs=6)
    b.cyl(0.05, 0.05, 0.06, (0.15, 0.1, 0.93), DARK, None, segs=4)
    b.cyl(0.46, 0.46, 0.06, (0, 0, 0.45), IRON, None, segs=6)


@detail("crate_stack")
def crate_detail(b, name):
    b.box((0.12, 0.04, 1.0), (0, -0.46, 0.4), PLANK_DARK, None, rot=(0, 0.7, 0))
    b.box((0.12, 0.04, 1.0), (0, -0.46, 0.4), PLANK_DARK, None, rot=(0, -0.7, 0))
    b.ball(0.32, (-0.3, -1.0, 0.22), 0xe0d0a0, None, scale=(1, 0.9, 0.8), segs=6, rings=4)
    b.box((0.2, 0.1, 0.04), (-0.3, -1.0, 0.45), IRON, None)


@detail("fence")
def fence_detail(b, name):
    for x in (-1.8, 0.0, 1.8):
        b.cyl(0.12, 0.0, 0.2, (x, 0, 1.1), PLANK_DARK, None, segs=4, rot=(0, 0, math.pi / 4))
    tuft(b, -1.0, 0.18)
    tuft(b, 1.2, 0.18, 0x4ea440)


@detail("haystack")
def haystack_detail(b, name):
    b.seg((1.35, -0.5, 0.0), (1.1, -0.2, 1.7), 0.035, 0.035, TRUNK_DARK, None, segs=4)
    b.box((0.3, 0.04, 0.04), (1.1, -0.2, 1.72), IRON, None)
    for dx in (-0.12, 0, 0.12):
        b.seg((1.1 + dx, -0.2, 1.72), (1.1 + dx, -0.2, 2.0), 0.02, 0.0, IRON, None, segs=3)
    for i in range(4):
        a = i * 1.6
        b.box((0.4, 0.04, 0.04), (math.cos(a) * 1.5, math.sin(a) * 1.5, 0.03), 0xe0c05a, None, rot=(0, 0, a))


@detail("cart")
def cart_detail(b, name):
    for s in (1, -1):
        for a in (0, math.pi / 4, math.pi / 2, 3 * math.pi / 4):
            b.box((0.07, 0.05, 1.0), (0, s * 0.78, 0.55), PLANK_DARK, None, rot=(0, a, 0))
        b.cyl(0.14, 0.14, 0.14, (0, s * 0.8, 0.55), IRON, None, rot=(math.pi / 2, 0, 0), segs=5)
    for x, y, r in ((-0.4, 0.2, 0.3), (0.3, -0.2, 0.28), (0.5, 0.25, 0.25)):
        b.ball(r, (x, y, 1.25), 0xe0d0a0, None, scale=(1, 1, 0.8), segs=5, rings=3)


@detail("log_pile")
def log_detail(b, name):
    for row, n in enumerate((3, 2, 1)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.62
            for y in (-1.01, 1.01):
                b.cyl(0.25, 0.25, 0.04, (x, y, 0.3 + row * 0.5), 0xd8b078, None, rot=(math.pi / 2, 0, 0), segs=6)
    b.seg((0.0, 0.0, 1.2), (0.6, 0.6, 0.3), 0.04, 0.04, TRUNK_DARK, None, segs=3)


@detail("stump")
def stump_detail(b, name):
    roots(b, 0.5, TRUNK, 2, 0.7)
    b.cyl(0.26, 0.26, 0.03, (0, 0, 0.575), 0xc0905a, None, segs=5)


@detail("goblin_tent")
def tent_detail(b, name):
    b.ball(0.2, (0, 0, 3.2), BONE, None, segs=5, rings=4)
    b.box((0.14, 0.05, 0.08), (0, -0.17, 3.14), DARK, None)
    for a in (0.8, 2.4, 4.0, 5.6):
        b.seg((math.cos(a) * 2.0, math.sin(a) * 2.0, 0.0), (math.cos(a) * 1.6, math.sin(a) * 1.6, 0.8), 0.05, 0.04, TRUNK, None, segs=3)
    b.box((0.7, 0.04, 0.5), (0.9, -1.1, 0.9), 0x6cc04a, None, rot=(0.5, 0.1, 0.3))
    b.box((0.5, 0.04, 0.6), (-0.9, -1.1, 0.8), 0xe8506b, None, rot=(0.5, -0.1, -0.3))
    for x in (-0.6, 0.6):
        b.ball(0.1, (x, -1.25, 0.1), BONE, None, segs=4, rings=3)


@detail("well")
def well_detail(b, name):
    b.seg((0.1, 0, 2.15), (0.1, 0, 1.78), 0.02, 0.02, 0x8a6a3a, None, segs=3)
    b.box((0.3, 0.3, 0.1), (0.95, 0, 2.2), IRON, None)
    b.ball(0.3, (-0.7, 0.8, 0.2), MOSS, None, scale=(1.5, 1, 0.5), segs=5, rings=3)
    for x, y in ((0.8, 0.9), (-0.2, -1.05), (1.1, -0.5)):
        b.rock(0.2, (x, y, 0.1), STONE, seed=int(abs(x * 10)), scale=(1.2, 1, 0.7))
    tuft(b, 1.0, 0.9, 0x4ea440)


@detail("watchtower")
def tower_wood_detail(b, name):
    for s in (-1, 1):
        b.seg((s * 0.25, -1.6, 0.0), (s * 0.25, -1.35, 5.3), 0.05, 0.05, TRUNK_DARK, None, segs=3)
    for i in range(9):
        b.box((0.55, 0.06, 0.06), (0, -1.58 + i * 0.027, 0.4 + i * 0.55), TRUNK, None)
    b.box((0.22, 0.22, 0.36), (1.4, -1.4, 7.25), EMBER, None)
    b.box((0.1, 0.1, 0.4), (1.4, -1.4, 7.0), TRUNK_DARK, None)


@detail("grave_stone", "grave_cross")
def grave_detail(b, name):
    b.box((0.06, 0.06, 0.16), (0.35, -0.2, 0.1), LAMP, None)
    studs(b, ((-0.3, 0.5, 0.15), (-0.15, 0.7, 0.14), (0.0, 0.55, 0.16)), 0xc8323c if name == "grave_cross" else 0xc99af0, 0.07)
    tuft(b, -0.4, -0.2, 0x5a6a48)


@detail("mushrooms")
def mushrooms_detail(b, name):
    b.cyl(0.05, 0.05, 0.22, (-0.35, -0.25, 0.11), 0xfff1d6, None, segs=4)
    b.cyl(0.14, 0.04, 0.1, (-0.35, -0.25, 0.26), 0xe8506b, None, segs=5)


@detail("giant_mushroom")
def giant_mushroom_detail(b, name):
    b.cyl(1.6, 1.6, 0.08, (0, 0, 2.88), 0xe6d2ae, None, segs=10)
    roots(b, 0.7, 0xe6d2ae, 3, 0.4)


@detail("glow_mushroom")
def glow_mushroom_detail(b, name):
    for x, y, h in ((-0.8, 0.5, 0.5),):
        b.cyl(0.05, 0.05, h, (x, y, h / 2), 0xd8e4f0, None, segs=4)
        b.cyl(0.22, 0.05, 0.12, (x, y, h + 0.05), CYAN, None, segs=5)


@detail("crystal", "crystal_blue")
def crystal_detail(b, name):
    col = CYAN if name == "crystal_blue" else VIOLET
    for x, y, h, rx in ((0.8, 0.5, 0.45, 0.3), (-0.75, -0.4, 0.4, -0.3), (0.6, -0.7, 0.3, 0.2)):
        b.cyl(0.1, 0.0, h, (x, y, h / 2), col, None, segs=4, rot=(rx, 0, 0))
    b.rock(0.2, (-0.9, 0.5, 0.1), STONE_DARK, seed=61, scale=(1.2, 1, 0.6))


@detail("pillar_broken")
def pillar_detail(b, name):
    b.seg((0.45, -0.46, 0.5), (0.4, -0.45, 1.9), 0.035, 0.03, 0x4a8a3a, None, segs=3)
    for z in (0.8, 1.2, 1.6):
        b.ball(0.1, (0.45, -0.5, z), 0x5cb44c, None, scale=(1.4, 0.6, 1), segs=4, rings=3)
    b.box((0.7, 0.04, 0.06), (0, -0.46, 1.3), STONE_DARK, None, rot=(0, 0, 0.3))


@detail("banner")
def banner_detail(b, name):
    for x in (-0.4, 0.0, 0.4):
        b.seg((x, -0.03, 1.95), (x, -0.03, 1.7), 0.03, 0.015, GOLD, None, segs=3)
    b.ball(0.08, (0.55, 0, 3.9), GOLD, None, segs=4, rings=3)
    b.ball(0.08, (-0.55, 0, 3.9), GOLD, None, segs=4, rings=3)


@detail("campfire")
def campfire_detail(b, name):
    for x, y, z in ((0.1, 0.0, 1.1), (-0.15, 0.1, 1.5)):
        b.ball(0.06, (x, y, z), LAMP, None, segs=4, rings=3)
    b.box((1.4, 0.3, 0.3), (1.6, 0.4, 0.15), TRUNK, None, rot=(0, 0, 0.5))


@detail("palisade")
def palisade_detail(b, name):
    for x in (-2.1, 0.7):
        b.ball(0.15, (x, -0.22, 2.3), BONE, None, segs=4, rings=3)
    b.seg((-2.45, -0.1, 0.0), (-2.45, -0.4, 0.6), 0.04, 0.04, TRUNK, None, segs=3)
    tuft(b, 1.5, -0.35)
