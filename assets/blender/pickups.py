import math

import builders
import lib

GLOW = (0x5fe0ff, 0x9a5bd0, 0x5fd3b0, 0xf2b84b)
BONE, BONE_SHADE, DARK = 0xf1e7cf, 0xd8c8a4, 0x241a2c

ITEMS = {}


def item(fn):
    ITEMS[fn.__name__] = fn
    return fn


@item
def bone(b):
    # thrown projectile: centred, long axis along Blender Y (glTF -Z)
    b.tube([(0, -0.31, 0), (0, -0.12, 0), (0, 0.12, 0), (0, 0.31, 0)], [0.06, 0.075, 0.075, 0.06], BONE, None, sides=5, rough=0.06)
    for y in (0.3, -0.3):
        for x in (0.085, -0.085):
            b.ball(0.1, (x, y, 0), BONE_SHADE if x > 0 else BONE, None, detail=0, rough=0.1)


def _gem(b, r, color, light):
    h = r * 2.4
    girdle = h * 0.12
    b.tube([(0, 0, -h / 2), (0, 0, -h * 0.18), (0, 0, girdle)], [0.0, r, r * 0.9], color, None, sides=6, rough=0.05)
    b.tube([(0, 0, girdle), (0, 0, h / 2)], [r * 0.9, 0.0], light, None, sides=6, rough=0.05)


@item
def gem_small(b):
    _gem(b, 0.26, 0x5fe0ff, 0xb8f4ff)


@item
def gem_big(b):
    _gem(b, 0.38, 0x9a5bd0, 0xd0a8f0)


@item
def guard_skull(b):
    b.ball(0.26, (0, 0.02, 0.06), BONE, None, scale=(1.0, 1.0, 0.95), detail=1, rough=0.08)
    b.ball(0.15, (0, -0.12, -0.14), BONE_SHADE, None, scale=(1.1, 0.85, 0.75), detail=0, rough=0.08)
    for s in (1, -1):
        b.disc(0.07, (s * 0.1, -0.215, 0.07), DARK, None, normal=(0, -1, 0), scale=(1, 1.15), segs=6)
        b.ball(0.03, (s * 0.1, -0.225, 0.07), 0x5fd3b0, None, detail=0, rough=0.0)
    b.gem(0.035, 0.1, (0, -0.225, -0.01), DARK, None, rot=(math.pi / 2, 0, 0), sides=3)
    for x in (-0.06, 0.0, 0.06):
        b.gem(0.03, 0.08, (x, -0.2, -0.2), BONE, None, rot=(math.pi, 0, 0), sides=3, rough=0.0)


@item
def heal_meat(b):
    b.rock(0.3, (0, 0, 0), 0xc0604a, scale=(1.2, 0.9, 0.85), seed=7, jitter=0.1, detail=1)
    b.rock(0.2, (-0.05, -0.05, 0.12), 0xd8806a, scale=(1.1, 0.8, 0.6), seed=8, jitter=0.1, detail=0)
    b.tube([(0.25, 0, 0.05), (0.42, 0, 0.1), (0.55, 0, 0.15)], [0.065, 0.055, 0.05], BONE, None, sides=5)
    for y in (0.06, -0.06):
        b.ball(0.07, (0.58, y, 0.16), BONE, None, detail=0, rough=0.1)


@item
def chest(b):
    b.box((0.9, 0.6, 0.5), (0, 0, 0.25), 0x9a6a3a, None, rough=0.03)
    b.cyl(0.3, 0.3, 0.9, (0, 0, 0.5), 0xb07a44, None, rot=(0, math.pi / 2, 0), segs=8, rings=2)
    for x in (-0.3, 0.3):
        b.box((0.08, 0.64, 0.5), (x, 0, 0.25), 0xf2b84b, None)
        b.cyl(0.32, 0.32, 0.08, (x, 0, 0.5), 0xf2b84b, None, rot=(0, math.pi / 2, 0), segs=8, rings=2)
    b.gem(0.07, 0.2, (0, -0.33, 0.5), 0xf2b84b, None, rot=(math.pi / 2, 0, 0), sides=4)
    for x, y in ((-0.4, -0.25), (0.4, -0.25), (-0.4, 0.25), (0.4, 0.25)):
        b.ball(0.06, (x, y, 0.04), 0x6a4a28, None, detail=0, rough=0.08)


def build(coll_name="Pickups"):
    coll = lib.get_coll(coll_name, clear=True)
    out = {}
    for name, fn in ITEMS.items():
        b = builders.ColorBuilder(emissive=GLOW)
        fn(b)
        out[name] = b.to_object(name, coll)
    return out
