"""Forest, swamp and highland props. Registered into props.PROPS."""
import math

from props import BONE, MOSS, STONE, STONE_DARK, TRUNK, TRUNK_DARK, prop

CYAN, LAMP = 0x5fe0ff, 0xf2b84b
SAND, SAND_DARK, SAND_RED = 0xc08a5a, 0xa3683f, 0xb5754a
REED, REED_DARK, CATTAIL = 0x7a9a4a, 0x5f7a3a, 0x6b4a2a


@prop
def giant_mushroom(b):
    b.cyl(0.45, 0.6, 3.0, (0, 0, 1.5), 0xf1e2c4, None, segs=8)
    b.cyl(0.75, 0.75, 0.15, (0, 0, 2.2), 0xe6d2ae, None, segs=8)
    b.cyl(2.3, 0.9, 1.1, (0, 0, 3.45), 0xd0484a, None, segs=10)
    b.cyl(0.9, 0.3, 0.4, (0, 0, 4.15), 0xd0484a, None, segs=10)
    for i in range(7):
        a = i / 7 * math.tau + 0.3
        r = 1.35 + (i % 2) * 0.5
        b.box((0.32, 0.32, 0.1), (math.cos(a) * r, math.sin(a) * r, 3.65 + (2.3 - r) * 0.35), 0xfff1d6, None, rot=(0, 0, a))


@prop
def glow_mushroom(b):
    b.cyl(0.35, 0.45, 2.2, (0, 0, 1.1), 0xd8e4f0, None, segs=8)
    b.cyl(1.6, 0.6, 0.8, (0, 0, 2.5), 0x4a5fb0, None, segs=10)
    for i in range(6):
        a = i / 6 * math.tau
        b.box((0.22, 0.22, 0.1), (math.cos(a) * 1.0, math.sin(a) * 1.0, 2.85), CYAN, None, rot=(0, 0, a))
    for x, y in ((0.9, 0.4), (-0.7, -0.6)):
        b.cyl(0.08, 0.08, 0.5, (x, y, 0.25), 0xd8e4f0, None, segs=5)
        b.cyl(0.3, 0.1, 0.2, (x, y, 0.55), CYAN, None, segs=6)


@prop
def crystal_blue(b):
    b.rock(0.55, (0, 0, 0.15), STONE_DARK, scale=(1.3, 1.3, 0.6), seed=61)
    shards = ((0, 0, 2.0, 0, 0), (0.4, 0.1, 1.2, 0, 0.4), (-0.35, 0.25, 1.1, 0.25, -0.4), (0.05, -0.4, 0.9, -0.45, 0))
    for x, y, h, rx, ry in shards:
        b.cyl(0.25, 0.0, h, (x, y, h / 2), CYAN, None, segs=5, rot=(rx, ry, 0))


@prop
def menhir(b):
    b.box((0.9, 0.6, 2.8), (0, 0, 1.4), STONE, None, taper=(0.7, 0.8), bevel=0.08, rot=(0.04, 0.05, 0))
    b.box((0.95, 0.65, 0.5), (0, 0, 0.25), MOSS, None, bevel=0.06)
    b.box((0.3, 0.06, 0.5), (0, -0.31, 1.7), CYAN, None)
    b.box((0.4, 0.06, 0.08), (0, -0.31, 1.55), CYAN, None)


@prop
def reeds(b):
    spots = ((0, 0), (0.3, 0.2), (-0.25, 0.3), (0.15, -0.3), (-0.35, -0.15), (0.45, -0.1))
    for i, (x, y) in enumerate(spots):
        h = 1.0 + (i * 37 % 5) * 0.12
        col = REED if i % 2 else REED_DARK
        b.cyl(0.04, 0.02, h, (x, y, h / 2), col, None, rot=(x * 0.3, y * 0.3, 0), segs=4, soft=True)
        if i % 2 == 0:
            b.ball(0.06, (x + x * 0.15, y + y * 0.15, h + 0.05), CATTAIL, None, scale=(1, 1, 2.2), segs=5, rings=3)


@prop
def lantern(b):
    b.box((0.4, 0.4, 0.2), (0, 0, 0.1), STONE_DARK, None)
    b.box((0.1, 0.1, 2.2), (0, 0, 1.2), 0x3a3440, None)
    b.box((0.6, 0.08, 0.08), (0.25, 0, 2.25), 0x3a3440, None)
    b.box((0.3, 0.3, 0.4), (0.5, 0, 1.95), LAMP, None)
    b.cyl(0.25, 0.02, 0.25, (0.5, 0, 2.28), 0x3a3440, None, segs=4, rot=(0, 0, math.pi / 4))


@prop
def chapel_ruin(b):
    b.box((6.4, 9.4, 0.35), (0, 0, 0.17), STONE_DARK, None, bevel=0.05)
    walls = ((-2.9, -3.3, 3.2), (-2.9, -1.2, 2.0), (-2.9, 1.6, 2.8), (2.9, -3.0, 2.4), (2.9, 0.8, 3.4), (2.9, 3.4, 1.2))
    for x, y, h in walls:
        b.box((0.6, 1.9, h), (x, y, 0.35 + h / 2), STONE, None, bevel=0.05)
    b.box((6.4, 0.7, 4.4), (0, 4.4, 2.55), STONE, None, bevel=0.06)
    b.box((5.4, 0.7, 1.8), (0, 4.4, 5.6), STONE, None, taper=(0.15, 1.0))
    b.box((1.0, 0.75, 1.8), (0, 4.4, 3.6), 0x2a2236, None)
    b.box((0.18, 0.2, 1.2), (0, 4.0, 7.0), BONE, None)
    b.box((0.7, 0.2, 0.18), (0, 4.0, 7.2), BONE, None)
    b.box((2.2, 0.7, 2.0), (-1.9, -4.5, 1.35), STONE, None, bevel=0.05)
    b.box((1.4, 0.7, 1.1), (2.3, -4.5, 0.9), STONE, None, bevel=0.05)
    for x, y in ((-1.2, -1.0), (1.2, 1.4)):
        b.cyl(0.35, 0.35, 1.8, (x, y, 1.25), STONE, None, segs=6)
    for i, (x, y) in enumerate(((0.5, -2.0), (-0.8, 2.6), (1.8, -1.2), (-1.6, 0.3))):
        b.rock(0.35, (x, y, 0.4), STONE_DARK, seed=70 + i)
    b.box((1.2, 2.4, 0.5), (0, 2.6, 0.6), STONE_DARK, None, bevel=0.05)


@prop
def palisade(b):
    for i in range(8):
        x = -2.45 + i * 0.7
        h = 2.4 + (i * 13 % 4) * 0.15
        b.cyl(0.2, 0.2, h, (x, 0, h / 2), TRUNK if i % 2 else TRUNK_DARK, None, segs=6)
        b.cyl(0.2, 0.0, 0.5, (x, 0, h + 0.25), 0xc8a070, None, segs=6)
    for z in (0.7, 1.7):
        b.box((5.6, 0.14, 0.16), (0, -0.2, z), TRUNK_DARK, None)
    b.box((0.18, 0.18, 0.18), (0.3, -0.3, 2.0), BONE, None)


@prop
def watchtower(b):
    for x in (-1.2, 1.2):
        for y in (-1.2, 1.2):
            b.seg((x * 1.2, y * 1.2, 0), (x, y, 5.2), 0.14, 0.12, TRUNK, None, segs=5)
    b.seg((-1.4, -1.4, 0.5), (1.3, 1.3, 4.5), 0.07, 0.07, TRUNK_DARK, None, segs=4)
    b.seg((1.4, -1.4, 0.5), (-1.3, 1.3, 4.5), 0.07, 0.07, TRUNK_DARK, None, segs=4)
    b.box((3.2, 3.2, 0.2), (0, 0, 5.2), 0x8a5a3a, None, bevel=0.03)
    for s in (1, -1):
        b.box((3.2, 0.12, 0.8), (0, s * 1.55, 5.7), TRUNK, None)
        b.box((0.12, 3.2, 0.8), (s * 1.55, 0, 5.7), TRUNK, None)
    for x in (-1.4, 1.4):
        for y in (-1.4, 1.4):
            b.box((0.12, 0.12, 1.8), (x, y, 6.2), TRUNK, None)
    b.cyl(2.6, 0.05, 1.6, (0, 0, 7.8), 0xa8744a, None, segs=4, rot=(0, 0, math.pi / 4))
    b.box((0.3, 0.05, 0.4), (0.2, -1.62, 5.75), 0xe8506b, None)


@prop
def rock_arch(b):
    for s, seed in ((1, 81), (-1, 82)):
        b.rock(1.3, (s * 2.8, 0, 1.0), SAND_RED, scale=(1.0, 0.9, 1.3), seed=seed)
        b.rock(1.0, (s * 2.7, 0.1, 2.9), SAND, scale=(1.0, 0.9, 1.2), seed=seed + 10)
    for i, x in enumerate((-2.2, -0.8, 0.7, 2.1)):
        b.rock(0.95, (x, 0, 4.5 + (1.1 - abs(x) * 0.25)), SAND if i % 2 else SAND_DARK, scale=(1.2, 0.85, 0.75), seed=90 + i)
    b.rock(0.5, (1.0, -0.2, 5.9), MOSS, scale=(1.4, 1.0, 0.4), seed=99, jitter=0.1)


@prop
def rock_spire(b):
    b.rock(1.4, (0, 0, 0.6), SAND_DARK, scale=(1.1, 1.0, 0.6), seed=101)
    b.box((1.8, 1.6, 3.2), (0, 0, 2.2), SAND_RED, None, taper=(0.6, 0.65), bevel=0.1, rot=(0.05, 0, 0.3))
    b.box((1.1, 1.0, 2.2), (0.1, 0.05, 4.6), SAND, None, taper=(0.5, 0.5), bevel=0.08, rot=(-0.06, 0.04, 0.7))
    b.box((1.9, 1.7, 0.25), (0, 0, 2.0), SAND_DARK, None, rot=(0.05, 0, 0.3))
