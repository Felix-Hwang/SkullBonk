"""Castle and town props for the north-west region. Registered into props.PROPS."""
import math

from props import BONE, STONE, STONE_DARK, prop
from props_trim import door_lamp, window_trim

WALL, WALL_DARK, WALL_TOP = 0xb8b4c4, 0x8e8a9e, 0xc9c5d4
TIMBER, PLASTER = 0x5a3a2a, 0xeadfc6
ROOF_RED, ROOF_BLUE = 0xb8433a, 0x4a5f94
FLAG, GOLD = 0xc8323c, 0xe8c05a
WINDOW = 0xf2b84b
DARK = 0x2a2236


def merlons(b, length, z, y=0.0, depth=0.5, step=1.2, col=WALL_TOP):
    n = int(length / step)
    for i in range(n):
        x = -length / 2 + step * (i + 0.5)
        b.box((0.65, depth, 0.6), (x, y, z), col, None, bevel=0.03)


def flag(b, x, y, z, h=1.6, w=0.9, col=FLAG):
    b.seg((x, y, z), (x, y, z + h + 0.4), 0.05, 0.04, TIMBER, None, segs=5)
    b.box((w, 0.05, h * 0.55), (x + w / 2, y, z + h), col, None)
    b.box((0.22, 0.06, 0.22), (x + w / 2, y, z + h), GOLD, None, rot=(0, math.pi / 4, 0))


@prop
def castle_wall(b):
    b.box((6.0, 1.7, 0.5), (0, 0, 0.25), WALL_DARK, None, bevel=0.05)
    b.box((6.0, 1.5, 2.9), (0, 0, 1.9), WALL, None, bevel=0.06)
    for x in (-2.0, 0.0, 2.0):
        b.box((0.9, 0.06, 0.6), (x, -0.76, 1.9 + (x % 3) * 0.1), WALL_DARK, None)
    merlons(b, 6.0, 3.65, y=-0.5)
    merlons(b, 6.0, 3.65, y=0.5)


@prop
def castle_tower(b):
    b.cyl(2.2, 2.2, 0.6, (0, 0, 0.3), WALL_DARK, None, segs=8)
    b.cyl(1.9, 1.75, 6.0, (0, 0, 3.4), WALL, None, segs=8)
    b.cyl(2.2, 2.2, 0.5, (0, 0, 6.6), WALL_TOP, None, segs=8)
    for i in range(8):
        a = i / 8 * math.tau
        b.box((0.6, 0.6, 0.6), (math.cos(a) * 1.95, math.sin(a) * 1.95, 7.15), WALL_TOP, None, rot=(0, 0, a))
    b.cyl(2.0, 0.05, 2.8, (0, 0, 8.4), ROOF_RED, None, segs=8)
    for z in (2.6, 4.6):
        b.box((0.3, 0.1, 0.7), (0, -1.78, z), DARK, None)
    flag(b, 0, 0, 9.6, h=1.2, w=0.8)


@prop
def castle_gate(b):
    for s in (1, -1):
        b.box((1.9, 2.0, 5.2), (s * 2.9, 0, 2.6), WALL, None, bevel=0.06)
        b.box((2.2, 2.3, 0.6), (s * 2.9, 0, 5.4), WALL_TOP, None, bevel=0.04)
        for dx in (-0.55, 0.55):
            b.box((0.5, 0.5, 0.55), (s * 2.9 + dx, -0.85, 6.0), WALL_TOP, None)
        flag(b, s * 2.9 - 0.4, -1.2, 5.7, h=1.4, w=0.8)
    b.box((4.0, 2.0, 1.3), (0, 0, 4.55), WALL, None, bevel=0.05)
    merlons(b, 4.0, 5.5, y=-0.6)
    b.box((4.0, 0.3, 0.25), (0, -0.9, 3.95), WALL_DARK, None)
    for x in (-1.5, -0.75, 0.0, 0.75, 1.5):
        b.box((0.09, 0.09, 0.9), (x, -0.95, 3.45), 0x3a3440, None)
    b.box((0.7, 0.08, 0.7), (0, -1.03, 4.5), GOLD, None, rot=(0, math.pi / 4, 0))
    for x in (-1.7, 1.7):
        b.box((0.1, 0.1, 0.9), (x, -1.0, 2.6), 0x3a3440, None)
        b.box((0.24, 0.24, 0.32), (x, -1.0, 3.2), 0xff7a3a, None)


@prop
def castle_keep(b):
    b.box((9.6, 9.6, 0.6), (0, 0, 0.3), WALL_DARK, None, bevel=0.06)
    b.box((9.0, 9.0, 6.4), (0, 0, 3.8), WALL, None, bevel=0.08)
    for s in (1, -1):
        merlons(b, 9.0, 7.3, y=s * 4.25)
    for s in (1, -1):
        for y in (-3.4, -1.2, 1.2, 3.4):
            b.box((0.65, 0.5, 0.6), (s * 4.25, y, 7.3), WALL_TOP, None)
    b.box((4.2, 4.2, 5.0), (0, 0, 9.5), WALL, None, bevel=0.06)
    b.cyl(3.4, 0.05, 3.6, (0, 0, 13.8), ROOF_RED, None, segs=4, rot=(0, 0, math.pi / 4))
    flag(b, 0, 0, 15.4, h=1.4, w=1.0)
    for x in (-2.6, 2.6):
        b.box((1.2, 0.08, 3.2), (x, -4.53, 4.6), FLAG, None)
        b.box((0.4, 0.1, 0.4), (x, -4.58, 5.2), GOLD, None, rot=(0, math.pi / 4, 0))
    b.box((1.8, 0.2, 2.6), (0, -4.5, 1.9), TIMBER, None)
    b.cyl(0.9, 0.9, 0.2, (0, -4.5, 3.2), TIMBER, None, rot=(math.pi / 2, 0, 0), segs=8)
    for x in (-1.2, 1.2):
        b.box((0.4, 0.1, 0.8), (x, -2.12, 10.2), WINDOW, None)


def gable_roof(b, w, d, z, h, col, overhang=0.35):
    half = w / 2 + overhang
    slope = math.atan2(h, half)
    length = math.hypot(half, h)
    for s in (1, -1):
        b.box((length + 0.1, d + overhang * 2, 0.22), (s * half / 2, 0, z + h / 2), col, None, rot=(0, s * slope, 0))
    b.box((0.3, d + overhang * 2 + 0.05, 0.25), (0, 0, z + h + 0.05), TIMBER, None)
    b.box((w, d, h * 0.95), (0, 0, z + h * 0.475), PLASTER, None, taper=(0.03, 1.0))


def timber_frame(b, w, d, z0, h):
    for x in (-w / 2, w / 2):
        for y in (-d / 2, d / 2):
            b.box((0.2, 0.2, h), (x, y, z0 + h / 2), TIMBER, None)
    for y in (-d / 2 - 0.02, d / 2 + 0.02):
        b.box((w, 0.08, 0.16), (0, y, z0 + h - 0.08), TIMBER, None)
        b.box((w * 0.9, 0.08, 0.14), (0, y, z0 + h * 0.5), TIMBER, None, rot=(0, 0.45, 0))


@prop
def house_a(b):
    w, d, h = 4.2, 3.2, 2.5
    b.box((w + 0.3, d + 0.3, 0.3), (0, 0, 0.15), STONE_DARK, None, bevel=0.04)
    b.box((w, d, h), (0, 0, 0.3 + h / 2), PLASTER, None)
    timber_frame(b, w, d, 0.3, h)
    gable_roof(b, w, d, 0.3 + h, 1.8, ROOF_RED)
    b.box((0.9, 0.1, 1.6), (0.6, -d / 2 - 0.04, 1.1), TIMBER, None)
    b.box((0.7, 0.1, 0.6), (-1.1, -d / 2 - 0.04, 1.7), WINDOW, None)
    window_trim(b, -1.1, -d / 2 - 0.04, 1.7)
    door_lamp(b, 1.4, -d / 2 - 0.08, 1.4)
    b.box((0.6, 0.6, 1.6), (1.3, 0.6, 0.3 + h + 1.4), STONE, None, bevel=0.04)


@prop
def house_b(b):
    w, d = 3.2, 3.0
    b.box((w + 0.3, d + 0.3, 0.3), (0, 0, 0.15), STONE_DARK, None, bevel=0.04)
    b.box((w, d, 2.2), (0, 0, 1.4), STONE, None, bevel=0.04)
    b.box((w + 0.5, d + 0.5, 2.1), (0, 0, 3.55), PLASTER, None)
    timber_frame(b, w + 0.5, d + 0.5, 2.5, 2.1)
    gable_roof(b, w + 0.5, d + 0.5, 4.6, 2.0, ROOF_BLUE)
    b.box((0.9, 0.1, 1.7), (0, -d / 2 - 0.04, 1.15), TIMBER, None)
    for x in (-0.9, 0.9):
        b.box((0.55, 0.1, 0.6), (x, -d / 2 - 0.3, 3.6), WINDOW, None)
        window_trim(b, x, -d / 2 - 0.3, 3.6)
    b.box((0.4, 0.06, 0.6), (1.35, -d / 2 - 0.5, 2.6), FLAG, None)
    door_lamp(b, 0.75, -d / 2 - 0.08, 1.5)


@prop
def market_stall(b):
    for x in (-1.5, 1.5):
        for y in (-1.0, 1.0):
            b.box((0.16, 0.16, 2.4), (x, y, 1.2), TIMBER, None)
    b.box((3.2, 1.4, 0.9), (0, -0.2, 0.45), 0x8a5a3a, None, bevel=0.03)
    for i in range(6):
        col = FLAG if i % 2 == 0 else PLASTER
        b.box((0.55, 2.6, 0.08), (-1.375 + i * 0.55, -0.2, 2.55), col, None, rot=(0.25, 0, 0))
    goods = ((-1.0, 0xd0484a), (-0.3, 0x6cc04a), (0.4, 0xf2c94a), (1.1, 0xd07a3a))
    for x, col in goods:
        for k in range(3):
            b.ball(0.13, (x + (k - 1) * 0.18, -0.45, 1.0 + (k % 2) * 0.1), col, None, segs=6, rings=4)
    b.box((0.7, 0.5, 0.5), (1.9, 0.4, 0.25), 0x8a5a3a, None, bevel=0.03)


@prop
def well(b):
    b.cyl(1.0, 1.0, 0.9, (0, 0, 0.45), STONE, None, segs=10)
    b.cyl(0.74, 0.74, 0.03, (0, 0, 0.93), 0x2a4a6a, None, segs=10)
    for i in range(10):
        t = i / 10 * math.tau
        b.box((0.3, 0.2, 0.14), (math.cos(t) * 0.88, math.sin(t) * 0.88, 0.97), STONE, None, rot=(0, 0, t + math.pi / 2))
    for x in (-0.85, 0.85):
        b.box((0.16, 0.16, 2.2), (x, 0, 1.6), TIMBER, None)
    b.box((1.9, 0.12, 0.12), (0, 0, 2.2), TIMBER, None)
    for s in (1, -1):
        b.box((1.6, 1.0, 0.1), (0, s * 0.4, 2.85), ROOF_RED, None, rot=(s * 0.55, 0, 0))
    b.cyl(0.18, 0.15, 0.3, (0.1, 0, 1.6), 0x8a5a3a, None, segs=6)


@prop
def banner(b):
    b.box((0.6, 0.6, 0.3), (0, 0, 0.15), STONE_DARK, None, bevel=0.03)
    b.box((0.14, 0.14, 4.0), (0, 0, 2.1), TIMBER, None)
    b.box((1.2, 0.1, 0.1), (0, 0, 3.9), TIMBER, None)
    b.box((1.0, 0.06, 1.9), (0, -0.02, 2.9), FLAG, None)
    b.box((0.36, 0.08, 0.36), (0, -0.06, 3.1), GOLD, None, rot=(0, math.pi / 4, 0))
    b.box((1.0, 0.07, 0.12), (0, -0.03, 1.95), GOLD, None)
    b.box((0.2, 0.2, 0.2), (0, 0, 4.2), BONE, None, rot=(0, 0, math.pi / 4))
