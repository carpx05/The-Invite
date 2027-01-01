"""Shared building blocks for the place scenes."""
import math
import pathlib
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

ROOT = pathlib.Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets-inbox" / "polyhaven"


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def mesh_object(name, verts, faces, material=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if smooth:
        mesh.shade_smooth()
    if material:
        mesh.materials.append(material)
    return link(bpy.data.objects.new(name, mesh))


def copy(obj, location, rotation=(0, 0, 0), scale=1.0):
    """A linked duplicate: shares the mesh, so thousands cost little memory."""
    dup = obj.copy()
    dup.location = location
    dup.rotation_euler = rotation
    dup.scale = (scale,) * 3
    return link(dup)


def bevel(obj, width=0.01, segments=2):
    mod = obj.modifiers.new("bevel", "BEVEL")
    mod.width, mod.segments, mod.limit_method = width, segments, "ANGLE"
    return obj


def box(name, size, location, material, rounding=0.012, rotation=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    verts = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    obj = mesh_object(name, verts, faces, material)
    obj.location, obj.rotation_euler = location, rotation
    return bevel(obj, rounding) if rounding else obj


def prism(name, outline, depth, material, y=0.0, rounding=0.012):
    """Extrudes an (x, z) outline along +y."""
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x, y, z)) for x, z in outline])
    out = bmesh.ops.extrude_face_region(bm, geom=[face])
    bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[v for v in out["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    obj = link(bpy.data.objects.new(name, mesh))
    return bevel(obj, rounding) if rounding else obj


def lathe(name, profile, material, segments=96, flutes=None, location=(0, 0, 0)):
    """Turns a (radius, height) profile. flutes = (z_from, z_to, count, depth)."""
    verts, faces = [], []
    for r, z in profile:
        for i in range(segments):
            a = i / segments * math.tau
            k = 1.0
            if flutes and flutes[0] <= z <= flutes[1]:
                k -= flutes[3] * (1 - abs(math.sin(a * flutes[2] / 2)) ** 0.5)
            verts.append((r * k * math.cos(a), r * k * math.sin(a), z))
    for j in range(len(profile) - 1):
        for i in range(segments):
            a, b = j * segments + i, j * segments + (i + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    obj = mesh_object(name, verts, faces, material, smooth=True)
    obj.location = location
    obj.data.set_sharp_from_angle(angle=math.radians(35))
    return obj


def cusped_arch(half_width, spring, rise, cusps=5, steps=12):
    """(x, z) points of a pointed, scalloped arch from left to right."""
    def bezier(a, c, b, t):
        return tuple((1 - t) ** 2 * a[i] + 2 * (1 - t) * t * c[i] + t * t * b[i] for i in range(2))

    start, apex, control = (-half_width, spring), (0.0, spring + rise), (-half_width, spring + rise * 0.85)
    left = []
    for i in range(cusps):
        a, b = bezier(start, control, apex, i / cusps), bezier(start, control, apex, (i + 1) / cusps)
        dx, dz = b[0] - a[0], b[1] - a[1]
        bulge = ((a[0] + b[0]) / 2 - dz * 0.55, (a[1] + b[1]) / 2 + dx * 0.55)
        left += [bezier(a, bulge, b, s / steps) for s in range(steps)]
    return left + [apex] + [(-x, z) for x, z in reversed(left)]


def tube(name, points, radius, material, cyclic=False):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = "3D", radius, 4, True
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, co in zip(spline.points, points):
        p.co = (*co, 1)
    spline.use_cyclic_u = cyclic
    curve.materials.append(material)
    return link(bpy.data.objects.new(name, curve))


def principled(name, color=(0.8, 0.8, 0.8), roughness=0.5, metallic=0.0, emission=None, strength=0.0, **inputs):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = strength
    for key, value in inputs.items():
        bsdf.inputs[key.replace("_", " ")].default_value = value
    return mat


def textured(name, folder, scale=1.0, tint=None, roughness=None, bump=0.8):
    """PBR material from a Poly Haven texture, box-projected so no UVs are needed."""
    mat = principled(name)
    tree = mat.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    coords = tree.nodes.new("ShaderNodeTexCoord")
    mapping = tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (scale,) * 3
    tree.links.new(coords.outputs["Object"], mapping.inputs["Vector"])

    def image(file, data):
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(ASSETS / folder / file), check_existing=True)
        node.projection, node.projection_blend = "BOX", 0.2
        if data:
            node.image.colorspace_settings.name = "Non-Color"
        tree.links.new(mapping.outputs["Vector"], node.inputs["Vector"])
        return node

    colour = image("diff.jpg", False).outputs["Color"]
    if tint:
        mix = tree.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = (*tint, 1)
        tree.links.new(colour, mix.inputs["A"])
        colour = mix.outputs["Result"]
    tree.links.new(colour, bsdf.inputs["Base Color"])
    if roughness is None and (ASSETS / folder / "rough.jpg").exists():
        tree.links.new(image("rough.jpg", True).outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.5 if roughness is None else roughness
    if bump and (ASSETS / folder / "nor.jpg").exists():
        normal = tree.nodes.new("ShaderNodeNormalMap")
        normal.inputs["Strength"].default_value = bump
        tree.links.new(image("nor.jpg", True).outputs["Color"], normal.inputs["Color"])
        tree.links.new(normal.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


_models = {}


def load_model(name, height):
    """Imports a glTF model as one template object, its base at the origin, scaled to height."""
    if (name, height) in _models:
        return _models[name, height]  # one copy in memory, however many places use it
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ASSETS / name / f"{name}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    bm = bmesh.new()
    materials = []
    for o in meshes:
        part = o.data.copy()
        part.transform(o.matrix_world)
        offset = len(materials)
        materials += list(part.materials)
        for poly in part.polygons:
            poly.material_index += offset
        bm.from_mesh(part)
    for o in new:
        bpy.data.objects.remove(o)
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)])
    scale = height / (hi.z - lo.z)
    base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    bm.transform(Matrix.Scale(scale, 4) @ Matrix.Translation(-base))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for m in materials:
        mesh.materials.append(m)
    _models[name, height] = bpy.data.objects.new(name, mesh)  # not linked: place it with copy()
    return _models[name, height]


def petal_mesh(name, length, width, curl, material):
    verts, faces = [], []
    for j in range(5):
        t = j / 4
        w = width * math.sin(math.pi * (0.15 + 0.8 * t)) / 2
        for s in (-1, 0, 1):
            ruffle = math.sin(s * 2.5 + t * 9) * width * 0.08 * t
            verts.append((s * w, t * length, curl * t * t + abs(s) * w * 0.35 + ruffle))
    for j in range(4):
        for i in range(2):
            a = j * 3 + i
            faces.append((a, a + 1, a + 4, a + 3))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.shade_smooth()
    mesh.materials.append(material)
    return mesh


def marigold(name, material, radius=0.05, petals=110):
    """A ruffled round bloom made of individual petals."""
    rng = random.Random(name)
    petal = petal_mesh(name, radius * 0.85, radius * 0.55, radius * 0.25, material)
    bm = bmesh.new()
    golden = math.pi * (3 - 5 ** 0.5)
    for i in range(petals):
        z = 1 - 1.7 * i / petals
        r = math.sqrt(max(0, 1 - z * z))
        out = Vector((r * math.cos(i * golden), r * math.sin(i * golden), z))
        matrix = (
            Matrix.Translation(out * radius * 0.28)
            @ out.to_track_quat("Y", "Z").to_matrix().to_4x4()
            @ Matrix.Rotation(rng.uniform(-0.8, 0.8), 4, "Y")
            @ Matrix.Rotation(rng.uniform(-0.1, 0.5), 4, "X")
        )
        part = petal.copy()
        part.transform(matrix)
        bm.from_mesh(part)
        bpy.data.meshes.remove(part)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.shade_smooth()
    mesh.materials.append(material)
    return bpy.data.objects.new(name, mesh)


def garland(blooms, start, end, sag, spacing=0.062, seed=1, block=6):
    """Strings blooms along a hanging curve, changing colour every few flowers."""
    rng = random.Random(seed)
    start, end = Vector(start), Vector(end)
    point = lambda t: start.lerp(end, t) + Vector((0, 0, -sag * 4 * t * (1 - t)))
    samples = [point(i / 200) for i in range(201)]
    travelled, index = spacing, 0
    for a, b in zip(samples, samples[1:]):
        travelled += (b - a).length
        if travelled >= spacing:
            travelled -= spacing
            bloom = blooms[(index // block) % len(blooms)]
            copy(bloom, a, [rng.uniform(0, math.tau) for _ in range(3)], rng.uniform(0.85, 1.15))
            index += 1


def displaced_sphere(name, radius, strength, material, squash=1.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=radius)
    for v in bm.verts:
        v.co *= 1 + noise.noise(v.co * 25) * strength
        v.co.z *= squash
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.shade_smooth()
    mesh.materials.append(material)
    return link(bpy.data.objects.new(name, mesh))


def light(kind, location, energy, color, size=0.05, rotation=(0, 0, 0)):
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, color
    if kind == "AREA":
        data.size = size
    elif kind == "POINT":
        data.shadow_soft_size = size
    else:
        data.angle = size
    obj = link(bpy.data.objects.new(kind, data))
    obj.location, obj.rotation_euler = location, rotation
    return obj


def sun(direction, energy, color, softness=1.2):
    """direction is the way the light travels."""
    rotation = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()
    return light("SUN", (0, 0, 8), energy, color, math.radians(softness), rotation)


def sky(hdri, strength, tint=(1, 1, 1)):
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    tree = world.node_tree
    env = tree.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(ASSETS / "hdri" / f"{hdri}.hdr"))
    mix = tree.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["B"].default_value = (*tint, 1)
    tree.links.new(env.outputs["Color"], mix.inputs["A"])
    tree.links.new(mix.outputs["Result"], tree.nodes["Background"].inputs["Color"])
    tree.nodes["Background"].inputs["Strength"].default_value = strength


def walk_progress(t, ramp_in, ramp_out):
    """0..1 distance for 0..1 time: speed eases in, holds steady, then eases out."""
    def speed(u):
        smooth = lambda k: k * k * (3 - 2 * k)
        return smooth(min(1, u / ramp_in)) * smooth(min(1, (1 - u) / ramp_out)) + 1e-9

    steps = [speed((i + 0.5) / 600) for i in range(600)]
    n = int(t * 600)
    done = sum(steps[:n]) + (steps[n] * (t * 600 - n) if n < 600 else 0)
    return done / sum(steps), speed(min(max(t, 0.0), 1.0))


def ease(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def transformed(matrix, build):
    """Runs a builder, then moves and turns everything it made."""
    scene = bpy.context.scene
    before = set(scene.collection.objects)
    build()
    for obj in set(scene.collection.objects) - before:
        obj.matrix_basis = matrix @ obj.matrix_basis


# Cloth, used by several places
def fabric(name, color, through=0.45):
    """Thin cloth that glows when light is behind it."""
    mat = principled(name, color, 0.75, Sheen_Weight=0.3)
    tree = mat.node_tree
    translucent = tree.nodes.new("ShaderNodeBsdfTranslucent")
    translucent.inputs["Color"].default_value = (*color, 1)
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = through
    tree.links.new(tree.nodes["Principled BSDF"].outputs["BSDF"], mix.inputs[1])
    tree.links.new(translucent.outputs["BSDF"], mix.inputs[2])
    tree.links.new(mix.outputs["Shader"], tree.nodes["Material Output"].inputs["Surface"])
    return mat


def sheet(name, columns, rows, point, material):
    """A cloth surface from point(u, v), with u and v running 0 to 1."""
    verts = [point(i / columns, j / rows) for j in range(rows + 1) for i in range(columns + 1)]
    faces = []
    for j in range(rows):
        for i in range(columns):
            a = j * (columns + 1) + i
            faces.append((a, a + 1, a + columns + 2, a + columns + 1))
    return mesh_object(name, verts, faces, material, smooth=True)


def swag(x0, x1, y, z, sag, drop, material):
    """Gathered cloth hung between two points."""
    def point(u, v):
        hang = math.sin(math.pi * u)
        return (x0 + (x1 - x0) * u,
                y + 0.045 * math.sin(v * 22) * hang - 0.1 * hang * math.sin(math.pi * v),
                z - sag * hang - drop * v * (0.12 + 0.88 * hang))
    sheet("swag", 48, 30, point, material)


def curtain(x, y, top, bottom, width, side, material, cord, tie=1.25):
    """A full-length curtain in deep folds, drawn back at waist height."""
    def point(u, v):
        z = top * (1 - v) + bottom * v
        pinch = math.exp(-((z - tie) / 0.55) ** 2)
        w = width * (1 - 0.6 * pinch)
        return (x + side * (u * w - w / 2 + pinch * width * 0.18),
                y + 0.09 * math.sin(u * 34 + v * 1.5) * (1 - 0.5 * pinch), z)
    sheet("curtain", 90, 50, point, material)
    tube("tie", [(x - side * 0.02, y - 0.13, tie), (x + side * width * 0.34, y - 0.1, tie + 0.03)], 0.03, cord)


def arch_wall(cx, y, half, spring, rise, top, depth, material, trim=None, cusps=5):
    """A wall panel with a scalloped arched opening, optionally edged in another material."""
    points = [(cx + x, z) for x, z in cusped_arch(half, spring, rise, cusps)]
    verts, faces = [], []
    for x, z in points:
        verts += [(x, y, z), (x, y, top), (x, y + depth, z), (x, y + depth, top)]
    for i in range(len(points) - 1):
        a, b = i * 4, i * 4 + 4
        faces += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
    mesh_object("arch", verts, faces, material)
    if trim:
        for grow, radius in ((0.015, 0.035), (0.13, 0.018)):
            tube("trim", [(cx + (x - cx) * (1 + grow / half), y - 0.02, spring + (z - spring) * (1 + grow / rise)) for x, z in points], radius, trim)


def heap(rng, x, y, z, radius, height, meshes, count, scale=1.0):
    for _ in range(count):
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.random()) * radius
        copy(rng.choice(meshes), (x + r * math.cos(a), y + r * math.sin(a), z + (1 - (r / radius) ** 2) * height),
             [rng.uniform(-0.5, 0.5) for _ in range(3)], scale)


def scatter(rng, mesh, location, scale=1.0, tilt=0.2):
    obj = link(bpy.data.objects.new("scatter", mesh))
    obj.location = location
    obj.rotation_euler = (rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), rng.uniform(0, math.tau))
    obj.scale = (scale,) * 3
    return obj
