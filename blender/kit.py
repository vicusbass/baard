"""Baard Kolstad's Drumeo kit, in the studio. Needs Blender 5.3 or later.

    Blender -b --factory-startup --python blender/kit.py -- --view hero --out hero.png --width 3840 --samples 160
    Blender -b --factory-startup --python blender/kit.py -- --view plan --out plan.png
    Blender -b --factory-startup --python blender/kit.py -- --frames 48 --out turn/ --width 1280
    Blender -b --factory-startup --python blender/kit.py -- --hits src/assets/kit/hits.json
    Blender -b --factory-startup --python blender/kit.py -- --blend blender/kit.blend

What the page needs after a change, from the project folder:
    seat.jpg   the "hero" render at 3840x2160, cropped: magick hero.png -crop 3072x1728+384+20 +repage -quality 90 seat.jpg
    front.jpg  --view front --width 2800
    hits.json  the --hits command above
    turn.mp4   ffmpeg -framerate 30 -i turn/%03d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
               -c:v libx264 -preset slow -crf 23 -colorspace bt709 -color_primaries bt709 -color_trc bt709
               -movflags +faststart -an turn.mp4
    turn-back.mp4  the same, with "reverse," at the start of -vf

Text is set in Brush Script and Arial Narrow where the Mac has them, otherwise in League Gothic.

Views: "hero" (above and behind the throne, with room around the kit), "seat" (the middle 80% of it, for the page),
"front", and "plan" (straight down, no perspective).
--hits writes the outline of every drum and cymbal in "seat" and "front", for the buttons on the page.
--check lists parts that run into each other and how much room each view leaves around the kit.

Sizes come from Drumeo's gear list. Positions and tilts were solved from five camera angles of the session
(the stills in Baard-Kolstad-3D-References.zip and the two videos they come from), using the known diameters.

Everything here is in inches and is scaled to metres at the end. +X is the drummer's right, +Y the audience.
"""

import argparse
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = argparse.ArgumentParser()
args.add_argument("--view", default="hero", choices=("hero", "seat", "front", "plan"))
args.add_argument("--camera", help="JSON file with a 4x4 'matrix' in inches and a 'lens', instead of --view")
args.add_argument("--out")
args.add_argument("--hits")
args.add_argument("--blend")
args.add_argument("--check", action="store_true")
args.add_argument("--frames", type=int, default=0)
args.add_argument("--first", type=int, default=1)
args.add_argument("--last", type=int, default=0)
args.add_argument("--crop", type=float, nargs=4, help="left right bottom top, 0 to 1")
args.add_argument("--width", type=int, default=1200)
args.add_argument("--samples", type=int, default=48)
args = args.parse_args(sys.argv[sys.argv.index("--") + 1 :])

INCH = 0.0254
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
UP = Vector((0, 0, 1))


# --- Materials -------------------------------------------------------------------------------


class Nodes:
    """A short way to write shader nodes: n("TexNoise", Scale=3, Vector=other)."""

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.tree = self.mat.node_tree
        self.shader = self.tree.nodes["Principled BSDF"]
        self.coords = self("VectorMath", operation="SCALE", _0=self("TexCoord").outputs["Object"], Scale=1 / INCH).outputs[0]

    def __call__(self, kind, **inputs):
        node = self.tree.nodes.new("ShaderNode" + kind)
        for key, value in inputs.items():
            if key[0] != "_" and hasattr(node, key):
                setattr(node, key, value)
        for key, value in inputs.items():
            if key[0] == "_" or not hasattr(node, key):
                self.set(node.inputs[int(key[1:]) if key[0] == "_" else key.replace("_", " ")], value)
        return node

    def set(self, socket, value):
        if isinstance(value, bpy.types.Node):
            value = value.outputs[0]
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = (*value, 1) if socket.type == "RGBA" and len(value) == 3 else value

    def surface(self, **inputs):
        for key, value in inputs.items():
            self.set(self.shader.inputs[key.replace("_", " ")], value)

    def ramp(self, value, *stops):
        node = self("ValToRGB", Fac=value)
        elements = node.color_ramp.elements
        while len(elements) < len(stops):
            elements.new(0.5)
        for element, (at, color) in zip(elements, stops):
            element.position = at
            element.color = (*color, 1) if isinstance(color, tuple) else (color, color, color, 1)
        return node

    def mapped(self, scale, vector=None):
        return self("Mapping", Vector=vector or self.coords, Scale=scale)

    def math(self, operation, a, b=0.0):
        return self("Math", operation=operation, _0=a, _1=b)

    def radius(self):
        flat = self("VectorMath", operation="MULTIPLY", _0=self.coords, _1=(1, 1, 0))
        return self("VectorMath", operation="LENGTH", _0=flat).outputs["Value"]

    def bump(self, height, strength, distance, normal=None):
        node = self("Bump", Height=height, Strength=strength, Distance=distance * INCH)
        if normal:
            self.set(node.inputs["Normal"], normal)
        return node

    def finish(self, shader):
        self.set(next(n for n in self.tree.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"], shader)


def plain(name, color, metallic=0.0, roughness=0.5, **inputs):
    n = Nodes(name)
    n.surface(Base_Color=color, Metallic=metallic, Roughness=roughness, **inputs)
    return n.mat


def maple(name, light, dark, roughness, coat):
    n = Nodes(name)
    grain = n("TexNoise", Vector=n.mapped((0.10, 0.10, 3.0)), Scale=1.6, Detail=8, Distortion=0.5)
    pores = n("TexNoise", Vector=n.mapped((0.35, 0.35, 22)), Scale=1.4, Detail=3)
    color = n.ramp(grain, (0.33, dark), (0.62, light))
    fine = n("MixRGB", blend_type="MULTIPLY", Fac=0.35, Color1=color, Color2=n.ramp(pores, (0.36, 0.62), (0.56, 1.0)))
    n.surface(Base_Color=fine, Roughness=roughness, Coat_Weight=coat, Coat_Roughness=0.22)
    return n.mat


def bronze(name, color, bell, bell_radius, roughness=0.17, fan=0.90, waves=0.22, dents=0.40, clouds=0.35, dark=(0.52, 0.47, 0.40), pits=0.0, crackle=0.0):
    """Hammered, lathed metal. The turned surface fans the lights out from the bell: `fan` is how strongly.

    `waves` and `dents` are the hammering, `pits` the dark marks on raw bronze, `crackle` the worn finish near a rim.
    """
    n = Nodes(name)
    r = n.radius()
    lathe_lines = n("TexNoise", noise_dimensions="1D", W=r, Scale=7.5, Detail=4)
    bands = n("TexNoise", noise_dimensions="1D", W=r, Scale=1.1, Detail=3)
    cloud = n("TexNoise", Vector=n.coords, Scale=0.33, Detail=5, Distortion=0.6)
    shade = tuple(c * k for c, k in zip(color, dark))
    tone = n.ramp(n("MixRGB", Fac=clouds, Color1=bands, Color2=cloud), (0.30, shade), (0.56, color))
    rough = n("MapRange", Value=cloud, _1=0.3, _2=0.7, _3=roughness + 0.14 * clouds, _4=roughness - 0.09 * clouds)
    cells = n("TexVoronoi", feature="SMOOTH_F1", Vector=n("VectorMath", operation="ADD", _0=n.coords, _1=n("TexNoise", Vector=n.coords, Scale=0.8).outputs["Color"]), Scale=1.25, Smoothness=0.8)
    if pits:  # small hammer marks, and dark streaks running out from the bell
        spots = n("TexVoronoi", feature="F1", Vector=n.coords, Scale=2.3)
        way = n("VectorMath", operation="NORMALIZE", _0=n("VectorMath", operation="MULTIPLY", _0=n.coords, _1=(1, 1, 0)))
        along = n("VectorMath", operation="ADD", _0=n("VectorMath", operation="SCALE", _0=way, Scale=9.0), _1=n("VectorMath", operation="SCALE", _0=n.coords, Scale=0.35))
        streaks = n.ramp(n("TexNoise", Vector=along, Scale=1.0, Detail=5), (0.54, 0.0), (0.72, 1.0))
        inner = n("MapRange", Value=r, _1=bell_radius, _2=bell_radius * 3.6, _3=0.75, _4=0.0)
        marks = n("Math", operation="MAXIMUM", _0=n.ramp(spots.outputs["Distance"], (0.10, 0.55), (0.20, 0.0)), _1=n.math("MULTIPLY", streaks, inner))
        tone = n("MixRGB", Fac=n.math("MULTIPLY", marks, pits), Color1=tone, Color2=tuple(c * 0.22 for c in color))
    if crackle:
        flakes = n("TexNoise", Vector=n.coords, Scale=0.75, Detail=12, Roughness=0.70)
        outer = n("MapRange", Value=r, _1=bell_radius * 1.6, _2=bell_radius * 3.9, _3=-0.16, _4=0.06)
        worn = n.math("MULTIPLY", n.ramp(n.math("ADD", flakes, outer), (0.54, 0.0), (0.64, 1.0)), crackle)
        tone = n("MixRGB", Fac=worn, Color1=tone, Color2=(0.50, 0.42, 0.30))
        rough = n("Mix", data_type="FLOAT", Factor=worn, _2=rough, _3=0.40)
    on_bell = n.math("LESS_THAN", r, bell_radius)
    n.surface(Base_Color=n("MixRGB", Fac=on_bell, Color1=tone, Color2=bell), Metallic=1.0)
    n.surface(Roughness=rough, Anisotropic=fan, Anisotropic_Rotation=0.25, Tangent=n("Tangent", direction_type="RADIAL", axis="Z"))
    normal = n.bump(n("TexNoise", Vector=n.coords, Scale=0.28, Detail=1), waves, 0.10)
    normal = n.bump(cells, dents, 0.032, normal)
    n.surface(Normal=n.bump(lathe_lines, 0.25, 0.006, normal))
    return n.mat


def clear_head(name, wear, tint=(0.93, 0.93, 0.92)):
    """Clear plastic: see-through, shiny at a glance, and scuffed where the sticks land."""
    n = Nodes(name)
    film = n("MixShader", Fac=n.math("ADD", n("Fresnel", IOR=1.5), 0.02), _1=n("BsdfTransparent", Color=tint), _2=n("BsdfGlossy", Color=(1, 1, 1), Roughness=0.10, Normal=n.bump(n("TexNoise", Vector=n.coords, Scale=0.45, Detail=2), 0.35, 0.09)))
    specks = n("TexNoise", Vector=n.mapped((1, 0.30, 1), n("VectorRotate", rotation_type="Z_AXIS", Vector=n.coords, Angle=0.6)), Scale=8.5, Detail=5)
    spread = n("MapRange", Value=n.radius(), _1=0.4, _2=wear, _3=0.10, _4=-0.03)
    marks = n.ramp(n.math("ADD", specks, spread), (0.66, 0.0), (0.76, 0.42))
    n.finish(n("MixShader", Fac=marks, _1=film, _2=n("BsdfDiffuse", Color=(0.75, 0.75, 0.73))))
    return n.mat


def rug():
    n = Nodes("Distressed rug")
    shapes = n("TexNoise", Vector=n.mapped((0.060, 0.085, 1)), Scale=1.0, Detail=12, Roughness=0.74, Distortion=0.25)
    threads = n("TexNoise", Vector=n.mapped((0.13, 1.7, 1)), Scale=1.0, Detail=5, Roughness=0.7)
    warp = n("TexNoise", Vector=n.mapped((1.5, 0.30, 1)), Scale=1.0, Detail=4, Roughness=0.7)
    mixed = n.math("ADD", n.math("MULTIPLY", shapes, 0.62), n.math("ADD", n.math("MULTIPLY", threads, 0.28), n.math("MULTIPLY", warp, 0.10)))
    color = n.ramp(mixed, (0.445, (0.020, 0.021, 0.023)), (0.482, (0.062, 0.063, 0.065)), (0.515, (0.145, 0.143, 0.136)), (0.565, (0.340, 0.322, 0.285)))
    pile = n("TexNoise", Vector=n.coords, Scale=9, Detail=3)
    n.surface(Base_Color=color, Roughness=0.95, Specular_IOR_Level=0.12, Normal=n.bump(n.math("ADD", pile, mixed), 0.7, 0.12))
    return n.mat


def planks():
    n = Nodes("Wood floor")
    turned = n("VectorRotate", rotation_type="Z_AXIS", Vector=n.coords, Angle=math.radians(38))
    boards = n("TexBrick", Vector=turned, Color1=(0.25, 0.25, 0.25), Color2=(0.75, 0.75, 0.75), Mortar=(0, 0, 0), Scale=1.0, Mortar_Size=0.05, Brick_Width=58, Row_Height=6.5, offset=0.37)
    shifted = n("VectorMath", operation="ADD", _0=turned, _1=n("VectorMath", operation="SCALE", _0=boards.outputs["Color"], Scale=90))
    grain = n("TexNoise", Vector=n.mapped((0.022, 0.75, 1), shifted.outputs[0]), Scale=1.0, Detail=12, Roughness=0.62, Distortion=0.35)
    wood = n.ramp(grain, (0.25, (0.050, 0.034, 0.023)), (0.75, (0.112, 0.080, 0.055)))
    tone = n("MixRGB", blend_type="MULTIPLY", Fac=0.7, Color1=wood, Color2=n.ramp(boards.outputs["Color"], (0.0, 0.06), (0.24, 0.78), (0.76, 1.05)))
    n.surface(Base_Color=tone, Roughness=0.42, Normal=n.bump(boards.outputs["Color"], 0.2, 0.03))
    return n.mat


def blockwork():
    n = Nodes("Grey wall")
    flat = n("CombineXYZ", X=n.math("ADD", n("SeparateXYZ", Vector=n.coords).outputs[0], n("SeparateXYZ", Vector=n.coords).outputs[1]), Y=n("SeparateXYZ", Vector=n.coords).outputs[2])
    blocks = n("TexBrick", Vector=flat, Color1=(0.20, 0.195, 0.185), Color2=(0.25, 0.245, 0.235), Mortar=(0.01, 0.01, 0.01), Scale=1.0, Mortar_Size=0.32, Brick_Width=50, Row_Height=22)
    n.surface(Base_Color=blocks.outputs["Color"], Roughness=0.85, Normal=n.bump(n("TexNoise", Vector=n.coords, Scale=0.8, Detail=8), 0.25, 0.08))
    return n.mat


def glow(name, color, strength):
    n = Nodes(name)
    n.finish(n("Emission", Color=color, Strength=strength))
    return n.mat


MAPLE = maple("Maple, satin", (0.70, 0.455, 0.215), (0.53, 0.305, 0.125), 0.36, 0.25)
INSIDE = maple("Maple, inside the shell", (0.44, 0.225, 0.105), (0.27, 0.125, 0.055), 0.55, 0.0)
HOOP = maple("Maple hoop", (0.62, 0.36, 0.145), (0.45, 0.225, 0.08), 0.32, 0.35)
CHROME = plain("Chrome", (0.80, 0.81, 0.83), 1.0, 0.085)
STEEL = plain("Brushed steel", (0.50, 0.51, 0.53), 1.0, 0.30)
BRASS_DARK = plain("Brass shell, dark", (0.24, 0.17, 0.085), 1.0, 0.20)
BRASS = plain("Brass shell", (0.78, 0.54, 0.22), 1.0, 0.17)
COATED = plain("Coated head", (0.79, 0.79, 0.77), 0.0, 0.60)
CLEAR = clear_head("Clear head", 4.6)
CLEAR_UNDER = clear_head("Clear head, underneath", 0.5)
BLACK = plain("Black plastic", (0.012, 0.012, 0.013), 0.0, 0.42)
RUBBER = plain("Rubber", (0.014, 0.014, 0.015), 0.0, 0.80)
FELT = plain("Black felt", (0.016, 0.016, 0.017), 0.0, 0.95)
VINYL = plain("Throne vinyl", (0.018, 0.018, 0.019), 0.0, 0.48)
INK = plain("Ink", (0.010, 0.010, 0.011), 0.0, 0.55)
PATCH = plain("White patch", (0.86, 0.86, 0.85), 0.0, 0.45)
BLUE = plain("Blue damper", (0.015, 0.20, 0.36), 0.0, 0.40)
GRILLE = plain("Mic grille", (0.055, 0.055, 0.06), 1.0, 0.42)
STICK = maple("Hickory stick", (0.80, 0.60, 0.36), (0.68, 0.46, 0.24), 0.42, 0.2)
FOAM = plain("Acoustic panel", (0.010, 0.010, 0.011), 0.0, 0.96)

n = Nodes("Kick front head")  # pale and a little see-through
n.finish(n("MixShader", Fac=0.32, _1=n("BsdfPrincipled", Base_Color=(0.50, 0.49, 0.47), Roughness=0.42), _2=n("BsdfTranslucent", Color=(0.70, 0.66, 0.58))))
KICK_FRONT = n.mat


# --- Building --------------------------------------------------------------------------------


collections = {}
pieces = {}  # id -> points around the outside, for the hit areas and the framing
loose = []  # parts made since the last join()


def collection(name, parent=None):
    if name not in collections:
        collections[name] = bpy.data.collections.new(name)
        (collections[parent] if parent else scene.collection).children.link(collections[name])
    return collections[name]


for name in ("Drums", "Cymbals", "Hardware", "Microphones", "Studio", "Lights and cameras"):
    collection(name)
collection("Hi-hat pair", "Cymbals")
collection("Center stack", "Cymbals")


def add(bm, mat, matrix, sharp=35):
    mesh = bpy.data.meshes.new("part")
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(sharp))
    obj = bpy.data.objects.new("part", mesh)
    obj.matrix_world = matrix
    scene.collection.objects.link(obj)
    loose.append(obj)
    return obj


def join(name, where):
    """Everything made since the last join becomes one named object, with its origin on the first part."""
    root, parts = loose[0], loose[:]
    loose.clear()
    if len(parts) > 1:
        bpy.context.view_layer.update()
        with bpy.context.temp_override(active_object=root, object=root, selected_objects=parts, selected_editable_objects=parts):
            bpy.ops.object.join()
    root.name = root.data.name = name
    scene.collection.objects.unlink(root)
    collection(where).objects.link(root)
    return root


def lathe(profile, mat, matrix, steps=96, closed=False, sharp=35):
    """Spin a list of (radius, height) points around Z."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in (2 * math.pi * i / steps for i in range(steps))])
    pairs = list(zip(rings, rings[1:]))
    if closed:
        pairs.append((rings[-1], rings[0]))
    for a, b in pairs:
        for i in range(steps):
            j = (i + 1) % steps
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], b[0], a[j]))
            else:
                bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return add(bm, mat, matrix, sharp)


def frame(at, normal=UP, spin=0.0):
    """A place whose Z axis follows `normal` and whose X axis stays as close to the world's as it can."""
    z = Vector(normal).normalized()
    side = Vector((1, 0, 0)) if abs(z.x) < 0.9 else Vector((0, 1, 0))
    y = z.cross(side).normalized()
    x = y.cross(z)
    return Matrix.Translation(at) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(spin, 4, "Z")


def tube(a, b, radius, mat=CHROME, end=None, steps=20):
    a, b = Vector(a), Vector(b)
    axis = b - a
    h, end = axis.length, radius if end is None else end
    e = min(radius * 0.25, h * 0.2)
    return lathe([(0, 0), (radius - e, 0), (radius, e), (end, h - e), (end - e, h), (0, h)], mat, frame(a, axis), steps)


def ball(at, radius, mat=CHROME, stretch=(1, 1, 1), matrix=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=radius, matrix=Matrix.Diagonal((*stretch, 1)))
    return add(bm, mat, (matrix or Matrix.Identity(4)) @ Matrix.Translation(at))


def block(size, mat, matrix, bevel=0.1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1)))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * 0.4), segments=3, affect="EDGES", profile=0.5)
    return add(bm, mat, matrix)


def lettering(text, size, matrix, fonts, lift=lambda x, y: 0.0, weight=0.0):
    curve = bpy.data.curves.new(text, "FONT")
    path = next((p for p in fonts if Path(p).exists()), None)
    if path:
        curve.font = bpy.data.fonts.load(str(path))
    curve.body, curve.size, curve.align_x, curve.align_y, curve.offset = text, size, "CENTER", "CENTER", weight
    obj = bpy.data.objects.new(text, curve)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj)
    mesh.materials.clear()
    mesh.materials.append(INK)
    for v in mesh.vertices:
        v.co.z = lift(v.co.x, v.co.y)
    made = bpy.data.objects.new("part", mesh)
    made.matrix_world = matrix
    scene.collection.objects.link(made)
    loose.append(made)


SCRIPT = ("/System/Library/Fonts/Supplemental/Brush Script.ttf", Path(__file__).with_name("league-gothic.ttf"))
SANS = ("/System/Library/Fonts/Supplemental/Arial Narrow Bold Italic.ttf", Path(__file__).with_name("league-gothic.ttf"))


def outline(name, matrix, rings):
    pieces[name] = [matrix @ Vector((r * math.cos(a), r * math.sin(a), z)) for r, z in rings for a in (2 * math.pi * i / 48 for i in range(48))]


# --- Drums -----------------------------------------------------------------------------------

LIP = 0.36  # how far the metal hoop stands above the head


def metal_hoop(r, z, s, m):
    profile = [(r + 0.06, z - s * 0.55), (r + 0.62, z - s * 0.55), (r + 0.64, z - s * 0.40), (r + 0.30, z - s * 0.36), (r + 0.27, z + s * 0.20), (r + 0.40, z + s * 0.28), (r + 0.40, z + s * LIP), (r + 0.16, z + s * LIP), (r + 0.10, z + s * 0.20)]
    lathe(profile, CHROME, m, 128, closed=True, sharp=50)


def drum(title, name, diameter, depth, at, normal=UP, lugs=6, shell=MAPLE, head="clear", spin=0.0, badge=None):
    """`at` is the middle of the top rim. Returns the frame that sits there."""
    r, m = diameter / 2, frame(at, normal)
    top, bottom = -LIP, -LIP - depth
    outline(name, m, [(r + 0.5, 0), (r + 0.5, bottom - LIP)])
    lathe([(r, top - 0.06), (r, bottom + 0.06), (r - 0.05, bottom)], shell, m, 160)
    lathe([(r - 0.05, top), (r - 0.28, top - 0.18), (r - 0.28, bottom + 0.18), (r - 0.05, bottom)], INSIDE if shell == MAPLE else shell, m, 160)
    lathe([(0, top + 0.02), (r - 0.25, top + 0.02), (r + 0.05, top - 0.02), (r + 0.08, top - 0.3)], COATED if head == "coated" else CLEAR, m, 128, sharp=60)
    lathe([(0, bottom - 0.02), (r - 0.25, bottom - 0.02), (r + 0.05, bottom + 0.02), (r + 0.08, bottom + 0.3)], CLEAR_UNDER, m, 128, sharp=60)
    metal_hoop(r, top, 1, m)
    metal_hoop(r, bottom, -1, m)
    for i in range(lugs):
        side = m @ Matrix.Rotation(spin + 2 * math.pi * i / lugs, 4, "Z")
        rod = r + 0.50
        if depth > 7:
            for end, s in ((top, 1), (bottom, -1)):
                low = end - s * 2.6
                tube(side @ Vector((rod, 0, end + s * 0.42)), side @ Vector((rod, 0, low)), 0.10, steps=10)
                tube(side @ Vector((rod, 0, end + s * 0.30)), side @ Vector((rod, 0, end + s * 0.62)), 0.19, steps=8)
                ball((rod - 0.10, 0, low - s * 0.25), 1, CHROME, (0.34, 0.36, 0.95), side)
                ball((r + 0.05, 0, low - s * 0.25), 1, CHROME, (0.30, 0.24, 0.70), side)
        else:
            tube(side @ Vector((rod, 0, top + 0.62)), side @ Vector((rod, 0, bottom - 0.62)), 0.10, steps=10)
            for end, s in ((top, 1), (bottom, -1)):
                tube(side @ Vector((rod, 0, end + s * 0.30)), side @ Vector((rod, 0, end + s * 0.62)), 0.19, steps=8)
            half = max(depth / 2 - 0.85, 0.45)
            ball((rod - 0.06, 0, (top + bottom) / 2), 1, CHROME, (0.30, 0.32, half), side)
            ball((r + 0.05, 0, (top + bottom) / 2), 1, CHROME, (0.28, 0.20, half * 0.7), side)
    if badge is not None:
        plate = m @ Matrix.Rotation(badge, 4, "Z") @ Matrix.Translation((r - 0.01, 0, top - min(3.2, depth / 2))) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Diagonal((0.55, 1, 1, 1))
        lathe([(0, 0.09), (0.90, 0.09), (0.98, 0)], BLACK, plate, 40)
        lathe([(0.90, 0.08), (0.94, 0.11), (1.0, 0.08), (1.0, 0)], CHROME, plate, 40)
    join(title, "Drums")
    return m


def snare(title, name, diameter, depth, at, normal, shell, stand_turn, throw, badge):
    m = drum(title, name, diameter, depth, at, normal, 10, shell, "coated", 0.15, badge)
    r, bottom = diameter / 2, -LIP - depth
    # Strainer, butt end and the wires underneath.
    for angle, height in ((throw, 1.6), (throw + math.pi, 1.0)):
        side = m @ Matrix.Rotation(angle, 4, "Z")
        block((0.55, 1.15, min(height, depth * 0.5)), CHROME, side @ Matrix.Translation((r + 0.35, 0, -LIP - depth / 2)), 0.12)
        if height > 1.2:
            tube(side @ Vector((r + 0.7, 0, -LIP - depth / 2)), side @ Vector((r + 1.25, 0, -LIP - depth / 2 + 1.5)), 0.13)
    along = m @ Matrix.Rotation(throw, 4, "Z")
    for i in range(20):
        y = (i - 9.5) * 0.085
        tube(along @ Vector((-r + 1.2, y, bottom - 0.10)), along @ Vector((r - 1.2, y, bottom - 0.10)), 0.022, STEEL, steps=6)
    for s in (1, -1):
        block((0.5, 1.9, 0.10), CHROME, along @ Matrix.Translation((s * (r - 1.0), 0, bottom - 0.11)), 0.03)
    join(f"{title}, strainer and wires", "Drums")
    # A basket stand: post, three arms and three legs.
    under = m @ Vector((0, 0, bottom - LIP))
    x, y = under.x, under.y
    tube((x, y, 1.6), (x, y, under.z - 2.6), 0.42)
    tripod(x, y, 7.6, 7.2, stand_turn)
    ball((x, y, under.z - 2.6), 0.75)
    for i in range(3):
        a = stand_turn + math.pi / 3 + 2 * math.pi * i / 3
        rim = m @ Vector(((r + 0.75) * math.cos(a), (r + 0.75) * math.sin(a), bottom - LIP - 0.18))
        tube((x, y, under.z - 2.6), rim, 0.24)
        tube(rim, m @ Vector(((r + 0.85) * math.cos(a), (r + 0.85) * math.sin(a), bottom - LIP + 1.0)), 0.30, RUBBER)
    join(f"{title}, stand", "Hardware")
    return m


def kick(at, facing):
    """`at` is the middle of the front head. The frame's Z axis points at the audience, its Y axis up."""
    r, depth = 11, 16
    z = Vector(facing).normalized()
    m = Matrix.Translation(at) @ Matrix((UP.cross(z), UP, z)).transposed().to_4x4()
    outline("kick", m, [(r + 0.6, 0.8), (r + 0.6, -depth - 0.8)])
    lathe([(r, -0.05), (r, -depth + 0.05)], MAPLE, m, 192)
    lathe([(r - 0.05, 0), (r - 0.3, -0.2), (r - 0.3, -depth + 0.2), (r - 0.05, -depth)], INSIDE, m, 192)
    lathe([(0, 0.05), (r - 0.3, 0.05), (r + 0.05, 0)], KICK_FRONT, m, 160)
    lathe([(0, -depth - 0.05), (r - 0.3, -depth - 0.05), (r + 0.05, -depth)], CLEAR_UNDER, m, 160)
    for z in (0.02, -depth - 0.02):
        lathe([(r + 0.04, z - 0.72), (r + 0.48, z - 0.68), (r + 0.48, z + 0.68), (r + 0.40, z + 0.76), (r + 0.12, z + 0.76), (r + 0.04, z + 0.68)], HOOP, m, 192, closed=True)
        s = 1 if z > 0 else -1
        lathe([(r - 0.32, z + s * 0.07), (r - 0.16, z + s * 0.10), (r + 0.04, z + s * 0.07)], BLACK, m, 160)
    for i in range(10):
        side = m @ Matrix.Rotation(2 * math.pi * (i + 0.5) / 10, 4, "Z")
        for z, s in ((0, 1), (-depth, -1)):
            block((0.34, 0.80, 1.75), BLACK, side @ Matrix.Translation((r + 0.62, 0, z + s * 0.02)), 0.14)
            tube(side @ Vector((r + 0.72, 0, z + s * 0.5)), side @ Vector((r + 0.72, 0, z - s * 3.4)), 0.12, steps=10)
            ball((r + 0.50, 0, z - s * 3.7), 1, CHROME, (0.42, 0.42, 1.0), side)
            ball((r + 0.05, 0, z - s * 3.7), 1, CHROME, (0.30, 0.28, 0.75), side)
    lettering("Pearl", 3.7, m @ Matrix.Translation((0, 6.7, 0.075)), SCRIPT, weight=0.02)
    block((3.3, 0.10, 0.012), INK, m @ Matrix.Translation((0.5, 5.35, 0.075)), 0)
    for s in (1, -1):  # where the beaters land
        lathe([(0, -0.02), (1.42, -0.02), (1.45, 0.02)], PATCH, m @ Matrix.Translation((s * 1.5, 0, -depth - 0.06)), 48)
    plate = m @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((r - 0.01, 0, -5)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Diagonal((1, 0.55, 1, 1))
    lathe([(0, 0.09), (0.95, 0.09), (1.05, 0)], BLACK, plate, 40)
    join("Kick 22x16", "Drums")
    for s in (1, -1):
        hold = m @ Vector((s * (r - 1.6), -6.6, -3.2))
        foot = m @ Vector((s * (r + 3.2), -r - 0.2, 0.6))
        tube(hold, foot, 0.32)
        tube(foot, foot + (foot - hold).normalized() * 0.7, 0.45, RUBBER, 0.15)
        block((1.2, 1.2, 2.0), CHROME, m @ Matrix.Translation((s * (r - 1.45), -6.5, -3.2)), 0.2)
    join("Kick spurs", "Hardware")
    return m


# --- Cymbals ---------------------------------------------------------------------------------


def cymbal(title, name, diameter, edge, normal, mat, height, where="Cymbals", bell=0.20, lip=0.0, lip_at=0.80, holes=(), mark=None, thick=0.05, flip=False, curl=1.45, crimp=0):
    """`edge` is the middle of the rim's plane. The origin ends up in the mounting hole, so the plate can swing."""
    r, z = diameter / 2, Vector(normal).normalized()
    hole = Vector(edge) + z * height
    m = frame(hole, z)
    rb, hb = r * bell, height * 0.50

    def surface(d):
        if d < rb:
            return -hb * math.sin(d / rb * math.pi / 2) ** 2.4  # a dome that runs out softly into the bow
        t = (d - rb) / (r - rb)
        drop = -hb - (height - hb) * t**curl
        if lip and d > r * lip_at:
            k = (lip_at * r - rb) / (r - rb)
            t = (d - r * lip_at) / (r * (1 - lip_at))
            drop = -hb - (height - hb) * k**curl + lip * t * t * (3 - 2 * t)
        return drop

    if name:
        outline(name, m, [(r, surface(r)), (rb * 0.5, 0.9)])
    steps = [0.22 + (rb - 0.22) * i / 10 for i in range(10)] + [rb + (r - rb) * i / 48 for i in range(49)]
    top = [(d, surface(d)) for d in steps]
    plate = lathe(top + [(d, h - thick) for d, h in reversed(top)], mat, m @ Matrix.Rotation(math.pi, 4, "X") if flip else m, 192, closed=True, sharp=60)
    if holes:
        cutters = bmesh.new()
        for distance, angle, size in holes:
            spot = (distance * r * math.cos(angle), distance * r * math.sin(angle), surface(distance * r))
            bmesh.ops.create_cone(cutters, cap_ends=True, segments=96, radius1=size, radius2=size, depth=2, matrix=Matrix.Translation(spot))
        cutter = add(cutters, mat, m)
        loose.remove(cutter)
        cut = plate.modifiers.new("holes", "BOOLEAN")
        cut.operation, cut.solver, cut.object = "DIFFERENCE", "EXACT", cutter
        bpy.context.view_layer.update()
        mesh = bpy.data.meshes.new_from_object(plate.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        plate.modifiers.clear()
        plate.data = mesh
        bpy.data.objects.remove(cutter)
        # Cutting leaves uneven faces, so take the shading from the true shape instead.
        normals = [None] * len(mesh.loops)
        for face in mesh.polygons:
            for i in face.loop_indices:
                x, y, _ = mesh.vertices[mesh.loops[i].vertex_index].co
                d = max(math.hypot(x, y), 0.01)
                slope = (surface(min(d + 0.02, r)) - surface(d - 0.02)) / 0.04 if d < r - 0.02 else (surface(r) - surface(r - 0.04)) / 0.04
                true = Vector((-slope * x / d, -slope * y / d, 1)).normalized()
                normals[i] = true * (1 if face.normal.z > 0 else -1) if abs(face.normal.dot(true)) > 0.7 else face.normal.copy()
        mesh.normals_split_custom_set(normals)
    if crimp:  # small folds pressed into the edge
        for v in plate.data.vertices:
            d = math.hypot(v.co.x, v.co.y)
            if d > r * 0.94:
                v.co.z += 0.016 * (d / r - 0.94) / 0.06 * math.sin(crimp * math.atan2(v.co.y, v.co.x))
    if mark:
        text, size, distance, angle = mark
        spot = Matrix.Rotation(angle, 4, "Z") @ Matrix.Translation((0, -distance * r, 0))
        lettering(text, size, m @ spot, SANS, lambda x, y: surface(math.hypot(x, y - distance * r)) + 0.02, 0.012 * size)
    join(title, where)
    return m


def topper(m, low=-0.05):
    """Felt, nut and the end of the rod, above the mounting hole."""
    lathe([(0.12, low), (0.72, low), (0.78, low + 0.08), (0.78, low + 0.36), (0.70, low + 0.44), (0.12, low + 0.44)], FELT, m, 40, closed=True)
    lathe([(0, low + 1.5), (0.40, low + 1.5), (0.48, low + 1.4), (0.44, low + 0.44), (0, low + 0.44)], BLACK, m, 24)
    block((1.15, 0.30, 0.60), BLACK, m @ Matrix.Translation((0, 0, low + 1.05)), 0.12)


# --- Hardware --------------------------------------------------------------------------------


def tripod(x, y, spread, height, turn):
    for i in range(3):
        a = turn + 2 * math.pi * i / 3
        out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)) * 0.42
        foot, hub = Vector((x, y, 0.55)) + out * spread, Vector((x, y, height)) + out * 0.5
        for s in (1, -1):
            tube(hub + side * s, foot + side * s, 0.15, steps=10)
        tube(Vector((x, y, 2.0)) + out * 0.4, hub.lerp(foot, 0.52), 0.17, steps=10)
        tube(foot - out * 0.9 + Vector((0, 0, 0.55)), foot + out * 0.7 - Vector((0, 0, 0.05)), 0.62, RUBBER, 0.50)
    tube((x, y, height - 0.9), (x, y, height + 0.9), 0.80)
    tube((x, y, 1.4), (x, y, 2.6), 0.66)


def wing(at, direction):
    """A wing bolt sticking out of a clamp."""
    at, d = Vector(at), Vector(direction).normalized()
    tube(at, at + d * 1.1, 0.14, steps=10)
    block((1.3, 0.22, 0.5), CHROME, frame(at + d * 1.25, d), 0.1)


def post(base, top, turn, spread=11.5):
    x, y = base
    tripod(x, y, spread, 11, turn)
    split = 11 + (top - 11) * 0.45
    tube((x, y, 1.6), (x, y, split), 0.50)
    tube((x, y, split - 1.0), (x, y, split + 0.8), 0.74)
    wing((x + 0.5, y, split), (1, 0.4, 0))
    tube((x, y, split), (x, y, top), 0.38)


def boom_stand(title, base, joint_z, plate, turn, tail=5.0, spread=11.5, shaft=1.7):
    """A tripod, a boom and a tilter whose rod goes through the cymbal."""
    post(base, joint_z, turn, spread)
    joint, under = Vector((*base, joint_z)), plate @ Vector((0, 0, -shaft))
    way = (under - joint).normalized()
    ball(joint, 0.95)
    wing(joint, way.cross(UP))
    tube(joint - way * tail, under, 0.30)
    ball(under, 0.62)
    tube(under, plate @ Vector((0, 0, 1.55)), 0.16, steps=12)
    lathe([(0, -0.62), (0.62, -0.62), (0.70, -0.50), (0.60, -0.16), (0, -0.16)], FELT, plate, 32)
    topper(plate)
    join(title, "Hardware")


def bracket(title, post_at, tom, radius, angle, drop):
    """An L-arm from a stand's post to a clamp on the side of a tom."""
    grip = tom @ Matrix.Rotation(angle, 4, "Z")
    pad, out = grip @ Vector((radius + 0.35, 0, drop)), grip @ Vector((radius + 2.3, 0, drop))
    block((0.7, 1.7, 2.2), CHROME, grip @ Matrix.Translation((radius + 0.35, 0, drop)), 0.18)
    tube(pad, out, 0.36)
    ball(out, 0.62)
    start = Vector(post_at)
    tube(start - UP * 0.9, start + UP * 0.9, 0.78)
    wing(start, start - out)
    tube(start, out, 0.34)
    join(title, "Hardware")


def pedal(title, x, axle_y, beaters, along=(0, 1)):
    """Footboard, frame, chain and axle. The beaters are separate, so they can swing."""
    f = Matrix.Translation((x, axle_y, 0)) @ Matrix.Rotation(-math.atan2(along[0], along[1]), 4, "Z")
    p = lambda *v: f @ Vector(v)
    block((3.4, 11.5, 0.22), STEEL, f @ Matrix.Translation((0, -4.6, 0.45)), 0.08)
    board = f @ Matrix.Translation((0, -4.9, 2.1)) @ Matrix.Rotation(math.radians(16), 4, "X")
    block((2.9, 9.2, 0.28), STEEL, board, 0.12)
    for i in range(5):
        block((2.2, 0.22, 0.10), BLACK, board @ Matrix.Translation((0, -2.4 + i * 1.2, 0.17)), 0.03)
    block((2.9, 2.2, 0.5), STEEL, f @ Matrix.Translation((0, -10.2, 0.72)), 0.14)
    for s in (1, -1):
        block((0.55, 0.9, 6.4), CHROME, f @ Matrix.Translation((s * 1.95, 0, 3.4)), 0.15)
        ball((s * 1.95, 0, 6.5), 0.62, CHROME, matrix=f)
    tube(p(-2.9, 0, 6.5), p(2.9, 0, 6.5), 0.26)
    lathe([(0.3, -0.5), (1.05, -0.45), (1.05, 0.45), (0.3, 0.5)], BLACK, f @ Matrix.Translation((0, 0, 6.5)) @ Matrix.Rotation(math.pi / 2, 4, "Y"), 32, closed=True)
    for i in range(12):
        block((0.42, 0.20, 0.26), STEEL, f @ Matrix.Translation((0, -1.05, 6.4 - i * 0.29)), 0.05)
    join(title, "Hardware")
    for i, (offset, back) in enumerate(beaters):
        foot, head = p(offset, 0, 6.5), p(offset, back, 11.4)
        ball(foot, 0.55)
        way = (head - foot).normalized()
        tube(foot, head + way * 0.9, 0.12, STEEL, steps=10)
        turned = frame(head, way)
        lathe([(0, -0.95), (0.80, -0.95), (0.98, -0.75), (0.98, 0.75), (0.80, 0.95), (0, 0.95)], BLACK, turned, 32)
        block((1.15, 0.7, 1.25), PATCH, turned @ Matrix.Translation((0, 0.62, 0)), 0.15)
        join(f"Beater, {('left', 'right')[i]}", "Hardware")
    return f


# --- Microphones -----------------------------------------------------------------------------


def cable(title, points):
    """A slack black cable through the given points, as a mesh."""
    curve = bpy.data.curves.new("cable", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.resolution_u = "3D", 0.12, 2, 10
    line = curve.splines.new("NURBS")
    line.points.add(len(points) - 1)
    for point, at in zip(line.points, points):
        point.co = (*at, 1)
    line.use_endpoint_u, line.order_u = True, 3
    obj = bpy.data.objects.new("cable", curve)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj)
    mesh.materials.clear()
    mesh.materials.append(RUBBER)
    mesh.shade_smooth()
    made = bpy.data.objects.new("part", mesh)
    scene.collection.objects.link(made)
    loose.append(made)
    join(title, "Microphones")


STAGE_BOX = Vector((-55, 30, 0.35))


def run(title, start, away, route):
    """Down from the mic to the rug, then along the floor to the stage box."""
    a = Vector(away).normalized()
    drop = Vector((start.x, start.y, 0)) + a * 2.6
    points = [start, start + a * 1.6, start + a * 2.6 - UP * 2.5, (drop.x, drop.y, start.z * 0.45), (drop.x, drop.y, 2.0), (drop.x + a.x, drop.y + a.y, 0.35)]
    spots = [Vector((*xy, 0.35)) for xy in route] + [STAGE_BOX + Vector((0, random.uniform(-2, 2), 0))]
    last = Vector(points[-1])
    for spot in spots:
        across = (spot - last).cross(UP).normalized()
        for t in (0.3, 0.65):
            points.append(last.lerp(spot, t) + across * random.uniform(-2.2, 2.2))
        points.append(spot)
        last = spot
    cable(title, points)


def close_mic(title, drum_frame, radius, angle, route, reach=1.5):
    """A compact mic held by a clamp on the hoop, aimed at the head."""
    side = drum_frame @ Matrix.Rotation(angle, 4, "Z")
    p = lambda out, up: side @ Vector((radius + out, 0, up))
    tip, tail = p(-reach, 1.25), p(2.0, 2.9)
    way = (tail - tip).normalized()
    tube(tip, tip + way * 1.0, 0.50, GRILLE, 0.56)
    tube(tip + way * 1.0, tail, 0.56, BLACK, 0.40)
    tube(tail, tail + way * 0.8, 0.30, CHROME)
    block((0.75, 0.9, 1.0), BLACK, side @ Matrix.Translation((radius + 0.72, 0, -0.35)), 0.12)
    tube(p(0.75, 0.1), p(0.85, 2.2), 0.16, BLACK)
    join(title, "Microphones")
    out = (p(2, 0) - p(0, 0))
    run(f"{title}, cable", tail + way * 0.8, (out.x, out.y, 0), route)


# --- The kit ---------------------------------------------------------------------------------

KICK = kick((5.6, 51.4, 11.5), (-0.08, 1, 0))

TOM_10 = drum("Rack tom 10x8", "tom-10", 10, 8, (-12.6, 27.6, 31.7), (0.17, -0.30, 1), 6, badge=2.2)
TOM_12 = drum("Rack tom 12x9", "tom-12", 12, 9, (-0.5, 29.6, 32.4), (0.03, -0.33, 1), 6, badge=1.57)
TOM_13 = drum("Rack tom 13x10", "tom-13", 13, 10, (13.7, 28.6, 33.2), (-0.05, -0.31, 1), 6, badge=1.0)
FLOOR_16 = drum("Floor tom 16x16", "floor-16", 16, 16, (16.8, 13.4, 25.6), (-0.045, -0.02, 1), 8, spin=0.2, badge=0.6)
FLOOR_18 = drum("Floor tom 18x16", "floor-18", 18, 16, (24.6, -4.0, 25.1), (-0.03, 0.02, 1), 8, spin=0.2, badge=0.2)

MAIN = snare("Snare 14x6.5 Reference Brass", "snare-brass", 14, 6.5, (-6.0, 16.6, 26.6), (0, -0.03, 1), BRASS_DARK, 0.0, 3.3, 1.2)
SIDE = snare("Snare 14x5 Sensitone Maple", "snare-maple", 14, 5, (-26.4, 2.7, 25.6), (0.05, 0.01, 1), MAPLE, 0.5, 2.4, 0.4)
PICCOLO = snare("Snare 13x3 Brass Piccolo", "snare-piccolo", 13, 3, (-27.6, -12.4, 25.7), (0.0, 0.04, 1), BRASS, 0.5, 3.6, 0.4)

for angle in (1.67, 3.96):  # two blue dampers on the maple snare
    spot = SIDE @ Matrix.Rotation(angle, 4, "Z") @ Matrix.Translation((5.85, 0, -LIP + 0.10))
    block((1.15, 2.7, 0.13), BLUE, spot, 0.05)
    block((0.5, 0.5, 0.05), BLACK, spot @ Matrix.Translation((0, 0, 0.08)), 0.02)
join("Snare dampers", "Drums")
for i, y in enumerate((-2.3, -3.6)):  # a pair of sticks resting on the piccolo
    butt, tip = PICCOLO @ Vector((6.2, y + 0.45, 0.31)), PICCOLO @ Vector((-9.7, y - 0.25, 0.20))
    lathe([(0, 0), (0.22, 0.03), (0.285, 0.2), (0.285, 11.2), (0.12, 15.2), (0.10, 15.4), (0.16, 15.6), (0.17, 15.85), (0.09, 16.05), (0, 16.08)], STICK, frame(butt, tip - butt), 24)
    join(f"Stick {i + 1}", "Drums")

GOLD, PALE = (0.80, 0.62, 0.38), (0.88, 0.74, 0.52)
turn = lambda i, count, offset=0.0: offset + 2 * math.pi * i / count
HATS = cymbal("Hi-hat top 14 HHX Legacy", "hi-hat", 14, (-20.6, 19.1, 32.4), UP, bronze("HHX Legacy", (0.80, 0.63, 0.40), (0.74, 0.56, 0.33), 1.7), 1.35, "Hi-hat pair", bell=0.24)
cymbal("Hi-hat bottom 14 HHX Legacy", None, 14, (-20.6, 19.1, 32.05), -UP, bronze("HHX Legacy, bottom", (0.80, 0.63, 0.40), (0.74, 0.56, 0.33), 1.7), 1.35, "Hi-hat pair", bell=0.24)
SPLASH = cymbal(
    "Splash 10 AAX O-Zone", "splash-ozone", 10, (-28.4, 15.2, 39.1), (0.07, -0.07, 1), bronze("AAX O-Zone splash", PALE, (0.62, 0.43, 0.20), 1.25, 0.16), 1.05, bell=0.25,
    holes=[(d, turn(i, 10, 0.16 + (0.10 if j == 1 else 0)), 0.22) for i in range(10) for j, d in enumerate((0.47, 0.64, 0.81))], mark=("AAX", 0.75, 0.70, 1.72),
)
CRASH = cymbal("Crash 18 HHX Complex Thin", "crash", 18, (-19.2, 31.6, 42.3), (0.07, -0.16, 1), bronze("HHX thin crash", GOLD, (0.40, 0.27, 0.13), 2.0), 1.5, bell=0.22)
CHINA = cymbal(
    "Stack bottom 16 AAX Chinese", "stack", 16, (5.2, 41.0, 37.0), (0.03, -0.08, 1), bronze("AAX Chinese", (0.72, 0.59, 0.36), (0.68, 0.54, 0.32), 1.8, 0.25, 0.80, waves=0.05, dents=0.14, clouds=0.15), 0.95, "Center stack",
    bell=0.23, lip=0.16, lip_at=0.74,
)
cymbal(
    "Stack top 12 AAX Splash", None, 12.3, CHINA @ Vector((0, 0, -0.60)), CHINA.to_3x3() @ UP, bronze("AAX splash", (0.60, 0.49, 0.30), (0.78, 0.64, 0.40), 1.65, 0.23, 0.62, waves=0.10, dents=0.16, clouds=0.30, dark=(0.70, 0.66, 0.58)), 0.72, "Center stack",
    bell=0.27, mark=("XSR", 1.15, 0.60, 3.0), crimp=34,
)
RIDE = cymbal("Ride 21 HHX Complex Medium", "ride", 21, (26.8, 26.4, 39.2), (-0.15, -0.16, 1), bronze("HHX medium ride", (0.84, 0.66, 0.42), (0.74, 0.55, 0.31), 2.2, 0.155), 1.7, bell=0.21)
OZONE = cymbal(
    "Crash 17 HHX Complex O-Zone", "ozone", 17, (31.6, 10.4, 31.6), (-0.02, -0.03, 1), bronze("HHX O-Zone crash", (0.86, 0.73, 0.54), (0.10, 0.078, 0.052), 2.2, 0.36, 0.60, waves=0.07, dents=0.30, clouds=0.12, dark=(0.86, 0.83, 0.78), pits=0.8), 1.45, bell=0.26,
    holes=[(0.65, turn(i, 8, 0.05), 0.98) for i in range(8)], mark=("HHX", 2.3, 0.80, -0.32),
)
DARK = cymbal(
    "Crash 18 HHX Evolution O-Zone", "ozone-dark", 18, (34.4, -0.8, 44.2), (-0.04, 0.02, 1), bronze("HHX Evolution", (0.27, 0.215, 0.14), (0.50, 0.41, 0.28), 2.5, 0.15, 0.62, waves=0.14, dents=0.36, clouds=0.30, crackle=0.40), 1.5, bell=0.28,
    holes=[(0.76, turn(i, 8, 0.39), 1.12) for i in range(8)], mark=("Evolution", 1.25, 0.52, -2.3),
)
REAR = cymbal(
    "China 19 prototype", "china", 19, (30.2, -19.4, 53.6), (-0.60, 0.62, 1), bronze("Prototype China", (0.80, 0.66, 0.45), (0.76, 0.61, 0.40), 2.2, 0.25, 0.84, waves=0.08, dents=0.16, clouds=0.25, dark=(0.76, 0.72, 0.66)), 1.9, bell=0.23,
    curl=2.6, mark=("SABIAN", 2.4, 0.62, -1.02),
)

boom_stand("Stand, left crash", (-29, 43), 31, CRASH, 0.9)
boom_stand("Stand, O-Zone splash", (-38, 23), 30, SPLASH, 2.6, 4)
boom_stand("Stand, center stack", (-9.6, 53), 27, CHINA, 2.1, 5, 10, 2.3)
boom_stand("Stand, ride", (31, 42), 30, RIDE, 0.5)
boom_stand("Stand, O-Zone crash", (45, 17), 25, OZONE, 0.0, 4)
boom_stand("Stand, dark O-Zone", (47, -2), 35, DARK, -1.0, 4)
boom_stand("Stand, rear cymbal", (47, -19), 43, REAR, 0.35, 5)

# The rack toms hang from two posts: one between the small toms, one shared with nothing else.
post((-9.4, 40), 29, 1.75, 8.5)
ball((-9.4, 40, 29), 0.6)
join("Tom stand, left", "Hardware")
bracket("Tom arm 10", (-9.4, 40, 25.2), TOM_10, 5, 1.55, -5.2)
bracket("Tom arm 12", (-9.4, 40, 27.8), TOM_12, 6, 2.55, -4.6)
post((22.5, 41), 29, 0.2, 8.5)
ball((22.5, 41, 29), 0.6)
join("Tom stand, right", "Hardware")
bracket("Tom arm 13", (22.5, 41, 26.6), TOM_13, 6.5, 0.72, -5.4)

for title, m, radius in (("Floor tom 16 legs", FLOOR_16, 8), ("Floor tom 18 legs", FLOOR_18, 9)):
    for i in range(3):
        side = m @ Matrix.Rotation(turn(i, 3, 0.59), 4, "Z")
        hold = side @ Vector((radius + 0.95, 0, -9.5))
        block((0.95, 1.3, 2.3), CHROME, side @ Matrix.Translation((radius + 0.45, 0, -9.5)), 0.2)
        wing(hold, side.to_3x3() @ Vector((1, 0, 0)))
        tube((hold.x, hold.y, hold.z + 5.0), (hold.x, hold.y, 1.4), 0.23)
        tube((hold.x, hold.y, 1.7), (hold.x, hold.y, 0.35), 0.45, RUBBER, 0.62)
    join(title, "Hardware")

# Hi-hat stand: tube, pull rod, clutch and footboard.
hx, hy = HATS.translation.x, HATS.translation.y
tripod(hx, hy, 8.0, 9, 1.31)
tube((hx, hy, 1.6), (hx, hy, 19), 0.50)
tube((hx, hy, 18), (hx, hy, 30.2), 0.38)
lathe([(0, 0), (0.95, 0), (0.95, 0.35), (0, 0.35)], FELT, frame((hx, hy, 30.0)), 32)
tube((hx, hy, 30), (hx, hy, 40.5), 0.13)
topper(HATS)
lathe([(0, 1.5), (0.36, 1.5), (0.36, 2.5), (0, 2.5)], CHROME, HATS, 24)
wing((hx, hy, HATS.translation.z + 2.0), (1, -0.5, 0))
join("Hi-hat stand", "Hardware")
heel = Matrix.Translation((hx, hy - 1.2, 0))
block((3.2, 10.5, 0.22), STEEL, heel @ Matrix.Translation((0, -5.2, 0.45)), 0.08)
block((2.8, 9.0, 0.28), STEEL, heel @ Matrix.Translation((0, -5.2, 2.0)) @ Matrix.Rotation(math.radians(15), 4, "X"), 0.12)
tube((hx, hy, 1.2), (hx, hy - 1.6, 3.3), 0.2, STEEL)
join("Hi-hat pedal", "Hardware")

batter = KICK @ Vector((0, 0, -16))
right_pedal = pedal("Kick pedal, right foot", batter.x + 0.35, batter.y - 5.0, [(-1.75, 1.9), (1.25, 1.9)], (0.05, 1))
left_pedal = pedal("Kick pedal, left foot", -13.6, 25.4, [], (-0.10, 1))
a, b = left_pedal @ Vector((2.9, 0, 6.5)), right_pedal @ Vector((-2.9, 0, 6.5))
for end, other in ((a, b), (b, a)):  # the jointed shaft between the two
    way = (other - end).normalized()
    ball(end + way * 0.5, 0.60)
    ball(end + way * 1.7, 0.52)
    tube(end, end + way * 2.2, 0.26)
tube(a + (b - a).normalized() * 1.9, a.lerp(b, 0.62), 0.42)
tube(a.lerp(b, 0.40), b - (b - a).normalized() * 1.9, 0.30)
join("Double pedal driveshaft", "Hardware")

THRONE = Vector((1.0, -6.0, 20.5))
lathe([(0, 0), (5.9, -0.05), (6.7, -0.45), (7.0, -1.3), (6.9, -3.0), (6.4, -3.6), (0, -3.6)], VINYL, frame(THRONE), 96, sharp=70)
lathe([(6.95, -1.35), (7.08, -1.5), (6.95, -1.65)], BLACK, frame(THRONE), 96)
tube((1, -6, 16.9), (1, -6, 4), 0.62)
tube((1, -6, 13), (1, -6, 10.5), 0.95)
tripod(1, -6, 9.5, 9.5, 1.57)
join("Throne", "Hardware")

left_side, far_side = [(-46, 20)], [(-22, 60), (-46, 46)]
close_mic("Mic, tom 10", TOM_10, 5, 2.15, [(-33, 46), (-46, 40)])
close_mic("Mic, tom 12", TOM_12, 6, 1.95, [(-14, 60), (-44, 48)])
close_mic("Mic, tom 13", TOM_13, 6.5, 1.25, [(20, 60), *far_side])
close_mic("Mic, floor tom 16", FLOOR_16, 8, 0.95, [(38, 34), (30, 60), *far_side])
close_mic("Mic, floor tom 18", FLOOR_18, 9, -0.35, [(56, 8), (50, 50), (20, 62), *far_side])
close_mic("Mic, main snare", MAIN, 7, 2.72, [(-31, 31), *left_side], 2.0)
close_mic("Mic, side snare", SIDE, 7, 2.95, left_side, 2.0)
close_mic("Mic, piccolo", PICCOLO, 6.5, 2.75, [(-45, 2), *left_side], 2.0)

tripod(-13, 66, 7.5, 6.5, 1.6)
tube((-13, 66, 1.6), (-13, 66, 9.5), 0.36, BLACK)
ball((-13, 66, 9.5), 0.7, BLACK)
nose = KICK @ Vector((-3.4, -3.2, 1.9))
tail = nose + Vector((-2.6, 3.4, 0.9))
tube((-13, 66, 9.5), tail, 0.24, BLACK)
way = (tail - nose).normalized()
tube(nose, nose + way * 1.4, 1.15, GRILLE, 1.2)
tube(nose + way * 1.4, tail, 1.15, BLACK, 0.8)
join("Mic, kick", "Microphones")
run("Mic, kick, cable", tail, (-0.3, 1, 0), [(-24, 64), (-46, 50)])
block((8, 5.5, 2.4), BLACK, Matrix.Translation(STAGE_BOX + Vector((-3.8, 0, 0.9))), 0.3)
join("Stage box", "Microphones")

kit = [o for name in ("Drums", "Cymbals", "Hi-hat pair", "Center stack", "Hardware") for o in collections[name].objects]


# --- Studio ----------------------------------------------------------------------------------

BACK, FRONT, LEFT, RIGHT, TALL = -135, 250, -215, 200, 150
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1, matrix=Matrix.Diagonal(((RIGHT - LEFT) / 2, (FRONT - BACK) / 2, 1, 1)))
add(bm, planks(), Matrix.Translation(((LEFT + RIGHT) / 2, (FRONT + BACK) / 2, -0.35)))
join("Floor", "Studio")
block((128, 114, 0.35), rug(), Matrix.Translation((0, 14, -0.175)), 0.12)
join("Rug", "Studio")

WALL = blockwork()
STRIP = glow("Blue light", (0.10, 0.42, 1.0), 7.0)
walls = (
    ("Back wall", Matrix.Translation((0, BACK, 0)), LEFT, RIGHT),
    ("Right wall", Matrix.Translation((RIGHT, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), BACK, FRONT),
    ("Front wall", Matrix.Translation((0, FRONT, 0)) @ Matrix.Rotation(math.pi, 4, "Z"), -RIGHT, -LEFT),
    ("Left wall", Matrix.Translation((LEFT, 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"), -FRONT, -BACK),
)
for title, m, start, end in walls:  # in each wall's own frame, the room is at +Y
    block((end - start, 4, TALL), WALL, m @ Matrix.Translation(((start + end) / 2, -2, TALL / 2)), 0)
    join(title, "Studio")
    block((end - start, 1, 6), BLACK, m @ Matrix.Translation(((start + end) / 2, 0.5, 3)), 0.1)
    x = start + 12
    while x + 46 < end:
        block((46, 3, 100), FOAM, m @ Matrix.Translation((x + 23, 1.5, 88)), 0.4)
        x += 62
    join(f"{title}, panels", "Studio")
    x = start + 12 + 46 + 8
    while x < end - 20 and title != "Front wall":
        tube(m @ Vector((x, 2.2, 44)), m @ Vector((x, 2.2, 132)), 0.75, STRIP)
        for z in (43, 133):
            tube(m @ Vector((x, 2.2, z - 1.2)), m @ Vector((x, 2.2, z + 1.2)), 0.95, BLACK)
        x += 62
    if loose:
        join(f"{title}, light strips", "Studio")


def area(title, at, look, width, height, color, power, reflect=True):
    light = bpy.data.lights.new(title, "AREA")
    light.shape, light.size, light.size_y = "RECTANGLE", width * INCH, height * INCH
    light.color, light.energy = color, power
    obj = bpy.data.objects.new(title, light)
    obj.matrix_world = frame(at, Vector(at) - Vector(look))
    obj.visible_glossy, obj.visible_camera = reflect, False
    collection("Lights and cameras").objects.link(obj)


area("Overhead, soft", (0, 34, 128), (2, 12, 28), 74, 40, (1.0, 0.95, 0.88), 62, reflect=False)
for i, (x, y, z) in enumerate(((-30, 74, 122), (40, 66, 124), (-64, 2, 118), (66, -14, 118))):
    area(f"Overhead, hard {i + 1}", (x, y, z), (2, 14, 32), 11, 11, (1.0, 0.94, 0.84), 21)  # these draw the wedges on the cymbals
area("Warm side fill", (118, -30, 52), (10, 8, 22), 40, 56, (1.0, 0.72, 0.44), 26)
area("Front fill", (-50, 170, 74), (0, 24, 20), 70, 46, (1.0, 0.93, 0.86), 66)
area("Drummer's side", (-20, -96, 96), (0, 8, 18), 60, 30, (1.0, 0.86, 0.70), 24, reflect=False)

world = bpy.data.worlds.new("Studio air")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.013, 0.016, 1)
scene.world = world


# --- To metres -------------------------------------------------------------------------------

bpy.context.view_layer.update()
for obj in scene.objects:
    at = obj.matrix_world.copy()
    if obj.type == "MESH":
        obj.data.transform(Matrix.Scale(INCH, 4))
    at.translation *= INCH
    obj.matrix_world = at
for points in pieces.values():
    points[:] = [p * INCH for p in points]


# --- Camera ----------------------------------------------------------------------------------

camera = bpy.data.cameras.new("Camera")
cam = bpy.data.objects.new("Camera", camera)
cam.rotation_mode = "QUATERNION"
collection("Lights and cameras").objects.link(cam)
scene.camera = cam
camera.sensor_width = 36
camera.clip_end = 60

HERO = dict(angle=-90, distance=146, height=192, look=(6, 7, 20), lens=45, shift=0)
SEAT = {**HERO, "lens": 45 / 0.8, "shift": 0.0638}
AUDIENCE = dict(angle=98, distance=208, height=62, look=(4, 12, 22), lens=49, shift=0)


def aim(t, start=SEAT):
    """From above the throne, round the drummer's right-hand side, to the audience."""
    mix = lambda key: start[key] + (AUDIENCE[key] - start[key]) * t
    look = Vector(start["look"]).lerp(Vector(AUDIENCE["look"]), t)
    angle = math.radians(mix("angle"))
    at = Vector((look.x + mix("distance") * math.cos(angle), look.y + mix("distance") * math.sin(angle), mix("height")))
    cam.location = at * INCH
    cam.rotation_quaternion = (look - at).to_track_quat("-Z", "Y")
    camera.lens, camera.shift_y = mix("lens"), mix("shift")


def show(view):
    camera.type = "ORTHO" if view == "plan" else "PERSP"
    if view == "plan":
        cam.location, cam.rotation_quaternion, camera.shift_y = Vector((4, 13, 220)) * INCH, (1, 0, 0, 0), 0
        camera.ortho_scale = 204 * INCH
    else:
        aim(view == "front", HERO if view == "hero" else SEAT)
    bpy.context.view_layer.update()


prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "METAL"
    gpu = True
except TypeError:
    gpu = False
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU" if gpu else "CPU"
scene.cycles.samples = args.samples
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.cycles.transparent_max_bounces = 12
scene.cycles.sample_clamp_indirect = 5
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width * 9 / 16)
scene.render.resolution_percentage = 100
if args.crop:
    scene.render.use_border = scene.render.use_crop_to_border = True
    for edge, value in zip(("border_min_x", "border_max_x", "border_min_y", "border_max_y"), args.crop):
        setattr(scene.render, edge, value)
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.image_settings.file_format = "PNG"


def hull(points):
    points = sorted(set(points))

    def half(points):
        out = []
        for p in points:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) <= (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]):
                out.pop()
            out.append(p)
        return out[:-1]

    return half(points) + half(points[::-1])


if args.check:
    trees = {}
    for obj in kit + [o for o in collections["Microphones"].objects if "cable" not in o.name]:
        trees[obj.name] = BVHTree.FromPolygons([obj.matrix_world @ v.co for v in obj.data.vertices], [p.vertices for p in obj.data.polygons])
    names = list(trees)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            hits = trees[a].overlap(trees[b])
            if hits:
                print("TOUCH", a, "|", b, "|", len(hits))
    for view in ("hero", "seat", "front", "plan"):
        show(view)
        seen = [world_to_camera_view(scene, cam, o.matrix_world @ v.co) for o in kit for v in list(o.data.vertices)[::7]]
        x, y = [p.x for p in seen], [p.y for p in seen]
        print("ROOM", view, "left %.3f right %.3f bottom %.3f top %.3f" % (min(x), 1 - max(x), min(y), 1 - max(y)))
if args.hits:
    views = {}
    for view in ("seat", "front"):
        show(view)
        shapes = []
        for name, points in pieces.items():
            seen = [world_to_camera_view(scene, cam, p) for p in points]
            shape = hull([(round(p.x * 1600), round((1 - p.y) * 900)) for p in seen])
            shapes.append((sum(p.z for p in seen) / len(seen), name, " ".join(f"{x},{y}" for x, y in shape)))
        views[view] = [{"id": name, "points": shape} for _, name, shape in sorted(shapes, reverse=True)]
    Path(args.hits).write_text(json.dumps(views, indent=2) + "\n")
if args.blend:
    show(args.view)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.blend).resolve()), compress=True)
if args.out and args.frames:
    scene.render.use_persistent_data = True
    scene.render.use_motion_blur = True
    for number in range(1, args.frames + 1):
        t = (number - 1) / (args.frames - 1)
        aim(t * t * (3 - 2 * t))
        cam.keyframe_insert("location", frame=number)
        cam.keyframe_insert("rotation_quaternion", frame=number)
        camera.keyframe_insert("lens", frame=number)
        camera.keyframe_insert("shift_y", frame=number)
    for number in range(args.first, (args.last or args.frames) + 1):
        scene.frame_set(number)
        scene.render.filepath = str(Path(args.out) / f"{number:03}.png")
        bpy.ops.render.render(write_still=True)
elif args.out:
    show(args.view)
    if args.camera:
        pose = json.loads(Path(args.camera).read_text())
        at = Matrix(pose["matrix"])
        cam.location, cam.rotation_quaternion, camera.lens = at.translation * INCH, at.to_quaternion(), pose["lens"]
    scene.render.filepath = str(Path(args.out).resolve())
    bpy.ops.render.render(write_still=True)
