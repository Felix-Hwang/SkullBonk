import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


LOW_POLY = True
PASTEL = 0.0 if LOW_POLY else 0.08
SMOOTH_ANGLE = math.radians(50)
BEVEL_SEGS = 2
BALL_SEGS, BALL_RINGS, CYL_SEGS, LIMB_SEGS = 6, 4, 6, 5


def pastel(c):
    return c + (1 - c) * PASTEL


def hexcol(h):
    return tuple(srgb_to_linear(pastel(((h >> s) & 255) / 255)) for s in (16, 8, 0)) + (1.0,)


def split_hard_edges(bm, sharp=False, soft=False):
    """Smooth shading everywhere; edges sharper than SMOOTH_ANGLE (or all of them with sharp) get split vertices.
    Low poly keeps every face flat, so nothing needs splitting."""
    if soft or LOW_POLY:
        return
    edges = [e for e in bm.edges if sharp or len(e.link_faces) != 2 or e.calc_face_angle(0) > SMOOTH_ANGLE]
    if edges:
        bmesh.ops.split_edges(bm, edges=edges)


def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def make_mat(name, hexc, rough=0.85, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = principled(m)
    col = hexcol(hexc)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = col
    return m


def palette_mat(name, emissive=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = principled(m)
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Color"
    nt.links.new(ca.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    if emissive:
        nt.links.new(ca.outputs[0], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.0
    return m


def get_coll(name, clear=False):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    if clear:
        c.hide_viewport = False
        c.hide_render = False
        for o in list(c.objects):
            data = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if isinstance(data, bpy.types.Mesh) and data.users == 0:
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Armature) and data.users == 0:
                bpy.data.armatures.remove(data)
    return c


def hide_coll(name, hidden=True):
    c = bpy.data.collections.get(name)
    if c:
        c.hide_viewport = hidden
        c.hide_render = hidden


class Builder:
    """Low-poly part builder. Each part is rigidly bound to one bone and uses one material."""

    def __init__(self, bones, mats):
        self.bm = bmesh.new()
        self.dl = self.bm.verts.layers.deform.verify()
        self.bones = bones
        self.mats = mats

    def _merge(self, tmp, matrix, mat, bone, sharp=False, soft=False):
        split_hard_edges(tmp, sharp, soft)
        tmp.transform(matrix)
        mi = self.mats.index(mat)
        gi = self.bones.index(bone)
        vmap = {}
        for v in tmp.verts:
            nv = self.bm.verts.new(v.co)
            nv[self.dl][gi] = 1.0
            vmap[v] = nv
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = mi
            nf.smooth = not LOW_POLY
        tmp.free()

    @staticmethod
    def _bevel(tmp, bevel, segs=BEVEL_SEGS):
        if bevel > 0 and not LOW_POLY:
            bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=segs, affect='EDGES', profile=0.5)

    @staticmethod
    def _scale(tmp, scale):
        for v in tmp.verts:
            v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))

    def box(self, size, loc, mat, bone, rot=(0, 0, 0), bevel=0.0, taper=None, bevel_segs=BEVEL_SEGS, **shade):
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        if taper:
            for v in tmp.verts:
                if v.co.z > 0:
                    v.co.x *= taper[0]
                    v.co.y *= taper[1]
        self._scale(tmp, size)
        self._bevel(tmp, bevel, bevel_segs)
        self._merge(tmp, Matrix.LocRotScale(Vector(loc), Euler(rot), None), mat, bone, **shade)

    def cyl(self, r1, r2, depth, loc, mat, bone, rot=(0, 0, 0), segs=10, bevel=0.0, **shade):
        tmp = bmesh.new()
        bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=min(segs, CYL_SEGS) if LOW_POLY else segs, radius1=r1, radius2=r2, depth=depth)
        self._bevel(tmp, bevel)
        self._merge(tmp, Matrix.LocRotScale(Vector(loc), Euler(rot), None), mat, bone, **shade)

    def seg(self, a, b, r1, r2, mat, bone, segs=8, **shade):
        a, b = Vector(a), Vector(b)
        d = b - a
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        tmp = bmesh.new()
        bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=min(segs, LIMB_SEGS) if LOW_POLY else segs,
                              radius1=r1, radius2=r2, depth=d.length)
        self._merge(tmp, Matrix.LocRotScale((a + b) / 2, q, None), mat, bone, **shade)

    def ball(self, r, loc, mat, bone, scale=(1, 1, 1), rot=(0, 0, 0), segs=12, rings=8, **shade):
        tmp = bmesh.new()
        if LOW_POLY:
            segs, rings = min(segs, BALL_SEGS), min(rings, BALL_RINGS)
        bmesh.ops.create_uvsphere(tmp, u_segments=segs, v_segments=rings, radius=r)
        self._scale(tmp, scale)
        sharp = shade.get('sharp', False)
        self._merge(tmp, Matrix.LocRotScale(Vector(loc), Euler(rot), None), mat, bone, sharp=sharp, soft=not sharp)

    def disc(self, r, loc, mat, bone, normal=(0, -1, 0), scale=(1, 1), segs=8):
        """One-sided flat n-gon facing 'normal': eyes, highlights, blush."""
        tmp = bmesh.new()
        bmesh.ops.create_circle(tmp, cap_ends=True, segments=segs, radius=r)
        for v in tmp.verts:
            v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], 0))
        q = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
        self._merge(tmp, Matrix.LocRotScale(Vector(loc), q, None), mat, bone, soft=True)

    def rock(self, r, loc, mat, bone=None, scale=(1, 1, 1), rot=(0, 0, 0), seed=0, jitter=0.25, **shade):
        rng = random.Random(seed)
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=r)
        floor = -r * scale[2] * 0.35
        for v in tmp.verts:
            k = 1 + (rng.random() - 0.5) * 2 * jitter
            v.co = Vector((v.co.x * scale[0] * k, v.co.y * scale[1] * k, max(floor, v.co.z * scale[2] * k)))
        sharp = shade.get('sharp', False)
        self._merge(tmp, Matrix.LocRotScale(Vector(loc), Euler(rot), None), mat, bone, sharp=sharp, soft=not sharp)

    def to_object(self, name, coll):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        for b in self.bones:
            ob.vertex_groups.new(name=b)
        return ob


class ColorBuilder(Builder):
    """Same primitives, but 'mat' is a hex color stored as a face-corner color on one palette material."""

    def __init__(self, emissive=()):
        self.bm = bmesh.new()
        self.cl = self.bm.loops.layers.float_color.new("Color")
        self.emissive = set(emissive)
        self.bones = [None]
        self.mats = [palette_mat("Palette")]

    def _material_index(self, col):
        # glTF has no per-vertex emission, so each glowing color gets its own small material
        if col not in self.emissive:
            return 0
        mat = make_mat(f"Glow_{col:06x}", col, 0.4, emit=1.0)
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _merge(self, tmp, matrix, col, bone=None, sharp=False, soft=False):
        split_hard_edges(tmp, sharp, soft)
        tmp.transform(matrix)
        c = hexcol(col)
        mi = self._material_index(col)
        vmap = {v: self.bm.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = mi
            nf.smooth = not LOW_POLY
            for lp in nf.loops:
                lp[self.cl] = c
        tmp.free()

    def to_object(self, name, coll):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        return ob


def _surface(center, loc, normal):
    if center is None:
        return Vector(normal).normalized()
    return (Vector(loc) - Vector(center)).normalized()


def eyes(B, loc, gap, size, cols, bone, center=None, normal=(0, -1, 0), look=(0.0, -0.12), segs=8):
    """Big cartoon eyes: sclera, pupil and a highlight, mirrored across x.
    cols = (sclera, pupil, shine) as materials (Builder) or hex colors (ColorBuilder).
    center: the head's centre, so each eye faces out of a round head."""
    sclera, pupil, shine = cols
    x, y, z = loc
    for s in (1, -1):
        p = Vector((s * gap, y, z))
        n = _surface(center, p, normal)
        side = n.cross(Vector((0, 0, 1))).normalized() if abs(n.z) < 0.99 else Vector((1, 0, 0))
        up = side.cross(n).normalized()
        B.disc(size, p, sclera, bone, n, scale=(1, 1.12), segs=segs)
        pp = p + n * size * 0.06 + side * (s * look[0] * size) + up * (look[1] * size)
        B.disc(size * 0.62, pp, pupil, bone, n, segs=max(5, segs - 2))
        hp = pp + n * size * 0.06 - side * (s * size * 0.22) + up * (size * 0.24)
        if not LOW_POLY:
            B.disc(size * 0.2, hp, shine, bone, n, segs=4)


def blush(B, loc, gap, size, col, bone, center=None, normal=(0, -1, 0)):
    if LOW_POLY:
        return
    x, y, z = loc
    for s in (1, -1):
        p = Vector((s * gap, y, z))
        B.disc(size, p, col, bone, _surface(center, p, normal), scale=(1.35, 0.8), segs=6)


def make_armature(name, spec, coll):
    """spec: list of (bone, head, tail, parent)."""
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    coll.objects.link(ob)
    view = bpy.context.view_layer
    view.objects.active = ob
    for o in view.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for bn, h, t, p in spec:
        eb = arm.edit_bones.new(bn)
        eb.head, eb.tail, eb.roll = h, t, 0
        if p:
            eb.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones:
        pb.rotation_mode = 'XYZ'
    return ob


def bind(mesh_ob, arm_ob):
    mesh_ob.parent = arm_ob
    mod = mesh_ob.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm_ob


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)


def animate(arm, name, keys, loop=True, loc_bones=("hips", "root")):
    """keys: {frame: {bone: {'r': euler, 'l': location, 's': scale}}}; bones missing at a frame are keyed at rest."""
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    if arm.animation_data is None:
        arm.animation_data_create()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    used, scaled = set(), set()
    for d in keys.values():
        used |= set(d)
        scaled |= {bn for bn, v in d.items() if 's' in v}
    for fr, d in sorted(keys.items()):
        for bn in used:
            pb = arm.pose.bones[bn]
            v = d.get(bn, {})
            pb.rotation_euler = v.get('r', (0, 0, 0))
            pb.location = v.get('l', (0, 0, 0))
            pb.keyframe_insert("rotation_euler", frame=fr, group=bn)
            if bn in loc_bones:
                pb.keyframe_insert("location", frame=fr, group=bn)
            if bn in scaled:
                pb.scale = v.get('s', (1, 1, 1))
                pb.keyframe_insert("scale", frame=fr, group=bn)
    frames = sorted(keys)
    act.frame_range = (frames[0], frames[-1])
    act.use_frame_range = True
    act.use_cyclic = loop
    arm.animation_data.action = None
    reset_pose(arm)
    return act


def mirror(d):
    out = {}
    for bn, v in d.items():
        if bn.endswith(".L"):
            nb = bn[:-2] + ".R"
        elif bn.endswith(".R"):
            nb = bn[:-2] + ".L"
        else:
            nb = bn
        r = v.get('r', (0, 0, 0))
        out[nb] = dict(v, r=(r[0], -r[1], -r[2]))
    return out


def push_nla(arm, actions, prefix_len=3):
    """One NLA track per action so the glTF exporter writes them as separate clips."""
    ad = arm.animation_data
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    for a in actions:
        act = bpy.data.actions[a]
        tr = ad.nla_tracks.new()
        tr.name = a[prefix_len:]
        tr.strips.new(tr.name, int(act.frame_range[0]), act)


def merge_mesh_instances(name, items, coll):
    """Bake many transformed copies of meshes into one mesh without bpy.ops.
    items: list of (mesh, Matrix). Material slots are unified by material."""
    cos, loops, starts, totals, mats, cols = [], [], [], [], [], []
    v_off = l_off = 0
    materials = []
    for me, _ in items:
        for m in me.materials:
            if m not in materials:
                materials.append(m)
    for me, mtx in items:
        nv, nl, npoly = len(me.vertices), len(me.loops), len(me.polygons)
        co = np.empty(nv * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        m = np.array(mtx, np.float32)
        cos.append(co @ m[:3, :3].T + m[:3, 3])
        vi = np.empty(nl, np.int32)
        me.loops.foreach_get("vertex_index", vi)
        loops.append(vi + v_off)
        st = np.empty(npoly, np.int32)
        me.polygons.foreach_get("loop_start", st)
        starts.append(st + l_off)
        tt = np.empty(npoly, np.int32)
        me.polygons.foreach_get("loop_total", tt)
        totals.append(tt)
        mi = np.empty(npoly, np.int32)
        me.polygons.foreach_get("material_index", mi)
        remap = np.array([materials.index(m) for m in me.materials], np.int32)
        mats.append(remap[mi])
        c = np.empty(nl * 4, np.float32)
        me.color_attributes["Color"].data.foreach_get("color", c)
        cols.append(c)
        v_off += nv
        l_off += nl
    out = bpy.data.meshes.new(name)
    allco = np.concatenate(cos)
    out.vertices.add(len(allco))
    out.vertices.foreach_set("co", allco.ravel())
    allloops = np.concatenate(loops)
    out.loops.add(len(allloops))
    out.loops.foreach_set("vertex_index", allloops)
    allst = np.concatenate(starts)
    out.polygons.add(len(allst))
    out.polygons.foreach_set("loop_start", allst)
    out.polygons.foreach_set("loop_total", np.concatenate(totals))
    out.polygons.foreach_set("material_index", np.concatenate(mats))
    out.update(calc_edges=True)
    ca = out.color_attributes.new("Color", 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set("color", np.concatenate(cols))
    for m in materials:
        out.materials.append(m)
    out.polygons.foreach_set("use_smooth", np.full(len(allst), not LOW_POLY, bool))
    ob = bpy.data.objects.new(name, out)
    coll.objects.link(ob)
    return ob


def export_glb(objs, path, **kw):
    view = bpy.context.view_layer
    unhidden = []
    for o in view.objects:
        o.select_set(False)
    for o in objs:
        for c in o.users_collection:
            if c.hide_viewport:
                c.hide_viewport = False
                unhidden.append(c)
        o.hide_viewport = False
        o.hide_set(False)
        o.select_set(True)
    view.objects.active = objs[0]
    args = dict(filepath=path, export_format='GLB', use_selection=True, export_lights=False,
                export_cameras=False, export_vertex_color='MATERIAL', export_yup=True, export_normals=not LOW_POLY)
    args.update(kw)
    result = bpy.ops.export_scene.gltf(**args)
    for c in unhidden:
        c.hide_viewport = True
    return result


def glb_json(path):
    import json
    import struct
    data = open(path, "rb").read()
    n = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + n])
