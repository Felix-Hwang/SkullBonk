"""Fantasy village dressing: fountain, lamps, windmill, bunting, witch hut, mine and rune stones.
Registered into props.PROPS."""
import math

from props import BONE, MOSS, STONE, STONE_DARK, TRUNK, TRUNK_DARK, prop
from props_trim import BLOOMS, IRON, LEAF, PLANK_DARK
from props_town import FLAG, GOLD, ROOF_RED, TIMBER, WALL_TOP

LAMP, CYAN, VIOLET = 0xf2b84b, 0x5fe0ff, 0xc99af0
PLANK = 0xa87848
WATER = 0x5fb4e8
CREAM, SAIL = 0xe8dcc0, 0xf2e8d0


@prop
def fountain(b):
    b.cyl(2.4, 2.4, 0.7, (0, 0, 0.3), STONE, None, segs=10)
    b.cyl(2.55, 2.55, 0.16, (0, 0, 0.72), WALL_TOP, None, segs=10)
    b.cyl(2.2, 2.2, 0.05, (0, 0, 0.7), WATER, None, segs=10)
    b.cyl(0.4, 0.3, 1.7, (0, 0, 1.4), STONE, None, segs=8)
    b.cyl(1.2, 0.5, 0.35, (0, 0, 2.15), WALL_TOP, None, segs=8)
    b.cyl(1.0, 1.0, 0.05, (0, 0, 2.33), WATER, None, segs=8)
    b.cyl(0.18, 0.12, 0.9, (0, 0, 2.7), STONE, None, segs=6)
    b.ball(0.3, (0, 0, 3.3), CYAN, None, segs=6, rings=4)
    for i in range(4):
        a = i / 4 * math.tau + 0.4
        b.box((0.3, 0.3, 0.3), (math.cos(a) * 2.5, math.sin(a) * 2.5, 1.0), STONE, None, rot=(0, 0, a), bevel=0.04)
        b.seg((math.cos(a) * 1.0, math.sin(a) * 1.0, 2.35), (math.cos(a) * 1.9, math.sin(a) * 1.9, 0.8), 0.04, 0.04, WATER, None, segs=3)


@prop
def lamp_post(b):
    b.box((0.4, 0.4, 0.25), (0, 0, 0.12), STONE_DARK, None)
    b.cyl(0.07, 0.1, 2.7, (0, 0, 1.5), IRON, None, segs=5)
    b.box((0.32, 0.32, 0.46), (0, 0, 3.05), LAMP, None)
    b.box((0.4, 0.4, 0.06), (0, 0, 2.78), IRON, None)
    b.cyl(0.32, 0.02, 0.26, (0, 0, 3.4), IRON, None, segs=4, rot=(0, 0, math.pi / 4))
    b.ball(0.07, (0, 0, 3.58), GOLD, None, segs=4, rings=3)


@prop
def bench(b):
    b.box((1.8, 0.5, 0.1), (0, 0, 0.5), PLANK, None)
    b.box((1.8, 0.08, 0.4), (0, 0.24, 0.85), PLANK, None, rot=(-0.12, 0, 0))
    for x in (-0.75, 0.75):
        b.box((0.1, 0.5, 0.5), (x, 0, 0.25), PLANK_DARK, None)


@prop
def notice_board(b):
    for x in (-0.8, 0.8):
        b.box((0.14, 0.14, 2.2), (x, 0, 1.1), TIMBER, None)
    b.box((1.8, 0.12, 1.2), (0, 0, 1.6), PLANK, None)
    b.box((2.1, 0.5, 0.12), (0, 0, 2.35), ROOF_RED, None, rot=(-0.4, 0, 0))
    for x, z, w, h, col in ((-0.5, 1.8, 0.4, 0.5, 0xf5f0e0), (0.1, 1.5, 0.45, 0.55, 0xf5f0e0), (0.55, 1.85, 0.35, 0.4, FLAG), (-0.35, 1.25, 0.3, 0.3, 0xf2c94a)):
        b.box((w, 0.05, h), (x, -0.08, z), col, None)


@prop
def statue_knight(b):
    b.box((1.5, 1.5, 0.7), (0, 0, 0.35), STONE_DARK, None, bevel=0.05)
    b.box((1.1, 1.1, 0.4), (0, 0, 0.9), STONE, None, bevel=0.05)
    for x in (-0.18, 0.18):
        b.box((0.26, 0.3, 1.0), (x, 0, 1.6), STONE, None, bevel=0.03)
    b.box((0.8, 0.45, 0.95), (0, 0, 2.55), WALL_TOP, None, bevel=0.05)
    b.ball(0.28, (0, 0, 3.3), WALL_TOP, None, segs=6, rings=4)
    b.box((0.1, 0.1, 0.2), (0, -0.24, 3.55), FLAG, None)
    b.seg((-0.5, -0.1, 2.0), (-0.5, -0.1, 3.9), 0.05, 0.03, STONE, None, segs=4)
    b.box((0.5, 0.1, 0.1), (-0.5, -0.1, 2.35), GOLD, None)
    b.box((0.1, 0.5, 0.7), (0.55, -0.1, 2.5), 0x4a5f94, None)


@prop
def flower_bed(b):
    b.cyl(1.15, 1.15, 0.3, (0, 0, 0.1), STONE, None, segs=8)
    b.cyl(1.0, 1.0, 0.3, (0, 0, 0.16), 0x5a3a2a, None, segs=8)
    for i in range(11):
        a = i * 2.4
        r = 0.2 + (i % 4) * 0.2
        b.ball(0.15, (math.cos(a) * r, math.sin(a) * r, 0.42), BLOOMS[i % len(BLOOMS)], None, segs=5, rings=3)
    b.ball(0.28, (0, 0, 0.4), LEAF, None, segs=5, rings=3)


@prop
def bunting(b):
    top = 3.2
    for x in (-3, 3):
        b.cyl(0.1, 0.12, top, (x, 0, top / 2), TIMBER, None, segs=5)
        b.ball(0.12, (x, 0, top + 0.05), GOLD, None, segs=4, rings=3)
    pts = [(-3 + 6 * i / 12, 0, top - 0.55 * math.sin(math.pi * i / 12)) for i in range(13)]
    for a, c in zip(pts, pts[1:]):
        b.seg(a, c, 0.025, 0.025, IRON, None, segs=3)
    flags = (FLAG, 0xf2c94a, 0x4a5f94, 0xfff1d6, 0x3f9a6a)
    for i, p in enumerate(pts[1:-1]):
        b.box((0.3, 0.03, 0.4), (p[0], 0, p[2] - 0.22), flags[i % len(flags)], None, taper=(0.5, 1.0), rot=(0, math.pi, 0))


@prop
def windmill(b):
    b.cyl(2.5, 2.5, 0.7, (0, 0, 0.3), STONE, None, segs=8)
    b.cyl(2.1, 1.5, 4.6, (0, 0, 2.7), CREAM, None, segs=8)
    for z in (1.6, 3.2):
        b.cyl(1.95 - z * 0.12, 1.95 - z * 0.12, 0.12, (0, 0, z), TIMBER, None, segs=8)
    b.cyl(1.8, 0.05, 2.0, (0, 0, 6.2), ROOF_RED, None, segs=8)
    b.box((0.9, 0.12, 1.6), (0, -2.0, 1.4), TIMBER, None)
    b.box((0.5, 0.1, 0.6), (0.9, -1.78, 3.4), LAMP, None, rot=(0, 0, 0.25))
    hub = (0, -1.55, 5.0)
    b.ball(0.32, hub, TIMBER, None, segs=6, rings=4)
    b.box((0.4, 0.8, 0.4), (0, -1.1, 5.0), TIMBER, None)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        d, p = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
        b.box((0.2, 0.1, 4.0), (hub[0] + d[0] * 2.0, hub[1] - 0.15, hub[2] + d[1] * 2.0), TIMBER, None, rot=(0, a, 0))
        b.box((0.95, 0.05, 2.4), (hub[0] + d[0] * 2.4 + p[0] * 0.5, hub[1] - 0.2, hub[2] + d[1] * 2.4 + p[1] * 0.5), SAIL, None, rot=(0, a, 0))


@prop
def elven_arch(b):
    r, base = 2.9, 3.0
    for s in (-1, 1):
        b.cyl(0.3, 0.22, base, (s * r, 0, base / 2), 0xf2ead8, None, segs=6)
        b.cyl(0.42, 0.42, 0.25, (s * r, 0, 0.12), STONE, None, segs=6)
        b.ball(0.2, (s * r, 0, 1.2), CYAN, None, segs=4, rings=3)
    pts = [(math.cos(math.pi * i / 8) * r, 0, base + math.sin(math.pi * i / 8) * r * 0.85) for i in range(9)]
    for a, c in zip(pts, pts[1:]):
        b.seg(a, c, 0.2, 0.2, 0xf2ead8, None, segs=5)
    for i, p in enumerate(pts[1:-1]):
        b.ball(0.32, (p[0], 0.05, p[2] + 0.12), LEAF if i % 2 else 0x6fbe4a, None, segs=5, rings=3)
    b.ball(0.3, (0, -0.05, base + r * 0.85 + 0.3), CYAN, None, segs=5, rings=3)


@prop
def fairy_ring(b):
    n = 9
    for i in range(n):
        a = i / n * math.tau
        x, y = math.cos(a) * 1.9, math.sin(a) * 1.9
        h = 0.3 + (i % 3) * 0.1
        b.cyl(0.05, 0.05, h, (x, y, h / 2), 0xe8f0f6, None, segs=4)
        b.cyl(0.2, 0.05, 0.12, (x, y, h + 0.04), CYAN if i % 2 else VIOLET, None, segs=5)
    for i in range(5):
        a = i * 1.7 + 0.4
        b.ball(0.07, (math.cos(a) * (0.4 + i * 0.25), math.sin(a) * (0.4 + i * 0.25), 0.7 + (i % 3) * 0.35), VIOLET, None, segs=4, rings=3)
    b.cyl(1.7, 1.7, 0.04, (0, 0, 0.05), 0x6fbe4a, None, segs=10)


@prop
def wisp(b):
    b.ball(0.2, (0, 0, 1.5), CYAN, None, segs=5, rings=4)
    for i, (x, z) in enumerate(((0.35, 1.25), (0.6, 1.0), (0.8, 0.8))):
        b.ball(0.13 - i * 0.03, (x, 0.1, z), VIOLET, None, segs=4, rings=3)


@prop
def witch_hut(b):
    for x in (-1.3, 1.3):
        for y in (-1.3, 1.3):
            b.seg((x * 1.15, y * 1.15, 0), (x, y, 1.7), 0.14, 0.12, TRUNK_DARK, None, segs=5)
    b.box((3.6, 3.6, 0.22), (0, 0, 1.7), PLANK_DARK, None, bevel=0.03)
    b.cyl(1.55, 1.45, 1.9, (0, 0, 2.75), 0x7a5a6a, None, segs=8)
    b.cyl(2.2, 0.05, 2.4, (0, 0, 4.9), 0x4a3a6a, None, segs=8, rot=(0.08, 0, 0))
    b.cyl(2.35, 2.35, 0.14, (0, 0, 3.75), 0x3a2a56, None, segs=8)
    b.box((0.8, 0.1, 1.3), (0, -1.5, 2.55), IRON, None)
    b.box((0.5, 0.08, 0.5), (0.95, -1.33, 3.05), 0x9a5bd0, None)
    for s in (-1, 1):
        b.seg((s * 0.5, -2.0, 0.1), (s * 0.5, -1.9, 1.6), 0.05, 0.05, TIMBER, None, segs=3)
    for z in (0.5, 0.9, 1.3):
        b.box((1.0, 0.08, 0.08), (0, -1.96, z), TIMBER, None)
    b.ball(0.42, (1.9, 0.6, 2.0), IRON, None, segs=6, rings=4)
    b.ball(0.2, (1.9, 0.6, 2.35), 0x6fbe4a, None, segs=4, rings=3)
    b.seg((0, 0.6, 5.9), (0, 0.6, 6.2), 0.04, 0.04, BONE, None, segs=3)
    b.ball(0.16, (0, 0.6, 6.25), BONE, None, segs=5, rings=3)
    b.seg((-1.9, -1.0, 1.9), (-1.9, -1.0, 2.7), 0.04, 0.04, IRON, None, segs=3)
    b.box((0.2, 0.2, 0.26), (-1.9, -1.0, 2.5), LAMP, None)


@prop
def mine_entrance(b):
    b.rock(2.4, (0, 1.4, 1.2), 0xb5754a, scale=(1.4, 1.0, 0.95), seed=121)
    b.rock(1.7, (-2.3, 0.4, 0.7), 0xa3683f, scale=(1.0, 1.0, 0.9), seed=122)
    b.rock(1.7, (2.3, 0.4, 0.7), 0xc08a5a, scale=(1.0, 1.0, 0.9), seed=123)
    b.box((2.0, 0.6, 2.1), (0, -0.4, 1.05), 0x1a141e, None)
    for x in (-1.15, 1.15):
        b.box((0.3, 0.3, 2.5), (x, -0.8, 1.25), TRUNK, None, bevel=0.03)
    b.box((2.9, 0.34, 0.3), (0, -0.8, 2.6), TRUNK_DARK, None)
    b.box((0.2, 0.2, 0.26), (1.3, -1.0, 2.0), LAMP, None)
    for y in (-1.5, -2.5, -3.5, -4.5):
        b.box((1.5, 0.18, 0.08), (0, y, 0.08), TRUNK_DARK, None)
    for x in (-0.55, 0.55):
        b.box((0.07, 4.2, 0.1), (x, -2.9, 0.16), IRON, None)


@prop
def rune_stone(b):
    b.box((1.0, 0.7, 2.4), (0, 0, 1.2), STONE, None, taper=(0.75, 0.8), bevel=0.08, rot=(0.03, 0.04, 0))
    b.box((1.1, 0.8, 0.4), (0, 0, 0.2), MOSS, None, bevel=0.06)
    b.box((0.18, 0.05, 0.7), (0, -0.33, 1.4), LAMP, None)
    b.box((0.5, 0.05, 0.14), (0, -0.33, 1.65), LAMP, None)
    b.box((0.4, 0.05, 0.12), (0, -0.33, 1.15), LAMP, None, rot=(0, 0.6, 0))


@prop
def rune_circle(b):
    b.cyl(5.2, 5.2, 0.14, (0, 0, 0.12), STONE, None, segs=14)
    b.cyl(4.2, 4.2, 0.14, (0, 0, 0.14), WALL_TOP, None, segs=14)
    b.cyl(1.2, 1.2, 0.14, (0, 0, 0.16), STONE_DARK, None, segs=8)
    for i in range(8):
        a = i / 8 * math.tau
        b.box((0.55, 0.22, 0.05), (math.cos(a) * 3.2, math.sin(a) * 3.2, 0.2), CYAN, None, rot=(0, 0, a + math.pi / 2))
        b.box((0.3, 0.3, 0.05), (math.cos(a) * 4.7, math.sin(a) * 4.7, 0.2), LAMP, None, rot=(0, 0, a + math.pi / 4))
    b.box((0.5, 0.5, 0.05), (0, 0, 0.24), LAMP, None, rot=(0, 0, math.pi / 4))
