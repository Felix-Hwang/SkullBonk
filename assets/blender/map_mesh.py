"""Turns the heightfield into smooth terrain chunks with soft, noise-blended vertex colors, and flat water sheets."""
import bpy
import numpy as np

import lib
from map_shapes import vnoise
from map_terrain import CASTLE, CHUNK, GRAVE_HILL, HALF, SIZE, TIERS, TOWN, WATER, heights


def C(x):
    return np.array(lib.hexcol(x)[:3], np.float32)


def quad_grid(h):
    h00, h10, h01, h11 = h[:-1, :-1], h[:-1, 1:], h[1:, :-1], h[1:, 1:]
    avg = (h00 + h10 + h01 + h11) / 4
    slope = np.max([h00, h10, h01, h11], 0) - np.min([h00, h10, h01, h11], 0)
    I, J = np.meshgrid(np.arange(SIZE), np.arange(SIZE))
    return avg, slope, I + 0.5 - HALF, J + 0.5 - HALF, ((I + J) & 1).astype(bool)[..., None]


def quad_colors(h, pathmask):
    avg, slope, cx, cz, _ = quad_grid(h)
    blend = vnoise(cx / 2.5, cz / 2.5, 55)[..., None]
    pick = lambda a, b: C(a) * (1 - blend) + C(b) * blend
    put = lambda col, mask, value: np.where(mask[..., None], value, col)
    jitter = (vnoise(cx / 6, cz / 6, 91) - 0.5) * 14 + (vnoise(cx / 2, cz / 2, 92) - 0.5) * 4
    west, north = cx + jitter < 0, cz - jitter < 0
    spot = vnoise(cx / 5, cz / 5, 77) > 0.72

    col = pick(0x6cb84a, 0x62ac44)
    col = put(col, ~west & north, pick(0x3f9a52, 0x388e4a))
    col = put(col, ~west & north & spot, pick(0x4fae5e, 0x48a256))
    col = put(col, west & ~north, pick(0x5d6b3c, 0x55623a))
    col = put(col, west & ~north & spot, pick(0x4a4030, 0x433a2c))
    col = put(col, ~west & ~north, pick(0xc49a62, 0xb88e58))
    col = put(col, ~west & ~north & (avg > 4), pick(0xb5754a, 0xa86c44))
    col = put(col, ~west & ~north & (avg > 10), pick(0xc98652, 0xbd7c4a))
    col = put(col, ~west & ~north & (avg > 14.5), pick(0x8e6a40, 0x83613a))

    town = np.hypot(cx - TOWN[0], cz - TOWN[1]) < TOWN[2] - 6
    col = put(col, town, pick(0xa8a294, 0x9a9486))
    ccx, ccz, half, top = CASTLE
    court = np.maximum(np.abs(cx - ccx), np.abs(cz - ccz)) < half - 1
    col = put(col, court & (avg > top - 0.5), pick(0xb8b4c4, 0xaaa6b8))
    hill = np.hypot(cx - GRAVE_HILL[0], cz - GRAVE_HILL[1]) < GRAVE_HILL[2] * 0.6
    col = put(col, hill, pick(0x6a7a58, 0x627250))

    col = put(col, slope > 1.6, pick(0x8c8fa3, 0x7a7d92))
    col = put(col, (slope > 1.6) & ~west & ~north, pick(0x9a5e3c, 0x8a5234))

    on_path = pathmask[:-1, :-1] | pathmask[1:, 1:]
    col = put(col, on_path & (slope < 1.6), pick(0xb08450, 0xa27a4a))
    col = put(col, on_path & west & north & (slope < 1.6), pick(0x9a96a8, 0x8a8698))
    d = np.hypot(cx, cz)
    col = put(col, (d < 13) & (d > 3), pick(0x9a96a8, 0x8a8698))
    col = put(col, d <= 3, C(0x7d7990))
    col = put(col, (avg < WATER["swamp"] + 0.3) & west & ~north, pick(0x3a4a2e, 0x34442a))
    col = put(col, (avg < WATER["stream"] + 0.3) & ~west & north, pick(0xb8a678, 0xac9a6e))
    shade = 0.88 + 0.16 * vnoise(cx / 8, cz / 8, 93)[..., None] + 0.07 * vnoise(cx / 1.7, cz / 1.7, 94)[..., None]
    return (col * shade).astype(np.float32)


def vertex_colors(col):
    """Averages the four cells around each grid vertex so color borders fade over a metre."""
    pad = np.pad(col, ((1, 1), (1, 1), (0, 0)), mode='edge')
    return (pad[:-1, :-1] + pad[1:, :-1] + pad[:-1, 1:] + pad[1:, 1:]) / 4


def mesh_from_quads(name, verts, faces, rgba, mat, smooth=False):
    """rgba: one color per face, or one per vertex when it has as many rows as verts."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), 4, np.int32))
    me.update(calc_edges=True)
    ca = me.color_attributes.new("Color", 'FLOAT_COLOR', 'CORNER')
    corner = rgba[faces.ravel()] if len(rgba) == len(verts) else np.repeat(rgba, 4, axis=0)
    ca.data.foreach_set("color", corner.ravel())
    me.polygons.foreach_set("use_smooth", np.full(len(faces), smooth, bool))
    me.materials.append(mat)
    return me


def chunk_mesh(name, h, vcol, ci, cj):
    i0, j0 = ci * CHUNK, cj * CHUNK
    n = CHUNK + 1
    ii, jj = np.meshgrid(np.arange(i0, i0 + n), np.arange(j0, j0 + n))
    verts = np.stack([ii - HALF, -(jj - HALF), h[jj, ii]], -1).reshape(-1, 3).astype(np.float32)
    I, J = np.meshgrid(np.arange(CHUNK), np.arange(CHUNK))
    v00 = (J * n + I).ravel()
    faces = np.stack([v00, v00 + n, v00 + n + 1, v00 + 1], 1)
    c = vcol[j0:j0 + n, i0:i0 + n].reshape(-1, 3)
    rgba = np.concatenate([c, np.ones((len(c), 1), np.float32)], 1)
    return mesh_from_quads(name, verts, faces, rgba, lib.palette_mat("Palette"), smooth=True)


def water_mesh(name, h, level, mask, color):
    """One flat quad per wet 1 m cell; the game swaps the 'Water' material for an animated shader."""
    avg, _, cx, cz, chk = quad_grid(h)
    wet = mask(cx, cz) & (avg < level + 0.05)
    xs, zs = cx[wet], cz[wet]
    corners = np.array([(-0.5, -0.5), (-0.5, 0.5), (0.5, 0.5), (0.5, -0.5)], np.float32)
    vx = xs[:, None] + corners[None, :, 0]
    vz = zs[:, None] + corners[None, :, 1]
    verts = np.stack([vx, -vz, np.full_like(vx, level)], -1).reshape(-1, 3).astype(np.float32)
    faces = np.arange(len(verts)).reshape(-1, 4)
    c = np.where(chk[wet], C(color), C(color) * 0.92)
    rgba = np.concatenate([c, np.ones((len(c), 1), np.float32)], 1)
    return mesh_from_quads(name, verts, faces, rgba, lib.palette_mat("Water"))


def build(coll):
    h, pathmask = heights()
    vcol = vertex_colors(quad_colors(h, pathmask))
    objs = []
    for ci in range(SIZE // CHUNK):
        for cj in range(SIZE // CHUNK):
            name = f"Terrain_{ci}_{cj}"
            ob = bpy.data.objects.new(name, chunk_mesh(name, h, vcol, ci, cj))
            coll.objects.link(ob)
            objs.append(ob)
    sheets = (("Water_Swamp", WATER["swamp"], lambda x, z: (x < 0) & (z > 0), 0x3f6a5a),
              ("Water_Stream", WATER["stream"], lambda x, z: (x > 0) & (z < 0), 0x4aa8d8))
    for name, level, mask, color in sheets:
        ob = bpy.data.objects.new(name, water_mesh(name, h, level, mask, color))
        coll.objects.link(ob)
        objs.append(ob)
    return h, pathmask, objs
