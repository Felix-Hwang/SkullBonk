"""Third layout pass: the lamps, fountain, windmill, bunting, fairy rings, witch hut and other life that makes the map feel inhabited.
Uses its own random stream and runs after map_dress, so earlier layouts never shift."""
import math
import random

import map_layout
from map_shapes import polyline_distance
from map_terrain import ROADS, STREAM, WATER, region_at


def open_put(L, name, x, z, rot, s=1.0, probe=0.6, slope=1.2, near_road=False):
    """Like map_dress.try_put, but a prop may stand right beside a road."""
    if abs(x) > map_layout.LIMIT or abs(z) > map_layout.LIMIT or L.wet(x, z, 0.4) or L.slope(x, z) > slope:
        return False
    if not near_road and L.near_path(x, z, 2):
        return False
    if not L.free(x, z, probe):
        return False
    return L.put(name, x, z, rot=rot, s=s, force=True)


def search_put(L, rnd, name, x, z, spread, probe, slope=1.0, rot=None, tries=80):
    for _ in range(tries):
        a, d = rnd.random() * math.tau, spread * math.sqrt(rnd.random())
        px, pz = x + math.cos(a) * d, z + math.sin(a) * d
        r = rnd.random() * math.tau if rot is None else rot
        if open_put(L, name, px, pz, r, probe=probe, slope=slope):
            return px, pz
    return None


def scatter_region(L, rnd, name, region, count, box, probe, slope=1.0, accept=None):
    placed = 0
    (x0, x1), (z0, z1) = box
    for _ in range(count * 40):
        if placed >= count:
            break
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        if region_at(x, z) != region or (accept and not accept(x, z)):
            continue
        placed += open_put(L, name, x, z, rnd.random() * math.tau, rnd.uniform(0.95, 1.1), probe, slope)
    return placed


def lamp_lines(L, rnd):
    flip = [1]

    def lamp(x, z, dx, dz):
        n = math.hypot(dx, dz)
        flip[0] = -flip[0]
        px, pz = -dz / n * 3.9 * flip[0], dx / n * 3.9 * flip[0]
        open_put(L, "lamp_post", x + px, z + pz, 0.0, probe=0.4, slope=2.0, near_road=True)

    L.along_roads([0, 1], 11, lamp)
    L.along_roads([2, 3, 4], 17, lamp)


def bunting_across_roads(L, rnd):
    for ri in (0, 1):
        pts = ROADS[ri]
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            length = math.hypot(bx - ax, bz - az)
            for t in (0.35, 0.7):
                if length < 30:
                    continue
                x, z = ax + (bx - ax) * t, az + (bz - az) * t
                open_put(L, "bunting", x, z, map_layout.along(-(bz - az), bx - ax), probe=1.0, slope=1.6, near_road=True)


def plaza_decor(L, rnd):
    L.put("rune_circle", 0, 0, rot=0.0, force=True)
    for k in range(4):
        a = k * math.pi / 2
        x, z = math.sin(a) * 9.5, math.cos(a) * 9.5
        L.put("statue_knight", x, z, rot=map_layout.facing(x, z, 0, 0), force=True)


def town_square(L, rnd):
    spot = search_put(L, rnd, "fountain", -34, -38, 12, 3.4, slope=0.8)
    if spot:
        fx, fz = spot
        for k in range(4):
            a = k / 4 * math.tau + 0.8
            x, z = fx + math.sin(a) * 4.0, fz + math.cos(a) * 4.0
            open_put(L, "bench", x, z, map_layout.facing(x, z, fx, fz), probe=0.9, slope=1.4, near_road=True)
        for k in range(3):
            a = k / 3 * math.tau + 0.3
            open_put(L, "flower_bed", fx + math.sin(a) * 6.8, fz + math.cos(a) * 6.8, 0.0, probe=1.3, slope=1.4, near_road=True)
    sx, sz = -52, -44
    for a in (0.5, 2.6, 4.4):
        x, z = sx + math.sin(a) * 13, sz + math.cos(a) * 13
        open_put(L, "notice_board", x, z, map_layout.facing(x, z, sx, sz), probe=1.2, slope=1.2, near_road=True)
    for k in range(5):
        a = k / 5 * math.tau + 1.1
        x, z = sx + math.sin(a) * 11.5, sz + math.cos(a) * 11.5
        open_put(L, "bench", x, z, map_layout.facing(x, z, sx, sz), probe=0.9, slope=1.4, near_road=True)


def windmills(L, rnd):
    search_put(L, rnd, "windmill", -86, -30, 14, 3.4, slope=0.9)
    search_put(L, rnd, "windmill", -20, -92, 12, 3.4, slope=0.9)


def house_gardens(L, rnd):
    houses = [it for it in L.items if it[0].startswith("house") or it[0] == "cabin"]
    for name, x, z, rot, s in houses:
        if rnd.random() > 0.55:
            continue
        side = rnd.choice((-1, 1))
        gx = x + math.cos(rot) * side * 3.9 * s + math.sin(rot) * 1.0
        gz = z - math.sin(rot) * side * 3.9 * s + math.cos(rot) * 1.0
        open_put(L, "flower_bed", gx, gz, 0.0, probe=1.1, slope=1.0, near_road=True)


def forest_magic(L, rnd):
    box = ((18, 150), (-150, -18))
    stream = lambda x, z: float(polyline_distance(x, z, STREAM)) > 6
    scatter_region(L, rnd, "fairy_ring", "forest", 8, box, 2.4, slope=0.8, accept=stream)
    for t in (0.28, 0.75):
        (ax, az), (bx, bz) = ROADS[2][1], ROADS[2][2]
        x, z = ax + (bx - ax) * t, az + (bz - az) * t
        open_put(L, "elven_arch", x, z, map_layout.along(-(bz - az), bx - ax), probe=1.5, slope=1.8, near_road=True)


def swamp_magic(L, rnd):
    search_put(L, rnd, "witch_hut", -90, 82, 10, 3.3, slope=0.9)
    box = ((-150, -18), (18, 150))
    placed = 0
    for _ in range(900):
        if placed >= 70:
            break
        x, z = rnd.uniform(*box[0]), rnd.uniform(*box[1])
        over_water = L.ground(x, z) < WATER["swamp"] - 0.3
        if region_at(x, z) != "swamp" or abs(x) > 146 or abs(z) > 146 or not over_water:
            continue
        placed += L.free(x, z, 1.6) and L.put("wisp", x, z, rot=rnd.random() * math.tau, s=rnd.uniform(0.8, 1.3), force=True)


def highland_magic(L, rnd):
    box = ((18, 150), (18, 150))
    scatter_region(L, rnd, "rune_stone", "highlands", 18, box, 1.4, slope=1.2)
    for x, z in ((52, 22), (50, 124)):
        search_put(L, rnd, "mine_entrance", x, z, 12, 4.2, slope=0.9, rot=map_layout.facing(x, z, 110, 110))


def place(L):
    rnd = random.Random(2024)
    plaza_decor(L, rnd)
    town_square(L, rnd)
    bunting_across_roads(L, rnd)
    lamp_lines(L, rnd)
    windmills(L, rnd)
    house_gardens(L, rnd)
    forest_magic(L, rnd)
    swamp_magic(L, rnd)
    highland_magic(L, rnd)
    return L.items
