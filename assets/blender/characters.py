"""The skeleton (rebuilt in skeleton_mesh) and a flat-shaded, vertex-coloured copy of the hand-made goblin.
The originals stay untouched so the step can be re-run."""
import bmesh
import bpy
from mathutils import Vector

import paint
import skeleton_mesh

CHARACTERS = {
    "Goblin": dict(mesh="Goblin_Mesh", eye="GB_Eye", socket="GB_Dark", grow=1.1),
}
EYE_REACH = 0.08


def material_islands(bm, mi):
    """Connected groups of faces that use material index mi."""
    seen, islands = set(), []
    for f in bm.faces:
        if f.material_index != mi or f in seen:
            continue
        stack, island = [f], []
        seen.add(f)
        while stack:
            g = stack.pop()
            island.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h.material_index == mi and h not in seen:
                        seen.add(h)
                        stack.append(h)
        islands.append(island)
    return islands


def centroid(verts):
    return sum((v.co for v in verts), Vector()) / len(verts)


def eye_parts(bm, mats, spec):
    """Each eye island plus any socket/pupil island right next to it, as vertex sets with their centre."""
    names = [m.name for m in mats]
    socket = material_islands(bm, names.index(spec["socket"]))
    eyes = []
    for island in material_islands(bm, names.index(spec["eye"])):
        verts = {v for f in island for v in f.verts}
        c = centroid(verts)
        for s in socket:
            sv = {v for f in s for v in f.verts}
            if (centroid(sv) - c).length < EYE_REACH:
                verts |= sv
        normal = sum((f.normal for f in island), Vector()).normalized()
        eyes.append((verts, c, normal, island))
    return eyes


def grow_eyes(eyes, factor):
    for verts, c, _, _ in eyes:
        for v in verts:
            v.co = c + (v.co - c) * factor


def flat_mesh(src, spec, name):
    me = src.data.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    grow_eyes(eye_parts(bm, me.materials, spec), spec["grow"])
    for f in bm.faces:
        f.smooth = False
    bm.to_mesh(me)
    bm.free()
    me.name = name
    return me


def remove_old(name):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    for me in [m for m in bpy.data.meshes if m.name.startswith(name) and m.users == 0]:
        bpy.data.meshes.remove(me)


def low_copy(arm_name, spec):
    src, arm = bpy.data.objects[spec["mesh"]], bpy.data.objects[arm_name]
    name = spec["mesh"].replace("_Mesh", "_Low")
    for stale in (name, spec["mesh"].replace("_Mesh", "_Cute"), spec["mesh"].replace("_Mesh", "_CuteLod")):
        remove_old(stale)
    ob = bpy.data.objects.new(name, flat_mesh(src, spec, name))
    src.users_collection[0].objects.link(ob)
    ob.parent = arm
    ob.matrix_world = src.matrix_world.copy()
    for vg in src.vertex_groups:
        ob.vertex_groups.new(name=vg.name)
    ob.modifiers.new("Armature", 'ARMATURE').object = arm
    paint.paint(ob)
    src.hide_set(True)
    return ob


def build():
    out = {"Skeleton": skeleton_mesh.build()}
    out.update({name: (bpy.data.objects[name], low_copy(name, spec)) for name, spec in CHARACTERS.items()})
    return out
