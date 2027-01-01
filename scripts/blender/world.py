"""The whole venue in one scene, and the camera that walks through it.

blender -b -P scripts/blender/world.py -- still <place> [percent] [samples]
blender -b -P scripts/blender/world.py -- check <place> <t> [percent] [samples]   one moment of a walk
blender -b -P scripts/blender/world.py -- video <place> [first] [last]            frames (resumable)

Each walk is named after the place it arrives at. "path" walks up into the mandap;
the others start where the last one ended, turn, and walk on.
"""
import math
import pathlib
import random
import runpy
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import bpy
from mathutils import Matrix, Vector

from common import *

HERE = pathlib.Path(__file__).parent
SECONDS, FPS = 6, 24
EAST = -math.pi / 2  # yaw: 0 looks north (+y), this looks east (+x)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def place(name, x, y, yaw):
    matrix = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, "Z")
    transformed(matrix, lambda: runpy.run_path(str(HERE / f"place_{name}.py")))


# The camera comes to rest at these points; each place is set out around its own.
STOPS = {
    "path": {"at": (0.0, -1.5, 1.95), "yaw": 0.0, "shift": -0.22, "lens": 26, "focus": 2.85},
    "haldi": {"at": (13.0, -1.5, 1.95), "yaw": EAST, "shift": 0.025, "lens": 36, "focus": 8.2},
    "mehendi": {"at": (13.0, 11.5, 1.95), "yaw": 0.0, "shift": 0.035, "lens": 36, "focus": 9.6},
    "celebration": {"at": (27.0, 11.5, 2.05), "yaw": EAST, "shift": 0.06, "lens": 36, "focus": 11.0},
}
ORDER = list(STOPS)

place("path", 0, 0, 0)
place("haldi", 20.0, -1.5, EAST)
place("mehendi", 13.0, 18.7, 0)
place("celebration", 34.4, 11.5, EAST)

# ---- What makes it one venue: shared paving, walkways and an outer wall ----
rng = random.Random(27)
paving = textured("paving", "white_sandstone_blocks_02", 0.45, tint=(0.55, 0.36, 0.27), roughness=0.45, bump=0.5)
boundary = textured("boundary", "red_sandstone_wall", 0.45, tint=(0.8, 0.55, 0.42))
coping = textured("coping", "white_sandstone_blocks_02", 0.5, tint=(1.0, 0.86, 0.68), bump=0.3)
gold = principled("gold", (0.83, 0.55, 0.19), 0.25, 1.0)
red = principled("walk_red", (0.3, 0.004, 0.02), 0.8, Sheen_Weight=0.4)
glow = principled("walk_flame", (0, 0, 0), 1.0, emission=(1.0, 0.45, 0.1), strength=14)
petals = [principled(n, c, 0.55) for n, c in (("o", (0.95, 0.2, 0.004)), ("y", (1.0, 0.6, 0.0)), ("r", (0.5, 0.01, 0.04)), ("w", (0.85, 0.82, 0.72)))]
orange, yellow, rose, white = (marigold(f"walk_{m.name}", m) for m in petals)
loose = [petal_mesh(f"loose_{i}", 0.055, 0.042, 0.012, m) for i, m in enumerate(petals)]

box("floor_north", (58, 31, 0.1), (21, 12.8, -0.062), paving, 0)  # south of y = -2.7 the mandap steps down
box("floor_south_east", (44, 12, 0.1), (28, -8.7, -0.062), paving, 0)

for y0, z0, x0, x1 in ((28.0, 0, -6, 46), (-13.0, 0, 6, 46)):
    box("outer", (x1 - x0, 0.5, 5.0), ((x0 + x1) / 2, y0, 2.5), boundary, 0)
    box("outer_coping", (x1 - x0, 0.7, 0.2), ((x0 + x1) / 2, y0, 5.1), coping, 0.02)
box("outer", (0.5, 41, 5.0), (46, 7.5, 2.5), boundary, 0)
box("outer_coping", (0.7, 41, 0.2), (46, 7.5, 5.1), coping, 0.02)
for y, face in ((27.7, -1), (-12.7, 1)):
    for x in [7.5 + k * 3.0 for k in range(13)]:
        points = [(x + u, y, z) for u, z in cusped_arch(0.8, 2.4, 1.0, 4)]
        tube("outer_niche", [(x - 0.8, y, 0.5), *points, (x + 0.8, y, 0.5)], 0.05, coping)
        light("POINT", (x, y + face * 0.35, 1.1), 14, (1.0, 0.52, 0.2), 0.12)
        heap(rng, x, y + face * 0.3, 0.05, 0.35, 0.3, [orange, yellow], 40)


def walkway(start, end, blooms):
    """A carpeted way from one place to the next, under flower arches and lined with lamps."""
    a, b = Vector((*start, 0)), Vector((*end, 0))
    along = (b - a).normalized()
    across = Vector((-along.y, along.x, 0))
    length, turn = (b - a).length, math.atan2(along.y, along.x)
    box("way", (length, 1.5, 0.012), tuple((a + b) / 2 + Vector((0, 0, 0.022))), red, 0.003, (0, 0, turn))
    for side in (-0.76, 0.76):
        tube("way_edge", [tuple(a + across * side + Vector((0, 0, 0.035))), tuple(b + across * side + Vector((0, 0, 0.035)))], 0.016, gold)
    count = max(2, round(length / 2.6) + 1)
    for n in range(count):
        p = a + along * (length * n / (count - 1))
        for side in (-1, 1):
            foot = p + across * side * 1.7
            lathe("way_post", [(0.13, 0), (0.13, 0.08), (0.04, 0.16), (0.032, 3.3), (0.08, 3.36), (0.0, 3.48)], gold, 24, location=tuple(foot))
            heap(rng, foot.x, foot.y, 0.05, 0.26, 0.22, blooms, 34)
        left, right = p + across * 1.7, p - across * 1.7
        top = Vector((0, 0, 3.3))
        garland(blooms, tuple(left + top), tuple(right + top), 0.42, spacing=0.075, seed=900 + n)
    for n in range(int(length / 0.6)):
        p = a + along * (n * 0.6 + 0.3)
        for side in (-1, 1):
            d = p + across * side * 1.05
            lathe("way_diya", [(0.0, 0.01), (0.07, 0.05), (0.06, 0.06), (0.0, 0.035)], gold, 16, location=tuple(d))
            lathe("way_flame", [(0.0, 0.055), (0.016, 0.08), (0.0, 0.13)], glow, 12, location=tuple(d))
            if n % 3 == 0:
                light("POINT", (d.x, d.y, 0.3), 3.0, (1.0, 0.5, 0.16), 0.03)
    for _ in range(int(length * 70)):
        p = a + along * rng.uniform(0, length) + across * rng.gauss(0, 0.7)
        scatter(rng, rng.choice(loose), (p.x, p.y, 0.032 if abs((p - a).dot(across)) < 0.76 else 0.004), 1.0)


walkway((3.2, -1.5), (9.8, -1.5), [orange, yellow])
walkway((13.0, 1.2), (13.0, 6.2), [rose, white])
walkway((16.0, 11.5), (21.4, 11.5), [rose, white])

# ---- Courtyard walls: each place has its own, entered through an open archway ----
ivy = principled("ivy", (0.02, 0.1, 0.008), 0.55)
ivy_light = principled("ivy_light", (0.06, 0.18, 0.012), 0.55)
ivy_leaves = [petal_mesh("ivy_a", 0.15, 0.1, 0.03, ivy), petal_mesh("ivy_b", 0.12, 0.085, 0.03, ivy_light)]
lamp_glass = principled("gate_lamp", (0, 0, 0), 1.0, emission=(1.0, 0.45, 0.12), strength=6)
HALF, SPRING, RISE, HIGH, THICK = 1.95, 2.6, 1.35, 4.7, 0.4


def creeper(x, y, z, spread, count, bloom):
    """A patch of climbing greenery with a few flowers, lying against a wall."""
    for _ in range(count):
        dx, dz = rng.gauss(0, spread), rng.gauss(0, spread * 0.9)
        leaf = scatter(rng, rng.choice(ivy_leaves), (x + dx, y - abs(rng.gauss(0, 0.05)), max(0.05, z + dz)), 1.0, 1.4)
        if rng.random() < 0.035:
            copy(bloom, (leaf.location.x, y - 0.1, leaf.location.z), scale=0.8)


def dressed_wall(length_left, length_right, bloom):
    """Built facing -y with the archway at the origin, then both faces are dressed."""
    for side, length in ((-1, length_left), (1, length_right)):
        if length > HALF:
            box("divider", (length - HALF, THICK, HIGH), (side * (length + HALF) / 2, 0, HIGH / 2), boundary, 0)
    arch_wall(0, -THICK / 2, HALF, SPRING, RISE, HIGH, THICK, boundary, coping, cusps=5)
    total = length_left + length_right
    box("divider_coping", (total, THICK + 0.22, 0.16), ((length_right - length_left) / 2, 0, HIGH + 0.08), coping, 0.02)
    for face in (-1, 1):
        def dress():
            y = -THICK / 2 - 0.03
            for side in (-1, 1):
                for n in range(3):  # pilasters in carved stone
                    px = side * (HALF + 0.22 + n * 2.4)
                    if abs(px) < (length_right if side > 0 else length_left):
                        box("divider_pilaster", (0.24, 0.14, HIGH), (px, y - 0.04, HIGH / 2), coping, 0.02)
                        creeper(px + side * 0.9, y, rng.uniform(0.7, 1.4), 0.5, 420, bloom)
                        creeper(px + side * 1.5, y, rng.uniform(3.2, 4.2), 0.42, 260, bloom)
                creeper(side * (HALF + 0.45), y - 0.1, 3.9, 0.3, 260, bloom)
                box("gate_lamp", (0.16, 0.16, 0.3), (side * (HALF + 0.22), y - 0.24, 2.35), lamp_glass, 0.06)
                light("POINT", (side * (HALF + 0.22), y - 0.45, 2.35), 22, (1.0, 0.55, 0.22), 0.12)
            garland([bloom, bloom], (-HALF, y - 0.06, SPRING + 0.35), (0, y - 0.06, SPRING + RISE + 0.12), 0.32, spacing=0.07, seed=31)
            garland([bloom, bloom], (0, y - 0.06, SPRING + RISE + 0.12), (HALF, y - 0.06, SPRING + 0.35), 0.32, spacing=0.07, seed=32)
        transformed(Matrix.Rotation(0 if face < 0 else math.pi, 4, "Z"), dress)


def divider(x, y, yaw, left, right, bloom):
    matrix = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, "Z")
    transformed(matrix, lambda: dressed_wall(left, right, bloom))


# left and right are as seen by someone walking through
divider(8.2, -1.5, EAST, 6.4, 11.5, orange)
divider(13.0, 4.9, 0, 6.8, 15.0, rose)
divider(20.4, 11.5, EAST, 16.3, 6.6, rose)

# ---- One sky and one sun, which move from dawn to night as you walk ----
MOODS = {  # sun travels along "way"; sky colours run horizon, middle, top
    "path": {"way": (-0.28, -0.82, -0.5), "sun": 8.0, "warm": (1.0, 0.62, 0.32), "fill": 0.35, "tint": (1.0, 0.62, 0.45),
             "sky": ((0.95, 0.42, 0.18), (0.45, 0.14, 0.2), (0.02, 0.035, 0.12)), "exposure": -0.15},
    "haldi": {"way": (0.62, -0.42, -0.66), "sun": 4.2, "warm": (1.0, 0.88, 0.68), "fill": 1.0, "tint": (1.0, 0.92, 0.86),
              "sky": ((0.62, 0.7, 0.82), (0.24, 0.4, 0.68), (0.07, 0.17, 0.48)), "exposure": -0.25},
    "mehendi": {"way": (0.62, 0.62, -0.42), "sun": 4.6, "warm": (1.0, 0.66, 0.3), "fill": 1.3, "tint": (1.0, 0.78, 0.55),
                "sky": ((1.0, 0.6, 0.28), (0.55, 0.42, 0.5), (0.12, 0.2, 0.45)), "exposure": -0.2},
    "celebration": {"way": (0.5, 0.5, -0.7), "sun": 0.06, "warm": (0.45, 0.55, 1.0), "fill": 0.04, "tint": (0.4, 0.45, 1.0),
                    "sky": ((0.05, 0.035, 0.09), (0.012, 0.012, 0.045), (0.002, 0.003, 0.014)), "exposure": 0.35},
}

sun_light = sun((0, 0, -1), 1.0, (1, 1, 1), 1.0)
sky("qwantani_mid_morning_puresky", 1.0)
tree = scene.world.node_tree
background = tree.nodes["Background"]
tint = next(n for n in tree.nodes if n.type == "MIX").inputs["B"]
coords = tree.nodes.new("ShaderNodeTexCoord")
split = tree.nodes.new("ShaderNodeSeparateXYZ")
tree.links.new(coords.outputs["Generated"], split.inputs["Vector"])
gradient = tree.nodes.new("ShaderNodeValToRGB")
bands = gradient.color_ramp.elements
bands[0].position, bands[1].position = 0.08, 0.65
bands.new(0.28)
tree.links.new(split.outputs["Z"], gradient.inputs["Fac"])
painted = tree.nodes.new("ShaderNodeBackground")
tree.links.new(gradient.outputs["Color"], painted.inputs["Color"])
rays = tree.nodes.new("ShaderNodeLightPath")
switch = tree.nodes.new("ShaderNodeMixShader")
tree.links.new(rays.outputs["Is Camera Ray"], switch.inputs["Fac"])
tree.links.new(background.outputs["Background"], switch.inputs[1])
tree.links.new(painted.outputs["Background"], switch.inputs[2])
tree.links.new(switch.outputs["Shader"], tree.nodes["World Output"].inputs["Surface"])


def between(a, b, k):
    if isinstance(a, (int, float)):
        return a + (b - a) * k
    return tuple(between(x, y, k) for x, y in zip(a, b))


def set_mood(mood, frame):
    way = Vector(mood["way"]).normalized()
    sun_light.rotation_euler = way.to_track_quat("-Z", "Y").to_euler()
    sun_light.data.energy, sun_light.data.color = mood["sun"], mood["warm"]
    background.inputs["Strength"].default_value = mood["fill"]
    tint.default_value = (*mood["tint"], 1)
    for band, colour in zip(gradient.color_ramp.elements, mood["sky"]):
        band.color = (*colour, 1)
    scene.view_settings.exposure = mood["exposure"]
    if frame:
        sun_light.keyframe_insert("rotation_euler", frame=frame)
        for key in ("energy", "color"):
            sun_light.data.keyframe_insert(key, frame=frame)
        background.inputs["Strength"].keyframe_insert("default_value", frame=frame)
        tint.keyframe_insert("default_value", frame=frame)
        for band in gradient.color_ramp.elements:
            band.keyframe_insert("color", frame=frame)
        scene.view_settings.keyframe_insert("exposure", frame=frame)


# ---- The walks ----
def rise(y, a, b):
    return ease((y - a) / (b - a))


def into_the_mandap(t):
    """Through the gateway and up the stairs, one footfall a metre."""
    start, end, low = -12.8, STOPS["path"]["at"][1], -0.54
    done, speed = walk_progress(t, 0.1, 0.3)
    y = start + (end - start) * done
    eye = low + 1.62 + 0.54 * rise(y, -3.6, -2.4) + 0.33 * rise(y, -2.6, end)
    stride = math.pi * (y - start)
    return {"at": (0.018 * math.sin(stride) * speed, y, eye + 0.03 * (abs(math.sin(stride)) - 0.6) * speed), "yaw": 0.0,
            "shift": 0.06 - 0.28 * rise(y, -6.0, end), "lens": 32 - 6 * rise(y, -4.5, end), "focus": 1.35 - y}


def walk_between(a, b):
    """Turn towards the next place while setting off, and arrive facing it."""
    def pose(t):
        k = min(1.0, max(0.0, t / 0.45))
        turn = k * k * k * (k * (6 * k - 15) + 10)  # no jolt at either end of the turn
        done, _ = walk_progress(min(1.0, max(0.0, (t - 0.2) / 0.8)), 0.3, 0.45)
        here = Vector(a["at"]).lerp(Vector(b["at"]), done)  # a steady glide, without footfalls
        wide = math.sin(math.pi * min(1.0, t / 0.85)) ** 2  # widen while turning, so the archway is framed
        return {"at": tuple(here), "yaw": between(a["yaw"], b["yaw"], turn),
                "shift": between(a["shift"], b["shift"], ease(t / 0.35)),
                "lens": between(a["lens"], b["lens"], ease(t)) - 11 * wide,
                "focus": between(a["focus"], b["focus"], ease(t)) + 3 * wide}
    return pose


def walk(name):
    i = ORDER.index(name)
    if i == 0:
        return into_the_mandap, MOODS[name], MOODS[name]
    return walk_between(STOPS[ORDER[i - 1]], STOPS[name]), MOODS[ORDER[i - 1]], MOODS[name]


camera = bpy.data.cameras.new("camera")
camera.sensor_fit, camera.sensor_height = "VERTICAL", 36
camera.dof.use_dof, camera.dof.aperture_fstop = True, 2.8
cam = link(bpy.data.objects.new("camera", camera))
scene.camera = cam


def aim(name, t, frame=None):
    pose, before, after = walk(name)
    p = pose(t)
    k = ease((t - 0.1) / 0.8)
    set_mood({key: between(before[key], after[key], k) for key in after}, frame)
    cam.location = p["at"]
    cam.rotation_euler = (math.pi / 2, 0, p["yaw"])  # level: uprights stay upright
    camera.shift_y, camera.lens = p["shift"], p["lens"]
    camera.dof.focus_distance = max(0.5, p["focus"])
    if frame:
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)
        for key in ("shift_y", "lens"):
            camera.keyframe_insert(key, frame=frame)
        camera.dof.keyframe_insert("focus_distance", frame=frame)


scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for device in prefs.devices:
    device.use = device.type == "OPTIX"
scene.cycles.device = "GPU"
scene.cycles.use_denoising = True
scene.cycles.sample_clamp_indirect = 8
scene.view_settings.view_transform = "Khronos PBR Neutral"
scene.render.image_settings.file_format = "PNG"

mode, name, *rest = sys.argv[sys.argv.index("--") + 1:]
if mode == "video":
    frames = SECONDS * FPS
    for frame in range(1, frames + 1):
        aim(name, (frame - 1) / (frames - 1), frame)
    scene.cycles.samples = 48
    scene.render.resolution_x, scene.render.resolution_y = 720, 1280
    scene.render.use_motion_blur = True  # turns read as camera movement, not as a series of stills
    scene.render.motion_blur_shutter = 0.5
    scene.render.use_persistent_data = True  # the scene is static, so reuse it between frames
    scene.render.use_overwrite = False
    scene.frame_start, scene.frame_end = (int(rest[0]), int(rest[1])) if rest else (1, frames)
    scene.render.filepath = str(ROOT / "renders" / f"{name}-frames") + "/"
    bpy.ops.render.render(animation=True)
else:
    # several moments may be given at once, so the venue is only built once
    names = name.split(",")
    times = [float(v) for v in rest.pop(0).split(",")] if mode == "check" else [1.0]
    percent, samples = (int(rest[0]) if rest else 100), (int(rest[1]) if len(rest) > 1 else 200)
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    scene.render.resolution_percentage = percent
    for one in names:
        for t in times:
            aim(one, t)
            scene.render.filepath = str(ROOT / "renders" / (f"place-{one}.png" if mode == "still" else f"check-{one}-{t}.png"))
            bpy.ops.render.render(write_still=True)
print("RENDERED", scene.render.filepath)
