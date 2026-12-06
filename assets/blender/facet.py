"""The shared faceted look: irregular triangles with a little vertex noise and per-face tone variation."""
import random

import bmesh
from mathutils import Vector

TONE_SPREAD = 0.075
UP_LIGHT = 0.06
THIN_LIMIT = 0.3


def mean_edge(bm):
    edges = list(bm.edges)
    return sum(e.calc_length() for e in edges) / len(edges) if edges else 0.0


def thinnest(bm):
    """Smallest bounding-box extent, so thin slabs and discs are not shaken apart."""
    if not bm.verts:
        return 0.0
    return min(max(v.co[i] for v in bm.verts) - min(v.co[i] for v in bm.verts) for i in range(3))


def roughen(bm, rough, seed):
    """Moves every vertex by up to rough * mean edge length, so no two facets are alike."""
    amount = min(rough * mean_edge(bm), THIN_LIMIT * thinnest(bm))
    rng = random.Random(seed)
    for v in bm.verts:
        v.co += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * amount


def triangulate(bm):
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')


def finish(bm, seed, rough):
    if rough > 0:
        roughen(bm, rough, seed)
        triangulate(bm)


def face_key(centroid):
    return hash((round(centroid.x, 3), round(centroid.y, 3), round(centroid.z, 3)))


def tone(rgb, key, up=0.0, spread=TONE_SPREAD):
    """Lightens or darkens one facet's linear colour: random value shift, a faint hue drift, and a lean towards the sky."""
    rng = random.Random(key)
    k = 1.0 + rng.uniform(-spread, spread) + UP_LIGHT * up
    drift = [rng.uniform(-1, 1) * spread * 0.25 for _ in range(3)]
    return tuple(max(0.0, min(1.0, c * k * (1 + d))) for c, d in zip(rgb[:3], drift)) + (rgb[3] if len(rgb) > 3 else 1.0,)
