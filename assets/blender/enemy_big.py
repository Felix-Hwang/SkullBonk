"""Troll, zombie, orc, golem and dullahan: the humanoid heavies, all on the shared chibi biped rig."""
import math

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
    B.ball(0.42, (0, -0.05, 0.68), M['skin'], "spine", scale=(1.05, 0.85, 0.95), segs=8, rings=5)
    B.disc(0.2, (0, -0.42, 0.62), M['belly'], "spine", (0, -1, -0.1), scale=(1.1, 1.2), segs=7)
    B.ball(0.3, (0, 0, 0.42), M['cloth'], "hips", scale=(1.3, 1.0, 0.5), segs=7, rings=4)
    B.ball(hr, c, M['skin'], "head", segs=8, rings=6)
    face(B, M, c, hr, "head", eye=0.3, gap=0.42, height=0.12)
    for s in (1, -1):
        B.cyl(0.04, 0.0, 0.11, (s * 0.1, c[1] - hr * 0.88, c[2] - hr * 0.45), M['tusk'], "head", segs=4)
        B.cyl(0.08, 0.0, 0.2, (s * (hr + 0.04), c[1], c[2] + 0.04), M['skin'], "head", rot=(0, s * 1.2, 0), segs=4)
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        B.ball(0.17, (s * 0.44, -0.04, 1.0), M['moss'], f"upperarm.{n}", scale=(1.1, 1, 0.65), segs=6, rings=3)
    for i in range(5):
        a = -1.1 + i * 0.55
        B.cyl(0.035, 0.0, 0.1, (math.sin(a) * 0.22, -0.2 - math.cos(a) * 0.08, 0.98), M['tusk'], "spine", segs=4)
    limbs(B, M, d, 0.24, 'skin')
    B.seg((-0.47, -0.2, 0.2), (-0.47, -0.45, 1.05), 0.05, 0.12, M['wood'], "forearm.R", segs=5, soft=True)
    for z, dy in ((0.95, -0.46), (0.82, -0.48), (1.03, -0.44)):
        B.cyl(0.04, 0.0, 0.1, (-0.47 + 0.1, dy, z), M['stud'], "forearm.R", rot=(0, 1.57, 0), segs=4)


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
    B.ball(0.25, (0, 0, 0.62), M['shirt'], "spine", scale=(1.0, 0.75, 1.05), segs=8, rings=5)
    B.disc(0.06, (0.1, -0.19, 0.64), M['patch'], "spine", (0.2, -1, 0), segs=4)
    B.ball(0.2, (0, 0, 0.4), M['pants'], "hips", scale=(1.1, 0.85, 0.55), segs=7, rings=4)
    B.ball(hr, c, M['skin'], "head", rot=(0, 0.12, 0.08), segs=8, rings=6)
    B.ball(0.2, (0.04, 0.03, c[2] + hr * 0.72), M['hair'], "head", scale=(1.3, 1.25, 0.45), segs=7, rings=3)
    face(B, M, c, hr, "head", eye=0.3, gap=0.42, height=0.1, look=(0.15, -0.05), blush=False)
    B.disc(0.05, (0.02, c[1] - hr * 0.93, c[2] - hr * 0.4), M['mouth'], "head", (0, -1, -0.3), scale=(1.4, 0.6), segs=5)
    limbs(B, M, d, 0.17, 'skin', boots='pants')
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        B.cyl(0.1, 0.1, 0.1, (s * 0.29, 0, 0.46), M['patch'], f"forearm.{n}", segs=5)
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
    B.ball(0.34, (0, 0, 0.68), M['armor'], "spine", scale=(1.05, 0.78, 0.95), segs=7, rings=5)
    B.disc(0.12, (0, -0.27, 0.7), M['trim'], "spine", (0, -1, 0), segs=4)
    B.ball(0.3, (0, 0, 0.42), M['leather'], "hips", scale=(1.15, 0.85, 0.5), segs=6, rings=3)
    B.ball(hr, c, M['skin'], "head", segs=7, rings=5)
    B.ball(hr * 1.02, (0, 0.03, c[2] + 0.08), M['armor'], "head", scale=(1, 1, 0.55), segs=7, rings=3)
    face(B, M, c, hr, "head", eye=0.28, gap=0.42, height=0.0, look=(0.0, 0.0))
    for s in (1, -1):
        B.cyl(0.035, 0.0, 0.11, (s * 0.1, c[1] - hr * 0.9, c[2] - hr * 0.42), M['tusk'], "head", segs=4)
        B.seg((s * 0.18, 0, c[2] + 0.16), (s * 0.34, -0.05, c[2] + 0.36), 0.06, 0.015, M['horn'], "head", segs=4, soft=True)
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        B.ball(0.18, (s * 0.4, 0, 0.99), M['armor'], f"upperarm.{n}", scale=(1.1, 1, 0.7), segs=6, rings=3)
        B.cyl(0.055, 0.0, 0.18, (s * 0.42, 0, 1.13), M['metal'], f"upperarm.{n}", segs=4)
    B.box((0.14, 0.05, 0.1), (0, -0.3, 0.5), M['trim'], "hips")
    limbs(B, M, d, 0.22, 'skin', boots='leather', gloves='leather')
    B.seg((-0.44, -0.05, 0.25), (-0.44, -0.25, 1.0), 0.035, 0.035, M['leather'], "forearm.R", segs=4, soft=True)
    B.box((0.06, 0.34, 0.3), (-0.44, -0.32, 0.88), M['metal'], "forearm.R", taper=(1, 0.6), sharp=True)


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
    B.rock(0.44, (0, -0.02, 0.74), M['stone'], "spine", scale=(1.2, 0.95, 1.0), seed=3, jitter=0.12)
    B.disc(0.1, (0, -0.44, 0.76), M['core'], "spine", (0, -1, 0), segs=4)
    B.ball(0.2, (0.14, 0.05, 1.08), M['moss'], "spine", scale=(1.2, 1, 0.4), segs=6, rings=3)
    B.rock(0.3, (0, 0, 0.44), M['stone2'], "hips", scale=(1.3, 1.0, 0.6), seed=5)
    B.rock(hr, c, M['stone'], "head", scale=(1.15, 1.0, 0.95), seed=6, jitter=0.06)
    face(B, M, c, hr, "head", eye=0.34, gap=0.42, height=0.05, look=(0.0, 0.0), blush=False)
    B.cyl(0.12, 0.0, 0.4, (0, 0.22, 1.0), M['core'], "spine", rot=(-0.5, 0, 0), segs=5)
    B.cyl(0.09, 0.0, 0.3, (0.18, 0.2, 0.9), M['core'], "spine", rot=(-0.5, 0.4, 0), segs=5)
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        B.cyl(0.1, 0.0, 0.34, (s * (d['shoulder'] + 0.06), -0.1, 1.18), M['core'], f"upperarm.{n}", rot=(0, s * 0.35, 0), segs=5)
        sx = s * (d['shoulder'] + 0.04)
        B.rock(0.22, (sx, -0.1, 0.92), M['stone2'], f"upperarm.{n}", seed=10 + s)
        B.rock(0.28, (sx + s * 0.06, -0.14, 0.34), M['stone'], f"forearm.{n}", scale=(1, 1, 1.1), seed=14 + s)
        B.rock(0.2, (s * d['hip'], -0.03, 0.14), M['stone'], f"shin.{n}", scale=(1, 1.2, 0.8), seed=18 + s)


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
    B.ball(0.3, (0, 0, 0.74), M['armor'], "spine", scale=(1.0, 0.72, 1.05), segs=8, rings=5)
    B.disc(0.14, (0, -0.22, 0.78), M['trim'], "spine", (0, -1, 0), segs=4)
    for s in (1, -1):
        B.ball(0.16, (s * 0.3, 0, 0.98), M['plate'], "spine", scale=(1.1, 1, 0.7), segs=6, rings=3)
    B.cyl(0.13, 0.13, 0.08, (0, 0, 1.0), M['armor'], "head", segs=6, soft=True)
    B.cyl(0.13, 0.0, 0.36, (0, 0, 1.2), M['flame'], "head", segs=5)
    B.cyl(0.08, 0.0, 0.22, (0.06, 0.03, 1.32), M['flame'], "head", segs=4)
    B.ball(0.24, (0, 0, 0.47), M['armor'], "hips", scale=(1.1, 0.85, 0.5), segs=7, rings=4)
    B.box((0.44, 0.04, 0.6), (0, 0.22, 0.66), M['cape'], "cape", taper=(1.4, 1), sharp=True)
    B.box((0.46, 0.045, 0.08), (0, 0.225, 0.4), M['trim'], "cape", taper=(1.2, 1))
    for s in (1, -1):
        B.cyl(0.05, 0.0, 0.2, (s * 0.32, 0, 1.13), M['trim'], "spine", rot=(0, s * 0.3, 0), segs=4)
    limbs(B, M, d, 0.18, 'armor', boots='plate', gloves='plate')
    B.cyl(0.03, 0.03, 0.2, (-0.38, -0.03, 0.42), M['hilt'], "forearm.R", segs=4)
    B.box((0.22, 0.05, 0.05), (-0.38, -0.03, 0.52), M['trim'], "forearm.R", sharp=True)
    B.box((0.08, 0.025, 0.9), (-0.38, -0.03, 1.0), M['blade'], "forearm.R", taper=(0.4, 1), sharp=True)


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
