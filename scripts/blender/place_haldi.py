"""Place 2: a haveli courtyard in bright morning light, for the Haldi."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import bpy
from mathutils import Matrix, Vector

from common import *

rng = random.Random(20)

# Materials: warm ochre walls, ivory stone, yellow cloth, with pink and green for contrast
ochre = textured("ochre", "yellow_plaster", 0.45, tint=(1.0, 0.56, 0.2), bump=0.6)
ivory = textured("ivory", "white_sandstone_blocks_02", 0.5, tint=(1.0, 0.93, 0.82), bump=0.3)
floor = textured("floor", "marble_01", 0.35, tint=(0.82, 0.62, 0.5), roughness=0.22, bump=0.15)
wood = textured("wood", "rosewood_veneer1", 1.4, roughness=0.35, bump=0.3)
velvet_yellow = principled("velvet_yellow", (0.95, 0.46, 0.0), 0.75, Sheen_Weight=0.5)
velvet_pink = principled("velvet_pink", (0.6, 0.012, 0.13), 0.75, Sheen_Weight=0.5)
teal = principled("teal", (0.008, 0.11, 0.12), 0.45)
gold = principled("gold", (0.83, 0.55, 0.19), 0.25, 1.0)
brass = principled("brass", (0.62, 0.40, 0.14), 0.3, 1.0)
orange = principled("orange", (0.95, 0.2, 0.004), 0.55)
yellow = principled("yellow", (1.0, 0.72, 0.0), 0.55)
white = principled("white_petal", (0.85, 0.82, 0.7), 0.5)
pink = principled("pink_petal", (0.75, 0.04, 0.17), 0.5)
leaf = principled("leaf", (0.05, 0.22, 0.012), 0.38)
paste = principled("haldi", (0.95, 0.5, 0.0), 0.6)
water = principled("water", (0.75, 0.88, 0.85), 0.02, Transmission_Weight=1.0, IOR=1.33)


cloth_yellow = fabric("cloth_yellow", (0.95, 0.52, 0.01))
cloth_white = fabric("cloth_white", (0.85, 0.78, 0.62))
cloth_pink = fabric("cloth_pink", (0.8, 0.05, 0.2))

blooms = [marigold("orange_bloom", orange), marigold("yellow_bloom", yellow)]
jasmine = [marigold("white_bloom", white, 0.036, 60), marigold("pink_bloom", pink, 0.045, 80)]
fallen = [petal_mesh(n, 0.055, 0.042, 0.012, m) for n, m in (("p_o", orange), ("p_y", yellow), ("p_p", pink), ("p_w", white))]


def petal(mesh, location, scale=1.0):
    obj = link(bpy.data.objects.new("petal", mesh))
    obj.location = location
    obj.rotation_euler = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, math.tau))
    obj.scale = (scale,) * 3


# Courtyard floor: checked tiles, a low dais
for i in range(-8, 9):
    for j in range(-18, 8):
        box("tile", (0.69, 0.69, 0.02), (i * 0.7, j * 0.7, 0.005), floor if (i + j) % 2 else ivory, 0.004)
box("dais", (4.5, 2.8, 0.22), (0, 1.9, 0.11), ivory, 0.02)
box("dais_top", (4.3, 2.6, 0.02), (0, 1.9, 0.225), floor, 0.005)
tube("dais_inlay", [(-2.25, 0.49, 0.2), (2.25, 0.49, 0.2)], 0.014, gold)

# Haveli wall: three arched doorways, a balcony row above, open sky over the parapet
WALL_Y, ROOF = 4.4, 5.9
openings = [(-2.25, 0.72, 2.25), (0.0, 1.15, 2.85), (2.25, 0.72, 2.25)]
edges = [-6.0] + [v for cx, half, _ in openings for v in (cx - half, cx + half)] + [6.0]
for left, right in zip(edges[::2], edges[1::2]):
    box("pier", (right - left, 0.35, ROOF), ((left + right) / 2, WALL_Y + 0.175, ROOF / 2), ochre)
for cx, half, spring in openings:
    arch_wall(cx, WALL_Y, half, spring, half * 0.85, ROOF, 0.35, ochre, ivory)
    box("door_back", (half * 2 + 0.2, 0.1, spring + half), (cx, WALL_Y + 0.7, (spring + half) / 2), teal)
    for x in [cx - half + k * 0.24 + 0.12 for k in range(int(half * 2 / 0.24))]:
        for z in [0.4 + k * 0.42 for k in range(int((spring - 0.2) / 0.42))]:
            displaced_sphere("stud", 0.022, 0.0, brass).location = (x, WALL_Y + 0.63, z)
    for side in (-1, 1):
        px = cx + side * (half + 0.09)
        lathe("column", [(0.13, 0), (0.13, 0.22), (0.09, 0.3), (0.075, 0.5), (0.065, spring - 0.2), (0.11, spring - 0.1), (0.12, spring)],
              ivory, 48, (0.5, spring - 0.25, 12, 0.12), (px, WALL_Y - 0.08, 0))
for z, height, deep in ((4.28, 0.12, 0.3), (4.42, 0.07, 0.5), (ROOF, 0.14, 0.36), (ROOF + 0.14, 0.08, 0.5)):
    box("cornice", (12, deep, height), (0, WALL_Y - deep / 2 + 0.1, z), ivory, 0.015)
for i in range(-22, 23):
    box("corbel", (0.08, 0.2, 0.14), (i * 0.2, WALL_Y - 0.08, 4.17), ivory, 0.012)
for x in (-2.25, -1.5, -0.75, 0.0, 0.75, 1.5, 2.25):
    box("window", (0.46, 0.04, 0.62), (x, WALL_Y - 0.005, 4.82), teal, 0)
    arch_wall(x, WALL_Y - 0.06, 0.23, 5.03, 0.24, 5.42, 0.07, ivory, cusps=3)
    for side in (-1, 1):
        box("jamb", (0.05, 0.07, 0.56), (x + side * 0.25, WALL_Y - 0.03, 4.76), ivory, 0.008)
    for k in range(4):
        box("rail", (0.022, 0.03, 0.26), (x - 0.15 + k * 0.1, WALL_Y - 0.13, 4.6), ivory, 0.004)
    box("handrail", (0.52, 0.07, 0.04), (x, WALL_Y - 0.13, 4.75), ivory, 0.008)
for i in range(-20, 21):
    lathe("merlon", [(0.09, 0), (0.1, 0.12), (0.05, 0.2), (0.0, 0.27)], ivory, 16, location=(i * 0.26, WALL_Y - 0.05, ROOF + 0.18))

# A wall along the right of the courtyard; the left opens onto the way to the next place
box("side_wall", (0.4, 14.4, 4.6), (5.65, -2.8, 2.3), ochre, 0)
box("side_cornice", (0.6, 14.4, 0.16), (5.55, -2.8, 4.65), ivory, 0.015)
for y in (-9.0, -7.0, -5.0, -3.0, -1.0, 1.0, 3.0):
    transformed(Matrix.Translation((5.4, y, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"),
                lambda: (box("alcove", (1.0, 0.04, 2.1), (0, 0.02, 1.35), teal, 0),
                         arch_wall(0, -0.05, 0.5, 1.9, 0.55, 2.7, 0.08, ivory, cusps=3)))
for y in range(-10, 4, 4):
    garland(blooms, (5.4, y, 4.45), (5.4, y + 4, 4.45), 0.55, spacing=0.085, seed=600 + y)

# Canopy: four poles, gathered cloth and marigold ropes
TOP = 3.75
for x in (-1.85, 1.85):
    for y in (0.75, 2.7):
        lathe("pole", [(0.09, 0), (0.09, 0.12), (0.045, 0.18), (0.045, TOP), (0.075, TOP + 0.05), (0.05, TOP + 0.14), (0.0, TOP + 0.24)], gold, 32, location=(x, y, 0.22))
        for turn in range(1):
            tube("wrap", [(x + 0.056 * math.cos(t * 0.5), y + 0.056 * math.sin(t * 0.5), 0.45 + t * 0.0135) for t in range(240)], 0.016, leaf)
for x0, x1, material in ((-1.85, 0.0, cloth_yellow), (0.0, 1.85, cloth_yellow)):
    swag(x0, x1, 0.75, TOP + 0.3, 0.2, 0.5, material)
    swag(x0, x1, 0.72, TOP + 0.34, 0.1, 0.24, cloth_pink)
    swag(x0, x1, 2.7, TOP + 0.3, 0.2, 0.45, cloth_white)
for i, (a, b) in enumerate(((-1.85, 0.0), (0.0, 1.85))):
    garland(blooms, (a, 0.66, TOP + 0.34), (b, 0.66, TOP + 0.34), 0.62, seed=i, block=5)
for x, side in ((-1.85, -1), (1.85, 1)):
    curtain(x, 0.82, TOP + 0.2, 0.38, 0.62, side, cloth_yellow, gold)
    garland(blooms, (x, 0.66, TOP + 0.3), (x, 0.66, 2.0), 0, seed=int(x * 10) + 50, block=4)

# A curtain of flower strings behind the seats
for i in range(21):
    x = -1.3 + i * 0.13
    length = 1.9 + 0.3 * abs(math.sin(i * math.pi / 4))
    strand = blooms if i % 4 < 2 else [jasmine[0], blooms[1]]
    garland(strand, (x, 2.75, TOP), (x, 2.75, TOP - length), 0, spacing=0.075, seed=i + 100, block=4)
tube("strand_rail", [(-1.85, 2.75, TOP), (1.85, 2.75, TOP)], 0.035, gold)

# Two carved seats with arched backs, for the couple
for side in (-1, 1):
    x = side * 0.52
    back = [(x - 0.44, 0.6), *[(x + u, z) for u, z in cusped_arch(0.42, 1.12, 0.46, 4)], (x + 0.44, 0.6)]
    prism("seat_back", back, 0.09, wood, 2.05, 0.02)
    panel = [(x - 0.32, 0.72), *[(x + u, z) for u, z in cusped_arch(0.31, 1.1, 0.34, 4)], (x + 0.32, 0.72)]
    prism("seat_panel", panel, 0.05, velvet_yellow, 2.01, 0.025)
    tube("seat_edge", [(px, 2.04, pz) for px, pz in back], 0.018, gold)
    tube("panel_edge", [(px, 2.0, pz) for px, pz in panel], 0.011, gold)
    displaced_sphere("finial", 0.05, 0.0, gold).location = (x, 2.09, 1.63)
    box("seat", (0.9, 0.6, 0.11), (x, 1.78, 0.56), wood, 0.03)
    tube("seat_lip", [(x - 0.45, 1.475, 0.56), (x + 0.45, 1.475, 0.56)], 0.02, gold)
    box("cushion", (0.8, 0.52, 0.13), (x, 1.76, 0.675), velvet_yellow, 0.065)
    for dx in (-0.39, 0.39):
        for dy in (1.55, 2.02):
            lathe("leg", [(0.035, 0), (0.07, 0.05), (0.03, 0.12), (0.062, 0.2), (0.042, 0.28)], gold, 32, location=(x + dx, dy, 0.23))
        lathe("arm_post", [(0.03, 0), (0.045, 0.06), (0.025, 0.14), (0.04, 0.24)], gold, 24, location=(x + dx, 1.56, 0.61))
        tube("arm", [(x + dx, 2.07, 0.91), (x + dx, 1.56, 0.87)], 0.035, wood)
        displaced_sphere("knob", 0.05, 0.0, gold).location = (x + dx, 1.55, 0.875)
    tube("bolster", [(x - 0.24, 1.95, 0.83), (x + 0.24, 1.95, 0.83)], 0.085, velvet_pink)
    for dx in (-0.255, 0.255):
        displaced_sphere("tassel", 0.04, 0.0, gold).location = (x + dx, 1.95, 0.83)

pot = load_model("brass_pot_01", 0.36)
tall_pot = load_model("brass_pot_02", 0.3)
vase = load_model("brass_vase_01", 0.62)
pan = load_model("brass_pan_01", 0.11)
goblet = load_model("brass_goblets", 0.2)




# Low table in front with the haldi bowls
box("table", (1.3, 0.55, 0.06), (0, 0.95, 0.5), wood, 0.02)
box("runner", (0.62, 0.58, 0.012), (0, 0.95, 0.536), velvet_pink, 0.004)
for x in (-0.56, 0.56):
    for y in (0.75, 1.15):
        lathe("table_leg", [(0.035, 0), (0.055, 0.06), (0.03, 0.14), (0.05, 0.25)], wood, 24, location=(x, y, 0.23))
for x, size in ((-0.36, 1.0), (0.0, 1.35), (0.36, 1.0)):
    copy(pan, (x, 0.95, 0.54), scale=size)
    displaced_sphere("paste", 0.095 * size, 0.18, paste, 0.42).location = (x, 0.95, 0.54 + 0.105 * size)
for x in (-0.57, 0.57):
    copy(goblet, (x, 1.0, 0.53))

for side in (-1, 1):
    copy(vase, (side * 1.5, 0.75, 0.23))
    heap(rng, side * 1.5, 0.75, 0.86, 0.17, 0.15, blooms, 80)
    copy(tall_pot, (side * 1.62, 1.35, 0.23))
    copy(pot, (side * 1.18, 0.72, 0.23))
    heap(rng, side * 1.18, 0.72, 0.6, 0.13, 0.1, [blooms[1]], 40, 0.85)

    # Banana plants at the sides
    bx, by = side * 2.0, 1.55
    lathe("planter", [(0.2, 0), (0.3, 0.12), (0.31, 0.38), (0.26, 0.46), (0.29, 0.5)], brass, 64, location=(bx, by, 0))
    tube("trunk", [(bx, by, 0.4), (bx + side * 0.03, by, 1.6), (bx, by, 2.3)], 0.07, leaf)
    for k in range(11):
        blade = petal_mesh(f"banana_{side}_{k}", rng.uniform(0.95, 1.4), rng.uniform(0.34, 0.46), -rng.uniform(0.35, 0.7), leaf)
        obj = link(bpy.data.objects.new("banana_leaf", blade))
        obj.location = (bx, by, 1.25 + k * 0.11)
        obj.rotation_euler = (math.radians(rng.uniform(32, 68)), 0, k * 2.4 + side)

# A brass urli of floating flowers at the front
UY = -1.15
lathe("urli", [(0.0, 0.02), (0.3, 0.02), (0.5, 0.1), (0.62, 0.22), (0.66, 0.23), (0.64, 0.25), (0.57, 0.22), (0.46, 0.12), (0.0, 0.1)], brass, 96, location=(0, UY, 0.04))
lathe("water", [(0.0, 0.215), (0.56, 0.215)], water, 96, location=(0, UY, 0.04))
for i in range(3):
    a = i * math.tau / 3 + 0.4
    lathe("urli_foot", [(0.06, 0), (0.045, 0.05)], brass, 24, location=(0.3 * math.cos(a), UY + 0.3 * math.sin(a), 0.015))
for _ in range(26):
    a, r = rng.uniform(0, math.tau), math.sqrt(rng.random()) * 0.47
    copy(rng.choice([*blooms, jasmine[1], jasmine[0]]), (r * math.cos(a), UY + r * math.sin(a), 0.27), scale=rng.uniform(0.9, 1.4))
for _ in range(60):
    a, r = rng.uniform(0, math.tau), math.sqrt(rng.random()) * 0.52
    petal(rng.choice(fallen), (r * math.cos(a), UY + r * math.sin(a), 0.258))

# Rangoli of petals around the urli
for radius, mesh, count in ((0.76, 1, 130), (0.82, 1, 140), (0.9, 2, 150), (0.99, 3, 130), (1.07, 0, 190), (1.13, 0, 200)):
    for i in range(count):
        a = i / count * math.tau
        r = radius + (0.07 * abs(math.sin(a * 6)) if radius > 1.0 else 0)
        petal(fallen[mesh], (r * math.cos(a) + rng.gauss(0, 0.008), UY + r * math.sin(a) + rng.gauss(0, 0.008), 0.02 + rng.uniform(0, 0.012)))
for _ in range(500):
    x, y = rng.gauss(0, 1.6), rng.uniform(-4.5, 2.9)
    petal(rng.choice(fallen), (x, y, 0.237 if (abs(x) < 2.1 and y > 0.55) else 0.018))

# Across the open sky: flower strings with hanging parasols
parasol_cloth = [fabric(f"parasol{i}", c, 0.55) for i, c in enumerate(((1.0, 0.55, 0.0), (0.82, 0.02, 0.18), (1.0, 0.2, 0.0)))]


def parasol(x, y, z, radius, material):
    ribs = 12
    verts, faces = [(x, y, z + radius * 0.55)], []
    for i in range(ribs * 4):
        a = i / (ribs * 4) * math.tau
        scallop = 0.07 * radius * abs(math.sin(a * ribs / 2))
        verts += [(x + radius * 0.6 * math.cos(a), y + radius * 0.6 * math.sin(a), z + radius * 0.34),
                  (x + radius * math.cos(a), y + radius * math.sin(a), z - scallop)]
    for i in range(ribs * 4):
        a, b = 1 + i * 2, 1 + (i + 1) % (ribs * 4) * 2
        faces += [(0, a, b), (a, a + 1, b + 1, b)]
    mesh_object("parasol", verts, faces, material)
    for i in range(ribs):
        a = i / ribs * math.tau
        tip = (x + radius * math.cos(a), y + radius * math.sin(a), z)
        tube("rib", [(x, y, z + radius * 0.56), (x + radius * 0.6 * math.cos(a), y + radius * 0.6 * math.sin(a), z + radius * 0.35), tip], 0.007, gold)
        copy(blooms[i % 2], (tip[0], tip[1], z - 0.09), scale=0.8)
    displaced_sphere("cap", 0.035, 0.0, gold).location = (x, y, z + radius * 0.6)


for line, (y, z, sag) in enumerate(((2.9, 6.75, 0.45), (1.7, 5.75, 0.35))):
    garland(blooms, (-4.0, y, z + 0.2), (0, y, z), sag, spacing=0.085, seed=400 + line)
    garland(blooms, (0, y, z), (4.0, y, z + 0.2), sag, spacing=0.085, seed=410 + line)
for i, (x, y, z, hang) in enumerate(((-1.6, 2.9, 5.85, 6.45), (0.0, 2.9, 6.1, 6.75), (1.6, 2.9, 5.85, 6.45),
                                      (-0.85, 1.7, 4.85, 5.45), (0.85, 1.7, 4.85, 5.45))):
    tube("string", [(x, y, z), (x, y, hang)], 0.006, gold)
    parasol(x, y, z - 0.15, 0.4, parasol_cloth[i % 3])

light("AREA", (3.6, -4.0, 2.6), 45, (1.0, 0.86, 0.66), 3.0, (math.radians(78), 0, math.radians(42)))

# The way in: a yellow runner between flower posts
box("runner", (1.3, 10.5, 0.012), (0, -7.6, 0.024), velvet_yellow, 0.003)
for x in (-0.62, 0.62):
    tube("runner_edge", [(x, -12.85, 0.036), (x, -2.35, 0.036)], 0.014, gold)
for side in (-1, 1):
    posts = [-3.0, -5.2, -7.4, -9.6]
    for n, y in enumerate(posts):
        lathe("post", [(0.12, 0), (0.12, 0.08), (0.04, 0.14), (0.035, 1.15), (0.09, 1.2), (0.0, 1.28)], gold, 32, location=(side * 1.45, y, 0.02))
        heap(rng, side * 1.45, y, 1.28, 0.16, 0.12, blooms, 55)
        copy(pot, (side * 1.75, y + 0.7, 0.02))
        heap(rng, side * 1.75, y + 0.7, 0.36, 0.13, 0.1, [blooms[1], jasmine[1]], 30, 0.85)
    for a, b in zip(posts, posts[1:]):
        garland(blooms, (side * 1.45, a, 1.2), (side * 1.45, b, 1.2), 0.45, spacing=0.08, seed=int(a * 10) + 500 + side)
for _ in range(700):
    x, y = rng.gauss(0, 1.0), rng.uniform(-12, -2.4)
    petal(rng.choice(fallen), (x, y, 0.034 if abs(x) < 0.65 else 0.018))
