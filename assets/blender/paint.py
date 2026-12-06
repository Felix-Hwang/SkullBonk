"""Turns a mesh with one material per colour into the game's vertex-colour form:
one palette material fed by per-face colours (with facet tone variation) plus a small material per glowing colour."""
import facet
import lib


def base_color(mat):
    return tuple(lib.principled(mat).inputs["Base Color"].default_value)


def glows(mat):
    bsdf = lib.principled(mat)
    return bsdf.inputs["Emission Strength"].default_value > 0 and any(bsdf.inputs["Emission Color"].default_value[:3])


def paint(ob, spread=facet.TONE_SPREAD):
    me = ob.data
    old = list(me.materials)
    palette = lib.palette_mat("Palette")
    slots = [palette] + [m for m in old if glows(m)]
    remap = [slots.index(m) if m in slots else 0 for m in old]
    ca = me.color_attributes.get("Color") or me.color_attributes.new("Color", 'FLOAT_COLOR', 'CORNER')
    for p in me.polygons:
        mat = old[p.material_index]
        color = base_color(mat)
        if not glows(mat):
            color = facet.tone(color, facet.face_key(p.center), p.normal.z, spread)
        for li in p.loop_indices:
            ca.data[li].color = color
        p.material_index = remap[p.material_index]
    me.materials.clear()
    for m in slots:
        me.materials.append(m)
    return ob
