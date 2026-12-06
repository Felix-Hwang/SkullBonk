"""Cute copies of the hand-made skeleton and goblin (characters.blend): rounded edges, smooth shading,
bigger eyes with a highlight. The originals stay untouched so the step can be re-run."""
import math

import bmesh
import bpy
from mathutils import Vector

import lib

CHARACTERS = {
    "Skeleton": dict(mesh="Skeleton_Mesh", eye="SK_Eye", socket="SK_Dark", grow=1.25),
    "Goblin": dict(mesh="Goblin_Mesh", eye="GB_Eye", socket="GB_Dark", grow=1.3),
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


def shine_spots(eyes, deform):
    """Where each eye's highlight goes, taken before rounding changes the topology."""
    spots = []
    for verts, c, normal, island in eyes:
        size = max((v.co - c).length for f in island for v in f.verts)
        front = max((v.co - c).dot(normal) for v in verts)
        side = Vector((1 if c.x >= 0 else -1, 0, 0))
        p = c + normal * (front + 0.004) + side * size * 0.25 + Vector((0, 0, size * 0.3))
        spots.append((p, normal, size * 0.22, dict(next(iter(verts))[deform])))
    return spots


def add_shine(bm, spots, mi, deform):
    """A small white highlight disc on the upper outer corner of each eye."""
    for p, normal, r, weights in spots:
        ring = []
        for k in range(6):
            a = k / 6 * math.tau
            v = bm.verts.new(p + Vector((r * math.cos(a), 0, r * math.sin(a))))
            for gi, w in weights.items():
                v[deform][gi] = w
            ring.append(v)
        f = bm.faces.new(ring)
        f.material_index = mi
        f.normal_update()
        if f.normal.dot(normal) < 0:
            f.normal_flip()


def round_edges(bm):
    """Rounded bevels shade smooth; the original flat faces stay flat so they keep one clean normal."""
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.6]
    for f in bm.faces:
        f.smooth = False
    made = bmesh.ops.bevel(bm, geom=edges, offset=18, offset_type='PERCENT', segments=2, profile=0.5,
                           affect='EDGES', clamp_overlap=True)
    for f in made["faces"]:
        f.smooth = True


def cute_mesh(src, spec, rounded, name):
    me = src.data.copy()
    shine = lib.make_mat("CH_Shine", 0xffffff, 0.3, emit=1.0)
    me.materials.append(shine)
    bm = bmesh.new()
    bm.from_mesh(me)
    deform = bm.verts.layers.deform.verify()
    eyes = eye_parts(bm, me.materials, spec)
    grow_eyes(eyes, spec["grow"])
    spots = shine_spots(eyes, deform)
    if rounded:
        round_edges(bm)
    else:
        lib.split_hard_edges(bm)
        for f in bm.faces:
            f.smooth = True
    add_shine(bm, spots, len(me.materials) - 1, deform)
    bm.to_mesh(me)
    bm.free()
    me.name = name
    return me


def remove_old(name):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    for me in [m for m in bpy.data.meshes if m.name.startswith(name) and m.users == 0]:
        bpy.data.meshes.remove(me)


def cute_copy(arm_name, spec, rounded=True):
    src, arm = bpy.data.objects[spec["mesh"]], bpy.data.objects[arm_name]
    name = spec["mesh"].replace("_Mesh", "_Cute" if rounded else "_CuteLod")
    remove_old(name)
    ob = bpy.data.objects.new(name, cute_mesh(src, spec, rounded, name))
    src.users_collection[0].objects.link(ob)
    ob.parent = arm
    ob.matrix_world = src.matrix_world.copy()
    for vg in src.vertex_groups:
        ob.vertex_groups.new(name=vg.name)
    ob.modifiers.new("Armature", 'ARMATURE').object = arm
    src.hide_set(True)
    return ob


def build():
    return {name: (bpy.data.objects[name], cute_copy(name, spec)) for name, spec in CHARACTERS.items()}
