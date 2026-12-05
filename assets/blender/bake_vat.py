"""Bakes skinned clips into a vertex animation texture for instanced crowds.

Output: <name>_vat.glb (static mesh, one palette material, `_VATINDEX` point attribute),
<name>_vat.bin (float32 RGBA, row = frame, column = source vertex, glTF-space positions) and <name>_vat.json.
"""
import json
import os

import bpy
import numpy as np

import lib


def static_copy(src, coll):
    """Copy the mesh with material colors moved into corner colors, and the source vertex index stored."""
    me = src.data.copy()
    me.name = src.name.replace("_Mesh", "") + "_VAT"
    cols = [tuple(lib.principled(m).inputs["Base Color"].default_value) for m in me.materials]
    ca = me.color_attributes.new("Color", 'FLOAT_COLOR', 'CORNER')
    for p in me.polygons:
        for li in p.loop_indices:
            ca.data[li].color = cols[p.material_index]
        p.material_index = 0
    me.materials.clear()
    me.materials.append(lib.palette_mat("Palette"))
    idx = me.attributes.new("_VATINDEX", 'FLOAT', 'POINT')
    idx.data.foreach_set("value", np.arange(len(me.vertices), dtype=np.float32))
    ob = bpy.data.objects.new(me.name, me)
    coll.objects.link(ob)
    ob.vertex_groups.clear()
    return ob


def make_lod(src, arm, ratio, coll):
    """Decimated copy, still skinned to the same armature, for large crowds."""
    tmp = bpy.data.objects.new(src.name + "_tmp", src.data)
    coll.objects.link(tmp)
    dec = tmp.modifiers.new("Decimate", 'DECIMATE')
    dec.ratio = ratio
    dec.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    bpy.data.objects.remove(tmp, do_unlink=True)
    me.name = src.name + "_LOD"
    lod = bpy.data.objects.new(me.name, me)
    coll.objects.link(lod)
    for vg in src.vertex_groups:
        if vg.name not in lod.vertex_groups:
            lod.vertex_groups.new(name=vg.name)
    lod.parent = arm
    lod.modifiers.new("Armature", 'ARMATURE').object = arm
    return lod


def sample_frames(src, arm, action, count):
    nv = len(src.data.vertices)
    ad = arm.animation_data
    ad.action = bpy.data.actions[action]
    mw = np.array(src.matrix_world, np.float32)
    frames = []
    for f in range(count):
        bpy.context.scene.frame_set(f)
        ev = src.evaluated_get(bpy.context.evaluated_depsgraph_get())
        em = ev.to_mesh()
        co = np.empty(nv * 3, np.float32)
        em.vertices.foreach_get("co", co)
        ev.to_mesh_clear()
        co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        frames.append(np.stack([co[:, 0], co[:, 2], -co[:, 1], np.ones(nv, np.float32)], 1))
    ad.action = None
    return frames


def bake(mesh_name, arm_name, clips, out_dir, basename, fps=24, decimate=None):
    """clips: {clip: (action, frame_count, loop)}"""
    src, arm = bpy.data.objects[mesh_name], bpy.data.objects[arm_name]
    coll = lib.get_coll(basename + "_vat", clear=True)
    if decimate:
        src = make_lod(src, arm, decimate, coll)
    for c in src.users_collection:
        c.hide_viewport = False
    tracks = arm.animation_data.nla_tracks
    muted = [t.mute for t in tracks]
    for t in tracks:
        t.mute = True
    rows, meta_clips = [], {}
    for name, (action, count, loop) in clips.items():
        meta_clips[name] = {"start": len(rows), "frames": count, "fps": fps, "loop": loop}
        rows += sample_frames(src, arm, action, count)
    for t, m in zip(tracks, muted):
        t.mute = m
    data = np.stack(rows).astype('<f4')
    data.tofile(os.path.join(out_dir, basename + "_vat.bin"))

    ob = static_copy(src, coll)
    ob.name = ob.data.name = basename + "_vat"
    first = data[0][:, :3]
    ob.data.vertices.foreach_set("co", np.stack([first[:, 0], -first[:, 2], first[:, 1]], 1).ravel())
    ob.data.update()
    lib.export_glb([ob], os.path.join(out_dir, basename + "_vat.glb"), export_attributes=True,
                   export_animations=False, export_skins=False)
    meta = {"texture": basename + "_vat.bin", "format": "float32 RGBA, row = frame, column = vertex (_VATINDEX)",
            "vertexCount": data.shape[1], "frameCount": data.shape[0], "clips": meta_clips,
            "bounds": {"min": data[..., :3].min((0, 1)).tolist(), "max": data[..., :3].max((0, 1)).tolist()}}
    with open(os.path.join(out_dir, basename + "_vat.json"), "w") as f:
        json.dump(meta, f, indent=2)
    lib.hide_coll(coll.name)
    return meta
