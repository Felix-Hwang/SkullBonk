"""Turns the heightfield into flat-shaded low-poly terrain chunks (one color per triangle), and flat water sheets."""
import bpy
import numpy as np

import lib
from map_colors import terrain_colors
from map_shapes import _hash
from map_terrain import CHUNK, HALF, SIZE, STEP, WATER


def C(x):
    return np.array(lib.hexcol(x)[:3], np.float32)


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


def mesh_from_tris(name, verts, tris, rgb, mat):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(tris.size)
    me.loops.foreach_set("vertex_index", tris.ravel().astype(np.int32))
    me.polygons.add(len(tris))
    me.polygons.foreach_set("loop_start", np.arange(0, tris.size, 3, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(tris), 3, np.int32))
    me.update(calc_edges=True)
    ca = me.color_attributes.new("Color", 'FLOAT_COLOR', 'CORNER')
    rgba = np.concatenate([rgb, np.ones((len(rgb), 1), np.float32)], 1)
    ca.data.foreach_set("color", np.repeat(rgba, 3, axis=0).ravel())
    me.polygons.foreach_set("use_smooth", np.zeros(len(tris), bool))
    me.materials.append(mat)
    return me


def chunk_mesh(name, t, colors, ci, cj):
    cells = CHUNK // STEP
    i0, j0 = ci * CHUNK, cj * CHUNK
    ii, jj = np.meshgrid(np.arange(i0, i0 + CHUNK + 1, STEP), np.arange(j0, j0 + CHUNK + 1, STEP))
    verts = np.stack([ii - HALF, -(jj - HALF), t.h[jj, ii]], -1).reshape(-1, 3).astype(np.float32)
    n = cells + 1
    I, J = np.meshgrid(np.arange(cells), np.arange(cells))
    a = (J * n + I).ravel()
    b, c, d = a + 1, a + n, a + n + 1
    diag = t.diag[j0 // STEP:j0 // STEP + cells, i0 // STEP:i0 // STEP + cells].ravel()[:, None]
    first = np.where(diag, np.stack([a, c, d], 1), np.stack([a, c, b], 1))
    second = np.where(diag, np.stack([a, d, b], 1), np.stack([b, c, d], 1))
    tris = np.stack([first, second], 1).reshape(-1, 3)
    gi, gj = I.ravel() + i0 // STEP, J.ravel() + j0 // STEP
    sub = np.where(diag[:, :, None], np.array([[0, 1], [1, 0]]), np.array([[0, 0], [1, 1]]))
    ci1 = 2 * gi[:, None] + sub[:, :, 0]
    cj1 = 2 * gj[:, None] + sub[:, :, 1]
    rgb = colors[cj1.reshape(-1), ci1.reshape(-1)]
    facet = (_hash(np.arange(len(rgb)) + ci * 7919 + cj * 104729, 3, 17)[:, None] - 0.5) * 0.07
    return mesh_from_tris(name, verts, tris, np.clip(rgb * (1 + facet), 0, 1).astype(np.float32), lib.palette_mat("Palette"))


def water_mesh(name, h, level, mask, color):
    """One flat quad per wet STEP m cell; the game swaps the 'Water' material for an animated shader."""
    n = SIZE // STEP
    h2 = h[::STEP, ::STEP]
    avg = (h2[:-1, :-1] + h2[:-1, 1:] + h2[1:, :-1] + h2[1:, 1:]) / 4
    I, J = np.meshgrid(np.arange(n), np.arange(n))
    cx, cz = I * STEP + STEP / 2 - HALF, J * STEP + STEP / 2 - HALF
    wet = mask(cx, cz) & (avg < level + 0.05)
    xs, zs = cx[wet], cz[wet]
    k = STEP / 2
    corners = np.array([(-k, -k), (-k, k), (k, k), (k, -k)], np.float32)
    vx = xs[:, None] + corners[None, :, 0]
    vz = zs[:, None] + corners[None, :, 1]
    verts = np.stack([vx, -vz, np.full_like(vx, level)], -1).reshape(-1, 3).astype(np.float32)
    faces = np.arange(len(verts)).reshape(-1, 4)
    chk = ((I + J) & 1).astype(bool)[wet][:, None]
    c = np.where(chk, C(color), C(color) * 0.92)
    rgba = np.concatenate([c, np.ones((len(c), 1), np.float32)], 1)
    return mesh_from_quads(name, verts, faces, rgba, lib.palette_mat("Water"))


def build(coll, t, items):
    colors = terrain_colors(t, items)
    objs = []
    for ci in range(SIZE // CHUNK):
        for cj in range(SIZE // CHUNK):
            name = f"Terrain_{ci}_{cj}"
            ob = bpy.data.objects.new(name, chunk_mesh(name, t, colors, ci, cj))
            coll.objects.link(ob)
            objs.append(ob)
    sheets = (("Water_Swamp", WATER["swamp"], lambda x, z: (x < 0) & (z > 0), 0x3f6a5a),
              ("Water_Stream", WATER["stream"], lambda x, z: (x > 0) & (z < 0), 0x4aa8d8))
    for name, level, mask, color in sheets:
        ob = bpy.data.objects.new(name, water_mesh(name, t.h, level, mask, color))
        coll.objects.link(ob)
        objs.append(ob)
    return objs
