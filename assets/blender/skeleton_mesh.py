"""The hero skeleton, rebuilt as faceted bones on the existing 18-bone rig (bone names and rest pose are unchanged).
Front is -Y, left (L) is +X."""
import math

import bpy

import builders
import lib
import paint
from anatomy import SIDE, lerp3

COLORS = {"bone": ("SK_Bone", 0xfaf2dc), "shade": ("SK_BoneShade", 0xd8c498), "dark": ("SK_Dark", 0x1d1528),
          "tooth": ("SK_Tooth", 0xfffbee), "scarf": ("SK_Scarf", 0x3a7de0)}
GLOW = ("SK_Eye", 0x4fd8a8, 1.6)
SKULL_C, SKULL_R = (0.0, 0.0, 2.09), 0.29


def materials():
    M = {k: lib.make_mat(name, col, 0.85) for k, (name, col) in COLORS.items()}
    M['eye'] = lib.make_mat(GLOW[0], GLOW[1], 0.4, emit=GLOW[2])
    return M


def skull_front(x, z, lift=0.0, sy=1.02):
    """A point on the front of the cranium at sideways offset x and height z."""
    cx, cy, cz = SKULL_C
    depth = math.sqrt(max(SKULL_R ** 2 - (x - cx) ** 2 - (z - cz) ** 2, 0.0))
    return (x, cy - depth * sy - lift, z)


def cranium(B, M):
    cx, cy, cz = SKULL_C
    B.ball(SKULL_R, SKULL_C, M['bone'], "head", scale=(1.0, 1.02, 0.98), detail=2, rough=0.07)
    B.ball(0.19, (0, cy + 0.11, cz - 0.07), M['bone'], "head", scale=(1.05, 1.0, 0.9), detail=1, rough=0.1)
    B.tube([(-0.22, -0.2, 2.185), (-0.11, -0.262, 2.175), (0.0, -0.272, 2.18), (0.11, -0.262, 2.175), (0.22, -0.2, 2.185)],
           [0.026, 0.034, 0.036, 0.034, 0.026], M['shade'], "head", sides=4)
    for s in (1, -1):
        p = skull_front(s * 0.118, 2.045, 0.012)
        B.disc(0.082, p, M['dark'], "head", (s * 0.12, -1, 0.08), scale=(1.0, 1.2), segs=8)
        q = skull_front(s * 0.118, 2.04, 0.02)
        B.disc(0.04, (q[0], q[1], q[2] - 0.004), M['eye'], "head", (s * 0.1, -1, 0.06), segs=6)
        B.tube([(s * 0.06, -0.272, 2.045), (s * 0.08, -0.282, 2.11), (s * 0.15, -0.262, 2.12), (s * 0.2, -0.23, 2.07),
                (s * 0.17, -0.252, 1.99), (s * 0.095, -0.272, 1.98)], [0.016, 0.017, 0.017, 0.017, 0.016, 0.014],
               M['shade'], "head", sides=3, rough=0.05)
        B.tube([(s * 0.1, -0.235, 1.955), (s * 0.19, -0.17, 1.985), (s * 0.275, -0.05, 2.0)], [0.03, 0.024, 0.016], M['bone'], "head", sides=4)
        B.ball(0.05, (s * 0.15, -0.23, 1.95), M['bone'], "head", scale=(1.1, 0.8, 0.8), detail=0, rough=0.1)
    B.prism([(-0.034, 0.03), (0.034, 0.03), (0.0, -0.05)], 0.02, (0, skull_front(0, 1.985)[1] - 0.012, 1.985), M['dark'], "head", rot=(0.12, 0, 0))
    B.tube([(0, -0.27, 2.075), (0, -0.285, 2.03), (0, -0.282, 2.0)], [0.014, 0.02, 0.016], M['shade'], "head", sides=3)
    B.box((0.27, 0.16, 0.085), (0, -0.19, 1.905), M['bone'], "head", taper=(0.82, 0.9), rough=0.05)
    B.box((0.2, 0.1, 0.05), (0, -0.115, 1.86), M['shade'], "head")
    for i in range(8):
        x = (i - 3.5) * 0.031
        B.box((0.028, 0.03, 0.06), (x, -0.262 + abs(x) * 0.5, 1.862), M['tooth'], "head", taper=(0.85, 0.85))


def jaw(B, M):
    pts = [(-0.172, 0.02, 1.95), (-0.17, 0.005, 1.84), (-0.15, -0.1, 1.795), (-0.075, -0.205, 1.775), (0.0, -0.228, 1.77),
           (0.075, -0.205, 1.775), (0.15, -0.1, 1.795), (0.17, 0.005, 1.84), (0.172, 0.02, 1.95)]
    B.tube(pts, [0.024, 0.032, 0.038, 0.04, 0.046, 0.04, 0.038, 0.032, 0.024], M['bone'], "jaw", sides=4)
    B.ball(0.05, (0, -0.225, 1.775), M['bone'], "jaw", scale=(1.2, 0.8, 0.9), detail=0, rough=0.1)
    B.tube([(-0.16, -0.09, 1.835), (0.0, -0.2, 1.84), (0.16, -0.09, 1.835)], [0.02, 0.026, 0.02], M['shade'], "jaw", sides=3)
    for i in range(8):
        x = (i - 3.5) * 0.0285
        B.box((0.025, 0.028, 0.05), (x, -0.215 + abs(x) * 0.6, 1.845), M['tooth'], "jaw", taper=(0.8, 0.8))


def neck(B, M):
    for i, z in enumerate((1.775, 1.715)):
        B.lathe([(0.045, -0.026), (0.052, 0.0), (0.045, 0.026)], (0, 0.035 + i * 0.01, z), M['shade'], "chest" if i else "head", sides=6)


def spine_column(B, M):
    for i in range(9):
        z = 1.145 + i * 0.066
        bone = "chest" if z >= 1.42 else "spine"
        B.lathe([(0.046, -0.026), (0.058, 0.0), (0.046, 0.026)], (0, 0.06, z), M['shade'], bone, sides=6)
        B.box((0.024, 0.05, 0.026), (0, 0.108, z - 0.004), M['bone'], bone, rot=(0.4, 0, 0))


def ribcage(B, M):
    shape = ((1.0, 0.7), (1.0, 0.86), (1.0, 0.96), (1.0, 1.0), (1.0, 0.94), (1.0, 0.82))
    for k, (_, w) in enumerate(shape):
        z0 = 1.69 - 0.06 * k
        bone = "chest" if z0 >= 1.46 else "spine"
        for s in (1, -1):
            pts = [(s * 0.04, 0.062, z0), (s * 0.15 * w, 0.075, z0 - 0.004), (s * 0.235 * w, 0.01, z0 - 0.012),
                   (s * 0.215 * w, -0.1, z0 - 0.026), (s * 0.12 * w, -0.17, z0 - 0.042), (s * 0.04, -0.188, z0 - 0.05)]
            B.tube(pts, [0.03, 0.027, 0.026, 0.026, 0.024, 0.03], M['bone'], bone, sides=4)
    B.tube([(0, -0.185, 1.7), (0, -0.2, 1.55), (0, -0.19, 1.4)], [0.04, 0.03, 0.0], M['shade'], "chest", sides=4)
    for s in (1, -1):
        B.tube([(s * 0.03, -0.17, 1.7), (s * 0.15, -0.1, 1.715), (s * 0.31, -0.02, 1.66)], [0.026, 0.022, 0.02], M['bone'], "chest", sides=4)


def pelvis(B, M):
    B.ball(0.105, (0, 0.045, 1.0), M['shade'], "hips", scale=(1.05, 0.8, 0.9), detail=1, rough=0.1)
    for s in (1, -1):
        wing = [(s * 0.05, 0.05), (s * 0.12, 0.085), (s * 0.21, 0.07), (s * 0.235, 0.0), (s * 0.2, -0.06), (s * 0.12, -0.08), (s * 0.06, -0.04)]
        B.prism([(x, z + 0.98) for x, z in wing], 0.075, (0, 0.0, 0), M['bone'], "hips", rot=(0.1, 0, s * 0.12), taper=0.7, rough=0.05)
        B.ball(0.062, (s * 0.145, 0.0, 0.925), M['shade'], "hips", detail=0, rough=0.1)
    B.tube([(-0.12, -0.075, 0.9), (0.0, -0.1, 0.87), (0.12, -0.075, 0.9)], [0.03, 0.034, 0.03], M['bone'], "hips", sides=4)


def arm_bones(B, M):
    for s in (1, -1):
        n = SIDE[s]
        shoulder, elbow, wrist = (s * 0.33, 0.0, 1.63), (s * 0.37, 0.0, 1.33), (s * 0.39, -0.02, 1.07)
        B.ball(0.074, shoulder, M['shade'], f"upperarm.{n}", detail=1, rough=0.1)
        B.tube([shoulder, lerp3(shoulder, elbow, 0.5), elbow], [0.046, 0.034, 0.042], M['bone'], f"upperarm.{n}", sides=5)
        B.ball(0.058, elbow, M['shade'], f"forearm.{n}", detail=0, rough=0.1)
        for dy, r0 in ((0.022, 0.026), (-0.022, 0.024)):
            a = (elbow[0], elbow[1] + dy, elbow[2] - 0.01)
            b = (wrist[0], wrist[1] + dy, wrist[2] + 0.01)
            B.tube([a, lerp3(a, b, 0.5), b], [r0 * 1.2, r0, r0 * 1.15], M['bone'], f"forearm.{n}", sides=4)
        B.ball(0.04, wrist, M['shade'], f"hand.{n}", detail=0, rough=0.1)
        palm = (wrist[0], wrist[1], wrist[2] - 0.01)
        B.tube([palm, (palm[0], palm[1] - 0.005, palm[2] - 0.05)], [0.036, 0.03], M['bone'], f"hand.{n}", sides=4, squash=0.7)
        for k, dy in enumerate((-0.036, -0.012, 0.012, 0.034)):
            ln = 0.08 - (0.012 if k in (0, 3) else 0.0)
            base = (palm[0], palm[1] + dy - 0.004, palm[2] - 0.05)
            B.tube([base, (base[0], base[1] - 0.012, base[2] - ln * 0.55), (base[0], base[1] - 0.03, base[2] - ln)],
                   [0.012, 0.011, 0.0], M['bone'], f"hand.{n}", sides=3, rough=0.03)
        B.tube([(palm[0] - s * 0.02, palm[1] - 0.04, palm[2] - 0.01), (palm[0] - s * 0.025, palm[1] - 0.075, palm[2] - 0.045)],
               [0.014, 0.0], M['bone'], f"hand.{n}", sides=3, rough=0.03)


def leg_bones(B, M):
    for s in (1, -1):
        n = SIDE[s]
        hip, knee, ankle = (s * 0.145, 0.0, 0.92), (s * 0.15, -0.005, 0.5), (s * 0.15, 0.02, 0.115)
        B.tube([hip, lerp3(hip, knee, 0.5), knee], [0.06, 0.046, 0.054], M['bone'], f"thigh.{n}", sides=5)
        B.ball(0.068, (knee[0], knee[1] - 0.01, knee[2]), M['shade'], f"shin.{n}", detail=1, rough=0.1)
        B.tube([knee, lerp3(knee, ankle, 0.5), ankle], [0.048, 0.036, 0.044], M['bone'], f"shin.{n}", sides=5)
        B.tube([(knee[0] + s * 0.04, knee[1] + 0.02, knee[2] - 0.04), (ankle[0] + s * 0.04, ankle[1] + 0.015, ankle[2] + 0.02)],
               [0.014, 0.012], M['bone'], f"shin.{n}", sides=3)
        B.ball(0.045, ankle, M['shade'], f"foot.{n}", detail=0, rough=0.1)
        B.ball(0.04, (ankle[0], ankle[1] + 0.045, 0.06), M['bone'], f"foot.{n}", scale=(1, 1, 0.9), detail=0, rough=0.1)
        for dx in (-0.03, 0.0, 0.03):
            B.tube([(ankle[0] + dx, 0.0, 0.06), (ankle[0] + dx, -0.1, 0.045), (ankle[0] + dx * 1.2, -0.185, 0.03)],
                   [0.02, 0.017, 0.0], M['bone'], f"foot.{n}", sides=3)


def scarf(B, M):
    B.lathe([(0.2, 1.585), (0.27, 1.62), (0.255, 1.7), (0.19, 1.77)], (0, 0.0, 0), M['scarf'], "chest", sides=8, rough=0.06)
    B.ball(0.075, (0.21, -0.2, 1.64), M['scarf'], "chest", scale=(1, 1, 0.85), detail=1, rough=0.12)
    for x, tilt, ln in ((0.11, 0.2, 0.55), (-0.08, -0.15, 0.42)):
        outline = [(-0.06, 0), (0.06, 0), (0.05, -ln * 0.8), (0.0, -ln), (-0.05, -ln * 0.85)]
        B.prism(outline, 0.03, (x, 0.27, 1.62), M['scarf'], "chest", rot=(tilt, 0, 0.1 * math.copysign(1, x)), taper=0.9)


def build(coll_name="Skeleton"):
    M = materials()
    arm = bpy.data.objects["Skeleton"]
    bones = [b.name for b in arm.data.bones]
    B = builders.Builder(bones, list(M.values()))
    for part in (cranium, jaw, neck, spine_column, ribcage, pelvis, arm_bones, leg_bones, scarf):
        part(B, M)
    coll = lib.get_coll(coll_name)
    old = bpy.data.objects.get("Skeleton_Low")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    mesh = B.to_object("Skeleton_Low", coll)
    paint.paint(mesh)
    lib.bind(mesh, arm)
    return arm, mesh
