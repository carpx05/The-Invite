"""Place 4: a royal hall at night, for the Silver Jubilee celebration."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import bpy
from mathutils import Matrix, Vector

from common import *

rng = random.Random(21)

marble = textured("marble", "marble_01", 0.35, tint=(0.55, 0.45, 0.48), roughness=0.05, bump=0.1)
stone = textured("stone", "white_sandstone_blocks_02", 0.5, tint=(0.95, 0.85, 0.75), bump=0.3)
wall = textured("wall", "yellow_plaster", 0.4, tint=(0.16, 0.03, 0.09), bump=0.4)
wood = textured("wood", "rosewood_veneer1", 1.4, roughness=0.3, bump=0.3)
gold = principled("gold", (0.83, 0.55, 0.19), 0.2, 1.0)
silver = principled("silver", (0.82, 0.84, 0.88), 0.16, 1.0)
velvet = principled("velvet", (0.3, 0.003, 0.028), 0.8, Sheen_Weight=0.35)
ivory_cloth = principled("ivory_cloth", (0.82, 0.74, 0.6), 0.7, Sheen_Weight=0.4)
icing = principled("icing", (0.86, 0.82, 0.76), 0.45)
night = principled("night", (0.008, 0.01, 0.045), 0.9)
leaf = principled("leaf", (0.012, 0.07, 0.012), 0.45)
bulb = principled("bulb", (0, 0, 0), 1.0, emission=(1.0, 0.6, 0.25), strength=14)
flame_mat = principled("flame", (0, 0, 0), 1.0, emission=(1.0, 0.36, 0.05), strength=28)
cloth_red = fabric("cloth_red", (0.3, 0.004, 0.035), 0.3)
cloth_ivory = fabric("cloth_ivory", (0.85, 0.76, 0.58))

red = principled("red_petal", (0.5, 0.005, 0.03), 0.5)
white = principled("white_petal", (0.85, 0.82, 0.74), 0.5)
blush = principled("blush", (0.8, 0.22, 0.24), 0.5)
blooms = [marigold("white_bloom", white, 0.048, 90), marigold("red_bloom", red, 0.055, 100), marigold("blush_bloom", blush, 0.052, 90)]
fallen = [petal_mesh(n, 0.055, 0.042, 0.012, m) for n, m in (("p_r", red), ("p_w", white), ("p_b", blush))]
leaf_mesh = petal_mesh("leaf", 0.16, 0.08, 0.03, leaf)
bead = displaced_sphere("bead", 0.014, 0.0, bulb)
bpy.context.scene.collection.objects.unlink(bead)
flame = lathe("flame", [(0.0, 0.0), (0.011, 0.01), (0.013, 0.025), (0.007, 0.045), (0.0, 0.07)], flame_mat, 16)
bpy.context.scene.collection.objects.unlink(flame)


def candle(x, y, z, height, lit=True):
    lathe("candle", [(0.028, 0), (0.028, height), (0.0, height)], icing, 20, location=(x, y, z))
    copy(flame, (x, y, z + height + 0.005))
    if lit:
        light("POINT", (x, y - 0.03, z + height + 0.1), 1.6, (1.0, 0.5, 0.18), 0.02)


# Floor, stage and steps
box("floor", (12, 21, 0.1), (0, -2, -0.055), marble, 0)
for y in [-12 + k * 1.6 for k in range(12)]:
    tube("inlay", [(-6, y, -0.008), (6, y, -0.008)], 0.008, gold)
for x in (-4.8, -3.2, -1.6, 1.6, 3.2, 4.8):
    tube("inlay", [(x, -12.4, -0.008), (x, 2, -0.008)], 0.008, gold)
box("aisle", (1.6, 14, 0.02), (0, -5.9, 0.005), velvet, 0.004)
for x in (-0.78, 0.78):
    tube("aisle_edge", [(x, -12.9, 0.02), (x, 1.1, 0.02)], 0.018, gold)
for k, (w, y, z) in enumerate(((6.0, 3.4, 0.1), (5.6, 3.55, 0.28), (5.2, 3.7, 0.46))):
    box("stage", (w, 4.6 - k * 0.3, 0.2), (0, y, z - 0.01), marble, 0.02)
    tube("stage_edge", [(-w / 2, y - (4.6 - k * 0.3) / 2 - 0.01, z + 0.085), (w / 2, y - (4.6 - k * 0.3) / 2 - 0.01, z + 0.085)], 0.016, gold)
STAGE = 0.55

# Back wall: a night sky through three tall arches, strung with fairy lights
BACK = 5.6
for cx, half, spring in ((-2.9, 0.85, 3.6), (0.0, 1.7, 3.9), (2.9, 0.85, 3.6)):
    arch_wall(cx, BACK, half, spring, half * 0.85, 9.5, 0.3, wall, gold)
for left, right in ((-7, -3.75), (-2.05, -1.7), (1.7, 2.05), (3.75, 7)):
    box("pier", (right - left, 0.3, 9.5), ((left + right) / 2, BACK + 0.15, 4.75), wall, 0)
box("night", (16, 0.1, 11), (0, BACK + 1.4, 5), night, 0)
for _ in range(550):
    copy(bead, (rng.uniform(-4, 4), BACK + 1.3, rng.uniform(1.0, 7.0)), scale=rng.uniform(0.25, 0.8))
for x in [-4.4 + k * 0.2 for k in range(45)]:
    if 1.75 < abs(x) < 2.0 or abs(x) > 3.8:
        for k in range(24):
            copy(bead, (x + rng.uniform(-0.02, 0.02), BACK - 0.08, 0.8 + k * 0.19 + rng.uniform(-0.05, 0.05)), scale=0.55)

# The silver 25
font_path = pathlib.Path("C:/Windows/Fonts/georgiab.ttf")
text = bpy.data.curves.new("25", "FONT")
text.body, text.align_x, text.size = "25", "CENTER", 1.9
text.extrude, text.bevel_depth, text.bevel_resolution = 0.12, 0.028, 4
if font_path.exists():
    text.font = bpy.data.fonts.load(str(font_path))
text.materials.append(silver)
numeral = link(bpy.data.objects.new("25", text))
numeral.location, numeral.rotation_euler = (0, 4.9, 2.55), (math.pi / 2, 0, 0)
light("AREA", (0, 3.2, 4.4), 45, (0.82, 0.88, 1.0), 0.8, (math.radians(52), 0, 0))
light("AREA", (-2.0, 3.6, 2.6), 14, (1.0, 0.75, 0.5), 0.5, (math.radians(75), 0, math.radians(-60)))

# Warm washes up the wall, and soft light for the numeral to reflect
for x in (-3.9, -1.9, 1.9, 3.9):
    light("POINT", (x, BACK - 0.45, 0.9), 55, (1.0, 0.45, 0.2), 0.2)
    light("POINT", (x, BACK - 0.6, 5.6), 30, (1.0, 0.5, 0.3), 0.3)
light("AREA", (0, 1.6, 3.2), 28, (1.0, 0.92, 0.85), 3.5, (math.radians(84), 0, 0))

# A flower arch framing the couple's seats
points = [(x, z) for x, z in cusped_arch(1.75, 2.5, 1.75, 1, 90)]
path = [(-1.75, STAGE)] + points + [(1.75, STAGE)]
for a, b in zip(path, path[1:]):
    length = math.dist(a, b)
    for _ in range(max(1, int(length * 120))):
        k = rng.random()
        x, z = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        where = (x + rng.gauss(0, 0.09), 3.85 + rng.gauss(0, 0.09), z + rng.gauss(0, 0.09))
        if rng.random() < 0.5:
            copy(rng.choice(blooms), where, [rng.uniform(-0.7, 0.7) for _ in range(3)], rng.uniform(0.9, 1.5))
        else:
            scatter(rng, leaf_mesh, where, 1.0, 1.3)

# Two thrones
for side in (-1, 1):
    x = side * 0.58
    back = [(x - 0.45, STAGE + 0.35), *[(x + u, z) for u, z in cusped_arch(0.43, 1.45, 0.55, 4)], (x + 0.45, STAGE + 0.35)]
    prism("throne_back", back, 0.1, wood, 3.5, 0.02)
    panel = [(x - 0.32, STAGE + 0.48), *[(x + u, z) for u, z in cusped_arch(0.31, 1.42, 0.42, 4)], (x + 0.32, STAGE + 0.48)]
    prism("throne_panel", panel, 0.05, velvet, 3.46, 0.025)
    tube("throne_edge", [(px, 3.49, pz) for px, pz in back], 0.026, gold)
    tube("panel_edge", [(px, 3.45, pz) for px, pz in panel], 0.013, gold)
    displaced_sphere("finial", 0.06, 0.0, gold).location = (x, 3.55, 2.06)
    box("seat", (0.92, 0.62, 0.13), (x, 3.22, STAGE + 0.34), wood, 0.03)
    box("cushion", (0.8, 0.54, 0.14), (x, 3.2, STAGE + 0.47), velvet, 0.065)
    for dx in (-0.4, 0.4):
        for dy in (2.97, 3.48):
            lathe("leg", [(0.04, 0), (0.075, 0.05), (0.032, 0.13), (0.066, 0.21), (0.045, 0.29)], gold, 32, location=(x + dx, dy, STAGE))
        tube("arm", [(x + dx, 3.5, STAGE + 0.75), (x + dx, 2.95, STAGE + 0.7)], 0.04, gold)
        lathe("arm_post", [(0.035, 0), (0.05, 0.08), (0.028, 0.2), (0.045, 0.3)], gold, 24, location=(x + dx, 2.97, STAGE + 0.4))
# Varmalas resting on a stand
lathe("stand", [(0.22, 0), (0.06, 0.08), (0.04, 0.55), (0.3, 0.62), (0.31, 0.65), (0.0, 0.66)], gold, 48, location=(1.55, 2.6, STAGE))
for n, r in enumerate((0.25, 0.17)):
    for k in range(int(r * 140)):
        a = k / (r * 140) * math.tau
        copy(blooms[(k // 3 + n) % 3], (1.55 + r * math.cos(a), 2.6 + r * math.sin(a), STAGE + 0.69 + n * 0.04), scale=0.8)

# A tiered cake
CX, CY = -1.6, 2.55
lathe("cake_table", [(0.34, 0), (0.08, 0.08), (0.055, 0.5), (0.46, 0.58), (0.47, 0.62), (0.0, 0.63)], gold, 64, location=(CX, CY, STAGE))
z = STAGE + 0.63
for radius, height in ((0.36, 0.2), (0.27, 0.18), (0.18, 0.17)):
    lathe("tier", [(radius, 0), (radius, height - 0.02), (radius - 0.025, height), (0.0, height)], icing, 96, location=(CX, CY, z))
    for dz in (0.012, height - 0.015):
        for k in range(int(radius * 190)):
            a = k / (radius * 190) * math.tau
            displaced_sphere("pearl", 0.012, 0.0, silver).location = (CX + radius * math.cos(a), CY + radius * math.sin(a), z + dz)
    for k in range(6):
        a = k / 6 * math.tau + radius * 9
        copy(blooms[k % 3], (CX + (radius - 0.02) * math.cos(a), CY + (radius - 0.02) * math.sin(a), z + height + 0.02), scale=0.7)
    z += height
heap(rng, CX, CY, z, 0.1, 0.09, blooms, 16, 0.8)

# Curtains at the edges and swags above
for x, side in ((-3.75, -1), (3.75, 1)):
    curtain(x, 2.6, 6.4, 0.02, 1.2, side, cloth_red, gold, 1.5)
for x0, x1 in ((-4.0, -1.35), (-1.35, 1.35), (1.35, 4.0)):
    swag(x0, x1, 2.2, 6.0, 0.35, 0.55, cloth_ivory)
    swag(x0, x1, 2.16, 6.12, 0.22, 0.3, cloth_red)
    garland(blooms, (x0, 2.05, 6.1), (x1, 2.05, 6.1), 0.85, seed=int(x0 * 10) + 800, block=4)

# Chandeliers
chandelier = load_model("lantern_chandelier_01", 0.9)
for x, y, z in ((-2.4, 1.0, 4.2), (2.4, 1.0, 4.2), (-2.4, -4.0, 4.0), (2.4, -4.0, 4.0)):
    copy(chandelier, (x, y, z))
    tube("chain", [(x, y, z + 0.85), (x, y, 8)], 0.008, gold)
    light("POINT", (x, y, z + 0.35), 45, (1.0, 0.62, 0.28), 0.15)

# The way in: candle stands and white flower urns along the aisle
for side in (-1, 1):
    for y in (0.3, -1.6, -3.5, -5.4, -7.3):
        lathe("urn_stand", [(0.14, 0), (0.05, 0.08), (0.035, 0.75), (0.13, 0.85), (0.15, 0.9), (0.0, 0.9)], gold, 32, location=(side * 1.25, y, 0))
        heap(rng, side * 1.25, y, 0.91, 0.19, 0.2, [blooms[0], blooms[2]], 60)
        for k, h in enumerate((0.34, 0.22, 0.28)):
            candle(side * (1.55 + 0.1 * (k % 2)), y + 0.55 + k * 0.14, 0, h, lit=k == 0)
    for y in (0.9, -0.2):
        candle(side * 2.6, y, STAGE if y > 0.8 else 0, 0.4)
    for y in (-8, -5, -2, 1):
        box("column", (0.45, 0.45, 8), (side * 4.9, y, 4), stone, 0.03)
        for z in (0.4, 1.0, 5.2, 5.6):
            box("band", (0.54, 0.54, 0.07), (side * 4.9, y, z), gold, 0.01)
    box("side_wall", (0.4, 16, 9), (side * 5.6, -3.0, 4.5), wall, 0)
# Lit, gold-edged niches along the side walls, seen while turning in
for side in (-1, 1):
    for y in (-7.4, -4.2, -1.0, 2.2):
        transformed(Matrix.Translation((side * 5.36, y, 0)) @ Matrix.Rotation(-side * math.pi / 2, 4, "Z"),
                    lambda: arch_wall(0, -0.05, 0.75, 2.5, 0.8, 4.0, 0.08, stone, gold))
        light("POINT", (side * 4.85, y, 1.2), 40, (1.0, 0.55, 0.22), 0.15)
        heap(rng, side * 5.0, y, 0.05, 0.3, 0.35, [blooms[0], blooms[2]], 70)
        for k in (-0.55, 0.55):
            candle(side * 4.85, y + k, 0, 0.5, lit=False)

for _ in range(1500):
    x, y = rng.gauss(0, 1.3), rng.uniform(-12, 1.0)
    scatter(rng, rng.choice(fallen), (x, y, (0.022 if abs(x) < 0.8 else -0.005) + rng.uniform(0, 0.01)))

light("AREA", (-3.6, -4.5, 4.0), 85, (1.0, 0.76, 0.55), 3.0, (math.radians(65), 0, math.radians(-38)))
light("AREA", (3.6, -3.5, 2.5), 35, (0.6, 0.65, 1.0), 2.0, (math.radians(78), 0, math.radians(48)))
light("AREA", (0, 1.0, 5.6), 80, (1.0, 0.68, 0.4), 2.5, (math.radians(38), 0, 0))
