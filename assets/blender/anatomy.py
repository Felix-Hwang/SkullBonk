"""Faceted body parts shared by the monsters: jointed limbs, hands, feet, ears, horns and tusks.
Front is -Y, left (L) is +X. Every helper takes the Builder, the material dict and a mirror sign where it matters."""
import math

from mathutils import Vector

SIDE = {1: "L", -1: "R"}


def lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def hand(B, M, wrist, r, mat, bone, s, claws=None, fingers=True):
    """A flattened mitten with a thumb; optional claws on the fingertips."""
    x, y, z = wrist
    B.tube([(x, y, z + r * 0.2), (x, y - r * 0.1, z - r * 0.55), (x, y - r * 0.2, z - r * 1.2), (x, y - r * 0.2, z - r * 1.55)],
           [r * 0.6, r * 0.82, r * 0.62, 0.0] if not claws else [r * 0.6, r * 0.82, r * 0.62, r * 0.3], M[mat], bone, sides=5, squash=0.75, rough=0.08)
    if fingers:
        B.tube([(x - s * r * 0.5, y - r * 0.2, z - r * 0.35), (x - s * r * 0.95, y - r * 0.55, z - r * 0.7), (x - s * r * 1.05, y - r * 0.8, z - r * 1.0)],
               [r * 0.3, r * 0.26, 0.0], M[mat], bone, sides=3, rough=0.04)
    if claws:
        for dx in (-0.35, 0.0, 0.35):
            B.tube([(x + dx * r, y - r * 0.25, z - r * 1.45), (x + dx * r, y - r * 0.45, z - r * 2.05)], [r * 0.2, 0.0],
                   M[claws], bone, sides=3, rough=0.0)


def foot(B, M, ankle, t, mat, bone, toe=None):
    """A wedge shoe running from the heel forwards (-Y), plus an optional claw toe."""
    x, y, z = ankle
    B.tube([(x, y + t * 0.5, z + t * 0.15), (x, y - t * 0.5, z + t * 0.05), (x, y - t * 1.5, z - t * 0.1)],
           [t * 0.5, t * 0.62, t * 0.38], M[mat], bone, sides=5, squash=0.62, rough=0.08)
    if toe:
        B.tube([(x, y - t * 1.4, z - t * 0.05), (x, y - t * 2.1, z - t * 0.2)], [t * 0.26, 0.0], M[toe], bone, sides=3, rough=0.0)


def legs(B, M, d, t, skin, boots=None, pants=None, claws=None):
    """Tapered thigh and calf tubes meeting at the knee, ending in a wedge foot."""
    leg = d['leg']
    for s in (1, -1):
        n, hip = SIDE[s], s * d['hip']
        top, knee, ankle = (hip, 0.0, leg - 0.02), (hip, -0.02, leg * 0.5), (hip, 0.0, leg * 0.11)
        B.tube([top, lerp3(top, knee, 0.5), knee], [t * 0.62, t * 0.58, t * 0.44], M[pants or skin], f"thigh.{n}", sides=6)
        B.tube([knee, lerp3(knee, ankle, 0.35), ankle], [t * 0.44, t * 0.52, t * 0.32], M[boots or skin], f"shin.{n}", sides=6)
        foot(B, M, ankle, t, boots or skin, f"shin.{n}", toe=claws)


def arms(B, M, d, t, skin, gloves=None, sleeve=None, claws=None):
    top, lean = d['leg'] + d['torso'], d.get('lean', 0.0)
    for s in (1, -1):
        n, sh = SIDE[s], s * d['shoulder']
        shoulder = (sh, -lean, top - 0.06)
        elbow = (sh + s * 0.05, -lean, top - 0.06 - d['arm'] / 2)
        wrist = (sh + s * 0.07, -lean - 0.03, top - 0.06 - d['arm'])
        B.tube([shoulder, lerp3(shoulder, elbow, 0.45), elbow], [t * 0.62, t * 0.55, t * 0.42], M[sleeve or skin], f"upperarm.{n}", sides=6)
        B.tube([elbow, lerp3(elbow, wrist, 0.4), wrist], [t * 0.42, t * 0.5, t * 0.32], M[skin], f"forearm.{n}", sides=6)
        hand(B, M, wrist, t * 0.62, gloves or skin, f"forearm.{n}", s, claws=claws)


def limbs(B, M, d, t, skin, boots=None, gloves=None, pants=None, sleeve=None, claws=None):
    legs(B, M, d, t, skin, boots, pants, claws)
    arms(B, M, d, t, skin, gloves, sleeve, claws)


def ear(B, M, root, length, width, mat, bone, s, inner=None, droop=0.25):
    """Pointed ear slab pointing outwards (+x for the left side); droop pulls the tip down."""
    outline = [(0, -width * 0.5), (length * 0.55, -width * 0.62), (length, -width * 0.05 - droop * length),
               (length * 0.55, width * 0.45), (0, width * 0.5)]
    B.prism([(s * x, z) for x, z in outline], width * 0.16, root, M[mat], bone, taper=0.5)
    if inner:
        small = [(x * 0.8 + length * 0.05, z * 0.55 - droop * length * 0.1) for x, z in outline]
        B.prism([(s * x, z) for x, z in small], width * 0.05, (root[0], root[1] - width * 0.09, root[2]), M[inner], bone, taper=0.5)


def horn(B, M, base, tip, curve, r, mat, bone, sides=4):
    """A curved cone from base to tip; curve pushes the middle sideways (vector)."""
    base, tip, curve = Vector(base), Vector(tip), Vector(curve)
    mid = (base + tip) / 2 + curve
    B.tube([base, mid, tip], [r, r * 0.6, 0.0], M[mat], bone, sides=sides, rough=0.04)


def fang(B, M, loc, h, r, mat, bone, down=True):
    z = h if down else -h
    B.tube([(loc[0], loc[1], loc[2] + z * 0.5), (loc[0], loc[1], loc[2] - z * 0.5)], [r, 0.0], M[mat], bone, sides=3, rough=0.0)


def spread(n, lo, hi):
    return [lo + (hi - lo) * i / max(n - 1, 1) for i in range(n)]


def ring_points(n, radius, z, start=0.0):
    return [(math.cos(start + math.tau * i / n) * radius, math.sin(start + math.tau * i / n) * radius, z) for i in range(n)]
