"""Window shutters, flower boxes and door lamps shared by every house prop."""
LAMP = 0xf2b84b
IRON, PLANK_DARK = 0x3a3440, 0x7a5232
SHUTTER, LEAF = 0x3f7a5a, 0x4ea440
BLOOMS = (0xe8506b, 0xf2c94a, 0xfff1d6, 0xc99af0, 0xff8a5a)


def window_trim(b, x, y, z):
    """Shutters and a flower box around a window whose center is (x, y, z) on a south-facing (-Y) wall."""
    for s in (-1, 1):
        b.box((0.2, 0.07, 0.64), (x + s * 0.42, y - 0.03, z), SHUTTER, None)
    b.box((0.78, 0.22, 0.16), (x, y - 0.12, z - 0.42), PLANK_DARK, None)
    for i in range(4):
        b.ball(0.1, (x - 0.27 + i * 0.18, y - 0.12, z - 0.28), BLOOMS[i % len(BLOOMS)], None, segs=5, rings=3)


def door_lamp(b, x, y, z):
    b.box((0.08, 0.14, 0.08), (x, y + 0.02, z + 0.22), IRON, None)
    b.box((0.16, 0.16, 0.22), (x, y - 0.1, z), LAMP, None)
