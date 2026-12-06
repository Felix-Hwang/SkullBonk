"""Ground cover: grass tufts, flower patches and pebbles, all under 0.4 m. Registered into props.PROPS; the map
bakes them into separate Cover_* meshes so the game can hide them on weak devices."""
import math

from props import prop

PETALS = {"white": 0xffffff, "red": 0xf2503c, "pink": 0xf28ab0, "yellow": 0xffd23f, "blue": 0x7a9af0, "violet": 0xb48ae8, "orange": 0xff8a2a}
GRASS = {"tuft_a": (0x5cc044, 0x7ad04e), "tuft_dark": (0x2f8a48, 0x3fa05a), "tuft_dry": (0xc4b050, 0xd8c460),
         "tuft_swamp": (0x5f7a3a, 0x72903f)}


def blades(b, base, tip, count=3, spread=0.2, height=0.75):
    for i in range(count):
        a = i / count * math.tau + 0.5
        x, y = math.cos(a) * spread, math.sin(a) * spread
        b.seg((x * 0.5, y * 0.5, 0), (x * 2.0, y * 2.0, height * (0.8 + 0.2 * (i % 2))), 0.09, 0.0, base if i % 2 else tip,
              None, segs=3)


def make_tuft(name, base, tip):
    def build(b):
        blades(b, base, tip)
    build.__name__ = name
    return prop(build)


for _name, (_a, _b) in GRASS.items():
    make_tuft(_name, _a, _b)


def flower(b, x, y, col, h=0.42):
    b.seg((x, y, 0), (x, y, h), 0.025, 0.02, 0x3f8a3a, None, segs=3)
    b.disc(0.19, (x, y, h + 0.01), col, None, normal=(0, 0, 1), segs=5)
    b.disc(0.07, (x, y, h + 0.03), 0xf2a81c, None, normal=(0, 0, 1), segs=3)


def make_patch(color, hexcol):
    def build(b):
        for x, y in ((0, 0), (0.32, 0.18), (-0.24, 0.28)):
            flower(b, x, y, hexcol)
        blades(b, 0x4fb040, 0x68c850, count=2, spread=0.14, height=0.55)
    build.__name__ = f"flowers_{color}"
    return prop(build)


for _color, _hex in PETALS.items():
    make_patch(_color, _hex)


@prop
def flowers_mixed(b):
    for (x, y), col in zip(((0, 0), (0.35, 0.2), (-0.3, 0.3), (0.1, -0.35)),
                           (0xffffff, 0xf2503c, 0xffd23f, 0xf28ab0)):
        flower(b, x, y, col)
    blades(b, 0x4fb040, 0x68c850, count=2, spread=0.16, height=0.55)


@prop
def pebbles(b):
    for x, y, r, col in ((0, 0, 0.16, 0x9a9db0), (0.28, 0.12, 0.11, 0x84879c)):
        b.cyl(r, r * 0.75, 0.1, (x, y, 0.04), col, None, segs=4)
