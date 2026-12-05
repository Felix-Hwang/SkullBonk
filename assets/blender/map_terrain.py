"""Heightfield for the 160 x 160 arena.

Game coordinates: x right, z toward the camera, y up. Blender vertex = (x, -z, height).
Heights are sampled every 1 m: heights[j, i] is at x = i - 80, z = j - 80.
"""
import bpy
import numpy as np

import lib

SIZE, HALF, N = 160, 80, 161
CHUNK = 40
SEED = 1337

AREAS = {"plaza": (0, 0, 15), "camp": (-44, 40, 15), "graveyard": (44, 42, 13)}
PATHS = [((0, 0), (-22, 24)), ((-22, 24), (-44, 40)), ((0, 0), (24, 26)), ((24, 26), (44, 42)),
         ((0, 0), (4, -30)), ((4, -30), (-6, -52))]


def _hash(xi, yi, s):
    h = (xi * 374761393 + yi * 668265263 + s * 2246822519) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffffff) / 4294967296.0


def vnoise(x, y, s):
    xi, yi = np.floor(x), np.floor(y)
    xf, yf = x - xi, y - yi
    u, v = xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf)
    xi, yi = xi.astype(np.int64), yi.astype(np.int64)
    a, b = _hash(xi, yi, s), _hash(xi + 1, yi, s)
    c, d = _hash(xi, yi + 1, s), _hash(xi + 1, yi + 1, s)
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def _seg_dist(px, pz, a, b):
    (ax, az), (bx, bz) = a, b
    vx, vz = bx - ax, bz - az
    t = np.clip(((px - ax) * vx + (pz - az) * vz) / (vx * vx + vz * vz), 0, 1)
    return np.hypot(px - (ax + t * vx), pz - (az + t * vz))


def grid():
    gx, gz = np.meshgrid(np.arange(N) - HALF, np.arange(N) - HALF)
    return gx.astype(np.float64), gz.astype(np.float64)


def path_distance(gx, gz):
    wobble = (vnoise(gx / 6, gz / 6, SEED + 9) - 0.5) * 2
    return np.min([_seg_dist(gx, gz, a, b) + wobble for a, b in PATHS], axis=0)


def heights():
    gx, gz = grid()
    n = vnoise(gx / 26, gz / 26, SEED) * 0.6 + vnoise(gx / 11, gz / 11, SEED + 1) * 0.28 + vnoise(gx / 5, gz / 5, SEED + 2) * 0.12
    h = np.maximum(0, n - 0.42) * 24
    north = smooth(-30, -48, gz)
    h += north * (5 + vnoise(gx / 9, gz / 9, SEED + 3) * 4)
    h += smooth(38, 55, gx) * np.maximum(0, vnoise(gx / 7, gz / 7, SEED + 4) - 0.35) * 18
    h = np.floor(h / 1.5) * 1.5 + (h % 1.5) * 0.3
    for cx, cz, r in AREAS.values():
        k = smooth(r, r + 7, np.hypot(gx - cx, gz - cz))
        h = h * k
    pd = path_distance(gx, gz)
    k = smooth(2.0, 6.0, pd)
    h = h * k + np.minimum(h, 1.5 + north * 5) * (1 - k)
    edge = HALF - np.maximum(np.abs(gx), np.abs(gz))
    h += np.where(edge < 9, (9 - edge) * 1.7 + vnoise(gx / 4, gz / 4, SEED + 5) * 2, 0)
    return np.maximum(h, 0).astype(np.float32), pd < 2.2


def ground(h, x, z):
    fx = min(SIZE - 0.001, max(0.0, x + HALF))
    fz = min(SIZE - 0.001, max(0.0, z + HALF))
    i, j = int(fx), int(fz)
    u, v = fx - i, fz - j
    a, b, c, d = h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]
    return float(a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v)


def quad_colors(h, pathmask):
    C = lambda x: np.array(lib.hexcol(x)[:3], np.float32)
    h00, h10, h01, h11 = h[:-1, :-1], h[:-1, 1:], h[1:, :-1], h[1:, 1:]
    avg = (h00 + h10 + h01 + h11) / 4
    slope = np.max([h00, h10, h01, h11], 0) - np.min([h00, h10, h01, h11], 0)
    I, J = np.meshgrid(np.arange(SIZE), np.arange(SIZE))
    cx, cz = I + 0.5 - HALF, J + 0.5 - HALF
    chk = ((I + J) & 1).astype(bool)[..., None]
    pick = lambda a, b: np.where(chk, C(a), C(b))

    col = pick(0x5fb043, 0x52a03a)
    col = np.where(((cz < -40)[..., None]) & chk, C(0x4f9c42), col)
    col = np.where((avg > 9)[..., None], pick(0xc0935a, 0x7a7d92), col)
    col = np.where((avg > 16)[..., None], C(0xeef4fb), col)
    col = np.where((slope > 2.0)[..., None], pick(0x8c8fa3, 0x7a7d92), col)
    on_path = pathmask[:-1, :-1] | pathmask[1:, 1:]
    col = np.where(on_path[..., None], pick(0xc0935a, 0xb08450), col)
    d = np.hypot(cx, cz)
    col = np.where(((d < 12.5) & (d > 3))[..., None], pick(0x9a96a8, 0x8a8698), col)
    col = np.where((d <= 3)[..., None], C(0x7d7990), col)
    col = np.where((np.hypot(cx + 44, cz - 40) < 13)[..., None], pick(0xa07a4a, 0x8e6a40), col)
    col = np.where((np.hypot(cx - 44, cz - 42) < 12)[..., None], pick(0x4a7a44, 0x43703e), col)
    return col


def chunk_mesh(name, h, col, ci, cj):
    i0, j0 = ci * CHUNK, cj * CHUNK
    n = CHUNK + 1
    ii, jj = np.meshgrid(np.arange(i0, i0 + n), np.arange(j0, j0 + n))
    verts = np.stack([ii - HALF, -(jj - HALF), h[jj, ii]], -1).reshape(-1, 3).astype(np.float32)
    I, J = np.meshgrid(np.arange(CHUNK), np.arange(CHUNK))
    v00 = (J * n + I).ravel()
    faces = np.stack([v00, v00 + n, v00 + n + 1, v00 + 1], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), 4, np.int32))
    me.update(calc_edges=True)
    c = col[j0:j0 + CHUNK, i0:i0 + CHUNK].reshape(-1, 3)
    rgba = np.concatenate([c, np.ones((len(c), 1), np.float32)], 1)
    ca = me.color_attributes.new("Color", 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set("color", np.repeat(rgba, 4, axis=0).ravel())
    me.polygons.foreach_set("use_smooth", np.zeros(len(faces), bool))
    me.materials.append(lib.palette_mat("Palette"))
    return me


def build(coll):
    h, pathmask = heights()
    col = quad_colors(h, pathmask)
    objs = []
    for ci in range(SIZE // CHUNK):
        for cj in range(SIZE // CHUNK):
            name = f"Terrain_{ci}_{cj}"
            ob = bpy.data.objects.new(name, chunk_mesh(name, h, col, ci, cj))
            coll.objects.link(ob)
            objs.append(ob)
    return h, pathmask, objs
