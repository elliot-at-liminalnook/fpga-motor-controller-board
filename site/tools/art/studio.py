"""Studio for the Get AI Running illustrations. Blender 4.5 LTS, millimetres."""

import bpy, os, math, random, json, sys
from pathlib import Path
from collections import defaultdict
from math import sin, cos, pi, tau, radians
from mathutils import Vector, Quaternion, Matrix

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
sc = scene.collection.objects
scene.render.engine = "CYCLES"
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.resolution_percentage = 100
scene.render.threads_mode = "FIXED"
scene.render.threads = int(os.getenv("WORKERS", "7"))
scene.cycles.samples = int(os.getenv("SAMPLES", "6"))
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 3
scene.cycles.sample_clamp_indirect = 5
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.028
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Light tent")
scene.world.use_nodes = True


def col(h):
    return tuple(
        ((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 3294.6 for v in bytes.fromhex(h)
    ) + (1,)


scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = col("e3e9f4")
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.38


def new(name, data):
    o = bpy.data.objects.new(name, data)
    sc.link(o)
    return o


def light(title, pos, wh, power, color="ffffff", at=(0, 0, 0)):
    data = bpy.data.lights.new(title, "AREA")
    data.energy = power
    data.color = col(color)[:3]
    data.shape = "RECTANGLE"
    data.size = wh[0]
    data.size_y = wh[1]
    o = new(title, data)
    o.location = pos
    o.rotation_euler = (Vector(at) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def studio(k=1):
    def p(pos):
        return tuple(x * k for x in pos)

    light("Key", p((-270, 40, 380)), p((285, 380)), 165000 * k * k, "fff8ef")
    light("Edge", p((40, 330, 135)), p((430, 60)), 132000 * k * k, "e9f3ff")
    light("Strip", p((-310, -60, 65)), p((70, 290)), 56500 * k * k, "ffefe0")
    light("Kicker", p((300, -110, 200)), p((240, 70)), 102000 * k * k, "fcfbff")
    light("Bounce", p((15, -340, 50)), p((490, 200)), 39000 * k * k, "fffafa")


def pointcamera(pos, target=(0, 0, 0), zoom=70, roll=0, ortho=False):
    data = bpy.data.cameras.new("camera")
    cam = new("camera", data)
    cam.location = pos
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), radians(roll))
    ).to_euler()
    data.clip_end = 5000
    data.clip_start = 0.1
    if ortho:
        data.type = "ORTHO"
        data.ortho_scale = zoom
    else:
        data.lens = zoom
    scene.camera = cam
    return cam


def render(name, w=1050, h=940):
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.filepath = str(Path(name + ".png").resolve())
    bpy.ops.render.render(write_still=True)


def mat(name, h, metal=0, rough=0.36, noise=0):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    p = material.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = col(h)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if noise:
        nodes = material.node_tree.nodes
        go = material.node_tree.links.new
        tex = nodes.new("ShaderNodeTexCoord")
        m = nodes.new("ShaderNodeTexNoise")
        m.inputs["Scale"].default_value = 13
        m.inputs["Detail"].default_value = 2
        go(tex.outputs["Object"], m.inputs[0])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = noise
        bump.inputs["Distance"].default_value = 0.02
        go(m.outputs[0], bump.inputs["Height"])
        go(bump.outputs[0], p.inputs["Normal"])
    return material


black = mat("Black composite", "191a1e", 0.1, 0.38, 0.26)
poly = mat("PPS", "111215", 0.1, 0.35)
etch = mat("Etch", "8d9192", 0.25, 0.46)
ceramic = mat("Ceramic", "99755a", 0.18, 0.44)
rubber = mat("Gasket", "060608", 0, 0.65)
white = mat("Polyamide", "e7dfcf", 0, 0.35)
nickel = mat("Nickel", "a4a5a6", 0.94, 0.25)
steel = mat("Stainless", "71757d", 0.94, 0.26)
tin = mat("Tin", "ced1d2", 0.91, 0.23, 0.1)
alu = mat("Aluminium", "dadce2", 0.9, 0.3, 0.12)
brass = mat("ENIG", "ffb455", 0.94, 0.24)
copper = mat("Copper", "e97932", 0.86, 0.25)
orange = mat("Enamel", "ff5f0e", 0.3, 0.32)
# One batch per finish and edge radius. Normals stay flat on broad metal faces.
batch = defaultdict(lambda: [[], []])


def add(verts, faces, material, bevel):
    vv, ff = batch[(material, bevel)]
    start = len(vv)
    vv.extend(verts)
    ff.extend([[start + i for i in f] for f in faces])


def finish(label="Parts"):
    result = []
    for (material, bevel), (vv, ff) in batch.items():
        mesh = bpy.data.meshes.new(material.name)
        mesh.from_pydata(vv, [], ff)
        mesh.update()
        ob = new(label + "." + material.name, mesh)
        ob.data.materials.append(material)
        result.append(ob)
        if bevel:
            be = ob.modifiers.new("Micro bevel", "BEVEL")
            be.width = bevel
            be.segments = 3
            be.harden_normals = True
            be.use_clamp_overlap = False
            be.limit_method = "ANGLE"
            be.angle_limit = 0.48
            wn = ob.modifiers.new("Weighted", "WEIGHTED_NORMAL")
            wn.keep_sharp = True
    batch.clear()
    return result


def box(x, y, z, w, d, h, m, b=0, a=0):
    c = cos(a)
    s = sin(a)
    pts = [
        (x + u * w * c - v * d * s, y + u * w * s + v * d * c, z + l * h)
        for l in [0, 1]
        for u, v in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
    ]
    add(
        pts,
        [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
        m,
        min(b, h * 0.38, w * 0.4, d * 0.4),
    )


def spin(x, y, rz, m, n=80, b=0, arc=None):
    a, da = arc if arc else (0, tau)
    count = n + 1 if arc else n
    pts = [
        (x + r * cos(a + i * da / n), y + r * sin(a + i * da / n), z)
        for r, z in rz
        for i in range(count)
    ]
    faces = []
    for j in range(len(rz)):
        h = j * count
        t = ((j + 1) % len(rz)) * count
        for i in range(n):
            k = (i + 1) % count
            faces.append((h + i, h + k, t + k, t + i))
    if arc:
        faces.extend([list(range(0, len(pts), count)), list(range(len(pts) - 1, 0, -count))])
    add(pts, faces, m, b)


def ring(x, y, z, r, h, m, b=0, n=64, hole=0, arc=None):
    if hole or arc:
        spin(x, y, [(r, z), (r, z + h), (hole, z + h), (hole, z)], m, n, b, arc)
        return
    pts = [
        (x + r * cos(i * tau / n), y + r * sin(i * tau / n), k) for k in (z, z + h) for i in range(n)
    ]
    add(
        pts,
        [tuple(reversed(range(n))), tuple(range(n, n * 2))]
        + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        m,
        b,
    )


def textbody(string, x, y, z, size, m, angle=0):
    cu = bpy.data.curves.new("Etching", "FONT")
    cu.body = string
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = new("Etching", cu)
    ob.location = (x, y, z)
    ob.rotation_euler.z = angle
    ob.data.materials.append(m)
    return ob
