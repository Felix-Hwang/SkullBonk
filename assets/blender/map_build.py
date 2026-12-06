"""Builds the arena: terrain chunks, water, merged prop chunks, and the data the game needs."""
import json
import os
from collections import Counter

import bpy
import numpy as np
from mathutils import Matrix

import lib
import map_layout
import map_mesh
from map_regions import SHRINES
from map_terrain import CHUNK, HALF, PLAZA_R, REGIONS, SIZE, ground

CLIFF_STEP, CLIFF_SLOPE, CLIFF_R = 2, 1.1, 1.3


def prop_chunks(items, h, props, coll):
    groups = {}
    last = SIZE // CHUNK - 1
    for p in items:
        key = (min(last, int((p[1] + HALF) // CHUNK)), min(last, int((p[2] + HALF) // CHUNK)))
        groups.setdefault(key, []).append(p)
    objs = []
    for (ci, cj), group in sorted(groups.items()):
        inst = []
        for name, x, z, rot, s in group:
            # sink slightly so props on slopes do not float
            mtx = Matrix.LocRotScale((x, -z, ground(h, x, z) - 0.08 * s), Matrix.Rotation(rot, 3, 'Z').to_quaternion(), (s, s, s))
            inst.append((props[name].data, mtx))
        objs.append(lib.merge_mesh_instances(f"Props_{ci}_{cj}", inst, coll))
    return objs


def cliff_obstacles(h):
    """Circles on steep faces. 'top' lets anything already above the cliff walk (or fall) over it."""
    out = []
    lim = HALF - 9
    for j in range(2, SIZE - 1, CLIFF_STEP):
        for i in range(2, SIZE - 1, CLIFF_STEP):
            x, z = i - HALF, j - HALF
            if max(abs(x), abs(z)) > lim:
                continue
            gx = (h[j, i + 1] - h[j, i - 1]) / 2
            gz = (h[j + 1, i] - h[j - 1, i]) / 2
            if np.hypot(gx, gz) < CLIFF_SLOPE:
                continue
            top = float(h[j - 2:j + 3, i - 2:i + 3].max())
            out.append({"type": "cliff", "x": float(x), "z": float(z), "r": CLIFF_R, "top": round(top, 1)})
    return out


def prop_obstacles(items):
    out = []
    for n, x, z, rot, s in items:
        for cx, cz, r in map_layout.world_circles(n, x, z, rot, s):
            out.append({"type": n, "x": round(cx, 2), "z": round(cz, 2), "r": round(r, 2)})
    return out


def write_data(h, items, out_dir):
    h.astype('<f4').tofile(os.path.join(out_dir, "map_height.bin"))
    shrines = [dict(s, y=round(ground(h, s["x"], s["z"]), 2)) for s in SHRINES]
    meta = {
        "size": SIZE, "half": HALF,
        "height": {"file": "map_height.bin", "format": "float32 little-endian, (size+1)^2, row j = z + half, column i = x + half",
                   "resolution": SIZE + 1, "sample": "bilinear, same as the prototype's groundAt"},
        "playableBounds": HALF - 8.5,
        "spawn": {"x": 0, "z": 0},
        "plazaRadius": PLAZA_R + 3,
        "regions": REGIONS,
        "shrines": shrines,
        "obstacles": prop_obstacles(items) + cliff_obstacles(h),
        "props": dict(Counter(p[0] for p in items)),
    }
    with open(os.path.join(out_dir, "map.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
    return meta


def build(props, out_dir):
    coll = lib.get_coll("Map", clear=True)
    h, pathmask, terrain = map_mesh.build(coll)
    items = map_layout.build(h, pathmask)
    chunks = prop_chunks(items, h, props, coll)
    meta = write_data(h, items, out_dir)
    return terrain + chunks, meta
