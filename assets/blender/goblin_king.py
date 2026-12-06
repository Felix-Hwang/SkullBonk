import math

import lib

K = 2.4  # designed at goblin scale, then enlarged


def s3(v):
    return tuple(c * K for c in v)


class Scaled:
    """Forwards Builder calls with every length multiplied by K."""

    def __init__(self, builder):
        self.b = builder

    def box(self, size, loc, mat, bone, rot=(0, 0, 0), bevel=0.0, taper=None, **shade):
        self.b.box(s3(size), s3(loc), mat, bone, rot=rot, bevel=bevel * K, taper=taper, **shade)

    def seg(self, a, b, r1, r2, mat, bone, segs=8):
        self.b.seg(s3(a), s3(b), r1 * K, r2 * K, mat, bone, segs=segs, soft=True)

    def ball(self, r, loc, mat, bone, segs=10, rings=7):
        self.b.ball(r * K, s3(loc), mat, bone, segs=segs, rings=rings)

    def eyes(self, loc, gap, size, cols, bone):
        lib.eyes(self.b, s3(loc), gap * K, size * K, cols, bone, look=(0.05, -0.1), segs=10)

    def blush(self, loc, gap, size, mat, bone):
        lib.blush(self.b, s3(loc), gap * K, size * K, mat, bone)

    def cyl(self, r1, r2, d, loc, mat, bone, rot=(0, 0, 0), segs=6):
        self.b.cyl(r1 * K, r2 * K, d * K, s3(loc), mat, bone, rot=rot, segs=segs)


def materials():
    m = lib.make_mat
    return dict(
        skin=m("GB_Skin", 0x6cc04a), skin2=m("GB_SkinDark", 0x4a8a34), belly=m("GK_Belly", 0x8fd468, 0.8),
        gold=m("GK_Gold", 0xf2b84b, 0.35), gem=m("GK_Gem", 0xe8506b, 0.3, emit=1.5),
        cape=m("GK_Cape", 0xb8304a), cape2=m("GK_CapeInner", 0x6a2a6e), fur=m("GK_Fur", 0xe8dcc0, 0.95),
        eye=m("GK_Eye", 0xff5a6e, 0.4, emit=2.5), dark=m("GB_Dark", 0x241a2c), tooth=m("GB_Tooth", 0xfff1d6, 0.6),
        sclera=m("GK_Sclera", 0xffffff, 0.5), shine=m("GK_Shine", 0xffffff, 0.3, emit=1.0), blush=m("GK_Blush", 0xff8aa6),
        wood=m("GB_Wood", 0x7a4a3a), belt=m("GB_Belt", 0x4a3226, 0.7), metal=m("GB_Metal", 0x9ea1b4, 0.4),
        ear=m("GB_EarInner", 0xd9707a),
    )


def bone_spec():
    spec = [
        ("root", (0, 0, 0), (0, 0.3, 0), None),
        ("hips", s3((0, 0, 0.42)), s3((0, 0, 0.6)), "root"),
        ("spine", s3((0, 0, 0.6)), s3((0, 0, 0.98)), "hips"),
        ("head", s3((0, -0.05, 1.02)), s3((0, -0.05, 1.6)), "spine"),
        ("jaw", s3((0, 0, 1.1)), s3((0, -0.3, 1.06)), "head"),
        ("cape", s3((0, 0.3, 1.0)), s3((0, 0.36, 0.3)), "spine"),
    ]
    for s, n in ((1, "L"), (-1, "R")):
        spec += [
            (f"ear.{n}", s3((s * 0.3, -0.02, 1.28)), s3((s * 0.62, 0.04, 1.2)), "head"),
            (f"upperarm.{n}", s3((s * 0.42, -0.02, 0.94)), s3((s * 0.52, -0.02, 0.68)), "spine"),
            (f"forearm.{n}", s3((s * 0.52, -0.02, 0.68)), s3((s * 0.55, -0.08, 0.44)), f"upperarm.{n}"),
            (f"hand.{n}", s3((s * 0.55, -0.08, 0.44)), s3((s * 0.56, -0.1, 0.32)), f"forearm.{n}"),
            (f"thigh.{n}", s3((s * 0.18, 0, 0.42)), s3((s * 0.2, 0, 0.22)), "hips"),
            (f"shin.{n}", s3((s * 0.2, 0, 0.22)), s3((s * 0.2, 0.02, 0.07)), f"thigh.{n}"),
            (f"foot.{n}", s3((s * 0.2, 0.02, 0.07)), s3((s * 0.2, -0.2, 0.03)), f"shin.{n}"),
        ]
    return spec


def body(B, M):
    B.box((0.8, 0.66, 0.5), (0, 0.02, 0.68), M['skin'], "spine", bevel=0.1, taper=(0.85, 0.85))
    B.box((0.56, 0.12, 0.36), (0, -0.31, 0.64), M['belly'], "spine", bevel=0.06)
    B.box((0.74, 0.5, 0.18), (0, 0.02, 0.94), M['skin'], "spine", bevel=0.06)
    B.box((0.86, 0.66, 0.12), (0, 0.0, 0.5), M['belt'], "hips", bevel=0.04)
    B.box((0.22, 0.06, 0.16), (0, -0.34, 0.5), M['gold'], "hips", bevel=0.02)
    B.box((0.36, 0.06, 0.26), (0, -0.3, 0.34), M['cape'], "hips", bevel=0.01)
    B.box((0.7, 0.56, 0.16), (0, 0.0, 0.42), M['belt'], "hips", bevel=0.04)
    for i in range(8):
        a = i / 8 * math.tau
        B.box((0.24, 0.2, 0.16), (math.sin(a) * 0.34, -math.cos(a) * 0.28 + 0.03, 1.02), M['fur'], "spine", rot=(0, 0, a), bevel=0.05)
    B.box((0.86, 0.07, 0.76), (0, 0.34, 0.62), M['cape'], "cape", bevel=0.02, taper=(0.75, 1))
    B.box((0.82, 0.04, 0.72), (0, 0.30, 0.63), M['cape2'], "cape", taper=(0.75, 1))
    B.box((0.88, 0.09, 0.06), (0, 0.34, 0.25), M['gold'], "cape")
    for x in (-0.3, -0.1, 0.1, 0.3):
        B.cyl(0.05, 0.0, 0.14, (x, 0.34, 0.18), M['gold'], "cape", rot=(math.pi, 0, 0), segs=4)
    B.cyl(0.1, 0.0, 0.3, (0, 0.38, 0.9), M['gem'], "cape", rot=(math.pi / 2, 0, 0), segs=4)


def head(B, M):
    B.box((0.6, 0.52, 0.46), (0, -0.05, 1.27), M['skin'], "head", bevel=0.1, taper=(0.9, 0.9))
    B.box((0.6, 0.1, 0.08), (0, -0.31, 1.37), M['skin2'], "head", bevel=0.03)
    B.eyes((0.14, -0.322, 1.27), 0.14, 0.075, (M['sclera'], M['eye'], M['shine']), "head")
    for s in (1, -1):
        B.box((0.24, 0.07, 0.07), (s * 0.14, -0.335, 1.37), M['dark'], "head", rot=(0, s * -0.45, 0))
        B.box((0.05, 0.05, 0.2), (s * 0.2, -0.33, 1.12), M['tooth'], "jaw", rot=(0.0, s * 0.12, 0))
    B.box((0.16, 0.22, 0.16), (0, -0.37, 1.19), M['skin2'], "head", bevel=0.05, taper=(0.7, 0.7))
    B.box((0.42, 0.06, 0.04), (0, -0.3, 1.11), M['dark'], "head")
    B.box((0.52, 0.36, 0.16), (0, -0.14, 1.06), M['skin'], "jaw", bevel=0.05)
    for s in (1, -1):
        B.box((0.07, 0.05, 0.16), (s * 0.16, -0.31, 1.16), M['tooth'], "jaw", rot=(0, s * 0.2, 0))
    B.box((0.5, 0.44, 0.12), (0, -0.05, 1.53), M['gold'], "head", bevel=0.02)
    for x, y in ((0, -0.22), (0.2, -0.18), (-0.2, -0.18), (0.24, 0.08), (-0.24, 0.08)):
        B.cyl(0.07, 0.0, 0.2, (x, y - 0.03, 1.68), M['gold'], "head", segs=4)
    for x in (-0.14, 0, 0.14):
        B.box((0.07, 0.04, 0.07), (x, -0.29, 1.53), M['gem'], "head", rot=(0, 0.78, 0))
    for s, n in ((1, "L"), (-1, "R")):
        B.box((0.36, 0.06, 0.2), (s * 0.46, 0.0, 1.26), M['skin'], f"ear.{n}", rot=(0, s * 0.25, s * -0.15), bevel=0.02)
        B.box((0.28, 0.03, 0.11), (s * 0.45, -0.03, 1.26), M['ear'], f"ear.{n}", rot=(0, s * 0.25, s * -0.15))
        B.cyl(0.05, 0.05, 0.025, (s * 0.56, -0.04, 1.14), M['gold'], f"ear.{n}", rot=(math.pi / 2, 0, 0), segs=6)


def limbs(B, M):
    for s, n in ((1, "L"), (-1, "R")):
        B.ball(0.12, (s * 0.42, -0.02, 0.94), M['skin'], f"upperarm.{n}", segs=6, rings=4)
        B.box((0.3, 0.3, 0.12), (s * 0.44, 0.0, 1.02), M['gold'], f"upperarm.{n}", bevel=0.03)
        B.cyl(0.08, 0.0, 0.26, (s * 0.46, 0.0, 1.2), M['gold'], f"upperarm.{n}", segs=4)
        B.cyl(0.05, 0.0, 0.16, (s * 0.58, 0.0, 1.1), M['gold'], f"upperarm.{n}", rot=(0, s * 1.2, 0), segs=4)
        B.seg((s * 0.42, -0.02, 0.92), (s * 0.52, -0.02, 0.68), 0.1, 0.085, M['skin'], f"upperarm.{n}")
        B.seg((s * 0.52, -0.02, 0.7), (s * 0.55, -0.08, 0.46), 0.09, 0.1, M['skin'], f"forearm.{n}")
        B.box((0.22, 0.18, 0.1), (s * 0.54, -0.06, 0.56), M['gold'], f"forearm.{n}", bevel=0.02)
        B.box((0.2, 0.2, 0.17), (s * 0.555, -0.09, 0.38), M['skin2'], f"hand.{n}", bevel=0.04)
        B.seg((s * 0.18, 0, 0.44), (s * 0.2, 0, 0.24), 0.12, 0.1, M['skin'], f"thigh.{n}")
        B.seg((s * 0.2, 0, 0.25), (s * 0.2, 0.02, 0.07), 0.09, 0.085, M['skin2'], f"shin.{n}")
        B.box((0.23, 0.34, 0.09), (s * 0.2, -0.06, 0.045), M['skin2'], f"foot.{n}", bevel=0.03)
        B.box((0.22, 0.22, 0.06), (s * 0.2, 0.0, 0.2), M['fur'], f"shin.{n}", bevel=0.02)


def club(B, M):
    hx, hy, hz = -0.555, -0.09, 0.38
    B.seg((hx, hy + 0.04, hz - 0.08), (hx, hy - 0.3, hz + 0.62), 0.045, 0.05, M['wood'], "hand.R")
    B.box((0.26, 0.26, 0.44), (hx, hy - 0.38, hz + 0.82), M['wood'], "hand.R", rot=(-0.45, 0, 0), bevel=0.05, taper=(1.2, 1.2))
    B.box((0.3, 0.3, 0.06), (hx, hy - 0.31, hz + 0.66), M['metal'], "hand.R", rot=(-0.45, 0, 0))
    B.box((0.3, 0.3, 0.06), (hx, hy - 0.43, hz + 0.92), M['metal'], "hand.R", rot=(-0.45, 0, 0))
    for dx, dz in ((0.16, 0.78), (-0.16, 0.78), (0.16, 0.95), (-0.16, 0.95)):
        B.cyl(0.04, 0.0, 0.14, (hx + dx, hy - 0.38, hz + dz), M['metal'], "hand.R", rot=(0, math.copysign(math.pi / 2, dx), 0), segs=4)
    B.cyl(0.05, 0.0, 0.16, (hx, hy - 0.52, hz + 1.1), M['metal'], "hand.R", rot=(-0.45, 0, 0), segs=4)


def build(coll_name="GoblinKing"):
    coll = lib.get_coll(coll_name, clear=True)
    M = materials()
    spec = bone_spec()
    raw = lib.Builder([b[0] for b in spec], list(M.values()))
    B = Scaled(raw)
    body(B, M)
    head(B, M)
    limbs(B, M)
    club(B, M)
    mesh = raw.to_object("GoblinKing_Mesh", coll)
    arm = lib.make_armature("GoblinKing", spec, coll)
    lib.bind(mesh, arm)
    return arm, mesh
