import math

import builders
import lib
import paint

K = 2.4  # designed at goblin scale, then enlarged


def s3(v):
    return tuple(c * K for c in v)


class Scaled:
    """Forwards Builder calls with every length multiplied by K."""

    def __init__(self, builder):
        self.b = builder

    def box(self, size, loc, mat, bone, rot=(0, 0, 0), taper=None, **shade):
        self.b.box(s3(size), s3(loc), mat, bone, rot=rot, taper=taper, **shade)

    def seg(self, a, b, r1, r2, mat, bone, segs=8):
        self.b.seg(s3(a), s3(b), r1 * K, r2 * K, mat, bone, segs=segs)

    def ball(self, r, loc, mat, bone, scale=(1, 1, 1), detail=1, rot=(0, 0, 0), rough=0.12):
        self.b.ball(r * K, s3(loc), mat, bone, scale=scale, detail=detail, rot=rot, rough=rough)

    def tube(self, points, radii, mat, bone, sides=5, **kw):
        self.b.tube([s3(p) for p in points], [r * K for r in radii], mat, bone, sides=sides, **kw)

    def lathe(self, profile, loc, mat, bone, sides=7, **kw):
        self.b.lathe([(r * K, z * K) for r, z in profile], s3(loc), mat, bone, sides=sides, **kw)

    def prism(self, outline, thickness, loc, mat, bone, **kw):
        self.b.prism([(x * K, z * K) for x, z in outline], thickness * K, s3(loc), mat, bone, **kw)

    def gem(self, radius, height, loc, mat, bone, **kw):
        self.b.gem(radius * K, height * K, s3(loc), mat, bone, **kw)

    def eyes(self, loc, gap, size, cols, bone):
        builders.eyes(self.b, s3(loc), gap * K, size * K, cols, bone, look=(0.05, -0.1), segs=10)

    def blush(self, loc, gap, size, mat, bone):
        builders.blush(self.b, s3(loc), gap * K, size * K, mat, bone)

    def cyl(self, r1, r2, d, loc, mat, bone, rot=(0, 0, 0), segs=6, **kw):
        self.b.cyl(r1 * K, r2 * K, d * K, s3(loc), mat, bone, rot=rot, segs=segs, **kw)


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
    B.ball(0.44, (0, 0.02, 0.7), M['skin'], "spine", scale=(1.05, 0.85, 0.9), detail=2, rough=0.1)
    B.ball(0.3, (0, -0.2, 0.62), M['belly'], "spine", scale=(1.0, 0.7, 1.0), detail=1, rough=0.1)
    B.ball(0.3, (0, 0.04, 0.97), M['skin'], "spine", scale=(1.6, 0.9, 0.6), detail=1, rough=0.1)
    B.lathe([(0.4, 0.46), (0.43, 0.5), (0.42, 0.56)], (0, 0, 0), M['belt'], "hips", sides=9)
    B.prism([(-0.13, 0.08), (0.13, 0.08), (0.15, -0.08), (0, -0.14), (-0.15, -0.08)], 0.05, (0, -0.4, 0.51), M['gold'], "hips")
    B.ball(0.05, (0, -0.44, 0.51), M['gem'], "hips", detail=0, rough=0.05)
    for x, h in ((-0.2, 0.2), (-0.07, 0.26), (0.07, 0.24), (0.2, 0.18)):
        B.prism([(-0.08, 0), (0.08, 0), (0.0, -h)], 0.03, (x, -0.34 + abs(x) * 0.3, 0.46), M['cape'], "hips", taper=0.7)
        B.prism([(-0.08, 0), (0.08, 0), (0.0, -0.03)], 0.04, (x, -0.345 + abs(x) * 0.3, 0.46 - h + 0.03), M['gold'], "hips")
    for i in range(9):
        a = i / 9 * math.tau
        B.ball(0.1, (math.sin(a) * 0.33, -math.cos(a) * 0.27 + 0.03, 1.03), M['fur'], "spine", scale=(1, 1, 0.7), detail=1, rough=0.16)
    wave = [(-0.4, 0.0), (0.4, 0.0), (0.46, -0.3), (0.38, -0.52), (0.22, -0.46), (0.1, -0.64), (-0.04, -0.5), (-0.2, -0.66), (-0.32, -0.5), (-0.44, -0.34)]
    B.prism(wave, 0.07, (0, 0.34, 1.0), M['cape'], "cape", taper=0.9, rough=0.03)
    B.prism([(x * 0.9, z * 0.95) for x, z in wave], 0.04, (0, 0.295, 1.0), M['cape2'], "cape", taper=0.9)
    B.prism([(-0.4, -0.5), (0.4, -0.5), (0.36, -0.58), (-0.36, -0.58)], 0.08, (0, 0.34, 1.0), M['gold'], "cape")
    for x in (-0.3, -0.1, 0.1, 0.3):
        B.gem(0.05, 0.14, (x, 0.34, 0.32), M['gold'], "cape", rot=(math.pi, 0, 0), sides=4)
    B.gem(0.1, 0.3, (0, 0.38, 0.9), M['gem'], "cape", rot=(math.pi / 2, 0, 0), sides=4)


def head(B, M):
    B.ball(0.31, (0, -0.05, 1.27), M['skin'], "head", scale=(1.1, 1.0, 0.94), detail=2, rough=0.1)
    B.ball(0.16, (0, -0.28, 1.17), M['skin2'], "head", scale=(1.3, 0.9, 0.85), detail=1, rough=0.1)
    B.tube([(0, -0.3, 1.3), (0, -0.4, 1.2), (0, -0.46, 1.16)], [0.08, 0.075, 0.0], M['skin2'], "head", sides=5, rough=0.06)
    B.eyes((0.14, -0.322, 1.27), 0.14, 0.075, (M['sclera'], M['eye'], M['shine']), "head")
    for s in (1, -1):
        B.tube([(s * 0.04, -0.335, 1.37), (s * 0.15, -0.33, 1.4), (s * 0.27, -0.28, 1.35)], [0.035, 0.04, 0.025], M['dark'], "head", sides=4)
        B.ball(0.08, (s * 0.2, -0.27, 1.17), M['skin'], "head", detail=0, rough=0.1)
        B.prism([(0, 0), (s * 0.04, 0.0), (s * 0.03, 0.2)], 0.05, (s * 0.2, -0.33, 1.0), M['tooth'], "jaw", taper=0.5)
    B.ball(0.25, (0, -0.14, 1.06), M['skin'], "jaw", scale=(1.15, 0.9, 0.5), detail=1, rough=0.1)
    B.box((0.4, 0.05, 0.03), (0, -0.3, 1.12), M['dark'], "head")
    B.lathe([(0.26, 1.5), (0.28, 1.55), (0.25, 1.6)], (0, -0.05, 0), M['gold'], "head", sides=9)
    for i in range(7):
        a = math.pi * (0.1 + 0.8 * i / 6) + math.pi
        h = 0.26 if i % 2 == 0 else 0.18
        B.gem(0.06, h, (math.cos(a) * 0.27, -0.05 + math.sin(a) * 0.27, 1.6 + h / 2), M['gold'], "head", sides=4)
    for x in (-0.14, 0, 0.14):
        B.gem(0.04, 0.09, (x, -0.31, 1.56), M['gem'], "head", sides=4)
    for s, n in ((1, "L"), (-1, "R")):
        outline = [(0, -0.09), (0.22, -0.11), (0.38, 0.0), (0.2, 0.11), (0, 0.09)]
        B.prism([(s * x, z) for x, z in outline], 0.04, (s * 0.3, 0.0, 1.27), M['skin'], f"ear.{n}", taper=0.4)
        B.prism([(s * x * 0.8, z * 0.55) for x, z in outline], 0.02, (s * 0.31, -0.03, 1.27), M['ear'], f"ear.{n}")
        B.lathe([(0.04, -0.01), (0.045, 0.01)], (s * 0.58, -0.04, 1.14), M['gold'], f"ear.{n}", sides=6, rot=(math.pi / 2, 0, 0))


def limbs(B, M):
    for s, n in ((1, "L"), (-1, "R")):
        B.ball(0.17, (s * 0.44, -0.02, 1.0), M['gold'], f"upperarm.{n}", scale=(1.2, 1.1, 0.6), detail=1, rough=0.08)
        B.gem(0.07, 0.24, (s * 0.46, 0.0, 1.16), M['gold'], f"upperarm.{n}", sides=4)
        B.gem(0.05, 0.16, (s * 0.58, 0.0, 1.07), M['gold'], f"upperarm.{n}", rot=(0, s * 1.2, 0), sides=4)
        B.tube([(s * 0.42, -0.02, 0.95), (s * 0.47, -0.02, 0.8), (s * 0.52, -0.02, 0.68)], [0.12, 0.105, 0.09], M['skin'], f"upperarm.{n}", sides=6)
        B.tube([(s * 0.52, -0.02, 0.68), (s * 0.54, -0.05, 0.56), (s * 0.55, -0.08, 0.46)], [0.09, 0.105, 0.085], M['skin'], f"forearm.{n}", sides=6)
        B.lathe([(0.1, -0.05), (0.115, 0.0), (0.1, 0.05)], (s * 0.54, -0.06, 0.56), M['gold'], f"forearm.{n}", sides=7)
        B.ball(0.105, (s * 0.555, -0.09, 0.37), M['skin2'], f"hand.{n}", scale=(1, 0.95, 1.1), detail=1, rough=0.1)
        for k in (-1, 0, 1):
            B.tube([(s * 0.555 + k * 0.05, -0.15, 0.4), (s * 0.555 + k * 0.05, -0.19, 0.32)], [0.03, 0.0], M['skin2'], f"hand.{n}", sides=3, rough=0.02)
        B.tube([(s * 0.18, 0, 0.44), (s * 0.19, 0, 0.33), (s * 0.2, 0, 0.24)], [0.14, 0.125, 0.105], M['skin'], f"thigh.{n}", sides=6)
        B.tube([(s * 0.2, 0, 0.25), (s * 0.2, 0.01, 0.15), (s * 0.2, 0.02, 0.07)], [0.1, 0.105, 0.09], M['skin2'], f"shin.{n}", sides=6)
        B.ball(0.12, (s * 0.2, 0.0, 0.2), M['fur'], f"shin.{n}", scale=(1.15, 1.1, 0.55), detail=1, rough=0.16)
        B.tube([(s * 0.2, 0.08, 0.07), (s * 0.2, -0.06, 0.05), (s * 0.2, -0.22, 0.03)], [0.08, 0.1, 0.07], M['skin2'], f"foot.{n}", sides=5, squash=0.6)
        for k in (-1, 0, 1):
            B.tube([(s * 0.2 + k * 0.05, -0.2, 0.04), (s * 0.2 + k * 0.05, -0.28, 0.03)], [0.035, 0.0], M['tooth'], f"foot.{n}", sides=3, rough=0.0)


def club(B, M):
    hx, hy, hz = -0.555, -0.09, 0.38
    B.tube([(hx, hy + 0.04, hz - 0.08), (hx, hy - 0.1, hz + 0.25), (hx, hy - 0.3, hz + 0.62), (hx, hy - 0.38, hz + 0.82), (hx, hy - 0.46, hz + 1.1)],
           [0.045, 0.05, 0.08, 0.15, 0.17], M['wood'], "hand.R", sides=7, rough=0.08)
    for z in (0.66, 0.92):
        B.lathe([(0.15, -0.03), (0.17, 0.03)], (hx, hy - 0.31 - (z - 0.66) * 0.46, hz + z), M['metal'], "hand.R", sides=7)
    for i in range(10):
        a = i / 10 * math.tau
        dz = 0.78 + (i % 2) * 0.2
        B.gem(0.04, 0.14, (hx + math.cos(a) * 0.17, hy - 0.4 + math.sin(a) * 0.17 - (dz - 0.78) * 0.4, hz + dz), M['metal'], "hand.R",
              rot=(0, math.pi / 2, a), sides=3)


def build(coll_name="GoblinKing"):
    coll = lib.get_coll(coll_name, clear=True)
    M = materials()
    spec = bone_spec()
    raw = builders.Builder([b[0] for b in spec], list(M.values()))
    B = Scaled(raw)
    body(B, M)
    head(B, M)
    limbs(B, M)
    club(B, M)
    mesh = raw.to_object("GoblinKing_Mesh", coll)
    arm = lib.make_armature("GoblinKing", spec, coll)
    paint.paint(mesh)
    lib.bind(mesh, arm)
    return arm, mesh
