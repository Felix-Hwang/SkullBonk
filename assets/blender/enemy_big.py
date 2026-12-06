"""Troll, zombie, orc, golem and dullahan: the humanoid heavies, all on the shared chibi biped rig."""
import math

from anatomy import ear, horn
from enemy_rig import biped_spec, face, limbs, r, run_cycle, swing_attack


def head_center(d, radius, forward=0.0):
    top = d['leg'] + d['torso']
    return (0, -d.get('lean', 0.0) - forward, top + radius * 0.78)


# ---- troll -------------------------------------------------------------------------------

TROLL_DIM = dict(leg=0.36, torso=0.5, shoulder=0.4, arm=0.7, hip=0.17, head=0.3, lean=0.15)
TROLL = {"spec": biped_spec(**TROLL_DIM),
         "colors": {"skin": 0x4fc4b0, "belly": 0x9ae0cc, "cloth": 0x8a5a34, "tusk": 0xfff8ea,
                    "wood": 0x6a4a3a, "hair": 0x4a6a5a, "moss": 0x6ac04a, "stud": 0xc8ccdb}}


def troll_parts(B, M):
    d, hr = TROLL_DIM, 0.34
    c = head_center(d, hr)
    B.ball(0.42, (0, -0.05, 0.68), M['skin'], "spine", scale=(1.08, 0.88, 0.95), detail=1, rough=0.12)
    B.ball(0.3, (0, -0.19, 0.56), M['belly'], "spine", scale=(1.0, 0.72, 0.95), detail=1, rough=0.1)
    B.ball(0.2, (0.0, 0.14, 0.86), M['skin'], "spine", scale=(1.5, 0.8, 0.9), detail=0, rough=0.1)
    B.ball(0.3, (0, 0, 0.42), M['cloth'], "hips", scale=(1.3, 1.0, 0.5), detail=1, rough=0.1)
    B.lathe([(0.34, -0.03), (0.36, 0.03)], (0, 0, 0.5), M['wood'], "hips", sides=8)
    for x, h in ((-0.2, 0.2), (-0.07, 0.26), (0.07, 0.22), (0.2, 0.18)):
        B.prism([(-0.065, 0), (0.065, 0), (0.02, -h)], 0.03, (x, -0.28 + abs(x) * 0.4, 0.46), M['cloth'], "hips", taper=0.7)
    B.ball(hr, c, M['skin'], "head", scale=(1.05, 1.0, 0.95), detail=1, rough=0.13)
    B.ball(0.16, (0, c[1] - hr * 0.55, c[2] - hr * 0.45), M['skin'], "head", scale=(1.55, 1.0, 0.8), detail=1, rough=0.12)
    B.ball(0.075, (0, c[1] - hr * 0.95, c[2] - hr * 0.12), M['belly'], "head", scale=(1.1, 0.9, 1.0), detail=0, rough=0.1)
    face(B, M, c, hr, "head", eye=0.3, gap=0.42, height=0.14)
    for s in (1, -1):
        horn(B, M, (s * 0.1, c[1] - hr * 0.8, c[2] - hr * 0.5), (s * 0.13, c[1] - hr * 1.1, c[2] + hr * 0.12), (s * 0.03, -0.03, 0), 0.05, 'tusk', "head")
        ear(B, M, (s * hr * 0.92, c[1] + 0.02, c[2] + 0.05), 0.2, 0.15, 'skin', "head", s, droop=0.1)
        B.ball(0.19, (s * 0.46, -0.04, 1.0), M['moss'], f"upperarm.{'L' if s > 0 else 'R'}", scale=(1.1, 1, 0.55), detail=1, rough=0.14)
    for x, y, h in ((0, 0.03, 0.2), (0.1, 0.0, 0.15), (-0.1, 0.0, 0.15), (0.05, 0.1, 0.12)):
        B.gem(0.05, h, (x, c[1] + y, c[2] + hr * 0.92 + h * 0.3), M['hair'], "head", sides=4)
    for i in range(5):
        a = -1.1 + i * 0.55
        B.gem(0.04, 0.12, (math.sin(a) * 0.24, -0.2 - math.cos(a) * 0.08, 0.98), M['tusk'], "spine", rot=(0.3, 0, 0), sides=3)
    limbs(B, M, d, 0.24, 'skin', pants='cloth', boots='wood', gloves='skin', sleeve='skin')
    B.tube([(-0.47, -0.2, 0.2), (-0.47, -0.32, 0.62), (-0.47, -0.45, 1.05), (-0.47, -0.5, 1.25)], [0.045, 0.06, 0.12, 0.16], M['wood'], "forearm.R", sides=6, rough=0.08)
    for z, dy, dx in ((1.0, -0.5, 1), (0.9, -0.52, -1), (1.1, -0.43, -1), (1.2, -0.52, 1), (0.85, -0.45, 1)):
        B.gem(0.04, 0.12, (-0.47 + dx * 0.14, dy, z), M['stud'], "forearm.R", rot=(0, dx * 1.57, 0), sides=3)


def troll_anims(arm):
    run = run_cycle(arm, "EN_troll_Run", stride=0.55, bounce=0.06, lean=0.25, swing=0.6)
    attack = swing_attack(arm, "EN_troll_Attack", lean=0.25)
    return run, attack


# ---- zombie ------------------------------------------------------------------------------

ZOMBIE_DIM = dict(leg=0.38, torso=0.42, shoulder=0.24, arm=0.5, hip=0.11, head=0.3)
ZOMBIE = {"spec": biped_spec(**ZOMBIE_DIM),
          "colors": {"skin": 0x8ccf6a, "shirt": 0x4a6ad0, "pants": 0x6a5a48, "pupil": 0x3a2a1a, "patch": 0xf6f0e0,
                     "mouth": 0x3a2a3a, "hair": 0x4a4038}}


def zombie_parts(B, M):
    d, hr = ZOMBIE_DIM, 0.3
    c = head_center(d, hr)
    B.ball(0.25, (0, 0, 0.62), M['shirt'], "spine", scale=(1.0, 0.75, 1.05), detail=1, rough=0.12)
    B.ball(0.2, (0, 0, 0.4), M['pants'], "hips", scale=(1.1, 0.85, 0.55), detail=1, rough=0.1)
    for i in range(6):
        a = -0.9 + i * 0.36
        B.prism([(-0.05, 0), (0.05, 0), (0.0, -0.1 - (i % 2) * 0.07)], 0.02, (math.sin(a) * 0.23, -math.cos(a) * 0.17, 0.5), M['shirt'], "spine", rot=(0, 0, -a), taper=0.7)
    B.prism([(-0.07, 0.06), (0.07, 0.06), (0.09, -0.05), (-0.04, -0.07)], 0.02, (0.1, -0.19, 0.64), M['patch'], "spine", rot=(0, 0, 0.1))
    B.ball(hr, c, M['skin'], "head", rot=(0, 0.12, 0.08), detail=1, rough=0.13)
    B.ball(0.12, (0.02, c[1] - hr * 0.55, c[2] - hr * 0.5), M['skin'], "head", scale=(1.4, 0.9, 0.8), detail=0, rough=0.12)
    for x, y, z, sc in ((0.04, 0.03, c[2] + hr * 0.72, 1.0), (-0.12, 0.08, c[2] + hr * 0.6, 0.7), (0.14, 0.1, c[2] + hr * 0.56, 0.7)):
        B.ball(0.14 * sc, (x, y, z), M['hair'], "head", scale=(1.3, 1.25, 0.5), detail=0, rough=0.14)
    face(B, M, c, hr, "head", eye=0.3, gap=0.42, height=0.1, look=(0.15, -0.05), blush=False)
    B.prism([(-0.07, 0.015), (0.07, 0.015), (0.06, -0.035), (-0.06, -0.035)], 0.02, (0.02, c[1] - hr * 0.97, c[2] - hr * 0.42), M['mouth'], "head", rot=(0.3, 0, 0))
    for s in (1, -1):
        ear(B, M, (s * hr * 0.96, c[1] + 0.03, c[2] + 0.0), 0.12, 0.13, 'skin', "head", s, droop=0.2)
    limbs(B, M, d, 0.17, 'skin', pants='pants', boots='pants', sleeve='shirt', gloves='skin')
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        B.lathe([(0.088, -0.05), (0.096, 0.05)], (s * 0.29, 0, 0.46), M['patch'], f"forearm.{n}", sides=5)
    B.box((0.5, 0.05, 0.1), (0, -0.19, 0.5), M['patch'], "spine", rot=(0, 0.3, 0))


def zombie_anims(arm):
    reach = {"upperarm.L": r(-1.45, 0, -0.1), "forearm.L": r(-0.15), "upperarm.R": r(-1.3, 0, 0.15), "forearm.R": r(-0.3)}
    run = run_cycle(arm, "EN_zombie_Run", stride=0.45, bounce=0.03, lean=0.2, swing=0.0, arms=reach, head=0.35)
    attack = swing_attack(arm, "EN_zombie_Attack", both=True, lean=0.2)
    return run, attack


# ---- orc ---------------------------------------------------------------------------------

ORC_DIM = dict(leg=0.38, torso=0.5, shoulder=0.38, arm=0.58, hip=0.16, head=0.3)
ORC = {"spec": biped_spec(**ORC_DIM),
       "colors": {"skin": 0x7fc23a, "armor": 0x5a5a76, "trim": 0xe8b04a, "pupil": 0xc0302a, "tusk": 0xfff8ea,
                  "leather": 0x6e4a36, "metal": 0xc8ccdb, "horn": 0xf0e6cc}}


def orc_parts(B, M):
    d, hr = ORC_DIM, 0.32
    c = head_center(d, hr)
    B.ball(0.34, (0, 0, 0.68), M['armor'], "spine", scale=(1.08, 0.8, 0.95), detail=1, rough=0.1)
    B.prism([(-0.14, 0.12), (0.14, 0.12), (0.18, -0.05), (0.0, -0.17), (-0.18, -0.05)], 0.035, (0, -0.265, 0.72), M['trim'], "spine", rot=(0, 0, 0), taper=0.9)
    B.ball(0.3, (0, 0, 0.42), M['leather'], "hips", scale=(1.15, 0.85, 0.5), detail=1, rough=0.1)
    B.lathe([(0.3, -0.04), (0.32, 0.04)], (0, 0, 0.5), M['leather'], "hips", sides=8)
    B.prism([(-0.08, 0), (0.08, 0), (0.06, -0.2), (-0.06, -0.2)], 0.03, (0, -0.3, 0.5), M['trim'], "hips", taper=0.8)
    B.ball(hr, c, M['skin'], "head", detail=1, rough=0.13)
    B.ball(0.14, (0, c[1] - hr * 0.55, c[2] - hr * 0.45), M['skin'], "head", scale=(1.5, 1.0, 0.8), detail=1, rough=0.12)
    B.ball(hr * 1.04, (0, 0.03, c[2] + 0.07), M['armor'], "head", scale=(1, 1, 0.55), detail=1, rough=0.08)
    B.lathe([(hr * 1.02, -0.025), (hr * 1.06, 0.025)], (0, 0.03, c[2] + 0.02), M['trim'], "head", sides=8)
    B.prism([(-0.035, 0), (0.035, 0), (0.0, -0.2)], 0.025, (0, -hr * 0.95, c[2] + 0.1), M['trim'], "head", taper=0.7)
    face(B, M, c, hr, "head", eye=0.28, gap=0.42, height=-0.02, look=(0.0, 0.0))
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        horn(B, M, (s * 0.1, c[1] - hr * 0.8, c[2] - hr * 0.5), (s * 0.12, c[1] - hr * 1.05, c[2] + hr * 0.05), (s * 0.03, -0.03, 0), 0.045, 'tusk', "head")
        horn(B, M, (s * 0.2, 0.0, c[2] + 0.15), (s * 0.38, -0.05, c[2] + 0.42), (s * 0.08, 0, -0.06), 0.065, 'horn', "head", sides=5)
        ear(B, M, (s * hr * 0.96, c[1] + 0.03, c[2] - 0.02), 0.16, 0.12, 'skin', "head", s, droop=0.1)
        B.ball(0.2, (s * 0.4, 0, 0.99), M['armor'], f"upperarm.{n}", scale=(1.1, 1, 0.7), detail=1, rough=0.1)
        B.gem(0.055, 0.2, (s * 0.42, 0, 1.15), M['metal'], f"upperarm.{n}", sides=4)
        B.lathe([(0.17, -0.02), (0.19, 0.02)], (s * 0.4, 0, 0.93), M['trim'], f"upperarm.{n}", sides=7)
    limbs(B, M, d, 0.22, 'skin', boots='leather', gloves='leather', pants='leather', sleeve='skin')
    B.tube([(-0.44, -0.05, 0.25), (-0.44, -0.15, 0.65), (-0.44, -0.25, 1.0)], [0.035, 0.035, 0.04], M['leather'], "forearm.R", sides=5)
    B.prism([(-0.17, 0.0), (0.15, 0.0), (0.2, 0.2), (0.12, 0.34), (-0.12, 0.34), (-0.19, 0.2)], 0.035, (-0.44, -0.27, 0.95), M['metal'], "forearm.R", rot=(0, 0, 1.57), taper=0.25)


def orc_anims(arm):
    run = run_cycle(arm, "EN_orc_Run", stride=0.65, bounce=0.05, lean=0.18, swing=0.55,
                    arms={"upperarm.R": r(-0.6, 0, 0.15), "forearm.R": r(-0.6)})
    attack = swing_attack(arm, "EN_orc_Attack", lean=0.18)
    return run, attack


# ---- golem -------------------------------------------------------------------------------

GOLEM_DIM = dict(leg=0.4, torso=0.56, shoulder=0.46, arm=0.78, hip=0.2, head=0.26, lean=0.1)
GOLEM = {"spec": biped_spec(**GOLEM_DIM),
         "colors": {"stone": 0xa8a8bc, "stone2": 0x8a8aa0, "moss": 0x6cc04a, "core": (0xffa04a, 2.0),
                    "eye": 0x3a3448, "pupil": (0xffc86a, 2.0)}}


def golem_parts(B, M):
    d, hr = GOLEM_DIM, 0.26
    c = head_center(d, hr, forward=0.08)
    B.rock(0.46, (0, -0.02, 0.74), M['stone'], "spine", scale=(1.2, 0.95, 1.0), seed=3, jitter=0.12, detail=1)
    B.gem(0.1, 0.24, (0, -0.42, 0.78), M['core'], "spine", rot=(math.pi / 2, 0, 0), sides=5)
    B.ball(0.2, (0.14, 0.05, 1.1), M['moss'], "spine", scale=(1.3, 1.1, 0.4), detail=1, rough=0.14)
    B.ball(0.14, (-0.2, -0.2, 0.55), M['moss'], "spine", scale=(1.2, 1.0, 0.4), detail=0, rough=0.14)
    B.rock(0.32, (0, 0, 0.44), M['stone2'], "hips", scale=(1.3, 1.0, 0.6), seed=5, detail=1)
    B.rock(hr, c, M['stone'], "head", scale=(1.15, 1.0, 0.95), seed=6, jitter=0.07, detail=1)
    B.rock(0.12, (0, c[1] - hr * 0.7, c[2] - hr * 0.55), M['stone2'], "head", scale=(1.5, 1.0, 0.7), seed=9, detail=1)
    face(B, M, c, hr, "head", eye=0.34, gap=0.42, height=0.05, look=(0.0, 0.0), blush=False)
    for sx, tilt, h in ((0, 0.0, 0.42), (0.18, 0.4, 0.3), (-0.17, -0.35, 0.28)):
        B.gem(0.12 if h > 0.4 else 0.09, h, (sx, 0.22, 0.98 + h * 0.2), M['core'], "spine", rot=(-0.5, tilt, 0), sides=5)
    limbs(B, M, d, 0.27, 'stone', boots='stone2', gloves='stone2', pants='stone2', sleeve='stone')
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        sx = s * (d['shoulder'] + 0.04)
        B.gem(0.1, 0.34, (s * (d['shoulder'] + 0.06), -0.1, 1.2), M['core'], f"upperarm.{n}", rot=(0, s * 0.35, 0), sides=5)
        B.rock(0.25, (sx, -0.1, 0.92), M['stone2'], f"upperarm.{n}", seed=10 + s, detail=1)
        B.rock(0.3, (sx + s * 0.06, -0.14, 0.32), M['stone'], f"forearm.{n}", scale=(1, 1, 1.1), seed=14 + s, detail=1)
        B.rock(0.22, (s * d['hip'], -0.05, 0.13), M['stone'], f"shin.{n}", scale=(1, 1.2, 0.8), seed=18 + s, detail=1)
        B.ball(0.12, (sx + s * 0.1, -0.1, 1.05), M['moss'], f"upperarm.{n}", scale=(1.3, 1, 0.4), detail=0, rough=0.14)


def golem_anims(arm):
    run = run_cycle(arm, "EN_golem_Run", stride=0.4, bounce=0.06, lean=0.15, swing=0.35)
    attack = swing_attack(arm, "EN_golem_Attack", both=True, lean=0.15)
    return run, attack


# ---- dullahan ----------------------------------------------------------------------------

DULLAHAN_DIM = dict(leg=0.42, torso=0.52, shoulder=0.3, arm=0.58, hip=0.13, head=0.15)
DULLAHAN = {"spec": biped_spec(**DULLAHAN_DIM) + [("cape", (0, 0.18, 0.96), (0, 0.24, 0.3), "spine")],
            "colors": {"armor": 0x4e4e68, "plate": 0x72729a, "trim": 0x9a6ad0, "flame": (0xc08aff, 2.5),
                       "cape": 0x7a2a3e, "blade": 0xe4e8f2, "hilt": 0x3a3048}}


def dullahan_parts(B, M):
    d = DULLAHAN_DIM
    B.ball(0.3, (0, 0, 0.74), M['armor'], "spine", scale=(1.0, 0.74, 1.08), detail=1, rough=0.09)
    B.prism([(-0.1, 0.1), (0.1, 0.1), (0.13, -0.04), (0.0, -0.14), (-0.13, -0.04)], 0.03, (0, -0.215, 0.8), M['trim'], "spine", taper=0.85)
    for s in (1, -1):
        B.ball(0.18, (s * 0.31, 0, 0.99), M['plate'], "spine", scale=(1.15, 1.05, 0.7), detail=1, rough=0.08)
        B.gem(0.05, 0.22, (s * 0.33, 0, 1.15), M['trim'], "spine", rot=(0, s * 0.3, 0), sides=4)
    B.lathe([(0.13, -0.05), (0.15, 0.0), (0.12, 0.05)], (0, 0, 1.0), M['armor'], "head", sides=7)
    B.lathe([(0.1, 0.0), (0.14, 0.08), (0.12, 0.22), (0.06, 0.36), (0.0, 0.46)], (0, 0, 1.03), M['flame'], "head", sides=5, rough=0.06)
    for x, y, h, tilt in ((0.07, 0.04, 0.3, 0.3), (-0.08, 0.02, 0.26, -0.35), (0.0, -0.05, 0.2, 0.0)):
        B.gem(0.05, h, (x, y, 1.14 + h * 0.5), M['flame'], "head", rot=(0, tilt, 0), sides=4)
    B.ball(0.24, (0, 0, 0.47), M['armor'], "hips", scale=(1.1, 0.85, 0.5), detail=1, rough=0.09)
    B.lathe([(0.25, -0.03), (0.27, 0.03)], (0, 0, 0.55), M['trim'], "hips", sides=8)
    cape = [(-0.22, 0.0), (0.22, 0.0), (0.3, -0.35), (0.22, -0.5), (0.08, -0.45), (0.0, -0.58), (-0.1, -0.46), (-0.24, -0.5), (-0.3, -0.35)]
    B.prism(cape, 0.04, (0, 0.22, 0.98), M['cape'], "cape", taper=0.95, rough=0.03)
    B.prism([(-0.28, -0.4), (0.28, -0.4), (0.24, -0.46), (-0.24, -0.46)], 0.045, (0, 0.225, 0.98), M['trim'], "cape")
    limbs(B, M, d, 0.18, 'armor', boots='plate', gloves='plate', pants='armor', sleeve='plate')
    B.tube([(-0.38, -0.03, 0.4), (-0.38, -0.03, 0.46)], [0.03, 0.03], M['hilt'], "forearm.R", sides=5)
    B.prism([(-0.13, 0.0), (0.13, 0.0), (0.12, 0.04), (-0.12, 0.04)], 0.05, (-0.38, -0.03, 0.5), M['trim'], "forearm.R")
    B.prism([(-0.045, 0), (0.045, 0), (0.04, 0.82), (0.0, 0.95), (-0.04, 0.82)], 0.028, (-0.38, -0.03, 0.54), M['blade'], "forearm.R", taper=0.3)


def dullahan_anims(arm):
    run = run_cycle(arm, "EN_dullahan_Run", stride=0.7, bounce=0.04, lean=0.12, swing=0.4,
                    arms={"upperarm.R": r(-0.4, 0, 0.1), "forearm.R": r(-0.9)})
    attack = swing_attack(arm, "EN_dullahan_Attack", lean=0.12)
    return run, attack


MONSTERS = {
    "troll": (TROLL, troll_parts, troll_anims),
    "zombie": (ZOMBIE, zombie_parts, zombie_anims),
    "orc": (ORC, orc_parts, orc_anims),
    "golem": (GOLEM, golem_parts, golem_anims),
    "dullahan": (DULLAHAN, dullahan_parts, dullahan_anims),
}
