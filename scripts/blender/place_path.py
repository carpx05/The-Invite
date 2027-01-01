"""Place 1: a temple mandap at dawn, for the Akhand Ramayan Path.

Built into the shared venue by world.py."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import bpy
from mathutils import Euler, Vector

from common import *

rng = random.Random(25)

scene = bpy.context.scene

# Materials
stone = textured("stone", "white_sandstone_blocks_02", 0.55, tint=(1.0, 0.86, 0.68), bump=0.5)
carved = textured("carved", "red_sandstone_wall", 0.16, tint=(1.0, 0.82, 0.66), bump=0.35)
wall = textured("wall", "red_sandstone_wall", 0.45, tint=(0.62, 0.42, 0.36))
marble = textured("marble", "marble_01", 0.35, roughness=0.07, bump=0.15)
wood = textured("wood", "rosewood_veneer1", 1.4, roughness=0.3, bump=0.3)
velvet = textured("velvet", "velour_velvet", 2.5, tint=(0.55, 0.03, 0.04), roughness=0.85)
gold = principled("gold", (0.83, 0.55, 0.19), 0.22, 1.0)
brass = principled("brass", (0.62, 0.40, 0.14), 0.3, 1.0)
orange = principled("orange", (0.95, 0.22, 0.004), 0.55)
yellow = principled("yellow", (1.0, 0.52, 0.01), 0.55)
red_petal = principled("rose", (0.55, 0.015, 0.03), 0.5)
leaf = principled("leaf", (0.035, 0.16, 0.012), 0.45)
husk = principled("husk", (0.17, 0.075, 0.025), 0.8)
cloth = principled("cloth", (0.62, 0.035, 0.01), 0.55, Sheen_Weight=0.4)
paper = principled("paper", (0.82, 0.68, 0.44), 0.8)
ink = principled("ink", (0.09, 0.025, 0.012), 0.8)
flame_mat = principled("flame", (0, 0, 0), 1.0, emission=(1.0, 0.36, 0.05), strength=28)

blooms = [marigold("orange_bloom", orange), marigold("yellow_bloom", yellow)]
lotus = petal_mesh("lotus", 0.2, 0.11, 0.06, carved)


def petal_ring(x, y, z, radius, count, flip, scale=1.0):
    for i in range(count):
        a = i / count * math.tau
        obj = link(bpy.data.objects.new("lotus_petal", lotus))
        obj.location = (x + math.cos(a) * radius, y + math.sin(a) * radius, z)
        obj.rotation_euler = (math.radians(-62 if flip else 62), 0, a - math.pi / 2)
        obj.scale = (scale,) * 3


bead = displaced_sphere("bead", 0.022, 0.0, gold)
scene.collection.objects.unlink(bead)


def bead_ring(x, y, z, radius, count, scale=1.0):
    for i in range(count):
        a = i / count * math.tau
        copy(bead, (x + math.cos(a) * radius, y + math.sin(a) * radius, z), scale=scale)


BASE = 0.36  # platform height
SPRING = BASE + 3.3


def pillar(x, y):
    box("plinth", (0.56, 0.56, 0.3), (x, y, BASE + 0.15), carved, 0.02)
    box("plinth_lip", (0.62, 0.62, 0.05), (x, y, BASE + 0.32), carved)
    profile = [
        (0.25, 0.34), (0.27, 0.40), (0.21, 0.46), (0.19, 0.52), (0.26, 0.68), (0.27, 0.78), (0.19, 0.95),
        (0.165, 1.0), (0.19, 1.04), (0.165, 1.08), (0.158, 1.7), (0.150, 2.45), (0.17, 2.5), (0.148, 2.55),
        (0.145, 2.8), (0.19, 2.86), (0.15, 2.9), (0.18, 2.98), (0.27, 3.08), (0.22, 3.14), (0.30, 3.2), (0.30, 3.24),
    ]
    lathe("shaft", [(r, z + BASE) for r, z in profile], carved, 128, (BASE + 0.54, BASE + 2.44, 20, 0.09), (x, y, 0))
    petal_ring(x, y, BASE + 0.36, 0.22, 16, False)
    petal_ring(x, y, BASE + 0.93, 0.17, 14, True, 0.75)
    petal_ring(x, y, BASE + 3.02, 0.17, 16, False, 0.95)
    for z, r, n in ((1.04, 0.193, 44), (2.5, 0.175, 40), (2.86, 0.195, 44), (3.2, 0.305, 60)):
        bead_ring(x, y, BASE + z, r, n)
    box("capital", (0.62, 0.62, 0.08), (x, y, SPRING - 0.02), carved)
    # Curved brackets carrying the arch, the Rajasthani way.
    for side in (-1, 1):
        outline = [(0, 0)] + [
            (side * (0.42 * t + 0.05 * math.sin(t * math.pi * 3)), -0.5 * (1 - t) ** 1.6 - 0.04 * math.sin(t * math.pi * 3))
            for t in [i / 24 for i in range(25)]
        ] + [(side * 0.42, 0.02)]
        prism("bracket", [(x + side * 0.17 + px, SPRING - 0.06 + pz) for px, pz in outline], 0.14, carved, y - 0.07)


def arch(cx, y, half, spring, rise, top, depth, material, trim=True, cusps=5):
    points = [(cx + x, z) for x, z in cusped_arch(half, spring, rise, cusps)]
    verts, faces = [], []
    for x, z in points:
        verts += [(x, y, z), (x, y, top), (x, y + depth, z), (x, y + depth, top)]
    for i in range(len(points) - 1):
        a, b = i * 4, i * 4 + 4
        faces += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
    mesh_object("arch", verts, faces, material)
    if trim:
        for grow, radius, forward in ((0.0, 0.028, 0.0), (0.075, 0.012, 0.012), (0.16, 0.02, 0.0)):
            tube("trim", [(cx + (x - cx) * (1 + grow / half), y - forward, spring + (z - spring) * (1 + grow / rise)) for x, z in points], radius, gold)
    return points


# Floor and platform
LOW = -0.54  # the forecourt lies three steps below the mandap court
box("ground", (30, 46, 0.1), (0, -10, LOW - 0.05), wall, 0)
box("court", (30, 12.7, 0.52), (0, 3.65, -0.265), stone, 0)
for i in range(-7, 8):
    for j in range(-3, 6):
        box("tile", (0.797, 0.797, 0.02), (i * 0.8, j * 0.8, 0.005), marble, 0.003)
box("step", (5.2, 4.6, 0.18), (0, 1.7, 0.09), marble)
box("platform", (4.6, 4.0, 0.18), (0, 1.9, 0.27), marble)
for z, y in ((0.178, -0.6), (0.355, -0.1)):
    tube("step_inlay", [(-2.3, y - 0.005, z), (2.3, y - 0.005, z)], 0.012, gold)

# Mandap: four pillars, arches and a beam
HALF = 1.62
for x in (-HALF, HALF):
    for y in (0.35, 2.7):
        pillar(x, y)
TOP = SPRING + 1.55
for y in (0.28, 2.63):
    arch(0, y, HALF - 0.17, SPRING + 0.02, 1.12, TOP, 0.14, carved)
    for x in (-HALF, HALF):
        box("spandrel", (0.5, 0.14, TOP - SPRING), (x, y + 0.07, (TOP + SPRING) / 2), carved)
for z, height, extra, mat in ((TOP + 0.09, 0.18, 0.0, carved), (TOP + 0.23, 0.07, 0.22, stone), (TOP + 0.52, 0.5, -0.05, carved)):
    box("beam", (3.9 + extra, 2.75 + extra, height), (0, 1.52, z), mat, 0.02)
for i in range(31):
    x = -1.86 + i * 0.124
    box("dentil", (0.06, 0.09, 0.1), (x, 0.13, TOP + 0.09), stone, 0.006)
    drop = lathe("drop", [(0.0, -0.07), (0.022, -0.045), (0.012, -0.02), (0.02, 0.0)], gold, 16, location=(x, 0.11, TOP + 0.19))
rosette = petal_mesh("rosette_petal", 0.085, 0.05, 0.03, gold)
for x in [-1.5 + i * 0.5 for i in range(7)]:
    for k in range(10):
        a = k / 10 * math.tau
        obj = link(bpy.data.objects.new("rosette", rosette))
        obj.location, obj.rotation_euler = (x, 0.12, TOP + 0.52), (math.pi / 2, a, 0)
    copy(bead, (x, 0.1, TOP + 0.52), scale=1.6)

# Back wall with three carved windows; dawn light comes through the lattice
WALL_Y = 4.6


def jali_cell(size):
    n, verts, faces = 64, [], []
    for i in range(n):
        a = i / n * math.tau
        c, s = math.cos(a), math.sin(a)
        square = size / 2 / max(abs(c), abs(s))
        star = size * (0.40 if i % 8 == 0 else 0.34 if i % 8 in (1, 7) else 0.25)
        verts += [(square * c, 0, square * s), (star * c, 0, star * s), (square * c, 0.06, square * s), (star * c, 0.06, star * s)]
    for i in range(n):
        a, b = i * 4, (i + 1) % n * 4
        faces += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a + 1, b + 1, b + 3, a + 3)]
    obj = mesh_object("jali", verts, faces, stone)
    scene.collection.objects.unlink(obj)
    return obj


cell = jali_cell(0.22)
windows = [(-2.15, 0.78), (0.0, 1.1), (2.15, 0.78)]
edges = [-6.0] + [v for cx, half in windows for v in (cx - half, cx + half)] + [6.0]
for left, right in zip(edges[::2], edges[1::2]):
    box("pier", (right - left, 0.3, 10.0), ((left + right) / 2, WALL_Y + 0.15, 5.0), wall)
for cx, half in windows:
    spring = 3.5 if half > 1 else 2.9
    arch(cx, WALL_Y, half, spring, half * 0.95, 10.0, 0.3, wall, trim=half > 1, cusps=4)
    box("sill", (half * 2 + 0.1, 0.4, 0.55), (cx, WALL_Y + 0.12, 0.27), stone)
    cols = round(half * 2 / 0.22)
    size = half * 2 / cols
    for c in range(cols):
        for r in range(int((spring + half) / size)):
            copy(cell, (cx - half + (c + 0.5) * size, WALL_Y + 0.17, 0.55 + (r + 0.5) * size), scale=size / 0.22)

# The granth on its stand, wrapped in cloth
box("chowki", (1.25, 0.75, 0.1), (0, 1.35, BASE + 0.36), wood, 0.02)
for x in (-0.54, 0.54):
    for y in (1.05, 1.65):
        lathe("leg", [(0.03, 0), (0.06, 0.04), (0.035, 0.1), (0.055, 0.22), (0.045, 0.31)], wood, 32, location=(x, y, BASE))
box("chowki_cloth", (1.3, 0.8, 0.025), (0, 1.35, BASE + 0.42), velvet, 0.008)
box("cloth_front", (1.3, 0.02, 0.24), (0, 0.945, BASE + 0.31), velvet, 0.006)
tube("cloth_border", [(-0.65, 0.93, BASE + 0.2), (0.65, 0.93, BASE + 0.2)], 0.014, gold)
for i in range(40):
    lathe("fringe", [(0.0, -0.05), (0.011, -0.035), (0.004, 0)], gold, 12, location=(-0.63 + i * 0.0323, 0.93, BASE + 0.19))
for side in (-1, 1):
    tilt = math.radians(side * 38)
    box("rehal", (0.07, 0.44, 0.66), (side * 0.05, 1.35, BASE + 0.72), wood, 0.014, (0, tilt, 0))
    lean = Euler((math.radians(38), math.radians(-side * 16), 0))
    centre = Vector((side * 0.235, 1.3, BASE + 1.09))
    on_book = lambda x, y, z: centre + lean.to_matrix() @ Vector((x, y, z))
    box("book_cover", (0.49, 0.43, 0.035), centre, cloth, 0.012, lean)
    box("pages", (0.45, 0.39, 0.05), on_book(-side * 0.008, 0, 0.04), paper, 0.018, lean)
    for row in range(9):
        box("line", (0.33, 0.011, 0.002), on_book(0, 0.14 - row * 0.035, 0.067), ink, 0, lean)
    tube("book_edge", [on_book(x, -0.217, 0.004) for x in (-0.245, 0.245)], 0.008, gold)
tube("book_ribbon", [(0, 1.14, BASE + 1.06), (0, 1.1, BASE + 0.82)], 0.012, gold)

# Lamps
flame = lathe("flame", [(0.0, 0.0), (0.014, 0.012), (0.017, 0.03), (0.009, 0.055), (0.0, 0.085)], flame_mat, 24)
scene.collection.objects.unlink(flame)
diya_bowl = lathe("diya_bowl", [(0.0, 0.0), (0.035, 0.0), (0.028, 0.02), (0.075, 0.055), (0.068, 0.062), (0.03, 0.035), (0.0, 0.035)], brass, 48)
scene.collection.objects.unlink(diya_bowl)


def diya(x, y, z, scale=1.0):
    copy(diya_bowl, (x, y, z), scale=scale)
    copy(flame, (x, y, z + 0.05 * scale), scale=scale)
    light("POINT", (x, y - 0.02, z + 0.12 * scale), 3.0 * scale, (1.0, 0.5, 0.16), 0.02)


for x in (-1.6, -1.2, -0.8, 0.8, 1.2, 1.6):  # the middle is left clear to walk through
    diya(x, -0.42, 0.18, 0.95)
for x in (-0.45, 0.45):
    diya(x, 1.05, BASE + 0.435, 0.8)

# A turned brass standing lamp, about a metre tall
samai = lathe("samai", [(0.0, 0), (0.17, 0), (0.18, 0.04), (0.08, 0.09), (0.045, 0.14), (0.07, 0.2), (0.032, 0.26),
                        (0.028, 0.55), (0.065, 0.6), (0.028, 0.65), (0.026, 0.86), (0.055, 0.9), (0.04, 0.94),
                        (0.15, 0.99), (0.16, 1.02), (0.13, 1.025), (0.04, 1.0), (0.03, 1.09), (0.055, 1.13), (0.0, 1.22)],
              brass, 64)
scene.collection.objects.unlink(samai)
pot = load_model("brass_pot_01", 0.38)
vase = load_model("brass_vase_01", 0.55)
pan = load_model("brass_pan_01", 0.09)
for side in (-1, 1):
    copy(samai, (side * 0.98, 0.75, BASE))
    light("POINT", (side * 0.98, 0.6, BASE + 1.1), 9, (1.0, 0.55, 0.2), 0.05)
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        copy(flame, (side * 0.98 + 0.13 * math.cos(a), 0.75 + 0.13 * math.sin(a), BASE + 1.025), scale=0.8)
    copy(vase, (side * 1.95, -0.25, 0.18))
    for k in range(70):
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.random()) * 0.17
        copy(rng.choice(blooms), (side * 1.95 + r * math.cos(a), -0.25 + r * math.sin(a), 0.75 + (0.17 - r) * 0.8),
             [rng.uniform(-0.6, 0.6) for _ in range(3)])

    # Kalash: pot, mango leaves and a coconut
    kx, ky = side * 0.95, 0.12
    copy(pot, (kx, ky, BASE))
    mango = petal_mesh("mango", 0.24, 0.085, -0.07, leaf)
    for i in range(9):
        obj = link(bpy.data.objects.new("mango_leaf", mango))
        a = i / 9 * math.tau
        obj.location = (kx + 0.04 * math.cos(a), ky + 0.04 * math.sin(a), BASE + 0.36)
        obj.rotation_euler = (math.radians(28), 0, a - math.pi / 2)
    displaced_sphere("coconut", 0.09, 0.12, husk, 1.25).location = (kx, ky, BASE + 0.47)

for x, count in ((-0.3, 26), (0.32, 26)):
    copy(pan, (x, 0.45, BASE))
    for k in range(count):
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.random()) * 0.12
        copy(blooms[x > 0], (x + r * math.cos(a), 0.45 + r * math.sin(a), BASE + 0.08 + (0.12 - r) * 0.5),
             [rng.uniform(-0.5, 0.5) for _ in range(3)], 0.8)

# Garlands and hanging strings
for i, (a, b) in enumerate(((-HALF, 0), (0, HALF))):
    garland(blooms, (a, 0.12, TOP - 0.02), (b, 0.12, TOP - 0.02), 0.34, seed=i)
    garland(blooms, (a, 0.1, TOP - 0.02), (b, 0.1, TOP - 0.02), 0.56, seed=i + 9, block=9)
for x in (-HALF, 0.0, HALF):
    length = 1.55 if x else 0.62
    garland(blooms, (x, 0.07, TOP), (x, 0.07, TOP - length), 0, seed=int(x * 10) + 40, block=4)
    lathe("bell", [(0.085, 0.0), (0.075, 0.015), (0.06, 0.06), (0.045, 0.12), (0.0, 0.14)], brass, 48, location=(x, 0.07, TOP - length - 0.17))
for x in (-1.15, -0.72, 0.72, 1.15):
    garland(blooms, (x, 0.2, TOP), (x, 0.2, TOP - (0.75 if abs(x) > 1 else 0.52)), 0, seed=int(x * 100), block=3)

lantern = load_model("lantern_chandelier_01", 0.85)
copy(lantern, (0, 1.5, SPRING + 0.2))
tube("chain", [(0, 1.5, SPRING + 1.0), (0, 1.5, TOP)], 0.008, brass)
light("POINT", (0, 1.5, SPRING + 0.55), 25, (1.0, 0.62, 0.28), 0.12)

# Fallen petals
fallen = [petal_mesh(n, 0.055, 0.042, 0.012, m) for n, m in (("p_o", orange), ("p_y", yellow), ("p_r", red_petal))]
for _ in range(900):
    x, y = rng.gauss(0, 1.5), rng.uniform(-4.5, 2.4)
    z = 0.365 if (abs(x) < 2.3 and y > -0.1) else 0.185 if (abs(x) < 2.6 and y > -0.6) else 0.02
    obj = link(bpy.data.objects.new("fallen", rng.choice(fallen)))
    obj.location = (x, y, z + rng.uniform(0, 0.008))
    obj.rotation_euler = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, math.tau))

light("AREA", (-3.5, -4.5, 4.2), 42, (1.0, 0.74, 0.52), 3.0, (math.radians(62), 0, math.radians(-38)))
light("AREA", (3.8, -3.0, 2.0), 22, (0.45, 0.55, 1.0), 2.0, (math.radians(80), 0, math.radians(52)))
light("AREA", (0, 4.2, 4.0), 60, (1.0, 0.56, 0.26), 2.5, (math.radians(-100), 0, 0))

haze = box("haze", (11, 9.4, 7), (0, -0.2, 3.5), principled("unused"), 0)
fog = bpy.data.materials.new("fog")
fog.use_nodes = True
volume = fog.node_tree.nodes.new("ShaderNodeVolumePrincipled")
volume.inputs["Density"].default_value = 0.022
volume.inputs["Anisotropy"].default_value = 0.55
volume.inputs["Color"].default_value = (1.0, 0.86, 0.68, 1)
fog.node_tree.nodes.remove(fog.node_tree.nodes["Principled BSDF"])
fog.node_tree.links.new(volume.outputs["Volume"], fog.node_tree.nodes["Material Output"].inputs["Volume"])
haze.data.materials[0] = fog

# The approach: stairs, a red runner, lamps, a flower-hung gateway and side columns
for i, top in enumerate((-0.18, -0.36)):
    box("stair", (4.6, 0.32, top - LOW), (0, -2.84 - i * 0.3, (top + LOW) / 2), marble, 0.012)
for top, y in ((0.0, -2.68), (-0.18, -2.99), (-0.36, -3.29)):
    tube("stair_edge", [(-2.3, y - 0.015, top), (2.3, y - 0.015, top)], 0.012, gold)
for i in range(-7, 8):
    for j in range(-28, -4):
        box("tile", (0.797, 0.797, 0.02), (i * 0.8, j * 0.8 + 0.05, LOW + 0.005), marble, 0.003)
box("runner", (1.5, 19.0, 0.012), (0, -12.8, LOW + 0.022), velvet, 0.003)
for x in (-0.72, 0.72):
    tube("runner_edge", [(x, -22.3, LOW + 0.034), (x, -3.35, LOW + 0.034)], 0.014, gold)


def raised(dz, build):
    """Runs a builder and lifts or lowers everything it made."""
    before = set(scene.collection.objects)
    build()
    for obj in set(scene.collection.objects) - before:
        obj.location.z += dz


for x in (-3.0, 3.0):
    for y in (-5.2, -8.4, -15.2, -18.4):
        raised(LOW - BASE, lambda: pillar(x, y))
for n, y in enumerate((-5.2, -8.4, -15.2)):
    height = LOW + 3.3
    garland(blooms, (-3.0, y, height), (0, y, height), 0.45, seed=200 + n)
    garland(blooms, (0, y, height), (3.0, y, height), 0.45, seed=210 + n)
    for x in (-1.5, 0.0, 1.5):
        garland(blooms, (x, y, height - (0.45 if x else 0)), (x, y, height - (0.95 if x else 0.45)), 0, seed=220 + n, block=3)


def gateway():
    y = -11.8
    for side in (-1, 1):
        box("gate_pier", (3.6, 0.5, 5.4), (side * 3.6, y + 0.25, 2.7), carved, 0.02)
        box("gate_jamb", (0.2, 0.62, 2.9), (side * 1.82, y + 0.25, 1.45), stone, 0.03)
    arch(0, y, 1.82, 2.9, 1.25, 5.4, 0.5, carved)
    for z, h, d in ((5.45, 0.16, 0.75), (5.68, 0.3, 0.55)):
        box("gate_cornice", (10.8, d, h), (0, y + 0.25, z), stone, 0.02)
    for i in range(-20, 21):
        box("gate_dentil", (0.07, 0.1, 0.12), (i * 0.15, y - 0.08, 5.35), stone, 0.008)
    for x0, x1 in ((-1.82, 0.0), (0.0, 1.82)):
        garland(blooms, (x0, y - 0.07, 4.3 if x0 else 4.75), (x1, y - 0.07, 4.75 if x0 else 4.3), 0.55, seed=int(x1 * 7) + 300)
    for x in (-1.72, 1.72):
        garland(blooms, (x, y - 0.07, 4.2), (x, y - 0.07, 1.4), 0, seed=int(x * 3) + 320, block=5)


raised(LOW, gateway)

for side in (-1, 1):
    for y in [-4.1 - k * 2.3 for k in range(8)]:
        copy(samai, (side * 1.3, y, LOW))
        for k in range(5):
            a = math.tau * k / 5 + 0.3
            copy(flame, (side * 1.3 + 0.13 * math.cos(a), y + 0.13 * math.sin(a), LOW + 1.025), scale=0.8)
        light("POINT", (side * 1.3, y - 0.15, LOW + 1.12), 7, (1.0, 0.52, 0.18), 0.05)
    for k in range(34):
        diya_bowl_y = -3.7 - k * 0.55
        copy(diya_bowl, (side * 0.9, diya_bowl_y, LOW + 0.02), scale=0.8)
        copy(flame, (side * 0.9, diya_bowl_y, LOW + 0.06), scale=0.8)
    for y in (-6.6, -13.6, -16.8):
        copy(vase, (side * 1.95, y, LOW))
        for k in range(60):
            a, r = rng.uniform(0, math.tau), math.sqrt(rng.random()) * 0.17
            copy(rng.choice(blooms), (side * 1.95 + r * math.cos(a), y + r * math.sin(a), LOW + 0.57 + (0.17 - r) * 0.8),
                 [rng.uniform(-0.6, 0.6) for _ in range(3)])
    end = 3.5 if side < 0 else -4.5  # the right side opens onto the way to the next place
    box("side_wall", (0.4, end + 22.5, 4.6), (side * 5.6, (end - 22.5) / 2, LOW + 2.3), wall, 0)
    box("side_cap", (0.6, end + 22.5, 0.18), (side * 5.55, (end - 22.5) / 2, LOW + 4.66), stone, 0.02)
    for k in range(13):
        y = -21.0 + k * 1.9
        if y + 1.5 > end:
            continue
        box("pilaster", (0.16, 0.3, 4.5), (side * 5.36, y, LOW + 2.25), carved, 0.02)
        points = [(side * 5.38, y + 0.95 + u, LOW + z) for u, z in cusped_arch(0.55, 1.9, 0.75, 4)]
        tube("niche", [(side * 5.38, y + 0.4, LOW + 0.7), *points, (side * 5.38, y + 1.5, LOW + 0.7)], 0.035, stone)
        box("shelf", (0.24, 1.0, 0.07), (side * 5.32, y + 0.95, LOW + 0.72), stone, 0.01)
        copy(diya_bowl, (side * 5.28, y + 0.95, LOW + 0.755), scale=1.3)
        copy(flame, (side * 5.28, y + 0.95, LOW + 0.82), scale=1.6)
        light("POINT", (side * 5.12, y + 0.95, LOW + 1.05), 6, (1.0, 0.5, 0.18), 0.08)

for _ in range(1400):
    x, y = rng.gauss(0, 1.1), rng.uniform(-22, -3.4)
    obj = link(bpy.data.objects.new("fallen", rng.choice(fallen)))
    obj.location = (x, y, LOW + (0.032 if abs(x) < 0.75 else 0.018) + rng.uniform(0, 0.008))
    obj.rotation_euler = (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, math.tau))

for y in (-6.0, -10.0, -15.0, -20.0):
    light("AREA", (0, y, 4.4), 55, (1.0, 0.72, 0.48), 2.6)
