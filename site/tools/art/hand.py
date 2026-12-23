"""The opposed gripper from the main picture, holding a cup. Adapted from the earlier page's hand.py.
Usage: blender -b --factory-startup -P hand.py (set SIZE and PASSES)

The study models two independent fingertips, a lift carriage, a differential
slide, and a 60 x 80 mm block in section. Casings and depth are illustrative.
Run with Blender 4.5 LTS in a fresh directory. See README.md.
"""

import os, sys

sys.path.insert(0, os.path.dirname(__file__))
from studio import *
from mathutils import Vector
from math import radians

warm = mat("Pearl", "efefeb", 0.37, 0.26, 0.2)
ivory = mat("Clear anodized", "dcdcd8", 0.53, 0.26, 0.19)
enamel = mat("Coating", "b7bbbe", 0.7, 0.26, 0.08)
spark = mat("Indicator", "0a3cf0", 0.09, 0.26)
spark.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = col(
    "0a3cf0"
)
spark.node_tree.nodes["Principled BSDF"].inputs[
    "Emission Strength"
].default_value = 0.38
ink = mat("Graphite", "26282a", 0.51, 0.27, 0.1)
charcoal = mat("Slate", "414143", 0.66, 0.29, 0.09)
edge = mat("Edge", "a7adb2", 0.85, 0.17, 0.06)
pad = mat("Nitrile", "282729", 0.02, 0.5, 0.32)
anodized = mat("Anodized copper", "0a34e0", 0.63, 0.24, 0.24)
load = mat("Orange load", "0a34e0", 0.0, 0.16)
stripe = mat("Logo", "0a34e0", 0.2, 0.32)
printink = mat("Stamp", "fffee9", 0.02, 0.39)
printink.node_tree.nodes["Principled BSDF"].inputs[
    "Emission Color"
].default_value = col("fffbf4")
printink.node_tree.nodes["Principled BSDF"].inputs[
    "Emission Strength"
].default_value = 0.55
labels = mat("Letters", "383631", 0.36, 0.34)
sets = {}


def store(name):
    extras = list(set(scene.objects) - set(q for group in sets.values() for q in group))
    sets[name] = extras + finish(name)


def bolt(x, y, z, r=2):
    # socket cap, axis pointing out of the drawing
    def disk(radius, depth, h, material, n=32):
        pts = [
            (x + radius * cos(i * tau / n), y - v, z + radius * sin(i * tau / n))
            for v in (depth, depth + h)
            for i in range(n)
        ]
        add(
            pts,
            [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
            + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
            material,
            min(0.12, h * 0.36),
        )

    disk(r * 1.19, -0.10, 0.21, rubber)
    disk(r, 0.11, 0.37, edge)
    disk(r * 0.8, 0.48, 0.13, steel)
    disk(r * 0.45, 0.61, 0.15, poly, 6)


def face(x, y, z, r, material, h=0.4, n=64):
    pts = [
        (x + r * cos(i * tau / n), y - v, z + r * sin(i * tau / n))
        for v in (0, h)
        for i in range(n)
    ]
    add(
        pts,
        [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        material,
        min(0.14, h * 0.32),
    )


def profile(points, front, depth, material, width):
    # points in x,z on a plate facing the camera
    p = list(points)
    if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(p, p[1:] + p[:1])) < 0:
        p.reverse()
    n = len(p)
    pts = [(x, y, z) for y in (front + depth, front) for x, z in p]
    add(
        pts,
        [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        material,
        width,
    )


def cord(coords, r, material):
    cu = bpy.data.curves.new("Wire", "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = 18
    cu.bevel_depth = r
    cu.bevel_resolution = 5
    s = cu.splines.new("BEZIER")
    s.bezier_points.add(len(coords) - 1)
    for p, xyz in zip(s.bezier_points, coords):
        p.co = xyz
        p.handle_left_type = p.handle_right_type = "AUTO"
    ob = new("Wire", cu)
    ob.data.materials.append(material)


def marking(string, x, y, z, size, m):
    ob = textbody(string, x, y, z, size, m)
    ob.rotation_euler.x = radians(90)
    if font:
        ob.data.font = font
    return ob


font = None
if Path("display.ttf").exists():
    font = bpy.data.fonts.load(str(Path("display.ttf").resolve()))

# A wide test base, with a thin machined lip
box(0, 0, -11, 181, 95, 7, ink, 2.4)
box(0, 0, -6.2, 188, 100, 3.6, edge, 1.3)
box(0, 0, -3.9, 188, 100, 3.9, ivory, 1.4)
for s in (-1, 1):
    for v in (-1, 1):
        ring(s * 84, v * 40, 0, 2.5, 0.12, steel)
        ring(s * 84, v * 40, 0.12, 1.24, 0.1, ink, n=6)
    # corners of the target
    for sign in (-1, 1):
        box(s * 36, sign * 30, 0.01, 10, 0.65, 0.09, etch)
        box(s * 41, sign * 26, 0.01, 0.65, 8, 0.09, etch)
    for i in range(16):
        box(s * (50 + 2 * i), -18, 0, 0.25, 4 if i % 5 == 0 else 2.5, 0.04, etch)
store("base")
# Bridge and mounting tube
icon = os.getenv("ICON")
ring(0, 0, 141, 26, 34 if icon else 115, ivory, 1.8)
if icon:
    ring(0, 0, 174, 22, 1.5, steel, 0.45, hole=14)
    ring(0, 0, 174, 14, 1.65, ink, 0.18)
    for i in range(6):
        ring(
            18 * cos(i * tau / 6),
            18 * sin(i * tau / 6),
            175,
            1.5,
            0.6,
            black,
            0.15,
            n=6,
        )

for r, z, h, material in [
    (32, 138, 8, ink),
    (28, 146, 2, edge),
    (27, 148, 11, charcoal),
    (28, 159, 2.1, anodized),
    (28, 161.1, 7.8, ink),
    (26.3, 169, 3, edge),
]:
    ring(0, 0, z, r, h, material, 0.52)
for i in range(56):
    a = i * tau / 56
    box(26.92 * cos(a), 26.92 * sin(a), 149, 0.6, 0.8, 8, ink, 0.13, a)
box(0, 0, 103, 174, 55, 38, warm, 6)
box(0, 0, 98, 173, 54, 16, ink, 4.3)
box(0, 0, 100, 175, 54, 36, ivory, 5)
box(0, -3, 103, 176, 52, 33, warm, 5)
# Long dark insert and copper alignment bar
box(0, -28, 110, 159, 3, 19, ink, 1.05)
box(0, -29.6, 112, 155, 1, 15, black, 0.38)
box(0, -30.12, 118, 126, 0.35, 2, edge, 0.13)
for s in (-1, 1):
    for i in range(16):
        box(
            s * (20 + i * 2.5),
            -30.27,
            115,
            0.35,
            0.24,
            2 if i % 5 == 0 else 1.1,
            etch,
            0.07,
        )
    bolt(s * 74, -30.4, 119.4, 2.05)
    face(s * 66, -30.36, 119.4, 1.4, spark)
    for i in range(4):
        box(s * 87.88, -11 + i * 5.8, 112, 0.52, 2.4, 13, black, 0.17)
for s in (-1, 1):
    bolt(s * 80.5, -28.99, 128, 1.14)
    bolt(s * 80.5, -28.99, 110, 1.14)
    for i in range(5):
        box(s * (75 - i * 3.5), -29.1, 106.85, 1.35, 0.44, 2.54, charcoal, 0.21)
box(0, -30.6, 111, 37, 2, 17, charcoal, 0.72)
box(0, -31.65, 112, 35, 0.4, 15, ink, 0.14)
for i in range(2):
    x = -7.55 + 4.1 * i
    profile(
        [(x, 115.3), (x + 2.8, 115.3), (x + 6.6, 123.5), (x + 3.8, 123.5)],
        -32.04,
        0.21,
        spark,
        0,
    )
profile([(1, 115.3), (4, 115.3), (5.8, 118.3), (4.33, 121.2)], -32.04, 0.21, spark, 0)
# Bottom guide
box(0, 0, 95, 159, 40, 6, black, 1.4)
for y in (-15, 15):
    box(0, y, 91, 151, 7, 7, steel, 0.83)
store("bar")
# Parallel fingers with a mirrored milled cheek and a spring pad
for sign, name in [(-1, "left"), (1, "right")]:

    def pt(xz, y, w, m, b):
        profile([(x * sign, z) for x, z in xz], y, w, m, b)

    box(sign * 54, 0, 86, 34, 42, 11, edge, 1.28)
    for i in range(5):
        box(sign * (47 + i * 3.5), -21, 91, 1.26, 0.42, 3.2, ink, 0.14)
    box(sign * 54, 0, 82.5, 32, 39, 6, black, 1.26)
    box(sign * 54, 0, 81, 31, 38, 3, anodized, 0.62)
    pt(
        [(42, 83), (68, 83), (68, 41), (55, 18), (40, 18), (40, 56), (45, 63)],
        -13.2,
        27,
        ink,
        1.2,
    )
    pt(
        [
            (42, 83),
            (66, 83),
            (66, 42),
            (54, 20),
            (39, 20),
            (39, 55),
            (47, 65),
            (47, 72),
            (42, 75),
        ],
        -16.5,
        5.2,
        ivory,
        1.4,
    )
    pt(
        [(50, 71), (61, 71), (61, 44), (52, 28), (45, 28), (45, 52), (50, 60)],
        -16.84,
        1.3,
        enamel,
        0.31,
    )
    pt(
        [(53, 64), (58, 64), (58, 47), (50, 34), (48, 34), (48, 48), (53, 58)],
        -17.07,
        1.1,
        charcoal,
        0.2,
    )
    # Sensor pack, flexure, contact pads
    box(sign * 39, 0, 21.2, 8, 31, 36, anodized, 1.2)
    box(sign * 36, 0, 18, 4.5, 33, 44, black, 1.2)
    box(sign * 32.6, 0, 18.2, 4.8, 31.8, 43.6, pad, 0.87)
    for i in range(12):
        box(30.15 * sign, 0, 19.8 + i * 3.43, 0.65, 30.8, 1.4, rubber, 0.2)
    for i in range(6):
        box(sign * 36, -16.69, 23.9 + i * 5.8, 2.7, 0.35, 0.5, etch, 0.09)
    for x, z, r in [(48, 77, 1.68), (60, 77, 1.68), (48, 25.6, 1.64)]:
        bolt(sign * x, -16.54, z, r)
    face(sign * 57.2, -17.1, 50, 5.1, ink, 0.52)
    face(sign * 57.2, -17.62, 50, 4.05, edge, 0.78)
    bolt(sign * 57.2, -18.4, 50, 2.66)
    # independent sensor wire and strain relief
    cord(
        [
            (sign * x, -2, z)
            for x, z in [(65, 91), (76, 87), (80, 70), (73, 49), (66, 47)]
        ],
        1.8,
        black,
    )
    cord(
        [
            (sign * x, -4, z)
            for x, z in [(65, 91), (76, 87), (80, 70), (73, 49), (66, 47)]
        ],
        0.88,
        anodized,
    )
    for z in (67.2, 69.5):
        ring(79.75 * sign, -2.3, z, 2.92, 1.35, steel, 0.24)
    box(68 * sign, -3, 44, 4, 10, 7, steel, 0.86)
    box(68 * sign, -3, 45, 5.2, 9, 5, black, 0.86)
    store(name)
# A mug, turned on a lathe, with its handle toward the viewer
cup = [(0, 0.6), (24, 0.6), (25.5, 0), (27, 0), (29.2, 1.6), (30, 5), (30, 79), (29.5, 80.6), (28.6, 81.2), (27.6, 80.6), (27.2, 79), (27.2, 8), (25, 5), (0, 5)]
spin(0, 0, cup, load, 160)
ha = radians(-117)
def grip(r, z):
    return (r * cos(ha), r * sin(ha), z)
cord([grip(28.5, 66), grip(37, 67.5), grip(46, 62), grip(49, 48), grip(46, 32), grip(38, 20.5), grip(28.5, 16)], 4.1, load)
store("load")
for o in sets["load"]:
    if o.type == "MESH":
        for f_ in o.data.polygons:
            f_.use_smooth = True
# Front-right camera, standard working scale on a 224 mm square
az = radians(24 if icon else 16)
el = radians(20 if icon else 10)
f = 850
pointcamera(
    (sin(az) * cos(el) * f, -cos(az) * cos(el) * f, 87 + sin(el) * f),
    (0, 0, 87),
    224,
    0,
    True,
)
light("Large softbox", (-199, -149, 305), (255, 236), 123000, "fff7eb", (0, 0, 73))
light("Side", (280, 53, 203), (190, 275), 57400, "eef6ff", (0, 0, 78))
light("White flag", (11, -365, 105), (435, 160), 45300, "ffffff", (0, 0, 74))
light("Banner", (-365, -215, 148), (86, 278), 57000, "ffffff", (0, 0, 73))
light("Top", (15, 187, 253), (240, 142), 80000, "fff4df", (0, 0, 56))
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.38
scene.view_settings.exposure = float(os.getenv("EXPOSURE", ".85"))
side = int(os.getenv("SIZE", "860"))
for passname in ["icon"] if icon else os.getenv("PASSES", "all").split(","):
    for group, objects in sets.items():
        for ob in objects:
            ob.visible_camera = (
                group != "base" if icon else (passname == "all" or passname == group)
            )
            cast = (
                passname in ["icon", "all"]
                or passname == group
                or (passname == "load" and group in ["base", "bar"])
                or (passname in ("left", "right") and group == "bar")
            )
            ob.visible_shadow = cast
            ob.visible_glossy = cast
            ob.visible_diffuse = cast
    render("hand-" + passname, side, side)
