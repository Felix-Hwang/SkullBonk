import math

import bmesh
from mathutils import Matrix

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
    b.box((0.14, 0.62, 0.14), (0, 0, 0), BONE, None, bevel=0.03)
    for y in (0.3, -0.3):
        for x in (0.08, -0.08):
            b.ball(0.1, (x, y, 0), BONE_SHADE if x > 0 else BONE, None, segs=6, rings=4)


def _gem(b, r, color):
    top = bmesh.new()
    bmesh.ops.create_cone(top, cap_ends=True, segments=6, radius1=r, radius2=r * 0.55, depth=r * 0.5)
    b._merge(top, Matrix.Translation((0, 0, r * 0.25)), color)
    bottom = bmesh.new()
    bmesh.ops.create_cone(bottom, cap_ends=True, segments=6, radius1=0.0, radius2=r, depth=r * 1.3)
    b._merge(bottom, Matrix.Translation((0, 0, -r * 0.65)), color)


@item
def gem_small(b):
    _gem(b, 0.26, 0x5fe0ff)


@item
def gem_big(b):
    _gem(b, 0.38, 0x9a5bd0)


@item
def guard_skull(b):
    b.box((0.46, 0.42, 0.38), (0, 0, 0.04), BONE, None, bevel=0.07)
    b.box((0.3, 0.14, 0.12), (0, -0.14, -0.17), BONE_SHADE, None, bevel=0.03)
    for s in (1, -1):
        b.box((0.13, 0.05, 0.12), (s * 0.1, -0.2, 0.05), DARK, None, bevel=0.01)
        b.ball(0.035, (s * 0.1, -0.235, 0.04), 0x5fd3b0, None, segs=6, rings=4)
    b.box((0.05, 0.04, 0.06), (0, -0.21, -0.05), DARK, None, rot=(0, 0.78, 0))
    for i in range(3):
        b.box((0.05, 0.04, 0.05), (-0.06 + i * 0.06, -0.215, -0.14), BONE, None)


@item
def heal_meat(b):
    b.rock(0.3, (0, 0, 0), 0xc0604a, scale=(1.2, 0.9, 0.85), seed=7, jitter=0.08)
    b.seg((0.25, 0, 0.05), (0.55, 0, 0.15), 0.06, 0.06, BONE, None, segs=5)
    for y in (0.06, -0.06):
        b.ball(0.07, (0.58, y, 0.16), BONE, None, segs=6, rings=4)


@item
def chest(b):
    b.box((0.9, 0.6, 0.5), (0, 0, 0.25), 0x9a6a3a, None, bevel=0.04)
    b.cyl(0.3, 0.3, 0.9, (0, 0, 0.5), 0xb07a44, None, rot=(0, math.pi / 2, 0), segs=8)
    for x in (-0.3, 0.3):
        b.box((0.08, 0.64, 0.5), (x, 0, 0.25), 0xf2b84b, None)
        b.cyl(0.32, 0.32, 0.08, (x, 0, 0.5), 0xf2b84b, None, rot=(0, math.pi / 2, 0), segs=8)
    b.box((0.16, 0.05, 0.2), (0, -0.325, 0.5), 0xf2b84b, None)


def build(coll_name="Pickups"):
    coll = lib.get_coll(coll_name, clear=True)
    out = {}
    for name, fn in ITEMS.items():
        b = lib.ColorBuilder(emissive=GLOW)
        fn(b)
        out[name] = b.to_object(name, coll)
    return out
