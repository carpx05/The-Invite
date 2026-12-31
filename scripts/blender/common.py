"""Shared building blocks for the place scenes."""
import math
import pathlib
import random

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


def load_model(name, height):
    """Imports a glTF model as one template object, its base at the origin, scaled to height."""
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
    return bpy.data.objects.new(name, mesh)  # not linked: place it with copy()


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
