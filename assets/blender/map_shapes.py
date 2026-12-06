"""Noise and distance helpers shared by the terrain and layout code (numpy, no bpy)."""
import numpy as np


def _hash(xi, yi, s):
    h = (xi * 374761393 + yi * 668265263 + s * 2246822519) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffffff) / 4294967296.0


def vnoise(x, y, s):
    x, y = np.asarray(x, np.float64), np.asarray(y, np.float64)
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


def seg_distance(px, pz, a, b):
    (ax, az), (bx, bz) = a, b
    vx, vz = bx - ax, bz - az
    t = np.clip(((px - ax) * vx + (pz - az) * vz) / (vx * vx + vz * vz), 0, 1)
    return np.hypot(px - (ax + t * vx), pz - (az + t * vz))


def polyline_distance(px, pz, pts):
    return np.min([seg_distance(px, pz, a, b) for a, b in zip(pts, pts[1:])], axis=0)


def roads_distance(px, pz, roads, seed):
    wobble = (vnoise(px / 6, pz / 6, seed + 19) - 0.5) * 2
    return np.min([polyline_distance(px, pz, r) for r in roads], axis=0) + wobble
