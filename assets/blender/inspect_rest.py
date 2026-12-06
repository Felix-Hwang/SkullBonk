"""Rest-pose, vertex-coloured GLB copies of the monsters in .snaps/, for tools/model_preview.html (?u=.snaps/rest_goblin.glb)."""
import os

import bpy

import bake_vat
import lib

SNAPS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".snaps")


def rest_glb(uid, mesh_name=None):
    os.makedirs(SNAPS, exist_ok=True)
    src = bpy.data.objects[mesh_name or f"EN_{uid}_Mesh"]
    coll = lib.get_coll("_inspect", clear=True)
    ob = bake_vat.static_copy(src, coll)
    path = os.path.join(SNAPS, f"rest_{uid}.glb")
    lib.export_glb([ob], path, export_attributes=True, export_animations=False, export_skins=False)
    bpy.data.objects.remove(ob, do_unlink=True)
    lib.hide_coll("_inspect")
    return path
