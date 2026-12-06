"""Slime, bat, mushroom soldier and ghost: the small or non-humanoid monsters."""
import math

from lib import animate
from enemy_rig import ATTACK_FRAMES, RUN_FRAMES, biped_spec, r, run_cycle

EYE, PUPIL, DARK = 0xfff6e0, 0x1a1424, 0x241a2c


def eyes(B, M, bone, z, y, gap=0.11, size=0.1):
    for s in (1, -1):
        B.box((size, 0.04, size * 1.2), (s * gap, y, z), M['eye'], bone)
        B.box((size * 0.5, 0.04, size * 0.6), (s * gap, y - 0.02, z - 0.01), M['pupil'], bone)


# ---- slime -------------------------------------------------------------------------------

SLIME = {"spec": [("root", (0, 0, 0), (0, 0.2, 0), None), ("body", (0, 0, 0), (0, 0, 0.9), "root")],
         "colors": {"jelly": 0x5fd36a, "core": 0x9cf0a0, "eye": EYE, "pupil": PUPIL, "mouth": 0x1f5a2a}}


def slime_parts(B, M):
    B.ball(0.55, (0, 0, 0.42), M['jelly'], "body", scale=(1, 1, 0.78), segs=10, rings=6)
    B.ball(0.25, (0.12, 0.1, 0.55), M['core'], "body", segs=6, rings=4)
    B.box((0.14, 0.04, 0.12), (-0.22, -0.4, 0.68), M['core'], "body", rot=(0.4, 0, 0.3))
    eyes(B, M, "body", 0.5, -0.5, gap=0.15, size=0.13)
    B.box((0.2, 0.04, 0.06), (0, -0.52, 0.33), M['mouth'], "body")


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
       "colors": {"fur": 0x5a3a6e, "wing": 0x3a2448, "bone": 0x8a6aa0, "eye": 0xff4a5a, "pupil": PUPIL, "fang": EYE}}


def bat_parts(B, M):
    B.ball(0.24, (0, 0, 0.82), M['fur'], "body", scale=(1, 0.9, 1.1), segs=8, rings=5)
    for s in (1, -1):
        B.box((0.09, 0.06, 0.22), (s * 0.12, 0, 1.08), M['fur'], "body", rot=(0, s * -0.3, 0), taper=(0.2, 0.5))
        B.box((0.08, 0.04, 0.06), (s * 0.08, -0.21, 0.88), M['eye'], "body")
        B.box((0.03, 0.03, 0.07), (s * 0.04, -0.2, 0.74), M['fang'], "body")
        side = "L" if s > 0 else "R"
        B.box((0.8, 0.36, 0.03), (s * 0.55, 0.06, 0.86), M['wing'], f"wing.{side}", taper=(1.0, 0.4))
        B.seg((s * 0.15, 0, 0.9), (s * 0.95, -0.02, 0.92), 0.025, 0.015, M['bone'], f"wing.{side}", segs=4)
        B.box((0.1, 0.05, 0.12), (s * 0.12, 0.05, 0.6), M['fur'], "body")


def bat_anims(arm):
    up, down = r(0.9), r(-0.6)
    run = animate(arm, "EN_bat_Run", {
        0: {"wing.L": up, "wing.R": up, "body": {'l': (0, -0.05, 0)}},
        6: {"wing.L": down, "wing.R": down, "body": {'l': (0, 0.08, 0), 'r': (0.1, 0, 0)}},
        RUN_FRAMES: {"wing.L": up, "wing.R": up, "body": {'l': (0, -0.05, 0)}}}, loc_bones=("body",))
    attack = animate(arm, "EN_bat_Attack", {
        0: {"wing.L": up, "wing.R": up, "body": {}},
        6: {"wing.L": r(1.2), "wing.R": r(1.2), "body": {'r': (-0.4, 0, 0), 'l': (0, 0.15, -0.1)}},
        11: {"wing.L": r(-0.9), "wing.R": r(-0.9), "body": {'r': (0.7, 0, 0), 'l': (0, -0.15, 0.55)}},
        15: {"wing.L": r(-0.3), "wing.R": r(-0.3), "body": {'r': (0.3, 0, 0), 'l': (0, 0, 0.3)}},
        ATTACK_FRAMES: {"wing.L": up, "wing.R": up, "body": {}}}, loop=False, loc_bones=("body",))
    return run, attack


# ---- mushroom soldier --------------------------------------------------------------------

MUSHROOM = {"spec": biped_spec(leg=0.3, torso=0.38, shoulder=0.21, arm=0.36, hip=0.1, head=0.4),
            "colors": {"stem": 0xf1e2c4, "cap": 0xd0484a, "spot": 0xfff1d6, "leg": 0x8a5a3a, "eye": DARK,
                       "pupil": 0xffffff, "wood": 0x7a4a3a, "metal": 0xb8bccb}}


def mushroom_parts(B, M):
    B.box((0.34, 0.3, 0.42), (0, 0, 0.52), M['stem'], "spine", taper=(0.85, 0.85))
    B.cyl(0.52, 0.18, 0.36, (0, 0, 0.98), M['cap'], "head", segs=8)
    B.cyl(0.22, 0.12, 0.12, (0, 0, 1.2), M['cap'], "head", segs=8)
    for x, y in ((0.3, -0.18), (-0.25, -0.25), (0.05, 0.32), (-0.32, 0.12), (0.12, -0.36)):
        B.box((0.1, 0.1, 0.05), (x, y, 1.08), M['spot'], "head", rot=(-y * 0.8, x * 0.8, 0))
    for s in (1, -1):
        B.box((0.07, 0.04, 0.1), (s * 0.08, -0.16, 0.72), M['eye'], "spine")
        B.box((0.025, 0.03, 0.03), (s * 0.08 + 0.015, -0.18, 0.74), M['pupil'], "spine")
        side = "L" if s > 0 else "R"
        B.box((0.12, 0.13, 0.3), (s * 0.1, 0, 0.15), M['leg'], f"thigh.{side}")
        B.box((0.14, 0.2, 0.06), (s * 0.1, -0.04, 0.03), M['leg'], f"shin.{side}")
        B.box((0.08, 0.08, 0.2), (s * 0.235, 0, 0.53), M['stem'], f"upperarm.{side}")
        B.box((0.08, 0.08, 0.2), (s * 0.27, -0.015, 0.35), M['stem'], f"forearm.{side}")
    B.seg((-0.26, -0.05, 0.25), (-0.26, -0.15, 1.35), 0.025, 0.025, M['wood'], "forearm.R", segs=4)
    B.cyl(0.06, 0.0, 0.18, (-0.26, -0.155, 1.44), M['metal'], "forearm.R", segs=4)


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
         "colors": {"sheet": 0xd8e6ff, "shade": 0xa8bce8, "eye": 0x1a1430, "pupil": 0x7ae0ff, "mouth": 0x2a2050}}


def ghost_parts(B, M):
    B.ball(0.42, (0, 0, 1.05), M['sheet'], "body", scale=(1, 0.95, 1.05), segs=10, rings=6)
    B.cyl(0.42, 0.42, 0.3, (0, 0, 0.78), M['sheet'], "body", segs=10)
    B.cyl(0.2, 0.42, 0.45, (0, 0.03, 0.42), M['shade'], "tail", segs=10)
    for i in range(5):
        a = i / 5 * 6.283
        B.box((0.12, 0.12, 0.22), (0.17 * math.cos(a), 0.03 + 0.17 * math.sin(a), 0.15), M['shade'], "tail", taper=(0.3, 0.3))
    for s in (1, -1):
        B.box((0.12, 0.05, 0.17), (s * 0.13, -0.39, 1.12), M['eye'], "body")
        B.box((0.04, 0.05, 0.05), (s * 0.13, -0.41, 1.15), M['pupil'], "body")
        side = "L" if s > 0 else "R"
        B.seg((s * 0.32, -0.05, 1.0), (s * 0.55, -0.3, 0.78), 0.08, 0.04, M['sheet'], f"arm.{side}", segs=5)
    B.box((0.14, 0.05, 0.18), (0, -0.4, 0.88), M['mouth'], "body")


def ghost_anims(arm):
    def pose(bob, sway):
        return {"body": {'l': (0, bob, 0), 'r': (0.25, 0, sway * 0.3)}, "tail": r(0.35, 0, sway),
                "arm.L": r(-0.4, 0, -0.2 + sway * 0.2), "arm.R": r(-0.4, 0, 0.2 + sway * 0.2)}
    run = animate(arm, "EN_ghost_Run", {0: pose(0, 0.3), 6: pose(0.12, -0.3), RUN_FRAMES: pose(0, 0.3)}, loc_bones=("body",))
    attack = animate(arm, "EN_ghost_Attack", {
        0: pose(0, 0),
        7: {"body": {'l': (0, 0.2, -0.2), 'r': (-0.35, 0, 0)}, "tail": r(-0.2), "arm.L": r(-1.6, 0, -0.5), "arm.R": r(-1.6, 0, 0.5)},
        11: {"body": {'l': (0, -0.05, 0.6), 'r': (0.6, 0, 0)}, "tail": r(0.8), "arm.L": r(-0.8, 0, 0.3), "arm.R": r(-0.8, 0, -0.3)},
        15: {"body": {'l': (0, 0, 0.4), 'r': (0.4, 0, 0)}, "tail": r(0.6)},
        ATTACK_FRAMES: pose(0, 0)}, loop=False, loc_bones=("body",))
    return run, attack


MONSTERS = {
    "slime": (SLIME, slime_parts, slime_anims),
    "bat": (BAT, bat_parts, bat_anims),
    "mushroom": (MUSHROOM, mushroom_parts, mushroom_anims),
    "ghost": (GHOST, ghost_parts, ghost_anims),
}
