"""Shared skeleton, animation and bake helpers for the monster models.

Every monster ends up as enemy_<id>_vat.{glb,bin,json} with a looping 'Run' (12 frames)
and a one-shot 'Attack' (20 frames), the clips the game's VAT crowd expects.
Front is Blender -Y. Leg and arm bones point down: negative X rotation swings them forward.
"""
import os

import lib
from lib import animate, mirror

RUN_FRAMES, ATTACK_FRAMES = 12, 20


def r(x, y=0.0, z=0.0):
    return {'r': (x, y, z)}


def biped_spec(leg=0.45, torso=0.45, shoulder=0.3, arm=0.5, hip=0.14, head=0.3, lean=0.0):
    top = leg + torso
    spec = [
        ("root", (0, 0, 0), (0, 0.2, 0), None),
        ("hips", (0, 0, leg), (0, 0, leg + 0.1), "root"),
        ("spine", (0, 0, leg + 0.1), (0, -lean, top), "hips"),
        ("head", (0, -lean, top), (0, -lean, top + head), "spine"),
    ]
    for s, n in ((1, "L"), (-1, "R")):
        sh = (s * shoulder, -lean, top - 0.06)
        elbow = (s * (shoulder + 0.05), -lean, top - 0.06 - arm / 2)
        spec += [
            (f"upperarm.{n}", sh, elbow, "spine"),
            (f"forearm.{n}", elbow, (s * (shoulder + 0.07), -lean - 0.03, top - 0.06 - arm), f"upperarm.{n}"),
            (f"thigh.{n}", (s * hip, 0, leg), (s * hip, 0, leg / 2), "hips"),
            (f"shin.{n}", (s * hip, 0, leg / 2), (s * hip, 0.01, 0.02), f"thigh.{n}"),
        ]
    return spec


def run_cycle(arm, name, stride=0.7, bounce=0.04, lean=0.15, swing=0.5, arms=None, head=0.0):
    """Four-pose run. 'arms' overrides both arm poses (e.g. a zombie's outstretched arms)."""
    contact = {"hips": {'l': (0, -bounce, 0)}, "spine": r(lean, 0.08), "head": r(head - lean * 0.5),
               "thigh.L": r(-stride), "shin.L": r(0.25), "thigh.R": r(stride * 0.7), "shin.R": r(0.6),
               "upperarm.L": r(swing * 0.8, 0, -0.1), "forearm.L": r(-0.4),
               "upperarm.R": r(-swing, 0, 0.1), "forearm.R": r(-0.6)}
    passing = {"hips": {'l': (0, bounce, 0)}, "spine": r(lean, -0.02), "head": r(head - lean * 0.5),
               "thigh.L": r(0.1), "shin.L": r(0.3), "thigh.R": r(-0.4), "shin.R": r(1.1),
               "upperarm.L": r(0.1, 0, -0.1), "forearm.L": r(-0.5),
               "upperarm.R": r(-0.1, 0, 0.1), "forearm.R": r(-0.5)}
    poses = [contact, passing, mirror(contact), mirror(passing)]
    if arms:
        for p in poses:
            p.update(arms)
    keys = {i * 3: p for i, p in enumerate(poses)}
    keys[RUN_FRAMES] = contact
    return animate(arm, name, keys)


def swing_attack(arm, name, both=False, lean=0.15):
    """Overhead strike with the right arm (or both arms for a slam)."""
    rest = {"spine": r(lean), "upperarm.R": r(-0.3, 0, 0.1), "forearm.R": r(-0.5),
            "upperarm.L": r(0.2, 0, -0.1), "forearm.L": r(-0.4)}
    wind = {"spine": r(-0.35, 0.15), "head": r(0.2), "hips": {'l': (0, 0.05, 0)},
            "upperarm.R": r(-2.8, 0, 0.2), "forearm.R": r(-0.7), "thigh.L": r(-0.35), "shin.L": r(0.3),
            "upperarm.L": r(-2.6 if both else 0.4, 0, -0.2), "forearm.L": r(-0.6)}
    hit = {"spine": r(0.55, -0.1), "head": r(-0.1), "hips": {'l': (0, -0.08, 0)},
           "upperarm.R": r(-0.5, 0, 0.1), "forearm.R": r(-0.1), "thigh.L": r(-0.6), "shin.L": r(0.5),
           "thigh.R": r(0.3), "shin.R": r(0.3),
           "upperarm.L": r(-0.5 if both else 0.3, 0, -0.1), "forearm.L": r(-0.1 if both else -0.4)}
    return animate(arm, name, {0: rest, 8: wind, 12: hit, 15: hit, ATTACK_FRAMES: rest}, loop=False)


def materials(uid, colors):
    """colors: {key: hex or (hex, emit)} -> {key: material}"""
    out = {}
    for key, c in colors.items():
        hexc, emit = c if isinstance(c, tuple) else (c, 0.0)
        out[key] = lib.make_mat(f"EN_{uid}_{key}", hexc, 0.8, emit=emit)
    return out


def make_rig(uid, spec, parts, colors):
    """parts(builder, materials) adds geometry; returns (armature, mesh)."""
    coll = lib.get_coll(f"Enemy_{uid}", clear=True)
    arm = lib.make_armature(f"EN_{uid}", spec, coll)
    M = materials(uid, colors)
    B = lib.Builder([b[0] for b in spec], list(M.values()))
    parts(B, M)
    mesh = B.to_object(f"EN_{uid}_Mesh", coll)
    lib.bind(mesh, arm)
    return arm, mesh


def bake_monster(uid, arm, mesh, run_action, attack_action, out_dir):
    import bake_vat
    lib.push_nla(arm, [run_action, attack_action], prefix_len=len(uid) + 4)
    clips = {"Run": (run_action, RUN_FRAMES, True), "Attack": (attack_action, ATTACK_FRAMES, False)}
    meta = bake_vat.bake(mesh.name, arm.name, clips, out_dir, f"enemy_{uid}")
    return meta["vertexCount"]


def out_dir():
    here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"C:\Source\SkullBonk\assets\blender"
    return os.path.join(os.path.dirname(here), "models")
