"""Slime, bat, mushroom soldier and ghost: the small or non-humanoid monsters."""
import math

from lib import animate
from enemy_rig import ATTACK_FRAMES, RUN_FRAMES, biped_spec, face, limbs, on_ball, r, run_cycle, swing_attack


# ---- slime -------------------------------------------------------------------------------

SLIME = {"spec": [("root", (0, 0, 0), (0, 0.2, 0), None), ("body", (0, 0, 0), (0, 0, 0.9), "root")],
         "colors": {"jelly": 0x4fd96a, "core": 0xc8ffc0, "mouth": 0x2a5a34, "spike": 0x2fa84a}}


def slime_parts(B, M):
    c = (0, 0, 0.44)
    B.ball(0.56, c, M['jelly'], "body", scale=(1, 1, 0.84), segs=10, rings=7)
    B.ball(0.16, (0.18, 0.12, 0.66), M['core'], "body", segs=6, rings=4)
    face(B, M, c, 0.52, "body", eye=0.32, gap=0.36, height=0.12)
    B.disc(0.07, on_ball(c, 0.5, 0, -0.06), M['mouth'], "body", (0, -1, -0.1), scale=(1.2, 0.6), segs=6)
    for x, y, h in ((0, 0.08, 0.3), (0.22, 0.02, 0.22), (-0.22, 0.02, 0.22)):
        B.cyl(0.09, 0.0, h, (x, y, 0.8 + h * 0.15), M['spike'], "body", segs=4, rot=(0, x * 0.8, 0))


def slime_anims(arm):
    squash, stretch = {'s': (1.25, 0.72, 1.25)}, {'s': (0.85, 1.25, 0.85)}
    run = animate(arm, "EN_slime_Run", {
        0: {"body": dict(squash, l=(0, 0, 0))}, 3: {"body": dict(stretch, l=(0, 0.45, 0.05), r=(0.15, 0, 0))},
        6: {"body": {'l': (0, 0.7, 0.1), 'r': (0.05, 0, 0)}}, 9: {"body": {'s': (0.9, 1.15, 0.9), 'l': (0, 0.3, 0.05)}},
        RUN_FRAMES: {"body": dict(squash, l=(0, 0, 0))}}, loc_bones=("body",))
    attack = animate(arm, "EN_slime_Attack", {
        0: {"body": {}}, 6: {"body": {'s': (1.4, 0.6, 1.4)}}, 10: {"body": dict(stretch, l=(0, 0.5, 0.6), r=(0.4, 0, 0))},
        14: {"body": {'s': (1.3, 0.75, 1.3), 'l': (0, 0, 0.4)}}, ATTACK_FRAMES: {"body": {}}}, loop=False, loc_bones=("body",))
    return run, attack


# ---- bat ---------------------------------------------------------------------------------

BAT = {"spec": [("root", (0, 0, 0), (0, 0.2, 0), None), ("body", (0, 0, 0.6), (0, 0, 1.05), "root"),
                ("wing.L", (0.15, 0, 0.88), (0.95, 0, 0.88), "body"), ("wing.R", (-0.15, 0, 0.88), (-0.95, 0, 0.88), "body")],
       "colors": {"fur": 0x6a48a8, "wing": 0x4a2f8a, "bone": 0xc0a0e8, "pupil": 0xff3a5a, "fang": 0xffffff, "ear": 0xffa0c0}}


def bat_parts(B, M):
    c = (0, 0, 0.84)
    B.ball(0.3, c, M['fur'], "body", scale=(1, 0.95, 1.0), segs=8, rings=6)
    face(B, M, c, 0.29, "body", eye=0.34, gap=0.4, height=0.1)
    for s in (1, -1):
        B.cyl(0.11, 0.0, 0.26, (s * 0.15, 0, 1.12), M['fur'], "body", rot=(0, s * -0.35, 0), segs=4)
        B.disc(0.05, (s * 0.16, -0.06, 1.1), M['ear'], "body", (s * 0.3, -1, 0.1), scale=(0.8, 1.6), segs=4)
        B.cyl(0.025, 0.0, 0.07, (s * 0.05, -0.27, 0.72), M['fang'], "body", rot=(math.pi, 0, 0), segs=3, sharp=True)
        side = "L" if s > 0 else "R"
        B.box((0.8, 0.36, 0.03), (s * 0.55, 0.06, 0.86), M['wing'], f"wing.{side}", taper=(1.0, 0.4), sharp=True)
        B.seg((s * 0.15, 0, 0.9), (s * 0.95, -0.02, 0.92), 0.03, 0.02, M['bone'], f"wing.{side}", segs=4, soft=True)
        B.ball(0.06, (s * 0.1, 0.02, 0.56), M['fur'], "body", segs=5, rings=3)


def bat_anims(arm):
    up, down = r(0.9), r(-0.6)
    run = animate(arm, "EN_bat_Run", {
        0: {"wing.L": up, "wing.R": up, "body": {'l': (0, -0.05, 0), 's': (1.06, 0.92, 1.06)}},
        6: {"wing.L": down, "wing.R": down, "body": {'l': (0, 0.08, 0), 'r': (0.1, 0, 0), 's': (0.95, 1.07, 0.95)}},
        RUN_FRAMES: {"wing.L": up, "wing.R": up, "body": {'l': (0, -0.05, 0), 's': (1.06, 0.92, 1.06)}}}, loc_bones=("body",))
    attack = animate(arm, "EN_bat_Attack", {
        0: {"wing.L": up, "wing.R": up, "body": {}},
        6: {"wing.L": r(1.2), "wing.R": r(1.2), "body": {'r': (-0.4, 0, 0), 'l': (0, 0.15, -0.1)}},
        11: {"wing.L": r(-0.9), "wing.R": r(-0.9), "body": {'r': (0.7, 0, 0), 'l': (0, -0.15, 0.55)}},
        15: {"wing.L": r(-0.3), "wing.R": r(-0.3), "body": {'r': (0.3, 0, 0), 'l': (0, 0, 0.3)}},
        ATTACK_FRAMES: {"wing.L": up, "wing.R": up, "body": {}}}, loop=False, loc_bones=("body",))
    return run, attack


# ---- mushroom soldier --------------------------------------------------------------------

MUSHROOM_DIM = dict(leg=0.24, torso=0.4, shoulder=0.2, arm=0.32, hip=0.1, head=0.4)
MUSHROOM = {"spec": biped_spec(**MUSHROOM_DIM),
            "colors": {"stem": 0xfbeed6, "cap": 0xe8404c, "rim": 0xa82e3c, "belt": 0x6a4a34, "spot": 0xfff6e6, "leg": 0x9a6a4a,
                       "wood": 0x8a5a44, "metal": 0xc8ccdb}}


def mushroom_parts(B, M):
    d = MUSHROOM_DIM
    B.cyl(0.24, 0.2, 0.46, (0, 0, 0.48), M['stem'], "spine", segs=8, soft=True)
    B.cyl(0.6, 0.2, 0.42, (0, 0, 0.92), M['cap'], "head", segs=10)
    B.cyl(0.62, 0.62, 0.06, (0, 0, 0.73), M['rim'], "head", segs=10)
    B.cyl(0.25, 0.25, 0.07, (0, 0, 0.36), M['belt'], "spine", segs=8)
    B.ball(0.22, (0, 0, 1.1), M['cap'], "head", scale=(1, 1, 0.6), segs=8, rings=4)
    for x, y, z in ((0.32, -0.25, 0.98), (-0.3, -0.27, 0.98), (0.0, -0.4, 0.88), (0.42, 0.12, 0.92), (-0.38, 0.2, 0.94)):
        B.disc(0.08, (x, y, z), M['spot'], "head", (x, y, 0.9), segs=5)
    face(B, M, (0, 0.02, 0.5), 0.23, "spine", eye=0.36, gap=0.42, height=0.25)
    limbs(B, M, d, 0.14, 'stem', boots='leg')
    B.seg((-0.27, -0.05, 0.2), (-0.27, -0.15, 1.25), 0.025, 0.025, M['wood'], "forearm.R", segs=4, soft=True)
    B.cyl(0.07, 0.0, 0.18, (-0.27, -0.155, 1.34), M['metal'], "forearm.R", segs=4)


def mushroom_anims(arm):
    run = run_cycle(arm, "EN_mushroom_Run", stride=0.8, bounce=0.05, lean=0.1, swing=0.4,
                    arms={"upperarm.R": r(-0.5, 0, 0.1), "forearm.R": r(-0.3)})
    attack = animate(arm, "EN_mushroom_Attack", {
        0: {"upperarm.R": r(-0.5), "forearm.R": r(-0.3)},
        7: {"spine": r(-0.25), "upperarm.R": r(-0.2, 0, 0.3), "forearm.R": r(-1.4), "thigh.R": r(0.3)},
        11: {"spine": r(0.4), "upperarm.R": r(-1.5), "forearm.R": r(0.0), "thigh.L": r(-0.5), "shin.L": r(0.4)},
        15: {"spine": r(0.3), "upperarm.R": r(-1.4), "forearm.R": r(0.0)},
        ATTACK_FRAMES: {"upperarm.R": r(-0.5), "forearm.R": r(-0.3)}}, loop=False)
    return run, attack


# ---- ghost -------------------------------------------------------------------------------

GHOST = {"spec": [("root", (0, 0, 0), (0, 0.2, 0), None), ("body", (0, 0, 0.7), (0, 0, 1.4), "root"),
                  ("tail", (0, 0, 0.7), (0, 0.05, 0.15), "body"),
                  ("arm.L", (0.32, -0.05, 1.05), (0.55, -0.3, 0.8), "body"), ("arm.R", (-0.32, -0.05, 1.05), (-0.55, -0.3, 0.8), "body")],
         "colors": {"sheet": 0xe4eeff, "shade": 0xa8b8f0, "eye": 0x2a2050, "pupil": (0x7ae0ff, 1.5), "mouth": 0x2a2050,
                    "lamp": (0xffe9a0, 2.0), "chain": 0x4a4660}}


def ghost_parts(B, M):
    c = (0, 0, 1.05)
    B.ball(0.44, c, M['sheet'], "body", scale=(1, 0.95, 1.05), segs=10, rings=7)
    B.cyl(0.44, 0.42, 0.3, (0, 0, 0.78), M['sheet'], "body", segs=10, soft=True)
    B.cyl(0.18, 0.42, 0.5, (0, 0.03, 0.42), M['shade'], "tail", segs=10, soft=True)
    face(B, M, c, 0.42, "body", eye=0.32, gap=0.4, height=0.12, look=(0.0, 0.0))
    B.disc(0.06, on_ball(c, 0.42, 0, -0.18), M['mouth'], "body", (0, -1, -0.2), scale=(0.9, 1.2), segs=6)
    B.cyl(0.2, 0.0, 0.34, (0, 0.02, 1.52), M['sheet'], "body", segs=6)
    for s in (1, -1):
        side = "L" if s > 0 else "R"
        B.seg((s * 0.32, -0.05, 1.0), (s * 0.55, -0.3, 0.78), 0.09, 0.06, M['sheet'], f"arm.{side}", segs=5, soft=True)
    B.seg((0.55, -0.3, 0.78), (0.55, -0.3, 0.52), 0.015, 0.015, M['chain'], "arm.L", segs=3)
    B.ball(0.1, (0.55, -0.3, 0.44), M['lamp'], "arm.L", segs=6, rings=4)


def ghost_anims(arm):
    def pose(bob, sway, sq):
        return {"body": {'l': (0, bob, 0), 'r': (0.25, 0, sway * 0.3), 's': (1 + sq, 1 - sq, 1 + sq)},
                "tail": r(0.35, 0, sway), "arm.L": r(-0.4, 0, -0.2 + sway * 0.2), "arm.R": r(-0.4, 0, 0.2 + sway * 0.2)}
    run = animate(arm, "EN_ghost_Run", {0: pose(0, 0.3, 0.05), 6: pose(0.12, -0.3, -0.04), RUN_FRAMES: pose(0, 0.3, 0.05)},
                  loc_bones=("body",))
    attack = animate(arm, "EN_ghost_Attack", {
        0: pose(0, 0, 0),
        7: {"body": {'l': (0, 0.2, -0.2), 'r': (-0.35, 0, 0)}, "tail": r(-0.2), "arm.L": r(-1.6, 0, -0.5), "arm.R": r(-1.6, 0, 0.5)},
        11: {"body": {'l': (0, -0.05, 0.6), 'r': (0.6, 0, 0)}, "tail": r(0.8), "arm.L": r(-0.8, 0, 0.3), "arm.R": r(-0.8, 0, -0.3)},
        15: {"body": {'l': (0, 0, 0.4), 'r': (0.4, 0, 0)}, "tail": r(0.6)},
        ATTACK_FRAMES: pose(0, 0, 0)}, loop=False, loc_bones=("body",))
    return run, attack


# ---- goblin ------------------------------------------------------------------------------

GOBLIN_DIM = dict(leg=0.3, torso=0.36, shoulder=0.2, arm=0.36, hip=0.1, head=0.36)
GOBLIN = {"spec": biped_spec(**GOBLIN_DIM),
          "colors": {"skin": 0x6fd04a, "ear": 0xf08a9a, "cloth": 0xa8703a, "belt": 0x5a3e2c, "pupil": 0x3a2414, "bandana": 0xd8423a, "blade": 0xe4e8f2,
                     "eye": 0xfff0a0, "tooth": 0xfff8ea, "wood": 0x8a5a44}}


def goblin_parts(B, M):
    d, hr = GOBLIN_DIM, 0.3
    c = (0, -0.02, d['leg'] + d['torso'] + hr * 0.72)
    B.ball(0.2, (0, 0, 0.5), M['cloth'], "spine", scale=(1.0, 0.8, 1.0), segs=8, rings=5)
    B.cyl(0.2, 0.2, 0.06, (0, 0, 0.36), M['belt'], "hips", segs=8, soft=True)
    B.ball(hr, c, M['skin'], "head", scale=(1.1, 1, 0.95), segs=8, rings=6)
    face(B, M, c, hr, "head", eye=0.32, gap=0.4, height=0.08)
    for s in (1, -1):
        B.cyl(0.11, 0.0, 0.34, (s * (hr + 0.12), c[1] + 0.02, c[2] + 0.05), M['skin'], "head", rot=(0, s * 1.25, 0), segs=4)
        B.disc(0.06, (s * (hr + 0.1), c[1] - 0.05, c[2] + 0.04), M['ear'], "head", (0, -1, 0), scale=(2.2, 0.8), segs=4)
        B.cyl(0.025, 0.0, 0.06, (s * 0.07, c[1] - hr * 0.9, c[2] - hr * 0.5), M['tooth'], "head", rot=(math.pi, 0, 0), segs=3)
    B.cyl(hr * 1.04, hr * 1.04, 0.09, (0, c[1], c[2] + hr * 0.42), M['bandana'], "head", segs=7)
    B.box((0.1, 0.1, 0.06), (0.12, c[1] + hr * 0.95, c[2] + hr * 0.42), M['bandana'], "head", rot=(0, 0, 0.7))
    limbs(B, M, d, 0.15, 'skin')
    B.seg((-0.27, -0.06, 0.18), (-0.27, -0.3, 0.9), 0.03, 0.07, M['wood'], "forearm.R", segs=5, soft=True)
    B.box((0.05, 0.05, 0.3), (-0.27, -0.32, 1.0), M['blade'], "forearm.R", taper=(0.4, 1), sharp=True)


def goblin_anims(arm):
    run = run_cycle(arm, "EN_goblin_Run", stride=0.75, bounce=0.06, lean=0.18, swing=0.5,
                    arms={"upperarm.R": r(-0.5, 0, 0.1), "forearm.R": r(-0.5)})
    attack = swing_attack(arm, "EN_goblin_Attack", lean=0.18)
    return run, attack


MONSTERS = {
    "goblin": (GOBLIN, goblin_parts, goblin_anims),
    "slime": (SLIME, slime_parts, slime_anims),
    "bat": (BAT, bat_parts, bat_anims),
    "mushroom": (MUSHROOM, mushroom_parts, mushroom_anims),
    "ghost": (GHOST, ghost_parts, ghost_anims),
}
