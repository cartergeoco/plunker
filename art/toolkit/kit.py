"""Reusable Blender modelling kit: geometry, procedural materials, and finish().

A model script builds parts with the geometry helpers, then calls finish(), which
joins, culls hidden faces, unwraps, bakes, exports a GLB, re-imports it into a clean
scene, validates it, and renders a contact sheet.

Conventions: metres, Z up, front faces -Y, origin on the ground at the centre.
"""
import math
import os
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise as mnoise
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soundness

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT.parent / "assets" / "models"
DRAFT = "--draft" in sys.argv
LARGE = "--large" in sys.argv
LOOK = "--look" in sys.argv  # characters: only pictures of the detailed pieces, in seconds
_loose = {}
_node = {}
_clock = [time.time()]


def log(*args):
    print("KIT", *args, flush=True)


def _lap(stage):
    now = time.time()
    log(f"  {stage}: {now - _clock[0]:.1f}s")
    _clock[0] = now


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"


# ------------------------------------------------------------------ geometry

def add(name, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, segments=1, grain=None, recalc=True):
    """Turn a bmesh into a scene object. rot is in degrees. grain: axis index the
    material's grain follows (default: the longest side). recalc=False keeps the
    face directions as built, for loose leaves and other open pieces."""
    if recalc:
        bm.normal_update()  # moved vertices leave old normals behind, which mislead the next step
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    bpy.context.scene.collection.objects.link(ob)
    if grain is not None:
        ob["grain"] = grain
    if bevel:
        mod = ob.modifiers.new("Bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, segments, "ANGLE"
        mod.angle_limit = math.radians(40)
    bpy.context.view_layer.update()
    return ob


def box(name, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.004, segments=1, cuts=0, grain=None):
    """Bevelled box. cuts adds loops along the longest side so deform() can bend it."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if cuts:
        axis = max(range(3), key=lambda i: size[i])
        edges = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co)[axis]) > size[axis] * 0.5]
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=True)
    return add(name, bm, mat, loc, rot, bevel, segments, grain)


def prism(name, outline, depth, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.003, segments=1, grain=None):
    """Extrude a 2D outline [(x, z), ...] along Y, centred on y=0."""
    bm = bmesh.new()
    front = [bm.verts.new((x, -depth / 2, z)) for x, z in outline]
    back = [bm.verts.new((x, depth / 2, z)) for x, z in outline]
    bm.faces.new(front)
    bm.faces.new(back[::-1])
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        bm.faces.new((front[i], back[i], back[j], front[j]))
    return add(name, bm, mat, loc, rot, bevel, segments, grain)


def lathe(name, profile, mat, loc=(0, 0, 0), rot=(0, 0, 0), sides=24, bevel=0.0, segments=1, grain=None):
    """Spin a [(radius, z), ...] profile around Z. Radius 0 closes to a point;
    open ends are capped."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z))
                          for a in (math.tau * i / sides for i in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            quad = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            bm.faces.new(list(dict.fromkeys(quad)))
    for ring in (rings[0], rings[-1]):
        if len(ring) > 1:
            bm.faces.new(ring)
    return add(name, bm, mat, loc, rot, bevel, segments, grain)


def tube(name, points, radius, mat, loc=(0, 0, 0), rot=(0, 0, 0), sides=8, smooth=4, closed=False, grain=None):
    """Sweep a circle along points. radius: number, or one value per point.
    smooth: Catmull-Rom steps between points."""
    pts = [Vector(p) for p in points]
    radii = list(radius) if isinstance(radius, (list, tuple)) else [radius] * len(pts)
    n = len(pts)
    at = (lambda i: i % n) if closed else (lambda i: min(max(i, 0), n - 1))
    path, rad = [], []
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = (pts[at(i + k)] for k in (-1, 0, 1, 2))
        for s in range(smooth):
            t = s / smooth
            path.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                               + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
            rad.append(radii[at(i)] * (1 - t) + radii[at(i + 1)] * t)
    if not closed:
        path.append(pts[-1])
        rad.append(radii[-1])
    m = len(path)
    tangents = [((path[(i + 1) % m] - path[i - 1]) if closed else
                 (path[min(i + 1, m - 1)] - path[max(i - 1, 0)])).normalized() for i in range(m)]
    normal = tangents[0].orthogonal().normalized()
    frames = []
    for i, tan in enumerate(tangents):
        if i:
            normal = tangents[i - 1].rotation_difference(tan) @ normal
        frames.append((normal.copy(), tan.cross(normal)))
    twist = 0.0
    if closed:  # spread the leftover rotation so the ends meet
        end = tangents[-1].rotation_difference(tangents[0]) @ normal
        twist = math.atan2(end.dot(frames[0][1]), end.dot(frames[0][0]))
    bm = bmesh.new()
    rings = []
    for i, (p, (u, v)) in enumerate(zip(path, frames)):
        off = -twist * i / m
        rings.append([bm.verts.new(p + rad[i] * (u * math.cos(a) + v * math.sin(a)))
                      for a in (math.tau * k / sides + off for k in range(sides))])
    for i in range(m if closed else m - 1):
        a, b = rings[i], rings[(i + 1) % m]
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if not closed:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    return add(name, bm, mat, loc, rot, 0, 1, grain)


def rivet(name, radius, mat, loc, rot=(90, 0, 0), sides=8):
    """Low domed stud. The default rotation points it at -Y (the front)."""
    r = radius
    return lathe(name, [(r, -r * 0.2), (r, r * 0.12), (r * 0.72, r * 0.5), (0, r * 0.68)], mat, loc, rot, sides)


def blob(name, shapes, mat, loc=(0, 0, 0), rot=(0, 0, 0), voxel=0.012, smooth=6, keep=0.35, grain=None):
    """Soft sculpted form: tapered capsules and balls melted into one skin.
    shapes: (p0, r0, p1, r1) capsules, or (centre, r) and (centre, (rx, ry, rz)) balls.
    keep: share of the triangles left after simplifying."""
    bm = bmesh.new()
    for shape in shapes:
        if len(shape) == 2:
            c, rad = shape
            rad = rad if isinstance(rad, (tuple, list)) else (rad,) * 3
            new = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)["verts"]
            for v in new:
                v.co = Vector(c) + Vector(v.co[i] * rad[i] for i in range(3))
            continue
        p0, r0, p1, r1 = Vector(shape[0]), shape[1], Vector(shape[2]), shape[3]
        axis = p1 - p0
        turn = Vector((0, 0, 1)).rotation_difference(axis.normalized()).to_matrix()
        new = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=13, radius=1)["verts"]
        for v in new:
            end = v.co.z > 1e-5
            v.co = (p1 if end else p0) + turn @ (v.co * (r1 if end else r0))
    ob = add(name, bm, mat, loc, rot, grain=grain)
    mod = ob.modifiers.new("Melt", "REMESH")
    mod.mode, mod.voxel_size = "VOXEL", voxel
    if smooth:
        mod = ob.modifiers.new("Smooth", "SMOOTH")
        mod.factor, mod.iterations = 0.5, smooth
    if keep < 1:
        ob.modifiers.new("Simplify", "DECIMATE").ratio = keep
    bpy.context.view_layer.update()
    return ob


def sheet(name, fn, nu, nv, mat, loc=(0, 0, 0), rot=(0, 0, 0), thick=0.008, closed=False, grain=None):
    """Cloth or curved plate: fn(u, v) -> point for u and v from 0 to 1, given thickness.
    closed=True joins the two u edges, for skirts and sleeves."""
    bm = bmesh.new()
    cols = nu if closed else nu + 1
    grid = [[bm.verts.new(fn(i / nu, j / nv)) for i in range(cols)] for j in range(nv + 1)]
    for a, b in zip(grid, grid[1:]):
        for i in range(nu):
            k = (i + 1) % cols
            bm.faces.new((a[i], a[k], b[k], b[i]))
    ob = add(name, bm, mat, loc, rot, grain=grain)
    mod = ob.modifiers.new("Thickness", "SOLIDIFY")
    mod.thickness, mod.offset = thick, 0
    bpy.context.view_layer.update()
    return ob


def shingles(name, p0, r0, p1, r1, mat, rows=5, around=9, length=0.06, flare=0.35, seed=1, squash=(1, 1), tip=0.75):
    """Overlapping rag, straw or feather strips in rows round a tapered limb, hanging from
    p0 (top) to p1. squash: scale of the ring in x and y. tip: width of the free end, as a share of the root."""
    rng = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    down = (p1 - p0).normalized()
    side = down.orthogonal().normalized()
    other = down.cross(side)
    bm = bmesh.new()
    for row in range(rows):
        t = row / max(1, rows - 1)
        c, rad = p0.lerp(p1, t), r0 + (r1 - r0) * t
        for k in range(around):
            a = math.tau * (k + 0.5 * (row % 2) + rng.uniform(-0.15, 0.15)) / around
            out = side * math.cos(a) + other * math.sin(a)
            out = Vector((out.x * squash[0], out.y * squash[1], out.z))
            wide = down.cross(out).normalized() * rad * math.pi / around * rng.uniform(0.95, 1.3)
            tall = length * rng.uniform(0.8, 1.25)
            root = c + out * rad * 0.93
            end = c + out * (rad + tall * flare) + down * tall
            lift = out.normalized() * 0.008
            quad = [root - wide, root + wide, end + wide * tip, end - wide * tip]
            top = [bm.verts.new(q + lift) for q in quad]
            low = [bm.verts.new(q - lift * 0.4) for q in quad]
            bm.faces.new(top)
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new((top[i], low[i], low[j], top[j]))
            bm.faces.new(low[::-1])
    return add(name, bm, mat)


def leaves(name, items, mat, fold=0.25):
    """Many loose leaves or grass blades in one part.
    items: (root, direction, outward, length, width)."""
    bm = bmesh.new()
    for root, along, out, length, width in items:
        root, along, out = Vector(root), Vector(along).normalized(), Vector(out).normalized()
        across = along.cross(out)
        across = across.normalized() if across.length > 1e-4 else along.orthogonal().normalized()
        face = across.cross(along)
        belly = root + along * length * 0.42 - face * width * fold
        a, b, c, d = (bm.verts.new(p) for p in (
            root, belly + across * width / 2 + face * width * fold, root + along * length,
            belly - across * width / 2 + face * width * fold))
        for tri in ((a, b, c), (a, c, d)):
            f = bm.faces.new(tri)
            f.normal_update()
            if f.normal.dot(face) < 0:
                f.normal_flip()
    ob = add(name, bm, mat, recalc=False)
    ob["open"] = True  # single sided on purpose
    return ob


def polygon_cells(outline, points, gap=0.01):
    """Split a convex outline [(x, y), ...] into one cell for each point, like cobbles
    in a path. Returns a shrunken outline for each point."""
    result = []
    for i, p in enumerate(points):
        poly = [Vector(q) for q in outline]
        cuts = [(Vector(q) - Vector(p), (Vector(q) + Vector(p)) / 2, gap / 2) for j, q in enumerate(points) if j != i]
        for a, b in zip(outline, outline[1:] + outline[:1]):
            edge = Vector(b) - Vector(a)
            n = Vector((edge.y, -edge.x))
            cuts.append((n if n.dot(Vector(a) - Vector(p)) > 0 else -n, Vector(a), gap / 2))
        for n, at, inset in cuts:
            n = n.normalized()
            keep = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = (a - at).dot(n) + inset, (b - at).dot(n) + inset
                if da <= 0:
                    keep.append(a)
                if (da < 0) != (db < 0):
                    keep.append(a.lerp(b, da / (da - db)))
            poly = keep
            if len(poly) < 3:
                break
        result.append(poly if len(poly) >= 3 else None)
    return result


def copy(ob, loc=None, rot=None, scale=None, name=None):
    """Duplicate that shares mesh data."""
    new = ob.copy()
    new.name = name or ob.name
    if loc is not None:
        new.location = loc
    if rot is not None:
        new.rotation_euler = [math.radians(a) for a in rot]
    if scale is not None:
        new.scale = scale
    bpy.context.scene.collection.objects.link(new)
    bpy.context.view_layer.update()
    return new


def deform(objects, fn):
    """Move every vertex through fn(world_position) -> world_position.
    Use it for tapers, bends and bulges over a whole assembly."""
    bpy.context.view_layer.update()
    for ob in objects:
        if ob.data.users > 1:
            ob.data = ob.data.copy()
        inv = ob.matrix_world.inverted()
        for v in ob.data.vertices:
            v.co = inv @ Vector(fn(ob.matrix_world @ v.co))


def jitter(objects, amount=0.003, scale=4.0):
    """Hand-made irregularity from smooth noise, so shared corners stay together."""
    mnoise.seed_set(1)  # unseeded, Blender seeds this from the clock and builds differ
    deform(objects, lambda p: p + amount * mnoise.noise_vector(p * scale))


def loosen(objects, fn):
    """Let parts swing in the game: fn(world_position) -> 0 (fixed) to 1 (hangs free).
    Use it for cloaks, rags, straps, feathers, bells, ropes, leaves and grass. Fixed ends must be
    0 where they are attached, and it must rise smoothly, or cloth will tear off."""
    for ob in objects:
        _loose[ob.name] = fn


def hanging(top, bottom, most=1.0):
    """For loosen(): fixed at height top, loosest at height bottom."""
    return lambda p: most * min(1.0, max(0.0, (top - p.z) / (top - bottom))) ** 1.5


def separate(name, objects, pivot):
    """Keep these parts as their own node in the GLB, so that the game can move them: sails, a door, a
    wheel. They share the material and textures of the rest. pivot: the point they turn about."""
    for ob in objects:
        _node[ob.name] = name, Vector(pivot)


def arc(rx, rz, a0, a1, steps, cx=0.0, cz=0.0):
    """Points on an ellipse from angle a0 to a1 (degrees), inclusive."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
             cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]


def parts():
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


# ----------------------------------------------------------------- materials

def rgb(hex_color):
    """'#8a5a33' (sRGB) to a linear RGBA tuple."""
    c = [int(hex_color.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


class Value:
    """A node output that supports + - * / with numbers and other values."""

    def __init__(self, shader, socket):
        self.shader, self.socket = shader, socket

    def _math(self, op, a, b):
        return self.shader.node("ShaderNodeMath", [a, b], operation=op)

    def __add__(self, o): return self._math("ADD", self, o)
    def __sub__(self, o): return self._math("SUBTRACT", self, o)
    def __mul__(self, o): return self._math("MULTIPLY", self, o)
    def __truediv__(self, o): return self._math("DIVIDE", self, o)
    def __rsub__(self, o): return self._math("SUBTRACT", o, self)
    __radd__, __rmul__ = __add__, __mul__

    def step(self, low, high):
        """Smooth 0..1 threshold; swap low and high to invert."""
        lo, hi = min(low, high), max(low, high)
        out = self.shader.node("ShaderNodeMapRange", {"Value": self, "From Min": lo, "From Max": hi},
                               interpolation_type="SMOOTHSTEP")
        return out if low < high else 1 - out


class Shader:
    """Small builder for procedural PBR materials that finish() can bake.

    Patterns use each part's own local coordinates (longest side = X), so grain
    follows the part, and a per-part random seed so no two parts match.
    """

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.nt = self.mat.node_tree
        self.nt.nodes.clear()
        self.bsdf = self.nt.nodes.new("ShaderNodeBsdfPrincipled")
        output = self.nt.nodes.new("ShaderNodeOutputMaterial")
        self.nt.links.new(self.bsdf.outputs[0], output.inputs["Surface"])
        seed = self.nt.nodes.new("ShaderNodeAttribute")
        seed.attribute_name = "kit_seed"
        self.seed = Value(self, seed.outputs["Fac"])
        rest = self.nt.nodes.new("ShaderNodeAttribute")
        rest.attribute_name = "kit_rest"
        self.rest = Value(self, rest.outputs["Vector"])

    def plug(self, value, socket):
        if isinstance(value, Value):
            self.nt.links.new(value.socket, socket)
        else:
            if isinstance(value, tuple) and socket.type == "VECTOR":
                value = value[:3]
            socket.default_value = value

    def node(self, kind, inputs=(), output=0, **props):
        node = self.nt.nodes.new(kind)
        for key, value in props.items():
            setattr(node, key, value)
        for key, value in (inputs.items() if isinstance(inputs, dict) else enumerate(inputs)):
            self.plug(value, node.inputs[key])
        return Value(self, node.outputs[output])

    def coords(self, stretch=(1, 1, 1)):
        offset = self.node("ShaderNodeCombineXYZ", [self.seed * 37, self.seed * 91, self.seed * 53])
        moved = self.node("ShaderNodeVectorMath", [self.rest, offset], operation="ADD")
        return self.node("ShaderNodeVectorMath", [moved, stretch], operation="MULTIPLY")

    def noise(self, scale, detail=4, rough=0.55, stretch=(1, 1, 1), distort=0.0):
        return self.node("ShaderNodeTexNoise", {
            "Vector": self.coords(stretch), "Scale": scale, "Detail": detail,
            "Roughness": rough, "Distortion": distort})

    def cells(self, scale, stretch=(1, 1, 1), feature="F1"):
        return self.node("ShaderNodeTexVoronoi", {"Vector": self.coords(stretch), "Scale": scale}, feature=feature)

    def dabs(self, scale, stretch=(1, 1, 1), soft=0.4):
        """Overlapping brush strokes, each with its own value from 0 to 1."""
        at = self.coords(stretch)
        wobble = self.node("ShaderNodeTexNoise", {"Vector": at, "Scale": scale * 0.7, "Detail": 2.0}, output="Color")
        push = self.node("ShaderNodeVectorMath", {0: wobble, "Scale": 0.9 / scale}, operation="SCALE")
        moved = self.node("ShaderNodeVectorMath", [at, push], operation="ADD")
        cell = self.node("ShaderNodeTexVoronoi", {"Vector": moved, "Scale": scale, "Smoothness": soft},
                         output="Color", feature="SMOOTH_F1")
        return self.node("ShaderNodeSeparateColor", [cell], output=0)

    def mask(self, name):
        """A value from 0 to 1 that was painted on the points of the mesh."""
        return self.node("ShaderNodeAttribute", output="Fac", attribute_name=name)

    def cavity(self, distance=0.03):
        """1 in crevices and contact areas, 0 in the open."""
        ao = self.node("ShaderNodeAmbientOcclusion", {"Distance": distance}, output="AO", samples=16)
        return ao.step(0.85, 0.3)

    def edges(self, radius=0.006):
        """1 on convex edges. Concave contacts are masked out."""
        bevel = self.node("ShaderNodeBevel", {"Radius": radius}, samples=16)
        normal = self.node("ShaderNodeNewGeometry", output="Normal")
        dot = self.node("ShaderNodeVectorMath", [bevel, normal], output="Value", operation="DOT_PRODUCT")
        ao = self.node("ShaderNodeAmbientOcclusion", {"Distance": radius * 2}, output="AO", samples=8)
        return (1 - dot).step(0.01, 0.12) * ao.step(0.6, 0.9)

    def mix(self, a, b, factor):
        node = self.nt.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        pick = lambda key: next(s for s in node.inputs if s.identifier == key)
        self.plug(factor, pick("Factor_Float"))
        self.plug(a, pick("A_Color"))
        self.plug(b, pick("B_Color"))
        return Value(self, next(s for s in node.outputs if s.identifier == "Result_Color"))

    def tint(self, color, brightness):
        """Multiply a colour by a brightness value."""
        return self.node("ShaderNodeVectorMath", {0: color, "Scale": brightness}, operation="SCALE")

    def done(self, color, rough=0.6, metal=0.0, height=None, depth=0.002, emit=None, strength=0.0):
        """height: 0..1 value; depth: its relief in metres."""
        self.plug(color, self.bsdf.inputs["Base Color"])
        self.plug(rough, self.bsdf.inputs["Roughness"])
        self.plug(metal, self.bsdf.inputs["Metallic"])
        if height is not None:
            bump = self.node("ShaderNodeBump", {"Height": height, "Distance": depth, "Strength": 1.0},
                             output="Normal")
            self.plug(bump, self.bsdf.inputs["Normal"])
        if emit is not None:
            self.plug(emit, self.bsdf.inputs["Emission Color"])
            self.plug(strength, self.bsdf.inputs["Emission Strength"])
        return self.mat


def wood(name="Wood", light="#a9713f", dark="#5b3318", worn="#cf9f68", grime="#26150b", wear=0.7):
    s = Shader(name)
    broad = s.noise(5, 3, stretch=(0.5, 3, 3), distort=0.6)
    grain = s.noise(22, 6, 0.65, stretch=(0.12, 4, 4), distort=0.4)
    cracks = s.noise(14, 3, 0.5, stretch=(0.09, 5, 5)).step(0.36, 0.28)
    color = s.mix(rgb(dark), rgb(light), (broad * 0.45 + grain * 0.75).step(0.38, 0.8))
    color = s.tint(color, s.seed * 0.5 + 0.75)
    color = s.mix(color, rgb(grime), cracks * 0.75)
    edge = s.edges(0.007) * s.noise(18, 3).step(0.35, 0.6)
    color = s.mix(color, rgb(worn), edge * wear)
    color = s.mix(color, rgb(grime), s.cavity(0.035) * 0.8)
    return s.done(color, rough=grain * 0.25 + 0.58, height=grain * 0.45 + broad * 0.3 - cracks * 0.6, depth=0.0025)


def metal(name="Iron", base="#4a4d52", shine="#b9bcc0", tarnish="#2b2320", rough=0.42, wear=0.8, dents=0.0016):
    s = Shader(name)
    patches = s.noise(9, 5, 0.6)
    hammer = s.noise(26, 1, 0.3)
    color = s.mix(rgb(base), rgb(tarnish), patches.step(0.48, 0.72) * 0.7)
    color = s.tint(color, hammer * 0.5 + 0.75)
    edge = s.edges(0.004) * s.noise(30, 3).step(0.3, 0.55) * wear
    dirt = s.cavity(0.02)
    color = s.mix(color, rgb(shine), edge)
    color = s.mix(color, rgb(tarnish), dirt * 0.75)
    return s.done(color, rough=patches * 0.35 + rough - 0.12 - edge * 0.15 + dirt * 0.2,
                  metal=1 - patches.step(0.55, 0.8) * 0.35 - dirt * 0.3, height=hammer, depth=dents)


def stone(name="Stone", light="#9a958b", dark="#5d5a55", moss=None):
    s = Shader(name)
    lumps, fine = s.noise(6, 6, 0.6), s.noise(45, 4, 0.6)
    pits = s.cells(28).step(0.28, 0.08)
    color = s.mix(rgb(dark), rgb(light), (lumps * 0.7 + fine * 0.4).step(0.35, 0.75))
    color = s.tint(color, s.seed * 0.35 + 0.82)
    color = s.mix(color, rgb(dark), pits * 0.6)
    color = s.mix(color, rgb(light), s.edges(0.012) * 0.6)
    crevice = s.cavity(0.06)
    color = s.mix(color, rgb("#2b2824"), crevice * 0.7)
    if moss:
        color = s.mix(color, rgb(moss), (lumps + crevice * 0.3).step(0.55, 0.68))
    return s.done(color, rough=fine * 0.2 + 0.72, height=lumps * 0.6 + fine * 0.3 - pits * 0.4, depth=0.006)


def leather(name="Leather", color="#6b3a20", worn="#a8713f"):
    s = Shader(name)
    pores = s.cells(140, feature="F1")
    blotch = s.noise(8, 4)
    c = s.tint(rgb(color), blotch * 0.8 + 0.55)
    c = s.mix(c, rgb(worn), s.edges(0.006) * 0.6)
    c = s.mix(c, rgb("#1d100a"), s.cavity(0.02) * 0.7)
    return s.done(c, rough=blotch * 0.3 + 0.4, height=pores, depth=0.0006)


def plain(name, color, rough=0.6, metallic=0.0, variation=0.25):
    """Painted, plastic, cloth or ceramic: a flat colour with soft variation."""
    s = Shader(name)
    n = s.noise(10, 4)
    c = s.tint(rgb(color), n * variation * 2 + 1 - variation)
    c = s.mix(c, s.tint(rgb(color), 0.35), s.cavity(0.03) * 0.6)
    return s.done(c, rough=n * 0.15 + rough - 0.07, metal=metallic)


def shift(hex_color, amount):
    """Lighter and warmer for a positive amount, darker and cooler for a negative one."""
    c = [int(hex_color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    goal = (255, 238, 205) if amount > 0 else (18, 16, 30)
    return "#" + "".join(f"{round(x + (g - x) * abs(amount)):02x}" for x, g in zip(c, goal))


def paint(name, color, light=None, dark=None, accent=None, rough=0.62, metal=0.0, dab=16, contrast=1.0,
          edge=0.65, wash=0.8, relief=0.0016, zenith=0.45, grain=(0.4, 1, 1), radius=0.007, amount=0.35):
    """Hand-painted miniature or concept-art surface: visible brush dabs, light from above,
    a dark wash in the recesses and a bright line on the edges. accent: a second colour
    that shows through in patches (moss, rust, dirt), over about amount of the surface."""
    s = Shader(name)
    light, dark = light or shift(color, 0.34), dark or shift(color, -0.55)

    broad, fine = s.dabs(dab, grain, 0.45), s.dabs(dab * 2.7, (grain[0] * 0.6, 1, 1), 0.3)
    mottle = s.noise(dab * 0.3, 3, 0.5)
    bristle = s.noise(dab * 7, 2, 0.6, stretch=(grain[0] * 0.25, 1, 1))
    normal = s.node("ShaderNodeNewGeometry", output="Normal")
    up = s.node("ShaderNodeSeparateXYZ", [normal], output=2) * 0.5 + 0.5
    tone = (broad * 0.34 + fine * 0.24 + mottle * 0.55 + bristle * 0.3 - 0.715) * contrast + 0.5 + (up - 0.55) * zenith
    c = s.mix(rgb(dark), rgb(color), tone.step(0.0, 0.52))
    c = s.mix(c, rgb(light), tone.step(0.48, 0.98) * 0.85)
    if accent:
        patch = (s.noise(dab * 0.35, 4, 0.6) + (broad - 0.5) * 0.25).step(0.72 - amount * 0.6, 0.78 - amount * 0.6)
        c = s.mix(c, s.mix(rgb(shift(accent, -0.35)), rgb(shift(accent, 0.12)), fine), patch * 0.85)
    c = s.tint(c, s.seed * 0.24 + 0.88)
    line = s.edges(radius) * fine.step(0.1, 0.45)
    c = s.mix(c, rgb(shift(light, 0.3)), line * edge)
    hollow = s.cavity(0.03)
    c = s.mix(c, rgb(shift(dark, -0.45)), hollow * wash)
    return s.done(c, rough=fine * 0.18 + rough - 0.09 - line * 0.1 * (1 if metal else 0) + hollow * 0.15,
                  metal=metal, height=broad * 0.35 + fine * 0.4 + bristle * 0.35, depth=relief)


def glow(name, color, strength=4.0, tip=None, span=(0, 1)):
    """Emissive. tip: second colour, blended in along the part's longest axis over span (metres)."""
    s = Shader(name)
    c = rgb(color)
    if tip:
        along = s.node("ShaderNodeSeparateXYZ", [s.rest])
        c = s.mix(c, rgb(tip), along.step(*span))
    return s.done(c, rough=0.5, emit=c, strength=strength)


def glass(name="Glass", color="#6f8a88", alpha=0.15, rough=0.06):
    """Transparent. Stays its own unbaked material slot on a separate mesh."""
    mat = Shader(name).done(rgb(color), rough=rough)
    mat.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    mat.surface_render_method = "BLENDED"
    mat["unbaked"] = True
    return mat


# -------------------------------------------------------------------- finish

def _use_gpu(scene, samples):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    if os.environ.get("KIT_CPU"):  # for graphics cards that Cycles hangs on, such as the ones of virtual machines
        scene.cycles.device = "CPU"
        return
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.refresh_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            return
    scene.cycles.device = "CPU"


def _node_names():
    return list(dict.fromkeys(name for name, _ in _node.values()))


def _split_nodes(ob, collection):
    """Cut the parts marked with separate() out of ob. Returns the new objects."""
    pivots = {name: pivot for name, pivot in _node.values()}
    made = []
    for number, name in [*enumerate(_node_names(), 1), (0, None)]:
        target = ob
        if name:
            target = bpy.data.objects.new(name, ob.data.copy())
            target.data.name = name
            collection.objects.link(target)
            made.append(target)
        bm = bmesh.new()
        bm.from_mesh(target.data)
        own = bm.verts.layers.float["kit_node"]
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if round(v[own]) != number], context="VERTS")
        bm.to_mesh(target.data)
        bm.free()
        if name:
            target.data.transform(Matrix.Translation(-pivots[name]))
            target.location = pivots[name]
    bpy.context.view_layer.update()
    return made


def _joined(name, objects, collection):
    """Apply modifiers on copies, tag them with pattern coordinates, and join them."""
    deps = bpy.context.evaluated_depsgraph_get()
    copies = []
    nodes = _node_names()
    for i, ob in enumerate(objects):
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps), depsgraph=deps)
        co = np.empty(len(me.vertices) * 3, "f")
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        long_axis = ob.get("grain", int(np.argmax(np.ptp(co, axis=0))))
        rest = np.roll(co, -long_axis, axis=1)
        me.attributes.new("kit_rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rest.ravel())
        seed = random.Random(f"{ob.name}{i}").random()
        me.attributes.new("kit_seed", "FLOAT", "POINT").data.foreach_set("value", np.full(len(co), seed, "f"))
        me.transform(ob.matrix_world)
        fn = _loose.get(ob.name)
        loose = [fn(v.co) if fn else 0.0 for v in me.vertices]
        me.attributes.new("kit_loose", "FLOAT", "POINT").data.foreach_set("value", loose)
        own = nodes.index(_node[ob.name][0]) + 1 if ob.name in _node else 0
        me.attributes.new("kit_node", "FLOAT", "POINT").data.foreach_set("value", np.full(len(co), own, "f"))
        if ob.matrix_world.determinant() < 0:
            me.flip_normals()
        new = bpy.data.objects.new(name, me)
        collection.objects.link(new)
        copies.append(new)
    if len(copies) > 1:
        with bpy.context.temp_override(active_object=copies[0], object=copies[0],
                                       selected_objects=copies, selected_editable_objects=copies):
            bpy.ops.object.join()
    ob = copies[0]
    ob.name = ob.data.name = name
    return ob


def _cull_hidden(ob, rays=96):
    """Delete faces that no outside viewpoint can see (inside or fully buried)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    # Loose cloth moves in the game, so whatever lies behind it has to stay.
    loose = bm.verts.layers.float["kit_loose"]
    firm = [t for t in bm.calc_loop_triangles() if max(c.vert[loose] for c in t) < 0.1]
    tree = BVHTree.FromPolygons([v.co for v in bm.verts], [[c.vert.index for c in t] for t in firm])
    golden = math.pi * (3 - math.sqrt(5))
    dirs = []
    for i in range(rays):
        z = 1 - 2 * (i + 0.5) / rays
        r = math.sqrt(1 - z * z)
        dirs.append(Vector((r * math.cos(golden * i), r * math.sin(golden * i), z)))
    # Sample the real triangles: the centre of a warped quad can lie under its own surface.
    visible = [False] * len(bm.faces)
    spacing = max(ob.dimensions) * 0.006
    bm.faces.index_update()
    for tri in bm.calc_loop_triangles():
        index = tri[0].face.index
        a, b, c = (loop.vert.co for loop in tri)
        normal = (b - a).cross(c - a)
        if visible[index] or normal.length < 1e-14:
            continue
        normal.normalize()
        mid = (a + b + c) / 3
        points = [mid] + [mid.lerp(q, 0.93) for q in (a, b, c, (a + b) / 2, (b + c) / 2, (c + a) / 2)]
        up = [d for d in dirs if d.dot(normal) > 0.02]
        seen = any(tree.ray_cast(q + normal * 2e-5, d)[0] is None for q in points for d in up)
        # A large panel may only show through a thin gap, so cover it by area as well.
        extra = 0 if seen else min(4000, int((b - a).cross(c - a).length / 2 / spacing ** 2))
        for k in range(extra):
            u, v = (0.7548776662 * (k + 1)) % 1, (0.5698402910 * (k + 1)) % 1
            if u + v > 1:
                u, v = 1 - u, 1 - v
            q = a + (b - a) * u + (c - a) * v + normal * 2e-5
            if any(tree.ray_cast(q, d)[0] is None for d in (normal, *(up[(k * 7 + j * 5) % len(up)] for j in range(8)))):
                seen = True
                break
        visible[index] = seen
    hidden = [f for f in bm.faces if not visible[f.index]]
    bmesh.ops.delete(bm, geom=hidden, context="FACES")
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    return len(hidden)


def _shade(ob, sharp_angle):
    me = ob.data
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.set_sharp_from_angle(angle=math.radians(sharp_angle))
    mod = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    mod.keep_sharp = True
    deps = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(deps), depsgraph=deps)
    ob.modifiers.clear()
    ob.data = new
    new.name = ob.name


def _mark_charts(me, limit=62):
    """Seams from region growing: each chart starts at the largest free face and takes
    neighbours facing roughly the same way, so bevels stay attached to their panels."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    chart = [-1] * len(bm.faces)
    least = math.cos(math.radians(limit))
    for seed in sorted(bm.faces, key=lambda f: -f.calc_area()):
        if chart[seed.index] >= 0:
            continue
        chart[seed.index] = seed.index
        stack = [seed]
        while stack:
            for e in stack.pop().edges:
                for f in e.link_faces:
                    if chart[f.index] < 0 and f.normal.dot(seed.normal) > least:
                        chart[f.index] = seed.index
                        stack.append(f)
    for e in bm.edges:
        e.seam = len({chart[f.index] for f in e.link_faces}) != 1
    bm.to_mesh(me)
    bm.free()
    return len(set(chart))


def _unwrap(ob, size):
    charts = _mark_charts(ob.data)
    view = bpy.context.view_layer
    for o in view.objects:
        o.select_set(o is ob)
    view.objects.active = ob
    ob.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=3 / size,
                            shape_method="AABB")  # CONVEX and CONCAVE can take a minute for 5% more space
    bpy.ops.object.mode_set(mode="OBJECT")
    return charts


def _export_looseness(me):
    """Second UV set for the game: x is how loose a point is, y tells the parts apart."""
    count = len(me.vertices)
    loose, seed = np.empty(count, "f"), np.empty(count, "f")
    me.attributes["kit_loose"].data.foreach_get("value", loose)
    me.attributes["kit_seed"].data.foreach_get("value", seed)
    if loose.max() <= 0:
        return
    corner = np.empty(len(me.loops), "i")
    me.loops.foreach_get("vertex_index", corner)
    layer = me.uv_layers.new(name="Loose", do_init=False)
    layer.uv.foreach_set("vector", np.stack((loose, seed), 1)[corner].ravel())
    me.uv_layers.active_index = 0


def _shift_points(ob, by):
    co = np.empty(len(ob.data.vertices) * 3, "f4")
    ob.data.vertices.foreach_get("co", co)
    ob.data.vertices.foreach_set("co", co + by.ravel())
    ob.data.update()


LEAST_LIGHT = 0.4


def _fill_misses(images, steps=32):
    """Where the light mesh found nothing of the detailed one, the pictures stay black. Such spots take the colours
    around them. Nothing real has no roughness at all, which is how they are found."""
    width, height = images["orm"].size
    pictures = {}
    for key, img in images.items():
        pictures[key] = np.empty(width * height * 4, "f4")
        img.pixels.foreach_get(pictures[key])
        pictures[key] = pictures[key].reshape(height, width, 4)
    known = pictures["orm"][..., 1] > 0.004
    around = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    for _ in range(steps):
        near = np.zeros_like(known)
        near[1:] |= known[:-1]
        near[:-1] |= known[1:]
        near[:, 1:] |= known[:, :-1]
        near[:, :-1] |= known[:, 1:]
        y, x = np.nonzero(near & ~known)
        if not len(y):
            break
        spots = [((y + dy).clip(0, height - 1), (x + dx).clip(0, width - 1)) for dy, dx in around]
        weights = [known[spot][:, None] for spot in spots]
        for picture in pictures.values():
            picture[y, x] = sum(picture[spot] * weight for spot, weight in zip(spots, weights)) / sum(weights)
        known[y, x] = True
    for key, img in images.items():
        img.pixels.foreach_set(pictures[key].ravel())
        img.update()


def _bake(ob, folder, size, bleed=None, high=None, reach=0.004, shade=None, apart=None):
    """Bake base colour, packed AO/roughness/metal, normals and optional emission.
    bleed: how many pixels the colours run on past the UV islands.
    high: a detailed version of ob to take everything from, at most reach metres away from it.
    shade: how far away things still darken each other.
    apart: how far to move each point of ob and of high meanwhile, so that no part takes the colours of its neighbour."""
    scene = bpy.context.scene
    _use_gpu(scene, 8 if DRAFT else 32)
    mats = [m for m in (high or ob).data.materials if m]
    jobs = [("basecolor", "EMIT"), ("orm", "EMIT"), ("normal", "NORMAL")]
    if any(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > 0 for m in mats):
        jobs.append(("emission", "EMIT"))
    rigs = []
    for m in mats:
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")

        def feed(source, target, nt=nt):
            if source.is_linked:
                nt.links.new(source.links[0].from_socket, target)
            else:
                target.default_value = source.default_value

        extra = {}
        for key in ("basecolor", "orm", "emission"):
            extra[key] = nt.nodes.new("ShaderNodeEmission")
        feed(bsdf.inputs["Base Color"], extra["basecolor"].inputs["Color"])
        feed(bsdf.inputs["Emission Color"], extra["emission"].inputs["Color"])
        extra["emission"].inputs["Strength"].default_value = \
            1.0 if bsdf.inputs["Emission Strength"].default_value > 0 else 0.0
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value = shade or max(ob.dimensions) * 0.12
        pack = nt.nodes.new("ShaderNodeCombineColor")
        nt.links.new(ao.outputs["AO"], pack.inputs[0])
        feed(bsdf.inputs["Roughness"], pack.inputs[1])
        feed(bsdf.inputs["Metallic"], pack.inputs[2])
        nt.links.new(pack.outputs[0], extra["orm"].inputs["Color"])
        target = nt.nodes.new("ShaderNodeTexImage")
        nt.nodes.active = target
        rigs.append((nt, bsdf, out, extra, target, [*extra.values(), ao, pack, target]))

    receiver, options = None, {}
    if high:  # the pictures belong to a plain material on the light mesh
        plain_mat = bpy.data.materials.new("Receiver")
        plain_mat.use_nodes = True
        receiver = plain_mat.node_tree.nodes.new("ShaderNodeTexImage")
        plain_mat.node_tree.nodes.active = receiver
        ob.data.materials.clear()
        ob.data.materials.append(plain_mat)
        for o in bpy.context.view_layer.objects:
            o.select_set(o in (ob, high))
        bpy.context.view_layer.objects.active = ob
        options = dict(use_selected_to_active=True, cage_extrusion=reach, max_ray_distance=reach * 2.5)
    if apart:  # how the parts darken each other has to be known before they are moved apart
        dark = high.data.attributes.new("kit_shade", "FLOAT_COLOR", "POINT")
        high.data.color_attributes.active_color = dark
        for o in bpy.context.view_layer.objects:
            o.select_set(o is high)
        bpy.context.view_layer.objects.active = high
        for nt, _, out, extra, _, temp in rigs:
            light = nt.nodes.new("ShaderNodeEmission")
            nt.links.new(next(n for n in temp if n.type == "AMBIENT_OCCLUSION").outputs["AO"], light.inputs["Color"])
            nt.links.new(light.outputs[0], out.inputs["Surface"])
            temp.append(light)
        was_hidden, ob.hide_render = ob.hide_render, True
        bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS")
        ob.hide_render = was_hidden
        for nt, _, _, _, _, temp in rigs:
            stored = nt.nodes.new("ShaderNodeAttribute")
            stored.attribute_name = "kit_shade"
            soft = nt.nodes.new("ShaderNodeMapRange")  # what is covered now shows as soon as a limb moves, so never black
            soft.inputs["To Min"].default_value = LEAST_LIGHT
            nt.links.new(stored.outputs["Fac"], soft.inputs["Value"])
            nt.links.new(soft.outputs["Result"], next(n for n in temp if n.type == "COMBINE_COLOR").inputs[0])
            temp += [stored, soft]
        _shift_points(ob, apart[0])
        _shift_points(high, apart[1])
        for o in (ob, high):
            o.select_set(True)
        bpy.context.view_layer.objects.active = ob
    images = {}
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.png"):
        old.unlink()
    for key, kind in jobs:
        img = bpy.data.images.new(f"{ob.name}_{key}", size, size, alpha=False)
        img.colorspace_settings.name = "sRGB" if key in ("basecolor", "emission") else "Non-Color"
        for nt, bsdf, out, extra, target, _ in rigs:
            target.image = img
            nt.links.new((bsdf if kind == "NORMAL" else extra[key]).outputs[0], out.inputs["Surface"])
        if receiver:
            receiver.image = img
        if bleed:
            bpy.ops.object.bake(type=kind, margin=bleed, margin_type="EXTEND", use_clear=True, **options)
        else:
            bpy.ops.object.bake(type=kind, margin=max(4, size // 128), use_clear=True, **options)
        images[key] = img
    if high:
        _fill_misses(images)
        for key, share in (("orm", 2), ("emission", 4)):  # soft pictures that nobody can tell from big ones
            if key in images:
                images[key].scale(size // share, size // share)
    for key, img in images.items():
        img.filepath_raw = str(folder / f"{key}.png")
        img.file_format = "PNG"
        img.save()
    for nt, bsdf, out, _, _, temp in rigs:
        nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
        for n in temp:
            nt.nodes.remove(n)
    if apart:
        _shift_points(ob, -apart[0])
        _shift_points(high, -apart[1])
    strength = max(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value for m in mats)
    return images, strength


def _game_material(name, images, strength):
    """One Principled material in the exact node layout the glTF exporter packs."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])

    def texture(key):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = images[key]
        return n.outputs["Color"]

    nt.links.new(texture("basecolor"), bsdf.inputs["Base Color"])
    split = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(texture("orm"), split.inputs[0])
    nt.links.new(split.outputs[1], bsdf.inputs["Roughness"])
    nt.links.new(split.outputs[2], bsdf.inputs["Metallic"])
    normal = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(texture("normal"), normal.inputs["Color"])
    nt.links.new(normal.outputs[0], bsdf.inputs["Normal"])
    if "emission" in images:
        nt.links.new(texture("emission"), bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = strength
    group = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    group.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    occlusion = nt.nodes.new("ShaderNodeGroup")
    occlusion.node_tree = group
    nt.links.new(split.outputs[0], occlusion.inputs["Occlusion"])
    return mat


def _uv_coverage(me, size=1024):
    """Rasterise the UVs. Returns (used fraction, overlapping fraction, count image)."""
    me.calc_loop_triangles()
    uv = np.empty(len(me.loops) * 2, "f")
    me.uv_layers.active.data.foreach_get("uv", uv)
    loops = np.empty(len(me.loop_triangles) * 3, "i")
    me.loop_triangles.foreach_get("loops", loops)
    tris = uv.reshape(-1, 2)[loops].reshape(-1, 3, 2) * size
    count = np.zeros((size, size), "u1")
    for a, b, c in tris:
        lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)), 0).astype(int)
        hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)), size).astype(int)
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9 or (hi <= lo).any():
            continue
        x = np.arange(lo[0], hi[0]) + 0.5
        y = (np.arange(lo[1], hi[1]) + 0.5)[:, None]
        inside = True
        for p, q in ((a, b), (b, c), (c, a)):  # strict test: shared edges do not count twice
            inside = inside & (((q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])) * np.sign(area) > 1e-3)
        count[lo[1]:hi[1], lo[0]:hi[0]] += inside.astype("u1")
    used = (count > 0).sum()
    return used / size ** 2, (count > 1).sum() / max(used, 1), count


def _save_pixels(path, array):
    h, w = array.shape[:2]
    img = bpy.data.images.new(path.stem, w, h, alpha=False)
    rgba = np.ones((h, w, 4), "f")
    rgba[..., :3] = array
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


VIEWS = [("front", 0, 8), ("side", 90, 8), ("rear", 180, 8),
         ("three-quarter", 35, 22), ("rear three-quarter", 215, 38), ("wireframe", 35, 22)]


def contact_sheet(objects, path, cell=640, samples=48):
    """Render VIEWS of the objects into one 3x2 sheet."""
    scene = bpy.context.scene
    _use_gpu(scene, samples)
    scene.cycles.use_denoising = True
    scene.render.use_persistent_data = True
    scene.render.resolution_x = scene.render.resolution_y = cell
    scene.render.image_settings.file_format = "PNG"
    corners = np.array([o.matrix_world @ Vector(c) for o in objects for c in o.bound_box])
    lo, hi = corners.min(0), corners.max(0)
    center, radius = Vector((lo + hi) / 2), float(np.linalg.norm(hi - lo) / 2)

    world = bpy.data.worlds.new("Preview")
    scene.world = world
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs[0].default_value = (0.62, 0.68, 0.78, 1)
    background.inputs[1].default_value = 0.55
    rig = bpy.data.objects.new("Rig", None)
    scene.collection.objects.link(rig)
    rig.location = center

    def light(name, where, energy, size, color):
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.size, data.color = energy * radius ** 2, size * radius, color
        ob = bpy.data.objects.new(name, data)
        scene.collection.objects.link(ob)
        ob.parent = rig
        ob.location = Vector(where) * radius
        ob.rotation_euler = (-Vector(where)).to_track_quat("-Z", "Y").to_euler()

    light("Key", (2.4, -2.6, 3.2), 260, 1.6, (1, 0.93, 0.83))
    light("Fill", (-3.2, -1.8, 1.4), 70, 3, (0.8, 0.88, 1))
    light("Rim", (-1.5, 3.2, 2.6), 170, 1.5, (0.9, 0.95, 1))
    bpy.ops.mesh.primitive_plane_add(size=radius * 60, location=(center.x, center.y, lo[2]))
    floor = bpy.context.object
    floor_mat = bpy.data.materials.new("Floor")
    floor_mat.use_nodes = True
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.165, 0.175, 1)
    floor_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    floor.data.materials.append(floor_mat)
    data = bpy.data.cameras.new("Camera")
    data.lens, data.sensor_width = 70, 36
    data.clip_start, data.clip_end = radius * 0.01, radius * 100
    camera = bpy.data.objects.new("Camera", data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    distance = radius / math.sin(math.atan(18 / 70)) * 1.02

    wire = bpy.data.materials.new("Wire")
    wire.use_nodes = True
    nt = wire.node_tree
    line = nt.nodes.new("ShaderNodeWireframe")
    line.use_pixel_size = True
    line.inputs[0].default_value = 0.8
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    sockets = {s.identifier: s for s in mix.inputs}
    nt.links.new(line.outputs[0], sockets["Factor_Float"])
    sockets["A_Color"].default_value = (0.55, 0.56, 0.58, 1)
    sockets["B_Color"].default_value = (0.02, 0.03, 0.05, 1)
    nt.links.new(next(s for s in mix.outputs if s.identifier == "Result_Color"),
                 nt.nodes["Principled BSDF"].inputs["Base Color"])

    sheet = np.zeros((cell * 2, cell * 3, 3), "f")
    temp = path.with_suffix(".tmp.png")
    for i, (label, turn, height) in enumerate(VIEWS):
        a, e = math.radians(turn), math.radians(height)
        direction = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        camera.location = center + direction * distance
        camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        rig.rotation_euler = (0, 0, a)
        if label == "wireframe":
            bpy.context.view_layer.material_override = wire
        scene.render.filepath = str(temp)
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(str(temp))
        img.colorspace_settings.name = "Non-Color"
        px = np.empty(cell * cell * 4, "f")
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        row, col = 1 - i // 3, i % 3
        sheet[row * cell:(row + 1) * cell, col * cell:(col + 1) * cell] = px.reshape(cell, cell, 4)[..., :3]
    bpy.context.view_layer.material_override = None
    temp.unlink()
    _save_pixels(path, sheet)


def finish(name, texture_size=2048, sharp_angle=50, cull=True, max_tris=None, bleed=None, below=0.0, ground=None):
    """Turn everything in the scene into a finished, checked, game-ready GLB.
    bleed: for models seen from far away, pixels of colour round every UV island, or mipmaps turn dark.
    below: how far the model reaches under the ground on purpose, such as foundations and posts.
    ground: height of the ground if several things stand on it next to each other, so that they do not count as loose."""
    folder = ROOT / "source" / name
    size = min(1024, texture_size) if DRAFT else texture_size
    source = parts()
    scene = bpy.context.scene
    editable, export = bpy.data.collections.new("Editable"), bpy.data.collections.new("Export")
    scene.collection.children.link(editable)
    scene.collection.children.link(export)
    for ob in source:
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        editable.objects.link(ob)

    title = "".join(w.capitalize() for w in name.replace("-", "_").split("_"))
    clear = [o for o in source if o.data.materials[0].get("unbaked")]
    solid = [o for o in source if o not in clear]
    _lap("parts")
    faults = soundness.lines(soundness.check(solid, ground))
    _lap("soundness")
    ob = _joined(title, solid, export)
    _lap("join")
    hidden = _cull_hidden(ob) if cull else 0
    _lap("cull")
    _shade(ob, sharp_angle)
    charts = _unwrap(ob, size)
    _lap("unwrap")
    editable.hide_render = True
    view_layer = bpy.context.view_layer
    view_layer.layer_collection.children["Editable"].exclude = True
    images, strength = _bake(ob, folder / "textures", size, bleed)
    _lap("bake")
    material = _game_material(title, images, strength)
    ob.data.materials.clear()
    ob.data.materials.append(material)
    ob.data.polygons.foreach_set("material_index", np.zeros(len(ob.data.polygons), "i"))
    _export_looseness(ob.data)
    used, overlap, count = _uv_coverage(ob.data)
    exported = [ob, *_split_nodes(ob, export)] if _node else [ob]
    for o in exported:
        for attribute in ("kit_rest", "kit_seed", "kit_loose", "kit_node"):
            o.data.attributes.remove(o.data.attributes[attribute])
    if clear:
        view_layer.layer_collection.children["Editable"].exclude = False
        glass_ob = _joined(title + "_Glass", clear, export)
        view_layer.layer_collection.children["Editable"].exclude = True
        _shade(glass_ob, sharp_angle)
        exported.append(glass_ob)
    for o in exported:
        o.data.calc_loop_triangles()
    expected = sum(len(o.data.loop_triangles) for o in exported)
    _save_pixels(folder / "uv.png", np.repeat((count > 0)[..., None] * 0.8, 3, axis=2))

    glb = folder / f"{name}.glb"
    for o in view_layer.objects:
        o.select_set(o in exported)
    view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True,
                              export_apply=True, export_tangents=True, export_animations=False)
    bpy.ops.file.make_paths_relative() if bpy.data.filepath else None
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / f"{name}.blend"), compress=True, relative_remap=True)

    # Everything below looks only at the exported file, re-imported into a clean scene.
    reset()
    bpy.ops.import_scene.gltf(filepath=str(glb))
    bpy.context.view_layer.update()
    got = parts()
    corners = np.array([o.matrix_world @ Vector(c) for o in got for c in o.bound_box])
    lo, hi = corners.min(0), corners.max(0)
    tris = degenerate = 0
    for o in got:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
        degenerate += sum(t.area < 1e-12 for t in o.data.loop_triangles)
    mats = {m.name for o in got for m in o.data.materials if m}
    textures = [f"{i.name} {i.size[0]}x{i.size[1]}" for i in bpy.data.images if i.size[0]]
    issues = []
    if tris != expected:
        issues.append(f"triangle count changed on export: {expected} -> {tris}")
    if max_tris and tris > max_tris:
        issues.append(f"over the triangle budget of {max_tris}")
    if degenerate:
        issues.append(f"{degenerate} zero-area triangles")
    if overlap > 0.002:
        issues.append(f"{overlap:.1%} of used UV space overlaps")
    if not all(o.data.uv_layers for o in got if not o.name.endswith("_Glass")):
        issues.append("missing UVs")
    if abs(lo[2] + below) > 0.005:
        issues.append(f"base is at z={lo[2]:.3f} m, not on the ground")
    if any((o.matrix_world.to_scale() - Vector((1, 1, 1))).length > 1e-4 for o in got):
        issues.append("unapplied scale")
    if len(textures) < len(images):
        issues.append("textures missing from the GLB")
    report = [f"# {title}", "",
              f"- Triangles: {tris}", f"- Materials: {len(mats)} ({', '.join(sorted(mats))})",
              f"- Textures: {', '.join(textures)}",
              *([f"- Separate nodes: {', '.join(o.name for o in got if o.location.length > 1e-6)}"] if len(got) > 1 else []),
              "- Size: " + " x ".join(f"{v:.2f}" for v in hi - lo) + " m (width x depth x height)",
              f"- UV islands: {charts}, space used: {used:.0%}, overlapping: {overlap:.2%}",
              f"- Hidden faces removed: {hidden}", f"- File: {glb.stat().st_size / 1e6:.1f} MB",
              f"- Issues: {'; '.join(issues) or 'none'}", "- Soundness:", *("  " + f for f in faults)]
    (folder / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    _lap("export and check")
    for line in report[2:]:
        log(line[2:])
    contact_sheet(got, folder / "preview.png", 1300 if LARGE else 480 if DRAFT else 640, 24 if DRAFT else 64)
    _lap("preview")
    if DRAFT:
        log(f"draft preview: source/{name}/preview.png (assets/models not touched)")
        return
    # Move into the game in one step, so that an open Godot editor never reads a half-written file.
    MODELS.mkdir(parents=True, exist_ok=True)
    os.replace(glb, MODELS / f"{name}.glb")
    log(f"published: assets/models/{name}.glb")
