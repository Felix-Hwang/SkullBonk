"""Slime, bat, mushroom soldier and ghost: the small or non-humanoid monsters."""
import math

from lib import animate
from anatomy import ear, fang
from enemy_rig import ATTACK_FRAMES, RUN_FRAMES, biped_spec, face, limbs, on_ball, r, run_cycle, swing_attack


# ---- slime -------------------------------------------------------------------------------

SLIME = {"spec": [("root", (0, 0, 0), (0, 0.2, 0), None), ("body", (0, 0, 0), (0, 0, 0.9), "root")],
         "colors": {"jelly": 0x4fd96a, "core": 0xc8ffc0, "mouth": 0x2a5a34, "spike": 0x2fa84a}}


def slime_parts(B, M):
    c = (0, 0, 0.44)
    B.ball(0.56, c, M['jelly'], "body", scale=(1, 1, 0.84), detail=2, rough=0.1)
    B.ball(0.3, (0, 0, 0.2), M['jelly'], "body", scale=(1.55, 1.55, 0.35), detail=1, rough=0.12)
    for i in range(7):
        a = i / 7 * math.tau + 0.3
        B.ball(0.12 + (i % 3) * 0.02, (math.cos(a) * 0.62, math.sin(a) * 0.62, 0.07), M['jelly'], "body", scale=(1.2, 1, 0.55), detail=0, rough=0.12)
    B.ball(0.2, (0.16, 0.1, 0.62), M['core'], "body", detail=1, rough=0.1)
    B.ball(0.07, (-0.22, 0.05, 0.4), M['core'], "body", detail=0, rough=0.1)
    face(B, M, c, 0.52, "body", eye=0.32, gap=0.36, height=0.12)
    B.prism([(-0.075, 0.03), (0.075, 0.03), (0.04, -0.03), (-0.04, -0.03)], 0.02, on_ball(c, 0.52, 0, -0.1), M['mouth'], "body", rot=(-0.1, 0, 0))
    for x, y, h, tilt in ((0, 0.1, 0.3, 0), (0.24, 0.04, 0.22, 0.45), (-0.24, 0.04, 0.22, -0.45), (0.1, 0.22, 0.17, 0.2)):
        B.gem(0.085, h, (x, y, 0.78 + h * 0.2), M['spike'], "body", rot=(0, tilt, 0), sides=4)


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
    B.ball(0.3, c, M['fur'], "body", scale=(1, 0.95, 1.05), detail=1, rough=0.12)
    B.ball(0.22, (0, 0.05, 0.62), M['fur'], "body", scale=(0.95, 0.9, 1.1), detail=1, rough=0.12)
    B.ball(0.16, (0, -0.1, 0.66), M['wing'], "body", scale=(0.9, 0.7, 1.0), detail=0, rough=0.1)
    face(B, M, c, 0.29, "body", eye=0.34, gap=0.4, height=0.1)
    B.tube([(0, -0.27, 0.82), (0, -0.33, 0.8)], [0.04, 0.0], M['ear'], "body", sides=3, rough=0.05)
    for s in (1, -1):
        side = "L" if s > 0 else "R"
        B.prism([(0, 0), (s * 0.1, 0.06), (s * 0.15, 0.3), (s * 0.04, 0.2), (0, 0.14)], 0.05, (s * 0.12, 0.0, 1.06), M['fur'], "body", taper=0.4)
        B.prism([(0, 0.02), (s * 0.06, 0.07), (s * 0.095, 0.24), (s * 0.03, 0.15)], 0.03, (s * 0.125, -0.03, 1.07), M['ear'], "body", taper=0.4)
        for dx in (-0.045, 0.045):
            B.tube([(s * 0.1 + dx, -0.26, 0.74), (s * 0.1 + dx, -0.275, 0.67)], [0.022, 0.0], M['fang'], "body", sides=3, rough=0.0)
        arm = [(s * 0.15, 0.0, 0.9), (s * 0.45, -0.02, 0.97), (s * 0.95, -0.03, 0.92)]
        B.tube(arm, [0.04, 0.032, 0.012], M['bone'], f"wing.{side}", sides=4)
        tips = [(s * 0.95, -0.03, 0.92), (s * 0.86, 0.02, 0.62), (s * 0.55, 0.08, 0.5), (s * 0.22, 0.06, 0.56)]
        for tip in tips[1:]:
            B.tube([(s * 0.2, 0.0, 0.88), tip], [0.016, 0.006], M['bone'], f"wing.{side}", sides=3)
        outline = [(s * 0.18, 0.88), (s * 0.5, 0.96), (s * 0.95, 0.92), (s * 0.86, 0.66), (s * 0.72, 0.6), (s * 0.55, 0.52), (s * 0.36, 0.6), (s * 0.2, 0.56)]
        B.prism(outline, 0.012, (0, 0.03, 0), M['wing'], f"wing.{side}")
        B.tube([(s * 0.08, 0.04, 0.54), (s * 0.08, 0.0, 0.46)], [0.03, 0.01], M['bone'], "body", sides=3)
        B.tube([(s * 0.08, 0.0, 0.46), (s * 0.08, -0.04, 0.4)], [0.012, 0.0], M['fang'], "body", sides=3, rough=0.0)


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
    B.lathe([(0.17, 0.26), (0.24, 0.38), (0.26, 0.5), (0.22, 0.62), (0.17, 0.72)], (0, 0, 0), M['stem'], "spine", sides=7, rough=0.08)
    B.lathe([(0.255, -0.035), (0.265, 0.035)], (0, 0, 0.36), M['belt'], "spine", sides=7)
    B.box((0.08, 0.03, 0.07), (0, -0.265, 0.36), M['spot'], "spine")
    B.lathe([(0.0, 0.0), (0.64, 0.0), (0.62, 0.06), (0.0, 0.06)], (0, 0, 0.7), M['rim'], "head", sides=9, rough=0.05)
    B.lathe([(0.62, 0.0), (0.64, 0.05), (0.58, 0.17), (0.46, 0.28), (0.3, 0.36), (0.14, 0.4), (0.0, 0.42)], (0, 0, 0.74), M['cap'], "head", sides=9, rough=0.07)
    spots = ((0.32, -0.26, 0.14, 0.34), (-0.34, -0.22, 0.12, 0.3), (0.0, -0.46, 0.12, 0.2), (0.46, 0.12, 0.12, 0.2), (-0.4, 0.22, 0.12, 0.24), (0.1, 0.12, 0.15, 0.42))
    for x, y, r, h in spots:
        B.ball(r, (x, y, 0.74 + h), M['spot'], "head", scale=(1, 1, 0.3), detail=0, rough=0.08)
    face(B, M, (0, 0.02, 0.5), 0.23, "spine", eye=0.36, gap=0.42, height=0.25)
    limbs(B, M, d, 0.14, 'stem', boots='leg', pants='stem')
    B.tube([(-0.27, -0.05, 0.2), (-0.27, -0.1, 0.7), (-0.27, -0.15, 1.25)], [0.032, 0.028, 0.026], M['wood'], "forearm.R", sides=4)
    B.gem(0.07, 0.3, (-0.27, -0.155, 1.4), M['metal'], "forearm.R", sides=4)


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
    B.ball(0.44, c, M['sheet'], "body", scale=(1, 0.95, 1.05), detail=2, rough=0.08)
    B.lathe([(0.2, 0.55), (0.34, 0.7), (0.43, 0.9), (0.45, 1.0)], (0, 0, 0), M['sheet'], "body", sides=9, rough=0.08)
    B.lathe([(0.1, 0.3), (0.2, 0.42), (0.3, 0.52), (0.38, 0.62), (0.43, 0.72)], (0, 0.03, 0), M['shade'], "tail", sides=9, rough=0.09)
    for i in range(7):
        a = i / 7 * math.tau + 0.2
        ln = 0.26 + (i % 3) * 0.08
        B.prism([(-0.075, 0), (0.075, 0), (0, -ln)], 0.03, (math.cos(a) * 0.3, math.sin(a) * 0.3 + 0.03, 0.34), M['shade'], "tail", rot=(0, 0, a + math.pi / 2), taper=0.7)
    face(B, M, c, 0.42, "body", eye=0.32, gap=0.4, height=0.12, look=(0.0, 0.0))
    B.prism([(-0.04, 0.05), (0.04, 0.05), (0.05, -0.04), (0.0, -0.07), (-0.05, -0.04)], 0.02, on_ball(c, 0.42, 0, -0.2), M['mouth'], "body", rot=(-0.15, 0, 0))
    B.tube([(0, 0.0, 1.42), (0.02, 0.04, 1.52), (0.0, 0.08, 1.6)], [0.14, 0.09, 0.0], M['sheet'], "body", sides=5)
    for s in (1, -1):
        side = "L" if s > 0 else "R"
        B.tube([(s * 0.32, -0.05, 1.0), (s * 0.44, -0.18, 0.9), (s * 0.55, -0.3, 0.78)], [0.095, 0.085, 0.06], M['sheet'], f"arm.{side}", sides=5)
        for k in (-1, 0, 1):
            B.tube([(s * 0.55, -0.3, 0.78), (s * (0.57 + k * 0.025), -0.34, 0.7)], [0.03, 0.0], M['sheet'], f"arm.{side}", sides=3, rough=0.0)
    B.tube([(0.55, -0.3, 0.78), (0.55, -0.3, 0.55)], [0.012, 0.012], M['chain'], "arm.L", sides=3)
    B.lathe([(0.07, 0.38), (0.1, 0.44), (0.1, 0.55), (0.0, 0.6)], (0.55, -0.3, 0.0), M['chain'], "arm.L", sides=5, rough=0.03)
    B.ball(0.075, (0.55, -0.3, 0.48), M['lamp'], "arm.L", detail=1, rough=0.1)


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
    B.ball(0.2, (0, 0.0, 0.52), M['cloth'], "spine", scale=(1.0, 0.8, 1.05), rough=0.12)
    B.ball(0.14, (0, -0.1, 0.45), M['cloth'], "spine", scale=(1.2, 0.8, 1.0), detail=0, rough=0.1)
    B.lathe([(0.2, -0.03), (0.21, 0.03)], (0, 0, 0.35), M['belt'], "hips", sides=7)
    B.box((0.09, 0.03, 0.08), (0, -0.2, 0.35), M['tooth'], "hips")
    for x, h in ((-0.1, 0.13), (0.0, 0.17), (0.1, 0.12)):
        B.prism([(-0.05, 0), (0.05, 0), (0.0, -h)], 0.02, (x, -0.17, 0.33), M['cloth'], "hips", taper=0.8)
    B.ball(hr, c, M['skin'], "head", scale=(1.12, 1.0, 0.95), detail=1, rough=0.14)
    B.ball(0.09, (0, c[1] - hr * 0.8, c[2] - hr * 0.55), M['skin'], "head", scale=(1.3, 0.9, 0.8), detail=0, rough=0.1)
    B.tube([(0, c[1] - hr * 0.88, c[2] - hr * 0.08), (0, c[1] - hr * 1.28, c[2] - hr * 0.2)], [hr * 0.17, 0.0], M['skin'], "head", sides=4, rough=0.06)
    face(B, M, c, hr, "head", eye=0.32, gap=0.4, height=0.12)
    for s in (1, -1):
        ear(B, M, (s * hr * 0.95, c[1] + 0.03, c[2] + 0.04), 0.4, 0.22, 'skin', "head", s, inner='ear', droop=0.2)
        fang(B, M, (s * 0.07, c[1] - hr * 0.86, c[2] - hr * 0.5), 0.07, 0.022, 'tooth', "head", down=False)
        B.ball(0.06, (s * hr * 0.62, c[1] - hr * 0.62, c[2] - hr * 0.2), M['skin'], "head", detail=0, rough=0.1)
    B.lathe([(hr * 1.0, -0.05), (hr * 1.05, 0.05)], (0, c[1], c[2] + hr * 0.36), M['bandana'], "head", sides=8, rough=0.05)
    B.tube([(0.02, c[1] + hr * 0.95, c[2] + hr * 0.36), (0.12, c[1] + hr * 1.5, c[2] + hr * 0.2), (0.22, c[1] + hr * 1.8, c[2] - hr * 0.2)],
           [0.05, 0.045, 0.0], M['bandana'], "head", sides=3)
    limbs(B, M, d, 0.16, 'skin', pants='cloth', boots='belt', gloves='skin')
    B.tube([(-0.27, -0.06, 0.2), (-0.27, -0.24, 0.62), (-0.27, -0.32, 0.88)], [0.035, 0.04, 0.05], M['wood'], "forearm.R", sides=4)
    B.prism([(-0.05, 0), (0.05, 0), (0.07, 0.22), (0.0, 0.34), (-0.05, 0.2)], 0.025, (-0.27, -0.33, 0.9), M['blade'], "forearm.R", taper=0.4)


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
