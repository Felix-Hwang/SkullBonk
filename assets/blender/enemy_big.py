"""Troll, zombie, orc, golem and dullahan: the humanoid heavies, all on the shared biped rig."""
from enemy_rig import biped_spec, r, run_cycle, swing_attack

DARK, EYE = 0x241a2c, 0xfff6e0


def limbs(B, M, skin, leg, torso, shoulder, arm, hip, thick=0.14, boots=None, gloves=None, lean=0.0):
    top = leg + torso
    for s, n in ((1, "L"), (-1, "R")):
        B.box((thick, thick, leg / 2 + 0.04), (s * hip, 0, leg * 0.75), M[skin], f"thigh.{n}")
        B.box((thick * 0.9, thick * 0.9, leg / 2), (s * hip, 0, leg * 0.27), M[boots or skin], f"shin.{n}")
        B.box((thick * 1.1, thick * 1.6, 0.08), (s * hip, -0.05, 0.04), M[boots or skin], f"shin.{n}")
        B.box((thick * 0.95, thick * 0.95, arm / 2 + 0.04), (s * (shoulder + 0.025), -lean, top - 0.06 - arm / 4), M[skin], f"upperarm.{n}")
        B.box((thick * 0.9, thick * 0.9, arm / 2), (s * (shoulder + 0.06), -lean - 0.015, top - 0.06 - arm * 0.75), M[skin], f"forearm.{n}")
        B.box((thick * 1.3, thick * 1.3, thick * 1.2), (s * (shoulder + 0.07), -lean - 0.03, top - 0.06 - arm), M[gloves or skin], f"forearm.{n}")


def face(B, M, z, y, gap=0.08, eye='eye'):
    for s in (1, -1):
        B.box((0.07, 0.04, 0.05), (s * gap, y, z), M[eye], "head")


# ---- troll -------------------------------------------------------------------------------

TROLL_DIM = dict(leg=0.4, torso=0.55, shoulder=0.38, arm=0.75, hip=0.17, head=0.25, lean=0.15)
TROLL = {"spec": biped_spec(**TROLL_DIM),
         "colors": {"skin": 0x6a9a8a, "belly": 0x8ab8a0, "cloth": 0x6b4a2a, "eye": 0xffd34a, "tusk": EYE,
                    "wood": 0x5a3a2a, "hair": 0x3a5a4a}}


def troll_parts(B, M):
    d = TROLL_DIM
    B.box((0.62, 0.5, 0.6), (0, -0.05, 0.72), M['skin'], "spine", taper=(1.15, 1.1))
    B.box((0.44, 0.1, 0.36), (0, -0.3, 0.66), M['belly'], "spine")
    B.box((0.5, 0.4, 0.12), (0, 0.05, 1.0), M['hair'], "spine")
    B.box((0.66, 0.52, 0.16), (0, 0, 0.42), M['cloth'], "hips")
    B.box((0.3, 0.3, 0.28), (0, -0.2, 1.08), M['skin'], "head")
    B.box((0.12, 0.14, 0.16), (0, -0.38, 1.04), M['skin'], "head", taper=(0.6, 0.6))
    face(B, M, 1.14, -0.35, gap=0.08)
    for s in (1, -1):
        B.box((0.04, 0.04, 0.12), (s * 0.08, -0.34, 0.96), M['tusk'], "head", rot=(0.3, 0, 0))
        B.box((0.16, 0.04, 0.1), (s * 0.19, -0.18, 1.15), M['skin'], "head", rot=(0, 0, s * -0.4))
    limbs(B, M, 'skin', d['leg'], d['torso'], d['shoulder'], d['arm'], d['hip'], thick=0.18, lean=d['lean'])
    B.seg((-0.45, -0.2, 0.2), (-0.45, -0.45, 1.1), 0.05, 0.12, M['wood'], "forearm.R", segs=6)


def troll_anims(arm):
    run = run_cycle(arm, "EN_troll_Run", stride=0.55, bounce=0.06, lean=0.25, swing=0.6)
    attack = swing_attack(arm, "EN_troll_Attack", lean=0.25)
    return run, attack


# ---- zombie ------------------------------------------------------------------------------

ZOMBIE_DIM = dict(leg=0.45, torso=0.45, shoulder=0.26, arm=0.55, hip=0.12, head=0.3)
ZOMBIE = {"spec": biped_spec(**ZOMBIE_DIM),
          "colors": {"skin": 0x8aa070, "shirt": 0x4a5a7a, "pants": 0x5a4a3a, "eye": 0xf2e04a, "bone": EYE,
                     "mouth": DARK, "hair": 0x3a3028}}


def zombie_parts(B, M):
    d = ZOMBIE_DIM
    B.box((0.42, 0.26, 0.46), (0, 0, 0.7), M['shirt'], "spine")
    B.box((0.16, 0.04, 0.2), (0.08, -0.14, 0.66), M['skin'], "spine")
    for z in (0.62, 0.7):
        B.box((0.12, 0.03, 0.025), (0.08, -0.165, z), M['bone'], "spine")
    B.box((0.4, 0.24, 0.12), (0, 0, 0.47), M['pants'], "hips")
    B.box((0.3, 0.28, 0.3), (0, -0.02, 1.07), M['skin'], "head", rot=(0, 0.15, 0.1))
    B.box((0.32, 0.3, 0.08), (0, 0.01, 1.24), M['hair'], "head", rot=(0, 0.15, 0.1))
    face(B, M, 1.1, -0.17, gap=0.07)
    B.box((0.14, 0.04, 0.05), (0.02, -0.17, 0.98), M['mouth'], "head")
    limbs(B, M, 'skin', d['leg'], d['torso'], d['shoulder'], d['arm'], d['hip'], thick=0.12, boots='pants')


def zombie_anims(arm):
    reach = {"upperarm.L": r(-1.45, 0, -0.1), "forearm.L": r(-0.15), "upperarm.R": r(-1.3, 0, 0.15), "forearm.R": r(-0.3)}
    run = run_cycle(arm, "EN_zombie_Run", stride=0.45, bounce=0.03, lean=0.2, swing=0.0, arms=reach, head=0.35)
    attack = swing_attack(arm, "EN_zombie_Attack", both=True, lean=0.2)
    return run, attack


# ---- orc ---------------------------------------------------------------------------------

ORC_DIM = dict(leg=0.45, torso=0.55, shoulder=0.36, arm=0.6, hip=0.16, head=0.3)
ORC = {"spec": biped_spec(**ORC_DIM),
       "colors": {"skin": 0x6a8a3a, "armor": 0x4a4a58, "trim": 0xb8834a, "eye": 0xff5a3a, "tusk": EYE,
                  "leather": 0x5a3a2a, "metal": 0xb8bccb, "horn": 0xe8dcc0}}


def orc_parts(B, M):
    d = ORC_DIM
    B.box((0.6, 0.38, 0.55), (0, 0, 0.75), M['armor'], "spine", taper=(1.1, 1.0))
    B.box((0.62, 0.4, 0.06), (0, 0, 0.62), M['trim'], "spine")
    for s in (1, -1):
        B.box((0.3, 0.34, 0.18), (s * 0.38, 0, 0.98), M['armor'], "spine", rot=(0, s * 0.35, 0))
        B.box((0.05, 0.05, 0.12), (s * 0.12, -0.2, 1.04), M['tusk'], "head")
        B.seg((s * 0.16, 0, 1.3), (s * 0.3, -0.05, 1.48), 0.05, 0.02, M['horn'], "head", segs=4)
    B.box((0.64, 0.42, 0.18), (0, 0, 0.45), M['leather'], "hips")
    B.box((0.34, 0.32, 0.3), (0, -0.04, 1.15), M['skin'], "head")
    B.box((0.38, 0.36, 0.14), (0, -0.02, 1.28), M['armor'], "head")
    face(B, M, 1.18, -0.2, gap=0.08)
    limbs(B, M, 'skin', d['leg'], d['torso'], d['shoulder'], d['arm'], d['hip'], thick=0.17, boots='leather', gloves='leather')
    B.seg((-0.42, -0.05, 0.25), (-0.42, -0.25, 1.0), 0.035, 0.035, M['leather'], "forearm.R", segs=4)
    B.box((0.06, 0.34, 0.3), (-0.42, -0.32, 0.88), M['metal'], "forearm.R", taper=(1, 0.6))


def orc_anims(arm):
    run = run_cycle(arm, "EN_orc_Run", stride=0.65, bounce=0.05, lean=0.18, swing=0.55,
                    arms={"upperarm.R": r(-0.6, 0, 0.15), "forearm.R": r(-0.6)})
    attack = swing_attack(arm, "EN_orc_Attack", lean=0.18)
    return run, attack


# ---- golem -------------------------------------------------------------------------------

GOLEM_DIM = dict(leg=0.42, torso=0.6, shoulder=0.45, arm=0.8, hip=0.2, head=0.22, lean=0.1)
GOLEM = {"spec": biped_spec(**GOLEM_DIM),
         "colors": {"stone": 0x8a8a96, "stone2": 0x6e6e7c, "moss": 0x6a9a4a, "core": (0xff9a3a, 2.0), "eye": (0xffc86a, 2.0)}}


def golem_parts(B, M):
    d = GOLEM_DIM
    B.rock(0.42, (0, -0.02, 0.75), M['stone'], "spine", scale=(1.2, 0.95, 1.0), seed=3, jitter=0.15)
    B.rock(0.3, (0, -0.06, 1.02), M['stone2'], "spine", scale=(1.4, 0.9, 0.6), seed=4, jitter=0.15)
    B.box((0.2, 0.06, 0.2), (0, -0.4, 0.78), M['core'], "spine", rot=(0, 0.785, 0))
    B.box((0.3, 0.2, 0.08), (0.12, 0.05, 1.15), M['moss'], "spine")
    B.rock(0.3, (0, 0, 0.45), M['stone2'], "hips", scale=(1.3, 1.0, 0.6), seed=5)
    B.rock(0.17, (0, -0.16, 1.14), M['stone'], "head", scale=(1.1, 1.0, 0.9), seed=6, jitter=0.1)
    for s in (1, -1):
        B.box((0.06, 0.03, 0.04), (s * 0.06, -0.3, 1.16), M['eye'], "head")
        n = "L" if s > 0 else "R"
        sx = s * (d['shoulder'] + 0.04)
        B.rock(0.2, (sx, -0.1, 0.95), M['stone2'], f"upperarm.{n}", seed=10 + s)
        B.rock(0.17, (sx + s * 0.03, -0.12, 0.7), M['stone'], f"upperarm.{n}", seed=12 + s)
        B.rock(0.27, (sx + s * 0.06, -0.14, 0.32), M['stone'], f"forearm.{n}", scale=(1, 1, 1.1), seed=14 + s)
        B.rock(0.17, (s * d['hip'], 0, 0.3), M['stone2'], f"thigh.{n}", seed=16 + s)
        B.rock(0.18, (s * d['hip'], -0.03, 0.1), M['stone'], f"shin.{n}", scale=(1, 1.2, 0.7), seed=18 + s)


def golem_anims(arm):
    run = run_cycle(arm, "EN_golem_Run", stride=0.4, bounce=0.06, lean=0.15, swing=0.35)
    attack = swing_attack(arm, "EN_golem_Attack", both=True, lean=0.15)
    return run, attack


# ---- dullahan ----------------------------------------------------------------------------

DULLAHAN_DIM = dict(leg=0.5, torso=0.55, shoulder=0.3, arm=0.6, hip=0.14, head=0.15)
DULLAHAN = {"spec": biped_spec(**DULLAHAN_DIM) + [("cape", (0, 0.18, 1.0), (0, 0.24, 0.35), "spine")],
            "colors": {"armor": 0x3a3a4e, "plate": 0x5a5a72, "trim": 0x7a4ab0, "flame": (0xb06aff, 2.5),
                       "cape": 0x5a1a2a, "blade": 0xd8dce8, "hilt": 0x2a2236}}


def dullahan_parts(B, M):
    d = DULLAHAN_DIM
    B.box((0.48, 0.3, 0.55), (0, 0, 0.8), M['armor'], "spine", taper=(1.15, 1.05))
    B.box((0.3, 0.05, 0.3), (0, -0.16, 0.85), M['plate'], "spine")
    B.box((0.06, 0.06, 0.32), (0, -0.19, 0.85), M['trim'], "spine")
    for s in (1, -1):
        B.box((0.26, 0.3, 0.14), (s * 0.32, 0, 1.03), M['plate'], "spine", rot=(0, s * 0.3, 0))
        B.box((0.28, 0.32, 0.04), (s * 0.32, 0, 1.1), M['trim'], "spine", rot=(0, s * 0.3, 0))
    B.box((0.2, 0.2, 0.1), (0, 0, 1.09), M['armor'], "head")
    B.cyl(0.11, 0.02, 0.3, (0, 0, 1.28), M['flame'], "head", segs=5)
    B.cyl(0.07, 0.0, 0.2, (0.06, 0.03, 1.38), M['flame'], "head", segs=4)
    B.box((0.5, 0.32, 0.16), (0, 0, 0.5), M['armor'], "hips")
    B.box((0.44, 0.05, 0.62), (0, 0.2, 0.68), M['cape'], "cape", taper=(1.4, 1))
    limbs(B, M, 'armor', d['leg'], d['torso'], d['shoulder'], d['arm'], d['hip'], thick=0.14, boots='plate', gloves='plate')
    B.box((0.06, 0.06, 0.2), (-0.37, -0.03, 0.42), M['hilt'], "forearm.R")
    B.box((0.22, 0.05, 0.05), (-0.37, -0.03, 0.52), M['trim'], "forearm.R")
    B.box((0.08, 0.025, 0.9), (-0.37, -0.03, 1.0), M['blade'], "forearm.R", taper=(0.4, 1))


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
