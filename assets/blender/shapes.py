"""Raw bmesh solids for the faceted look. Every function returns a fresh bmesh centred on the origin."""
import math

import bmesh
from mathutils import Vector


def ico(radius, detail=1):
    """Icosphere with 20 (detail 0), 80 (1) or 320 (2) triangles; Blender counts subdivision 1 as the bare icosahedron."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail + 1, radius=radius)
    return bm


def _frame(tangent, prev_u):
    if prev_u is None:
        u = tangent.cross(Vector((0, 0, 1)))
        if u.length < 1e-4:
            u = tangent.cross(Vector((1, 0, 0)))
    else:
        u = prev_u - tangent * prev_u.dot(tangent)
    u.normalize()
    return u, tangent.cross(u)


def tube(points, radii, sides=5, squash=1.0, caps=(True, True)):
    """A triangle-strip loft along a polyline. Rings alternate by half a step so the strip reads as irregular facets.
    A zero radius collapses the ring to a point (a tip)."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    rings, u = [], None
    for i, (p, r) in enumerate(zip(pts, radii)):
        tangent = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u, v = _frame(tangent, u)
        if r <= 1e-6:
            rings.append([bm.verts.new(p)])
            continue
        shift = math.pi / sides * (i % 2)
        rings.append([bm.verts.new(p + (u * math.cos(a + shift) + v * math.sin(a + shift) * squash) * r)
                      for a in (math.tau * k / sides for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        _strip(bm, a, b)
    for ring, cap in ((rings[0], caps[0]), (rings[-1], caps[1])):
        if cap and len(ring) > 2:
            bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def _strip(bm, a, b):
    n = max(len(a), len(b))
    if len(a) == 1:
        for j in range(len(b)):
            bm.faces.new([a[0], b[(j + 1) % len(b)], b[j]])
        return
    if len(b) == 1:
        for j in range(len(a)):
            bm.faces.new([a[j], a[(j + 1) % len(a)], b[0]])
        return
    for j in range(n):
        a0, a1, b0, b1 = a[j], a[(j + 1) % n], b[j], b[(j + 1) % n]
        bm.faces.new([a0, a1, b0])
        bm.faces.new([a1, b1, b0])


def prism(outline, thickness, taper=1.0):
    """A flat slab: outline is a list of (x, z) points in the XZ plane, extruded along Y.
    taper < 1 shrinks the back face towards the centre."""
    bm = bmesh.new()
    cx = sum(p[0] for p in outline) / len(outline)
    cz = sum(p[1] for p in outline) / len(outline)
    front = [bm.verts.new((x, -thickness / 2, z)) for x, z in outline]
    back = [bm.verts.new((cx + (x - cx) * taper, thickness / 2, cz + (z - cz) * taper)) for x, z in outline]
    bm.faces.new(front)
    bm.faces.new(back[::-1])
    n = len(outline)
    for i in range(n):
        bm.faces.new([front[i], front[(i + 1) % n], back[(i + 1) % n], back[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def gem(radius, height, sides=5, waist=0.55):
    """A pointed crystal: tip, shoulder ring, base ring."""
    return tube([(0, 0, -height / 2), (0, 0, -height / 2 + height * 0.18), (0, 0, height * waist - height / 2), (0, 0, height / 2)],
                [radius * 0.8, radius, radius * 0.95, 0], sides=sides)


def block(size, cuts=(1, 1, 1), taper=None):
    """A box whose faces are split into a grid, so roughening gives it irregular facets. taper shrinks the top (x, y)."""
    bm = bmesh.new()
    n = cuts
    corner = {}

    def vert(i, j, k):
        key = (i, j, k)
        if key not in corner:
            u, v, w = i / n[0] - 0.5, j / n[1] - 0.5, k / n[2] - 0.5
            f = 1.0 if not taper else 1 + (taper[0] - 1) * (w + 0.5)
            g = 1.0 if not taper else 1 + (taper[1] - 1) * (w + 0.5)
            corner[key] = bm.verts.new((u * size[0] * f, v * size[1] * g, w * size[2]))
        return corner[key]

    for axis in range(3):
        a, b = [x for x in range(3) if x != axis]
        for side in (0, n[axis]):
            for p in range(n[a]):
                for q in range(n[b]):
                    quad = []
                    for dp, dq in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        idx = [0, 0, 0]
                        idx[axis], idx[a], idx[b] = side, p + dp, q + dq
                        quad.append(vert(*idx))
                    bm.faces.new(quad)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm
