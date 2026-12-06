"""Heightfield for the 320 x 320 medieval arena: four regions around a central plaza.

Game coordinates: x right, z toward the camera (south), y up. Blender vertex = (x, -z, height).
Heights are sampled every 1 m: heights[j, i] is at x = i - HALF, z = j - HALF.

Quadrants: NW castle town, NE enchanted forest, SW cursed swamp, SE rocky highlands.
"""
from typing import NamedTuple

import numpy as np

import map_shapes as shapes
from map_shapes import _hash, smooth, vnoise

SIZE, HALF = 320, 160
N = SIZE + 1
CHUNK = 40
STEP = 2
SEED = 1337
PLAZA_R = 15

CASTLE = (-100, -100, 26, 10)
TOWN = (-48, -48, 30)
STREAM = [(25, -158), (45, -125), (62, -108), (95, -92), (128, -62), (158, -48)]
GRAVE_HILL = (-95, 95, 24, 3.2)
TIERS = [(92, 92, 52, 6), (104, 104, 30, 12), (112, 110, 17, 16)]
WATER = {"swamp": -4.9, "stream": -1.6}

# (start x, start z, dir x, dir z, length, width, top, bottom)
RAMPS = [
    (-75, -88, 1, 0, 24, 7, 10, 0),
    (-112, -75, 0, 1, 24, 7, 10, 0),
    (92 - 0.707 * 49, 92 - 0.707 * 49, -0.707, -0.707, 15, 7, 6, 0),
    (104, 77, 0, -1, 15, 7, 12, 6),
    (98, 110, -1, 0, 11, 6, 16, 12),
]

ROADS = [
    [(0, 0), (-28, -30), (-46, -62), (-50, -88)],
    [(-46, -62), (-80, -54), (-112, -51)],
    [(0, 0), (30, -30), (62, -72), (92, -104), (110, -118)],
    [(0, 0), (-30, 30), (-62, 66), (-95, 95)],
    [(0, 0), (28, 28), (47, 47), (58, 58)],
]

REGIONS = [
    {"id": "castle", "name": "왕국 성채 마을", "sx": -1, "sz": -1, "color": "#c9c5d4"},
    {"id": "forest", "name": "마법의 숲", "sx": 1, "sz": -1, "color": "#4fbf6a", "water": WATER["stream"]},
    {"id": "swamp", "name": "저주받은 늪", "sx": -1, "sz": 1, "color": "#7a6a9a", "water": WATER["swamp"]},
    {"id": "highlands", "name": "바위 고원", "sx": 1, "sz": 1, "color": "#d08a4a"},
]


def grid():
    gx, gz = np.meshgrid(np.arange(N) - HALF, np.arange(N) - HALF)
    return gx.astype(np.float64), gz.astype(np.float64)


def interior(gx, gz, sx, sz, e0=8, e1=30):
    return smooth(e0, e1, np.minimum(sx * gx, sz * gz))


def castle_height(gx, gz):
    hills = (vnoise(gx / 30, gz / 30, SEED) * 0.7 + vnoise(gx / 12, gz / 12, SEED + 1) * 0.3) * 3
    town_d = np.hypot(gx - TOWN[0], gz - TOWN[1])
    hills *= 0.25 + 0.75 * smooth(TOWN[2] - 8, TOWN[2] + 6, town_d)
    h = hills * interior(gx, gz, -1, -1)
    cx, cz, half, top = CASTLE
    d = np.maximum(np.abs(gx - cx), np.abs(gz - cz)) - half
    return np.maximum(h, top * (1 - smooth(0, 2.5, d)))


def forest_height(gx, gz, road_d):
    n = vnoise(gx / 22, gz / 22, SEED + 2) * 0.7 + vnoise(gx / 9, gz / 9, SEED + 3) * 0.3
    h = np.maximum((n - 0.45) * 10, -1.0) * interior(gx, gz, 1, -1)
    ds = shapes.polyline_distance(gx, gz, STREAM) + (vnoise(gx / 7, gz / 7, SEED + 4) - 0.5) * 3
    k = 1 - smooth(3, 13, ds)
    depth = 2.4 - 2.0 * (1 - smooth(3, 10, road_d))
    return h * (1 - k) - depth * k


def swamp_height(gx, gz):
    q = interior(gx, gz, -1, 1, 8, 40)
    mud = (vnoise(gx / 9, gz / 9, SEED + 5) - 0.5) * 1.6
    pits = smooth(0.55, 0.72, vnoise(gx / 14, gz / 14, SEED + 6))
    h = (-4.2 + mud - 1.6 * pits) * q
    hx, hz, r, lift = GRAVE_HILL
    hill = 1 - smooth(r * 0.4, r, np.hypot(gx - hx, gz - hz))
    return h + lift * hill * q - mud * q * hill


def highland_height(gx, gz):
    q = interior(gx, gz, 1, 1)
    h = (0.8 + vnoise(gx / 10, gz / 10, SEED + 7) * 1.5) * q
    wobble = (vnoise(gx / 9, gz / 9, SEED + 8) - 0.5) * 6
    for cx, cz, r, top in TIERS:
        d = np.hypot(gx - cx, gz - cz) - r + wobble
        h = np.maximum(h, top * (1 - smooth(0, 2.2, d)))
    return h


def apply_ramps(h, gx, gz):
    for x0, z0, dx, dz, length, width, top, bottom in RAMPS:
        u = (gx - x0) * dx + (gz - z0) * dz
        v = np.abs((gx - x0) * -dz + (gz - z0) * dx)
        side = 1 - smooth(width / 2, width / 2 + 1.5, v)
        along = np.clip(u / length, 0, 1)
        ramp = bottom + (top - bottom) * (1 - along)
        inside = (u > -3) & (u < length + 2)
        # cut the plateau lip inside the corridor so the slope starts right at u = 0
        lip = (u >= 0) & (u <= length) & (h > ramp) & (h > (top + bottom) / 2)
        h = np.where(inside & lip, ramp * side + h * (1 - side), h)
        h = np.where(inside, np.maximum(h, ramp * side + h * (1 - side)), h)
    return h


class Terrain(NamedTuple):
    h: np.ndarray
    pathmask: np.ndarray
    pd: np.ndarray
    diag: np.ndarray


def ramp_clear(gx, gz):
    """0 inside a ramp corridor (and its lead-in), 1 away from it."""
    out = np.ones_like(gx)
    for x0, z0, dx, dz, length, width, _, _ in RAMPS:
        u = (gx - x0) * dx + (gz - z0) * dz
        v = np.abs((gx - x0) * -dz + (gz - z0) * dx)
        near = smooth(width / 2 + 0.5, width / 2 + 3.5, v)
        out = np.minimum(out, np.where((u > -4) & (u < length + 3), near, 1.0))
    return out


def relief_mask(gx, gz, pd):
    from map_regions import SHRINES
    ccx, ccz, half, _ = CASTLE
    box = np.maximum(np.abs(gx - ccx), np.abs(gz - ccz)) - half
    mask = smooth(3.2, 7.5, pd) * smooth(PLAZA_R + 1, PLAZA_R + 8, np.hypot(gx, gz)) * smooth(2, 8, box)
    mask = mask * ramp_clear(gx, gz)
    for s in SHRINES:
        mask = mask * smooth(5, 10, np.hypot(gx - s["x"], gz - s["z"]))
    town = np.hypot(gx - TOWN[0], gz - TOWN[1]) / TOWN[2]
    return mask * (0.45 + 0.55 * smooth(0.6, 1.1, town))


def relief(gx, gz, pd):
    n = (vnoise(gx / 5.5, gz / 5.5, SEED + 11) - 0.5) * 0.8 + (vnoise(gx / 2.6, gz / 2.6, SEED + 12) - 0.5) * 0.5
    return n * relief_mask(gx, gz, pd)


def diagonals(low):
    """True where a cell is split along its (0,0)-(1,1) corners. Steep cells follow the smaller drop."""
    a, b, c, d = low[:-1, :-1], low[:-1, 1:], low[1:, :-1], low[1:, 1:]
    rows, cols = np.meshgrid(np.arange(a.shape[0]), np.arange(a.shape[1]), indexing='ij')
    chance = _hash(cols, rows, SEED + 30) > 0.5
    steep = (np.maximum.reduce([a, b, c, d]) - np.minimum.reduce([a, b, c, d])) > 1.2
    return np.where(steep, np.abs(a - d) < np.abs(b - c), chance)


def coarsen(h):
    """Keeps every STEP-th sample as a mesh corner. The samples in between lie exactly on the cell's two triangles,
    so the mesh, the ground height the game reads and the prop placement all describe the same surface."""
    low = h[::STEP, ::STEP]
    diag = diagonals(low)
    a, b, c, d = low[:-1, :-1], low[:-1, 1:], low[1:, :-1], low[1:, 1:]
    hi = np.zeros((N, N), np.float64)
    hi[::2, ::2] = low
    hi[::2, 1::2] = (low[:, :-1] + low[:, 1:]) / 2
    hi[1::2, ::2] = (low[:-1, :] + low[1:, :]) / 2
    hi[1::2, 1::2] = np.where(diag, (a + d) / 2, (b + c) / 2)
    return hi, diag


def heights():
    gx, gz = grid()
    pd = shapes.roads_distance(gx, gz, ROADS, SEED)
    west, north = gx < 0, gz < 0
    h = np.where(north, np.where(west, castle_height(gx, gz), forest_height(gx, gz, pd)),
                 np.where(west, swamp_height(gx, gz), highland_height(gx, gz)))
    h = apply_ramps(h, gx, gz)
    h *= smooth(PLAZA_R, PLAZA_R + 9, np.hypot(gx, gz))
    h = h + relief(gx, gz, pd)
    edge = HALF - np.maximum(np.abs(gx), np.abs(gz))
    h += np.where(edge < 10, (10 - edge) * 1.8 + vnoise(gx / 4, gz / 4, SEED + 9) * 2, 0)
    hi, diag = coarsen(h)
    return Terrain(hi.astype(np.float32), pd < 2.4, pd, diag)


def ground(h, x, z):
    fx = min(SIZE - 0.001, max(0.0, x + HALF))
    fz = min(SIZE - 0.001, max(0.0, z + HALF))
    i, j = int(fx), int(fz)
    u, v = fx - i, fz - j
    a, b, c, d = h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]
    return float(a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v)


def region_at(x, z):
    if np.hypot(x, z) < PLAZA_R + 3:
        return "plaza"
    return ("castle" if x < 0 else "forest") if z < 0 else ("swamp" if x < 0 else "highlands")


def water_level(x, z):
    r = region_at(x, z)
    return WATER["swamp"] if r == "swamp" else WATER["stream"] if r == "forest" else None
