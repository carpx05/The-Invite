"""Place 3: a garden pavilion in the golden afternoon, for the Mehendi."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import bpy
from mathutils import Matrix, Vector

from common import *

rng = random.Random(22)

marble = textured("marble", "marble_01", 0.35, roughness=0.15, bump=0.15)
stone = textured("stone", "white_sandstone_blocks_02", 0.5, tint=(1.0, 0.95, 0.85), bump=0.3)
wood = textured("wood", "rosewood_veneer1", 1.4, roughness=0.35, bump=0.3)
gold = principled("gold", (0.83, 0.55, 0.19), 0.25, 1.0)
brass = principled("brass", (0.62, 0.40, 0.14), 0.3, 1.0)
emerald = principled("emerald", (0.005, 0.16, 0.07), 0.75, Sheen_Weight=0.4)
rose = principled("rose", (0.55, 0.02, 0.14), 0.75, Sheen_Weight=0.5)
saffron = principled("saffron", (0.85, 0.3, 0.0), 0.75, Sheen_Weight=0.4)
lawn = principled("lawn", (0.03, 0.11, 0.008), 0.85)
leaf = principled("leaf", (0.028, 0.16, 0.008), 0.5)
leaf_light = principled("leaf_light", (0.09, 0.27, 0.015), 0.5)
trunk = principled("trunk", (0.09, 0.045, 0.018), 0.9)
water = principled("water", (0.55, 0.8, 0.75), 0.02, Transmission_Weight=0.85, IOR=1.33)
tile = principled("pool_tile", (0.005, 0.12, 0.13), 0.2)
glass_glow = principled("lantern_glow", (0, 0, 0), 1.0, emission=(1.0, 0.45, 0.1), strength=5)
cloth_green = fabric("cloth_green", (0.01, 0.3, 0.14))
cloth_rose = fabric("cloth_rose", (0.75, 0.05, 0.22))
cloth_white = fabric("cloth_white", (0.85, 0.78, 0.62))

pink = principled("pink_petal", (0.8, 0.05, 0.2), 0.5)
white = principled("white_petal", (0.85, 0.82, 0.7), 0.5)
orange = principled("orange", (0.95, 0.2, 0.004), 0.55)
blooms = [marigold("pink_bloom", pink), marigold("white_bloom", white, 0.038, 60)]
orange_bloom = marigold("orange_bloom", orange)
fallen = [petal_mesh(n, 0.055, 0.042, 0.012, m) for n, m in (("p_p", pink), ("p_w", white), ("p_o", orange))]
leaves = [petal_mesh("leaf_a", 0.16, 0.085, 0.03, leaf), petal_mesh("leaf_b", 0.14, 0.08, 0.03, leaf_light)]


def foliage(x, y, z, rx, ry, rz, count, scale=1.0):
    """A cloud of leaves filling an ellipsoid."""
    for _ in range(count):
        while True:
            p = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            if 0.35 < p.length <= 1:
                break
        scatter(rng, rng.choice(leaves), (x + p.x * rx, y + p.y * ry, z + p.z * rz), scale, 1.3)


# Ground: lawn, a stone walk, and a pavilion plinth
box("lawn", (13, 21, 0.1), (0, -2, -0.054), lawn, 0)
for j in range(-24, 0):
    for i in (-1, 0, 1):
        box("paver", (0.59, 0.59, 0.03), (i * 0.6, j * 0.6 + 2.0, 0.0), stone if (i + j) % 2 else marble, 0.008)
for x in (-0.92, 0.92):
    tube("walk_edge", [(x, -12.6, 0.02), (x, 1.5, 0.02)], 0.02, gold)
for _ in range(2600):
    x, y = rng.uniform(-4.5, 4.5), rng.uniform(-13, 3)
    if abs(x) > 1.0:
        scatter(rng, leaves[0], (x, y, -0.02), 0.45, 1.0)
box("step", (5.0, 3.2, 0.16), (0, 2.9, 0.08), marble, 0.02)
box("plinth", (4.5, 2.8, 0.16), (0, 3.1, 0.24), marble, 0.02)

# Pavilion: four slim columns, scalloped arches, a shallow dome
BASE, SPRING, TOP = 0.32, 3.0, 4.35
for x in (-1.95, 1.95):
    for y in (1.9, 4.2):
        lathe("column", [(0.19, 0), (0.2, 0.18), (0.12, 0.28), (0.16, 0.45), (0.095, 0.62), (0.085, SPRING - 0.55), (0.13, SPRING - 0.45), (0.1, SPRING - 0.38), (0.17, SPRING - BASE)],
              stone, 64, (0.62, SPRING - 0.6, 14, 0.14), (x, y, BASE))
        box("block", (0.36, 0.36, TOP - SPRING), (x, y, (TOP + SPRING) / 2), stone)
for y in (1.82, 4.14):
    arch_wall(0, y, 1.78, SPRING, 0.95, TOP, 0.16, stone, gold)
box("cornice", (4.9, 3.1, 0.14), (0, 3.05, TOP + 0.07), marble, 0.02)
box("parapet", (4.4, 2.6, 0.22), (0, 3.05, TOP + 0.25), stone, 0.02)
lathe("dome", [(1.55, 0), (1.62, 0.3), (1.45, 0.75), (1.0, 1.1), (0.45, 1.35), (0.16, 1.45), (0.06, 1.75), (0.14, 1.85), (0.0, 2.05)], marble, 96, location=(0, 3.05, TOP + 0.36))
for x in (-1.95, 1.95):
    lathe("kalash", [(0.2, 0), (0.24, 0.16), (0.14, 0.34), (0.03, 0.4), (0.07, 0.5), (0.0, 0.62)], gold, 48, location=(x, 1.9, TOP + 0.36))

# Drapes
for x0, x1 in ((-1.95, 0.0), (0.0, 1.95)):
    swag(x0, x1, 1.72, 3.75, 0.2, 0.55, cloth_green)
    swag(x0, x1, 1.69, 3.82, 0.1, 0.25, cloth_rose)
for x, side in ((-1.95, -1), (1.95, 1)):
    curtain(x, 1.72, 3.7, BASE + 0.05, 0.62, side, cloth_rose, gold, 1.35)
    curtain(x - side * 0.3, 4.25, 3.5, BASE + 0.05, 0.9, side, cloth_white, gold, 1.35)
for i, (a, b) in enumerate(((-1.95, 0.0), (0.0, 1.95))):
    garland(blooms, (a, 1.62, 3.82), (b, 1.62, 3.82), 0.55, seed=i + 1, block=5)

# The seat where mehendi is applied: a low diwan with bolsters
box("diwan", (2.5, 1.0, 0.28), (0, 3.2, BASE + 0.18), wood, 0.04)
box("mattress", (2.4, 0.92, 0.17), (0, 3.2, BASE + 0.4), emerald, 0.08)
box("backrest", (2.5, 0.14, 0.62), (0, 3.66, BASE + 0.72), rose, 0.09)
tube("diwan_piping", [(-1.2, 2.73, BASE + 0.34), (1.2, 2.73, BASE + 0.34)], 0.016, gold)
for x, mat in ((-0.78, saffron), (-0.26, rose), (0.26, saffron), (0.78, rose)):
    box("pillow", (0.46, 0.2, 0.42), (x, 3.52, BASE + 0.7), mat, 0.095, (math.radians(-12), rng.uniform(-0.12, 0.12), 0))
for x in (-1.12, 1.12):
    tube("bolster", [(x, 2.86, BASE + 0.62), (x, 3.45, BASE + 0.62)], 0.14, saffron)
    displaced_sphere("tassel", 0.06, 0.0, gold).location = (x, 2.83, BASE + 0.62)
for x, mat in ((-0.85, rose), (0.85, emerald), (-1.55, saffron), (1.55, rose)):
    y = 2.3 if abs(x) < 1 else 2.55
    lathe("pouf", [(0.0, 0), (0.24, 0.0), (0.31, 0.09), (0.3, 0.17), (0.2, 0.23), (0.0, 0.24)], mat, 24, location=(x, y, BASE))
    tube("pouf_band", [(x + 0.31 * math.cos(a / 24 * math.tau), y + 0.31 * math.sin(a / 24 * math.tau), BASE + 0.12) for a in range(24)], 0.012, gold, True)

# Low table with bowls, cones of mehendi and flowers
lathe("table", [(0.3, 0), (0.12, 0.06), (0.09, 0.2), (0.45, 0.27), (0.46, 0.31), (0.0, 0.32)], brass, 64, location=(0, 2.25, BASE))
pan = load_model("brass_pan_01", 0.08)
vase = load_model("brass_vase_01", 0.55)
pot = load_model("brass_pot_02", 0.2)
henna = principled("henna", (0.035, 0.075, 0.008), 0.8)
for x in (-0.2, 0.2):
    copy(pan, (x, 2.2, BASE + 0.32))
    displaced_sphere("paste", 0.07, 0.15, henna, 0.45).location = (x, 2.2, BASE + 0.39)
for k in range(5):
    lathe("cone", [(0.035, 0), (0.0, 0.2)], emerald if k % 2 else gold, 20, location=(-0.09 + k * 0.045, 2.42, BASE + 0.32))
for side in (-1, 1):
    copy(vase, (side * 1.75, 1.75, BASE))
    heap(rng, side * 1.75, 1.75, BASE + 0.55, 0.17, 0.15, blooms, 70)
    copy(pot, (side * 1.35, 1.65, BASE))
    heap(rng, side * 1.35, 1.65, BASE + 0.32, 0.14, 0.12, [orange_bloom], 35, 0.8)

# A long lotus channel in front, lined with flowers
box("channel", (1.0, 3.6, 0.06), (0, -1.0, 0.03), tile, 0)
for x in (-0.56, 0.56):
    box("kerb", (0.14, 3.85, 0.16), (x, -1.0, 0.08), marble, 0.02)
for y in (-2.86, 0.86):
    box("kerb_end", (1.26, 0.14, 0.16), (0, y, 0.08), marble, 0.02)
box("water", (0.98, 3.6, 0.01), (0, -1.0, 0.115), water, 0)
for _ in range(20):
    copy(rng.choice(blooms), (rng.uniform(-0.36, 0.36), rng.uniform(-2.6, 0.6), 0.14), scale=rng.uniform(1.0, 1.5))
for side in (-1, 1):
    for k in range(12):
        y = -2.7 + k * 0.32
        heap(rng, side * 0.82, y, 0.03, 0.09, 0.07, [blooms[0] if k % 2 else orange_bloom], 14, 0.75)

# Lanterns hanging and standing
def lantern(x, y, z, size=1.0, hang=None):
    lathe("lamp_glass", [(0.06 * size, 0), (0.11 * size, 0.1 * size), (0.08 * size, 0.24 * size)], glass_glow, 8, location=(x, y, z))
    lathe("lamp_base", [(0.0, -0.04 * size), (0.09 * size, 0.0), (0.06 * size, 0.012)], brass, 8, location=(x, y, z))
    lathe("lamp_cap", [(0.1 * size, 0.23 * size), (0.03 * size, 0.33 * size), (0.0, 0.38 * size)], brass, 8, location=(x, y, z))
    for k in range(8):
        a = k / 8 * math.tau
        tube("lamp_bar", [(x + r * size * math.cos(a), y + r * size * math.sin(a), z + h * size) for r, h in ((0.062, 0.0), (0.112, 0.1), (0.082, 0.24))], 0.006 * size, gold)
    if hang:
        tube("chain", [(x, y, z + 0.36 * size), (x, y, hang)], 0.006, brass)


for x, z in ((-1.2, 3.0), (-0.6, 2.75), (0.0, 3.05), (0.6, 2.75), (1.2, 3.0)):
    lantern(x, 1.78, z, 0.95, 3.7)
for side in (-1, 1):
    for y in (-2.2, -4.4, -6.6):
        lantern(side * 1.15, y, 0.06, 1.6)

# Garden: hedges, flowering shrubs and trees
for side in (-1, 1):
    for y0, y1 in ((-12.5, -9.0), (-5.4, 2.5)) if side > 0 else ((-12.5, 2.5),):  # a gap for the doorway
        box("hedge_core", (0.4, y1 - y0, 0.55), (side * 4.6, (y0 + y1) / 2, 0.28), principled("hedge_core_shade", (0.004, 0.025, 0.002), 0.9), 0.1)
    for y in [-12 + k * 0.8 for k in range(18)]:
        if side < 0 or not -9.2 < y < -5.2:
            foliage(side * 4.5, y, 0.55, 0.5, 0.55, 0.45, 130)
    for y in (-9.0, -6.0, -3.0, 0.0):
        foliage(side * 3.0, y + 0.3, 0.35, 0.45, 0.45, 0.38, 170)
        heap(rng, side * 3.0, y + 0.3, 0.45, 0.36, 0.3, [blooms[0], orange_bloom], 26)
    for x, y, h in ((3.6, 2.6, 3.6), (4.3, -1.6, 3.0), (3.0, 6.4, 4.6), (4.6, -11.0, 3.2)):
        tube("trunk", [(side * x, y, 0), (side * (x + 0.08), y, h * 0.5), (side * (x - 0.1), y, h)], 0.11, trunk)
        foliage(side * x, y, h + 0.35, 1.25, 1.1, 0.95, 850, 1.35)
for x in [-7 + k * 1.1 for k in range(14)]:
    foliage(x, 7.6 + rng.uniform(-0.5, 0.5), 1.4 + rng.uniform(-0.3, 0.6), 0.95, 0.6, 1.6, 420, 1.7)
box("garden_wall", (22, 0.4, 2.6), (0, 8.5, 1.3), stone, 0)
# A tall clipped hedge closes the left; the right opens onto the way to the next place
for side in (-1,):
    box("boundary", (0.6, 20.5, 3.0), (side * 6.6, -0.75, 1.5), principled("hedge_shade", (0.004, 0.025, 0.002), 0.9), 0.2)
    for k in range(21):
        foliage(side * 6.3, -10.5 + k * 0.95, 1.9 + rng.uniform(-0.2, 0.5), 0.5, 0.75, 1.5, 230, 1.6)

# Flower strings overhead along the walk
for n, y in enumerate((-4.8, -1.8)):
    for side in (-1, 1):
        lathe("pole", [(0.07, 0), (0.035, 0.1), (0.03, 3.6), (0.07, 3.66), (0.0, 3.76)], gold, 24, location=(side * 2.35, y, 0))
    garland(blooms, (-2.35, y, 3.6), (0, y, 3.6), 0.3, spacing=0.085, seed=700 + n)
    garland(blooms, (0, y, 3.6), (2.35, y, 3.6), 0.3, spacing=0.085, seed=710 + n)
for _ in range(900):
    x, y = rng.gauss(0, 1.1), rng.uniform(-13, 1.4)
    if abs(x) > 0.66 or y < -2.95 or y > 0.95:
        scatter(rng, rng.choice(fallen), (x, y, 0.022 + rng.uniform(0, 0.01)))

light("AREA", (3.8, -4.0, 2.8), 55, (1.0, 0.78, 0.6), 3.0, (math.radians(78), 0, math.radians(42)))
light("AREA", (0, 2.4, 3.9), 30, (1.0, 0.7, 0.45), 1.6)
