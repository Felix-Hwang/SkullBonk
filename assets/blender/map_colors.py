"""Paints the terrain: a color per 1 m cell from region, slope and height, plus baked ambient occlusion and prop shadows.
Everything here is numpy; the mesh code samples the result once per triangle."""
import numpy as np

import lib
from map_layout import BASE_OF
from map_shapes import smooth, vnoise
from map_terrain import CASTLE, GRAVE_HILL, HALF, SIZE, TOWN, WATER

SHADOW = {  # prop -> (radius, height) of the blob it casts, in metres at scale 1
    "tree_round": (2.1, 3.4), "tree_pine": (1.6, 4.2), "tree_dead": (1.0, 2.6), "bush": (1.0, 0.7),
    "rock_big": (1.7, 1.4), "rock_small": (0.8, 0.5), "house_a": (3.3, 3.5), "house_b": (3.1, 4.5),
    "market_stall": (2.3, 2.5), "castle_wall": (3.4, 3.6), "castle_tower": (2.6, 8.0), "castle_keep": (7.0, 14.0),
    "castle_gate": (4.2, 6.0), "watchtower": (2.2, 7.0), "goblin_tent": (2.0, 2.4), "banner": (0.8, 4.0),
    "giant_mushroom": (1.9, 3.2), "mesa_rock": (2.6, 4.0), "rock_slab": (2.0, 1.8), "boulder": (1.9, 1.5), "boulder_warm": (1.8, 1.5), "cabin": (3.2, 3.0), "house_tall": (3.0, 5.0),
    "tree_pine_tall": (1.7, 5.0), "haystack": (1.3, 1.4), "log_pile": (1.3, 1.0), "rock_spire": (1.6, 4.0), "rock_arch": (4.0, 4.0), "pillar_broken": (1.2, 2.0),
    "fountain": (3.4, 3.4), "windmill": (2.8, 7.0), "witch_hut": (3.0, 4.5), "mine_entrance": (3.4, 3.0), "statue_knight": (1.2, 3.8),
    "elven_arch": (2.0, 5.0), "rune_stone": (0.9, 2.4), "lamp_post": (0.5, 3.4), "notice_board": (1.4, 2.4),
    "chapel_ruin": (5.0, 4.0), "well": (1.4, 2.0), "crystal": (1.0, 1.4), "menhir": (0.9, 2.4),
}
SUN_SHIFT = (-0.35, -0.22)  # shadow offset per metre of prop height, away from the sun at (30, 50, 20)


def C(x):
    return np.array(lib.hexcol(x)[:3], np.float32)


def quad_grid(h):
    h00, h10, h01, h11 = h[:-1, :-1], h[:-1, 1:], h[1:, :-1], h[1:, 1:]
    avg = (h00 + h10 + h01 + h11) / 4
    slope = np.max([h00, h10, h01, h11], 0) - np.min([h00, h10, h01, h11], 0)
    I, J = np.meshgrid(np.arange(SIZE), np.arange(SIZE))
    return avg, slope, I + 0.5 - HALF, J + 0.5 - HALF, I, J


def mix(a, b, t):
    return C(a) * (1 - t) + C(b) * t


def box_extreme(h, r, fn):
    pad = np.pad(h, r, mode='edge')
    out = h.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out = fn(out, pad[r + dy:r + dy + h.shape[0], r + dx:r + dx + h.shape[1]])
    return out


def base_colors(h, pd):
    avg, slope, cx, cz, I, J = quad_grid(h)
    n = lambda scale, seed: vnoise(cx / scale, cz / scale, seed)[..., None]
    fine = n(2.2, 55)
    jitter = (vnoise(cx / 6, cz / 6, 91) - 0.5) * 14 + (vnoise(cx / 2, cz / 2, 92) - 0.5) * 4
    west, north = cx + jitter < 0, cz - jitter < 0
    put = lambda col, mask, value: np.where(mask[..., None], value, col)
    broad, sunny, deep = n(21, 61), n(9, 62)[..., 0], n(13, 63)[..., 0]

    col = mix(0x78c847, 0x6bbd3f, fine)
    col = put(col, sunny > 0.64, mix(0x95d650, 0x88cc48, fine))
    col = put(col, deep < 0.3, mix(0x58ab3c, 0x4e9f37, fine))
    col = put(col, ~west & north, mix(0x3fa05a, 0x37944f, fine))
    col = put(col, ~west & north & (sunny > 0.66), mix(0x7cc65c, 0x70ba54, fine))
    col = put(col, ~west & north & (deep < 0.32), mix(0x2c8447, 0x277a41, fine))
    col = put(col, west & ~north, mix(0x68783f, 0x5e6e3a, fine))
    col = put(col, west & ~north & (sunny > 0.58), mix(0x86a04a, 0x7a9444, fine))
    col = put(col, west & ~north & (deep < 0.4), mix(0x4a3e44, 0x40363c, fine))
    col = put(col, west & ~north & (broad[..., 0] > 0.7), mix(0x6a5a78, 0x5e506c, fine))
    hi = ~west & ~north
    col = put(col, hi, mix(0xd4a468, 0xc89a5e, fine))
    col = put(col, hi & (broad[..., 0] > 0.55), mix(0xb4553a, 0xa64c34, fine))
    col = put(col, hi & (broad[..., 0] < 0.42), mix(0xeed098, 0xe4c48a, fine))
    col = put(col, hi & (sunny > 0.7), mix(0xe0b878, 0xd6ac6c, fine))
    col = put(col, hi & (avg > 4), mix(0xbb7a4c, 0xae7048, fine))
    col = put(col, hi & (avg > 10), mix(0xd08a54, 0xc4804e, fine))
    col = put(col, hi & (avg > 14.5), mix(0x94704a, 0x896640, fine))
    col = put(col, hi & (avg < 3) & (deep > 0.62), mix(0x9bb450, 0x8cab48, fine))
    olive, dust, char = n(7, 64)[..., 0], n(16, 65)[..., 0], n(5, 66)[..., 0]
    col = put(col, hi & (avg < 6) & (olive > 0.68), mix(0x8fae4c, 0x84a444, fine))
    col = put(col, hi & (dust > 0.7), mix(0xf0dcae, 0xe6d0a0, fine))
    col = put(col, hi & (dust < 0.15), mix(0x8a4a3a, 0x7e4234, fine))
    col = put(col, hi & (char > 0.88), mix(0x5a4048, 0x4e363e, fine))
    col = put(col, hi & (avg > 12) & (olive > 0.6), mix(0xb09a60, 0xa68e58, fine))

    town = np.hypot(cx - TOWN[0], cz - TOWN[1]) < TOWN[2] - 6
    col = put(col, town, mix(0xb2ac9a, 0xa49e8c, fine))
    ccx, ccz, half, top = CASTLE
    court = np.maximum(np.abs(cx - ccx), np.abs(cz - ccz)) < half - 1
    col = put(col, court & (avg > top - 0.5), mix(0xc2bed0, 0xb4b0c4, fine))
    hill = np.hypot(cx - GRAVE_HILL[0], cz - GRAVE_HILL[1]) < GRAVE_HILL[2] * 0.6
    col = put(col, hill, mix(0x6a7a58, 0x627250, fine))

    strata = (np.floor(avg * 1.6).astype(int) & 1)[..., None].astype(np.float32)
    rock = slope > 1.5
    col = put(col, rock, mix(0x8c8fa3, 0xa3a6b8, strata))
    col = put(col, rock & hi, mix(0xa2603c, 0xb8744a, strata))
    col = put(col, rock & ~west & north, mix(0x80839a, 0x969aae, strata))
    return col, avg, slope, west, north, cx, cz, I, J


def paths(col, pd, avg, slope, west, north, I, J):
    put = lambda c, mask, value: np.where(mask[..., None], value, c)
    d = (pd[:-1, :-1] + pd[1:, 1:]) / 2
    on = (d < 2.4) & (slope < 1.5)
    edge = (d >= 2.4) & (d < 3.5) & (slope < 1.5)
    stone = (west & north)
    cobble = ((I // 2 + J // 2) & 1).astype(np.float32)[..., None]
    col = put(col, edge, col * 0.78 + C(0x9a7a4a) * 0.22)
    col = put(col, edge & stone, col * 0.78 + C(0x8a8698) * 0.22)
    col = put(col, on, mix(0xb98c52, 0xa9804a, cobble))
    col = put(col, on & stone, mix(0xa09cb0, 0x8c889e, cobble))
    return col


def plaza_and_water(col, avg, west, north, cx, cz):
    put = lambda c, mask, value: np.where(mask[..., None], value, c)
    d = np.hypot(cx, cz)
    ring = ((np.floor(d / 2.5)).astype(int) & 1)[..., None].astype(np.float32)
    col = put(col, (d < 13) & (d > 3), mix(0xa8a4b8, 0x938fa6, ring))
    col = put(col, d <= 3, C(0x7d7990))
    swamp, forest = west & ~north, ~west & north
    col = put(col, (avg < WATER["swamp"] + 1.1) & swamp, mix(0x44532f, 0x3c4a2b, 0.5))
    col = put(col, (avg < WATER["swamp"] + 0.3) & swamp, mix(0x2f3b4a, 0x28344a, 0.5))
    lvl = WATER["stream"]
    col = put(col, (avg < lvl + 1.0) & forest, mix(0xcdbd8c, 0xbfae7e, 0.5))
    col = put(col, (avg < lvl + 0.45) & forest, mix(0xe2d49e, 0xd2c48e, 0.5))
    col = put(col, (avg < lvl - 0.2) & forest, mix(0x6c8c8a, 0x5e807e, 0.5))
    return col


PADS = {  # prop -> (radius, color A, color B): paved or trampled ground around it
    "fountain": (6.0, 0xb4b0c4, 0x9a96ac), "windmill": (4.4, 0xb08a58, 0x9c7a4c),
    "witch_hut": (3.8, 0x4a3e44, 0x3c3238), "mine_entrance": (5.0, 0x7a5a48, 0x68503f),
}


def paved_pads(col, items, cx, cz, I, J):
    checker = ((I // 2 + J // 2) & 1).astype(np.float32)[..., None]
    for name, x, z, _, _ in items:
        if name not in PADS:
            continue
        r, a, b = PADS[name]
        d = np.hypot(cx - x, cz - z)
        edge = d > r - 1.2
        pad = mix(a, b, checker)
        col = np.where((d < r)[..., None], np.where(edge[..., None], col * 0.4 + pad * 0.6, pad), col)
    return col


def ambient_occlusion(h, col):
    hi = (h[:-1, :-1] + h[1:, 1:]) / 2
    up = box_extreme(hi, 4, np.maximum)
    down = box_extreme(hi, 4, np.minimum)
    pit = np.clip((up - hi) / 5, 0, 1)
    ridge = np.clip((hi - down) / 5, 0, 1)
    return col * (1 - 0.3 * pit[..., None]) * (1 + 0.1 * ridge[..., None])


def cast_shadows(col, items):
    shade = np.ones((SIZE, SIZE), np.float32)
    for name, x, z, _, s in items:
        name = BASE_OF.get(name, name)
        if name not in SHADOW:
            continue
        r, height = SHADOW[name]
        r, height = r * s, height * s
        ox, oz = x + SUN_SHIFT[0] * height, z + SUN_SHIFT[1] * height
        reach = int(r + 2)
        i0, j0 = int(ox + HALF) - reach, int(oz + HALF) - reach
        i1, j1 = i0 + 2 * reach + 1, j0 + 2 * reach + 1
        i0, j0, i1, j1 = max(0, i0), max(0, j0), min(SIZE, i1), min(SIZE, j1)
        if i0 >= i1 or j0 >= j1:
            continue
        xs = np.arange(i0, i1) + 0.5 - HALF - ox
        zs = np.arange(j0, j1) + 0.5 - HALF - oz
        d = np.hypot(xs[None, :], zs[:, None])
        k = 1 - smooth(r * 0.45, r, d)
        shade[j0:j1, i0:i1] *= 1 - 0.3 * k
    return col * shade[..., None]


def terrain_colors(t, items):
    col, avg, slope, west, north, cx, cz, I, J = base_colors(t.h, t.pd)
    col = paths(col, t.pd, avg, slope, west, north, I, J)
    col = plaza_and_water(col, avg, west, north, cx, cz)
    col = paved_pads(col, items, cx, cz, I, J)
    col = ambient_occlusion(t.h, col)
    col = cast_shadows(col, items)
    shade = 0.9 + 0.12 * vnoise(cx / 8, cz / 8, 93)[..., None] + 0.05 * vnoise(cx / 1.7, cz / 1.7, 94)[..., None]
    return np.clip(col * shade, 0, 1).astype(np.float32)
