"""Builds the arena: terrain chunks, merged prop chunks, and the data the game needs (heights, obstacles)."""
import json
import os
from collections import Counter

import bpy
import numpy as np
from mathutils import Matrix

import lib
import map_layout
import map_terrain
from map_terrain import AREAS, CHUNK, HALF, SIZE, ground


def prop_chunks(items, h, props, coll):
    groups = {}
    for p in items:
        key = (min(3, int((p[1] + HALF) // CHUNK)), min(3, int((p[2] + HALF) // CHUNK)))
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


def write_data(h, items, out_dir):
    h.astype('<f4').tofile(os.path.join(out_dir, "map_height.bin"))
    obstacles = [{"type": n, "x": round(x, 2), "z": round(z, 2), "r": round(map_layout.BLOCK[n] * s, 2)}
                 for n, x, z, _, s in items if n in map_layout.BLOCK]
    meta = {
        "size": SIZE, "half": HALF,
        "height": {"file": "map_height.bin", "format": "float32 little-endian, (size+1)^2, row j = z + half, column i = x + half",
                   "resolution": SIZE + 1, "sample": "bilinear, same as the prototype's groundAt"},
        "playableBounds": HALF - 8.5,
        "spawn": {"x": 0, "z": 0},
        "areas": {k: {"x": v[0], "z": v[1], "r": v[2]} for k, v in AREAS.items()},
        "obstacles": obstacles,
        "props": dict(Counter(p[0] for p in items)),
    }
    with open(os.path.join(out_dir, "map.json"), "w") as f:
        json.dump(meta, f, indent=1)
    return meta


def build(props, out_dir):
    coll = lib.get_coll("Map", clear=True)
    h, pathmask, terrain = map_terrain.build(coll)
    items = map_layout.build(h, pathmask)
    chunks = prop_chunks(items, h, props, coll)
    meta = write_data(h, items, out_dir)
    return terrain + chunks, meta
