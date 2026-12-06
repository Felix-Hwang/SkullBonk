"""Low-poly copies of the hand-made skeleton and goblin: flat shading and slightly bigger eyes.
The originals stay untouched so the step can be re-run."""
import bmesh
import bpy
from mathutils import Matrix, Vector

import lib

CHARACTERS = {
    "Skeleton": dict(mesh="Skeleton_Mesh", eye="SK_Eye", socket="SK_Dark", grow=1.0, scarf=True),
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


SCARF_COLOR = 0x3a7de0
BONE_COLORS = {"SK_Bone": 0xfaf2dc, "SK_BoneShade": 0xd8c498}
EYE_GLOW = 1.6


def set_color(mat, hexc, glow=None):
    bsdf = lib.principled(mat)
    bsdf.inputs["Base Color"].default_value = lib.hexcol(hexc)
    if glow:
        bsdf.inputs["Emission Color"].default_value = lib.hexcol(hexc)
        bsdf.inputs["Emission Strength"].default_value = glow


def restyle_materials(me):
    for mat in me.materials:
        if mat.name in BONE_COLORS:
            set_color(mat, BONE_COLORS[mat.name])
        elif mat.name == "SK_Eye":
            bsdf = lib.principled(mat)
            bsdf.inputs["Emission Color"].default_value = bsdf.inputs["Base Color"].default_value
            bsdf.inputs["Emission Strength"].default_value = EYE_GLOW


def scarf_parts():
    """(kind, centre, size, rotation) of the collar and the two tails, in the skeleton's local space."""
    return [("cone", (0, 0.0, 1.66), (0.27, 0.23, 0.17), (0, 0, 0)),
            ("cube", (0.12, 0.26, 1.46), (0.17, 0.035, 0.52), (0.18, 0, -0.1)),
            ("cube", (-0.08, 0.29, 1.4), (0.15, 0.035, 0.4), (0.25, 0, 0.12)),
            ("cube", (0.2, -0.2, 1.62), (0.13, 0.12, 0.13), (0, 0, 0.5))]


def add_scarf(ob):
    mat = lib.make_mat("SK_Scarf", SCARF_COLOR, 0.8)
    if mat.name not in [m.name for m in ob.data.materials]:
        ob.data.materials.append(mat)
    index = [m.name for m in ob.data.materials].index("SK_Scarf")
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    dl = bm.verts.layers.deform.verify()
    group = ob.vertex_groups["chest"].index
    for kind, (x, y, z), size, rot in scarf_parts():
        mtx = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[0], 4, 'X')
        if kind == "cone":
            res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=6, radius1=size[0], radius2=size[1],
                                        depth=size[2], matrix=mtx)
        else:
            res = bmesh.ops.create_cube(bm, size=1.0, matrix=mtx @ Matrix.Diagonal(Vector((*size, 1.0))))
        for v in res["verts"]:
            v[dl][group] = 1.0
            for f in v.link_faces:
                f.material_index = index
                f.smooth = False
    bm.to_mesh(ob.data)
    bm.free()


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
    if spec.get("scarf"):
        restyle_materials(ob.data)
        add_scarf(ob)
    src.hide_set(True)
    return ob


def build():
    return {name: (bpy.data.objects[name], low_copy(name, spec)) for name, spec in CHARACTERS.items()}
