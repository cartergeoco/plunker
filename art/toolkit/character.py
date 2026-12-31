"""Characters: detailed clay pieces become one light, rigged and animated model for the game.

A build script makes a Piece for each thing that has its own material (skin, glove, sleeve),
lists the bones, writes the animations as functions of time, and calls finish_character().
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import kit
from kit import Shader, log, rgb, shift
from sculpt import *
from sculpt import retopo, thin_out

FPS = 30
BASE = kit.ROOT / "base" / "human_base.blend"


def base_mesh(name, divide=2):
    """One of the CC0 base meshes, smoothed by dividing its faces."""
    with bpy.data.libraries.load(str(BASE)) as (_, into):
        into.objects = [name]
    ob = into.objects[0]
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("Divide", "SUBSURF").levels = divide
    bpy.context.view_layer.update()
    return ob


# ----------------------------------------------------------------- materials

def flesh(name, color, light=None, dark=None, flush="#c4553f", spots=None, spot_size=0.0, rough=0.5, dab=70,
          contrast=0.8, pores=0.00025):
    """Soft painted skin: broad brush strokes, warm where the mask "flush" says so (knuckles, noses),
    darker in the folds, and with optional spots."""
    s = Shader(name)
    light, dark = light or shift(color, 0.3), dark or shift(color, -0.4)
    broad, fine = s.dabs(dab, (0.45, 1, 1), 0.3), s.dabs(dab * 2.4, (0.45, 1, 1), 0.25)
    mottle = s.noise(dab * 0.22, 3, 0.55)
    up = s.node("ShaderNodeSeparateXYZ", [s.node("ShaderNodeNewGeometry", output="Normal")], output=2) * 0.5 + 0.5
    tone = (broad * 0.34 + fine * 0.2 + mottle * 0.6 - 0.53) * contrast + 0.5 + (up - 0.5) * 0.28
    c = s.mix(rgb(dark), rgb(color), tone.step(-0.15, 0.5))
    c = s.mix(c, rgb(light), tone.step(0.45, 1.1) * 0.8)
    c = s.mix(c, rgb(flush), s.mask("flush") * (mottle * 0.7 + 0.45))
    if spots:
        cell = s.cells(1 / spot_size)
        ragged = cell + (s.noise(3 / spot_size, 2) - 0.5) * 0.25
        c = s.mix(c, rgb(spots), ragged.step(0.34, 0.24) * s.mask("spots"))
    hollow = s.cavity(0.012)
    c = s.mix(c, s.mix(rgb(shift(dark, -0.2)), rgb(shift(flush, -0.45)), 0.55), hollow * 0.6)
    c = s.mix(c, rgb(shift(dark, -0.35)), s.mask("line") * 0.75)
    c = s.mix(c, rgb(shift(shift(flush, -0.6), -0.3)), s.mask("deep") * 0.85)                    # the inside of a mouth
    pore = s.cells(900)
    return s.done(c, rough=fine * 0.12 + rough - 0.06 + hollow * 0.15 - s.mask("wet") * 0.3,
                  height=broad * 0.5 + pore * 0.5, depth=pores)


def eyeball(name, white="#f2ead6", iris="#e0b23c", vein="#c4584a"):
    """A wet eye. The masks "iris" and "pupil" paint the look, "back" is where it turns red."""
    s = Shader(name)
    veins = s.noise(38, 5, 0.6, distort=2.5)
    line = 1 - (veins - 0.5).step(0.0, 0.028) - (0.5 - veins).step(0.0, 0.028)
    back = s.mask("back")
    c = s.mix(rgb(white), rgb(shift(vein, 0.35)), back * 0.8)
    c = s.mix(c, rgb(vein), line.step(0.0, 1.0) * back.step(0.05, 0.7) * 0.8)
    c = s.mix(c, rgb(iris), s.mask("iris"))
    c = s.mix(c, rgb("#0b0909"), s.mask("pupil"))
    return s.done(c, rough=0.12 + back * 0.1)


def fabric(name, color, light=None, dark=None, accent=None, rough=0.86, dab=45, weave=1500, wear=0.5, amount=0.25,
           relief=0.0006, metal=0.0, contrast=1.3, thread="#efe0b8"):
    """Painted cloth, leather or rubber: strokes, faded edges, dirt in the folds. weave=0 leaves the cloth pattern out.
    The mask "thread" paints stitches."""
    s = Shader(name)
    light, dark = light or shift(color, 0.32), dark or shift(color, -0.5)
    broad, fine = s.dabs(dab, (0.45, 1, 1), 0.3), s.dabs(dab * 2.6, (0.4, 1, 1), 0.25)
    mottle = s.noise(dab * 0.25, 4, 0.55)
    up = s.node("ShaderNodeSeparateXYZ", [s.node("ShaderNodeNewGeometry", output="Normal")], output=2) * 0.5 + 0.5
    tone = (broad * 0.32 + fine * 0.2 + mottle * 0.6 - 0.52) * contrast + 0.5 + (up - 0.5) * 0.3
    c = s.mix(rgb(dark), rgb(color), tone.step(0.0, 0.5))
    c = s.mix(c, rgb(light), tone.step(0.5, 1.0) * 0.75)
    if accent:
        stain = (s.noise(dab * 0.3, 4, 0.6) + (broad - 0.5) * 0.2).step(0.74 - amount * 0.6, 0.86 - amount * 0.6)
        c = s.mix(c, rgb(accent), stain * 0.55)
    edge = s.edges(0.004) * fine.step(0.05, 0.6)
    c = s.mix(c, rgb(shift(light, 0.25)), edge * wear)
    hollow = s.cavity(0.014)
    c = s.mix(c, rgb(shift(dark, -0.45)), hollow * 0.7)
    c = s.mix(c, rgb(thread), s.mask("thread") * 0.9)
    height = broad * 0.5 + fine * 0.35
    if weave:
        thread = s.node("ShaderNodeTexWave", {"Vector": s.coords(), "Scale": weave / 20, "Distortion": 1.5,
                                              "Detail": 1.0}, bands_direction="DIAGONAL")
        height = height * 0.7 + thread * 0.3
    return s.done(c, rough=fine * 0.14 + rough - 0.07 - edge * 0.12 + hollow * 0.08, metal=metal,
                  height=height, depth=relief)


# -------------------------------------------------------------------- pieces

class Piece:
    """One closed thing with one material.
    faces: how many four-sided faces the game gets. slot: which game material it uses, such as Skin or Cloth.
    masks: {name: function of points (n, 3) -> 0..1} that the material paints with.
    under: list of (clay, depth): faces that lie deeper than depth inside one of them are never seen and go.
    fine: clay with the small details (stitches, scratches) that only go into the pictures.
    bone: the one bone that carries it all, for stiff things. Without it, bones share it smoothly.
    weights: function of points -> {bone: how strongly it holds each one}, instead of the usual sharing.
    thin: keep narrow gaps and thin walls (lips, eyelids, fins), at the price of less even faces.
    node: name of its own mesh in the game, for things that are shown or hidden apart."""

    swap = (".R", ".L")

    def __init__(self, name, clay, mat, faces, slot="Cloth", masks=None, under=(), fine=None, bone=None, smooth=1,
                 only=None, node="Mesh", grain=None, weights=None, thin=False):
        self.weights = weights
        self.name, self.slot, self.under, self.bone, self.only, self.node = name, slot, under, bone, only, node
        shape = clay.mesh(name, smooth)
        self.high = fine.mesh(name + "_fine", smooth) if fine else shape
        self.high.data.materials.clear()
        self.high.data.materials.append(mat)
        if grain is not None:
            self.high["grain"] = grain
        self.low = None
        if faces and not kit.LOOK:
            self.low = (thin_out if thin else retopo)(shape, faces, name)
            _drop_hidden(self)
        if fine:
            bpy.data.objects.remove(shape)
        points = _points(self.high.data)
        for key, fn in (masks or {}).items():
            values = np.clip(fn(points), 0, 1).astype("f4")
            self.high.data.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", values)
        log(f"  {name}: {len(self.high.data.polygons)} detailed, {len(self.low.data.polygons) if self.low else 0} for the game")

    def move(self, by):
        for ob in (self.high, self.low):
            if ob:
                ob.data.transform(Matrix.Translation(by))

    def place(self, matrix):
        for ob in (self.high, self.low):
            if ob:
                ob.data.transform(matrix)

    def mirrored(self, name, across=0.0, swap=(".R", ".L")):
        """The same piece on the other side, sharing the pictures."""
        new = object.__new__(Piece)
        new.__dict__.update(self.__dict__)
        new.name, new.mirror_of, new.across, new.swap = name, self, across, swap
        return new


def _points(me):
    co = np.empty(len(me.vertices) * 3, "f4")
    me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def near(*spots):
    """Mask that is 1 at spots (point, radius) and fades out."""
    def fn(p):
        out = np.zeros(len(p), "f4")
        for centre, radius in spots:
            d = np.linalg.norm(p - np.array(centre, "f4"), axis=1) / radius
            out = np.maximum(out, np.clip(1 - d, 0, 1) ** 1.0)
        return smoothstep(0, 0.8, out)
    return fn


def along(lines, width):
    """Mask that is 1 on lines (lists of points) of a width."""
    segments = [(np.array(a[:3], "f4"), np.array(b[:3], "f4")) for line in lines for a, b in zip(line, line[1:])]

    def fn(p):
        best = np.full(len(p), 1e9, "f4")
        for a, b in segments:
            ab = b - a
            t = np.clip((p - a) @ ab / max(float(ab @ ab), 1e-12), 0, 1)
            best = np.minimum(best, np.linalg.norm(p - a - t[:, None] * ab, axis=1))
        return 1 - smoothstep(width * 0.4, width, best)
    return fn


# ------------------------------------------------------------------ pictures

def look(objects, path, views, cell=640, samples=40, lens=70, ground=None, columns=3, setup=None):
    """Pictures side by side, in the light of a soft studio.
    views: (direction the camera is in, point it looks at, how many metres fit). setup(i) runs before each picture."""
    scene = bpy.context.scene
    kit._use_gpu(scene, samples)
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = cell
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("Look")
    scene.world = world
    world.use_nodes = True
    back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    back.inputs[0].default_value, back.inputs[1].default_value = (0.55, 0.62, 0.72, 1), 0.7
    made = []
    rig = bpy.data.objects.new("LookRig", None)
    made.append(rig)
    scene.collection.objects.link(rig)
    for where, energy, size, color in (((-2.2, -2.6, 3.0), 190, 1.4, (1, 0.93, 0.83)), ((3.2, -1.8, 0.8), 80, 3, (0.75, 0.86, 1)),
                                       ((1.8, 3.0, 2.4), 260, 1.4, (0.85, 0.95, 1))):
        data = bpy.data.lights.new("LookLight", "AREA")
        data.color, data["energy"], data["size"] = color, energy, size
        lamp = bpy.data.objects.new("LookLight", data)
        lamp["where"] = where
        lamp.parent = rig
        scene.collection.objects.link(lamp)
        made.append(lamp)
    if ground is not None:
        me = bpy.data.meshes.new("LookFloor")
        me.from_pydata([(-20, -20, ground), (20, -20, ground), (20, 20, ground), (-20, 20, ground)], [], [(0, 1, 2, 3)])
        floor = bpy.data.objects.new("LookFloor", me)
        mat = bpy.data.materials.new("LookFloor")
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.17, 0.18, 0.19, 1)
        me.materials.append(mat)
        scene.collection.objects.link(floor)
        made.append(floor)
    data = bpy.data.cameras.new("LookCamera")
    data.lens, data.sensor_width, data.clip_start = lens, 36, 0.01
    camera = bpy.data.objects.new("LookCamera", data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    made.append(camera)
    for ob in scene.collection.all_objects:
        ob.hide_render = ob.type == "MESH" and ob not in objects and ob not in made
    rows = math.ceil(len(views) / columns)
    sheet = np.zeros((cell * rows, cell * columns, 3), "f4")
    temp = path.with_suffix(".tmp.png")
    for i, (direction, target, width) in enumerate(views):
        if setup:
            setup(i)
        toward, target = Vector(direction).normalized(), Vector(target)
        camera.location = target + toward * width * lens / 36
        camera.rotation_euler = (-toward).to_track_quat("-Z", "Y").to_euler()
        rig.location = target
        rig.rotation_euler = (0, 0, math.atan2(toward.x, -toward.y))
        for lamp in made:
            if lamp.type == "LIGHT":
                where = Vector(lamp["where"]) * width * 0.6
                lamp.location = where
                lamp.rotation_euler = (-where).to_track_quat("-Z", "Y").to_euler()
                lamp.data.energy = lamp.data["energy"] * (width * 0.6) ** 2
                lamp.data.size = lamp.data["size"] * width * 0.6
        scene.render.filepath = str(temp)
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(str(temp))
        img.colorspace_settings.name = "Non-Color"
        px = np.empty(cell * cell * 4, "f4")
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        row, col = rows - 1 - i // columns, i % columns
        sheet[row * cell:(row + 1) * cell, col * cell:(col + 1) * cell] = px.reshape(cell, cell, 4)[..., :3]
    temp.unlink()
    kit._save_pixels(path, sheet)
    for ob in made:
        bpy.data.objects.remove(ob)


# --------------------------------------------------------------------- bones

class Bone:
    """head and tail in metres. radius: how far its flesh reaches. up: where its Z axis points, so that
    a turn round X bends the joint (below 0 curls a finger). soft: half the length over which the bend is spread at its head."""

    def __init__(self, head, tail, parent=None, radius=0.05, up=(0, 0, 1), soft=None, carries=True):
        self.head, self.tail, self.parent = Vector(head), Vector(tail), parent
        self.radius, self.up, self.soft, self.carries = radius, Vector(up), soft or radius * 0.8, carries


def mirror_bones(bones, swap=(".R", ".L"), across=0.0):
    """Adds the other side of every bone whose name ends with swap[0]."""
    flip = lambda v, at=0.0: Vector((2 * at - v.x, v.y, v.z))
    other = lambda n: n[:-len(swap[0])] + swap[1] if n and n.endswith(swap[0]) else n
    for name, b in list(bones.items()):
        if name.endswith(swap[0]):
            bones[other(name)] = Bone(flip(b.head, across), flip(b.tail, across), other(b.parent), b.radius, flip(b.up),
                                      b.soft, b.carries)
    return bones


def share(points, bones, names):
    """How strongly each bone holds each point: only the nearest bone and its neighbour at a joint."""
    names = [n for n in names if bones[n].carries]
    index = {n: i for i, n in enumerate(names)}
    count = len(points)
    gap, ahead = np.empty((count, len(names)), "f4"), np.empty((count, len(names)), "f4")
    for i, n in enumerate(names):
        a, b = np.array(bones[n].head, "f4"), np.array(bones[n].tail, "f4")
        length = float(np.linalg.norm(b - a))
        way = (b - a) / length
        s = (points - a) @ way
        gap[:, i] = np.linalg.norm(points - a - np.clip(s, 0, length)[:, None] * way, axis=1) / bones[n].radius
        soft = bones[n].soft
        ahead[:, i] = smoothstep(-soft, soft, s)
    best = gap.argmin(1)
    weights = np.zeros((count, len(names)), "f4")
    rows = np.arange(count)
    for i, n in enumerate(names):
        mine = rows[best == i]
        if not len(mine):
            continue
        weights[mine, i] = 1
        parent = bones[n].parent
        if parent in index:
            w = ahead[mine, i]
            weights[mine, i] = w
            weights[mine, index[parent]] += 1 - w
        kids = [index[k] for k in names if bones[k].parent == n]
        if kids:
            near_kid = np.array(kids)[gap[np.ix_(mine, kids)].argmin(1)]
            reach = gap[mine, near_kid]
            w = ahead[mine, near_kid] * (reach < 1.6)
            weights[mine, near_kid] += w * weights[mine, i]
            weights[mine, i] *= 1 - w
    return weights, names


def _spread(me, weights, times):
    """Evens the weights out between neighbours, so that no edge tears."""
    ends = np.empty(len(me.edges) * 2, "i4")
    me.edges.foreach_get("vertices", ends)
    a, b = ends.reshape(-1, 2).T
    number = np.bincount(ends, minlength=len(me.vertices)).astype("f4")[:, None]
    for _ in range(times):
        total = np.zeros_like(weights)
        np.add.at(total, a, weights[b])
        np.add.at(total, b, weights[a])
        weights = weights * 0.5 + total / np.maximum(number, 1) * 0.5
    return weights


class Pose:
    """One moment of an animation. Directions are those of the character: X to its left, -Y ahead, Z up."""

    def __init__(self, bones, rest):
        self.bones, self.rest = bones, rest
        self.quat = {n: Quaternion() for n in bones}
        self.loc = {n: Vector() for n in bones}
        self.size = {}

    def world(self, name):
        b = self.bones[name]
        own = Matrix.Translation(self.loc[name]) @ self.quat[name].to_matrix().to_4x4()
        if not b.parent:
            return self.rest[name] @ own
        return self.world(b.parent) @ self.rest[b.parent].inverted() @ self.rest[name] @ own

    def turn(self, name, x=0.0, y=0.0, z=0.0):
        """Degrees round the axes of the character, on top of what the bone does already."""
        spin = Quaternion((0, 0, 1), math.radians(z)) @ Quaternion((0, 1, 0), math.radians(y)) @ Quaternion((1, 0, 0), math.radians(x))
        r = self.rest[name].to_quaternion()
        self.quat[name] = (r.inverted() @ spin @ r) @ self.quat[name]

    def bend(self, name, degrees, side=0.0, twist=0.0):
        """Degrees round the bone's own hinge."""
        self.quat[name] = self.quat[name] @ (Quaternion((0, 0, 1), math.radians(side)) @ Quaternion((1, 0, 0), math.radians(degrees))
                                             @ Quaternion((0, 1, 0), math.radians(twist)))

    def move(self, name, x=0.0, y=0.0, z=0.0):
        self.loc[name] = self.loc[name] + self.rest[name].to_quaternion().inverted() @ Vector((x, y, z))

    def scale(self, name, x, y=None, z=None):
        self.size[name] = Vector((x, x if y is None else y, x if z is None else z))

    def _set_world_turn(self, name, goal):
        b = self.bones[name]
        base = (self.world(b.parent) @ self.rest[b.parent].inverted() @ self.rest[name]) if b.parent else self.rest[name]
        self.quat[name] = base.to_quaternion().inverted() @ goal

    def aim(self, name, x=0.0, y=0.0, z=0.0):
        """Fixes how a bone stands in the world, whatever its parents do: degrees away from the rest pose."""
        spin = Quaternion((0, 0, 1), math.radians(z)) @ Quaternion((0, 1, 0), math.radians(y)) @ Quaternion((1, 0, 0), math.radians(x))
        self._set_world_turn(name, spin @ self.rest[name].to_quaternion())

    def reach(self, upper, lower, target, pole):
        """Bends two bones so that the end of the lower one is at target. The joint points towards pole (a direction)."""
        a = self.world(upper).translation
        l1 = (self.bones[upper].tail - self.bones[upper].head).length
        l2 = (self.bones[lower].tail - self.bones[lower].head).length
        way = Vector(target) - a
        far = min(max(way.length, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.9995)
        way.normalize()
        side = Vector(pole) - way * way.dot(Vector(pole))
        side.normalize()
        cos = (l1 * l1 + far * far - l2 * l2) / (2 * l1 * far)
        knee = a + way * l1 * cos + side * l1 * math.sqrt(max(0, 1 - cos * cos))
        end = a + way * far
        for name, start, stop in ((upper, a, knee), (lower, knee, end)):
            b = self.bones[name]
            self._set_world_turn(name, _frame(stop - start, side) @ _frame(b.tail - b.head, self._bend_side(upper, lower)).inverted()
                                 @ self.rest[name].to_quaternion())

    def _bend_side(self, upper, lower):
        a, b, c = self.bones[upper].head, self.bones[lower].head, self.bones[lower].tail
        way = (c - a).normalized()
        out = (b - a) - way * way.dot(b - a)
        if out.length < 1e-4:
            raise ValueError(f"{upper} and {lower} are straight in the rest pose. Bend them a little, so that the joint knows its way.")
        return out.normalized()


def _frame(way, side):
    y = way.normalized()
    z = (side - y * y.dot(side)).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_quaternion()


def wave(t, seconds, shift=0.0):
    """Swings between -1 and 1 once in this many seconds."""
    return math.sin(math.tau * (t / seconds + shift))


def ease(t, start, stop):
    x = min(max((t - start) / (stop - start), 0), 1)
    return x * x * (3 - 2 * x)


class Clip:
    """An animation: fn(pose, t) sets the pose at t seconds. A clip that loops must be the same at 0 and seconds."""

    def __init__(self, seconds, fn, loop=True):
        self.seconds, self.fn, self.loop = seconds, fn, loop


# -------------------------------------------------------------------- finish

def _armature(name, bones):
    data = bpy.data.armatures.new(name + "Skeleton")
    ob = bpy.data.objects.new(name + "Rig", data)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for n, b in bones.items():
        e = data.edit_bones.new(n)
        e.head, e.tail = b.head, b.tail
        e.align_roll(b.up)
        if b.parent:
            e.parent = data.edit_bones[b.parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for p in ob.pose.bones:
        p.rotation_mode = "QUATERNION"
    return ob


def _animate(rig, bones, clips):
    rest = {n: rig.data.bones[n].matrix_local.copy() for n in bones}
    rig.animation_data_create()
    loop_faults = []
    for name, clip in clips.items():
        action = bpy.data.actions.new(name)
        rig.animation_data.action = action
        frames = round(clip.seconds * FPS)
        last = {}
        first = None
        for f in range(frames + 1):
            pose = Pose(bones, rest)
            clip.fn(pose, clip.seconds * f / frames)
            if first is None:
                first = pose
            for n in bones:
                p = rig.pose.bones[n]
                q = pose.quat[n].normalized()
                if n in last and q.dot(last[n]) < 0:
                    q = -q
                last[n] = q
                p.rotation_quaternion, p.location, p.scale = q, pose.loc[n], pose.size.get(n, Vector((1, 1, 1)))
                p.keyframe_insert("rotation_quaternion", frame=f)
                p.keyframe_insert("location", frame=f)
                p.keyframe_insert("scale", frame=f)
        if clip.loop:
            worst = max(math.degrees(first.quat[n].rotation_difference(pose.quat[n]).angle) % 360 for n in bones)
            worst = min(worst, 360 - worst)
            if worst > 1 or max((first.loc[n] - pose.loc[n]).length for n in bones) > 0.002:
                loop_faults.append(f"{name} jumps by {worst:.1f} degrees where it starts again")
        rig.animation_data.action = None
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        track.strips.new(name, 0, action)
        track.mute = True
        for p in rig.pose.bones:
            p.rotation_quaternion, p.location, p.scale = Quaternion(), Vector(), Vector((1, 1, 1))
    return loop_faults


def _drop_hidden(piece):
    """Takes away the faces that lie deep inside other pieces."""
    if not piece.under:
        return
    points = _points(piece.low.data)
    deep = np.zeros(len(points), bool)
    for clay, depth in piece.under:
        deep |= clay.distance(points) < -depth
    bm = bmesh.new()
    bm.from_mesh(piece.low.data)
    bm.verts.ensure_lookup_table()
    gone = [f for f in bm.faces if all(deep[v.index] for v in f.verts)]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(piece.low.data)
    bm.free()


def _unwrap(ob, size, widest):
    """Folded skin, such as the inside of a mouth, can land on itself when it is laid flat. Then smaller charts help."""
    for angle in range(widest, 40, -9):
        charts = _lay_flat(ob, size, angle)
        overlap = kit._uv_coverage(ob.data)[1]
        if overlap < 0.0005:
            break
        log(f"  {overlap:.2%} overlap with charts of {angle} degrees")
    return charts


def _lay_flat(ob, size, angle):
    charts = kit._mark_charts(ob.data, angle)
    kit_view = bpy.context.view_layer
    for o in kit_view.objects:
        o.select_set(o is ob)
    kit_view.objects.active = ob
    if not ob.data.uv_layers:
        ob.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=6 / size, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    return charts


def finish_character(name, pieces, bones, clips, size=2048, reach=0.004, max_tris=30000, shade=0.05, spread=4, views=None,
                     pose_views=None, widest=75):
    """Turns pieces into assets/models/<name>.glb: one skeleton, one set of pictures, all animations.
    widest: up to how many degrees a piece of the texture layout may curve. Lower it if the build log says that pieces overlap."""
    folder = kit.ROOT / "source" / name
    title = "".join(w.capitalize() for w in name.split("_"))
    if kit.LOOK:
        shown = []
        for p in pieces:
            one = kit._joined(p.name, [p.high], bpy.context.scene.collection)
            if hasattr(p, "mirror_of"):
                one.data.transform(Matrix.Translation((2 * p.across, 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0)))
                one.data.flip_normals()
            shown.append(one)
        look(shown, folder / "preview.png", views, 900 if kit.LARGE else 560, 32)
        log(f"look: source/{name}/preview.png")
        return
    size = min(1024, size) if kit.DRAFT else size
    scene = bpy.context.scene
    own = [p for p in pieces if not hasattr(p, "mirror_of")]
    source = bpy.data.collections.new("Detailed")
    scene.collection.children.link(source)

    high = kit._joined(title + "_high", [p.high for p in own], source)
    for i, p in enumerate(own):
        me = p.low.data
        me.materials.clear()
        for key in list(me.attributes.keys()):
            if me.attributes[key].is_internal or key in ("position",) or me.attributes[key].is_required:
                continue
            me.attributes.remove(me.attributes[key])
        me.attributes.new("piece", "INT", "FACE").data.foreach_set("value", np.full(len(me.polygons), i, "i4"))
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    lows = [p.low for p in own]
    if len(lows) > 1:
        with bpy.context.temp_override(active_object=lows[0], object=lows[0], selected_objects=lows, selected_editable_objects=lows):
            bpy.ops.object.join()
    ob = lows[0]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    kit._lap("light meshes")
    charts = _unwrap(ob, size, widest)
    kit._lap("unwrap")
    for p in own:
        p.high.hide_render = True
    places = np.array([(i % 6 * 2.5, i // 6 * 2.5, 0) for i in range(len(own))], "f4")
    corners, sizes, owner = np.empty(len(ob.data.loops), "i4"), np.empty(len(ob.data.polygons), "i4"), np.empty(len(ob.data.polygons), "i4")
    ob.data.loops.foreach_get("vertex_index", corners)
    ob.data.polygons.foreach_get("loop_total", sizes)
    ob.data.attributes["piece"].data.foreach_get("value", owner)
    of_point = np.zeros(len(ob.data.vertices), "i4")
    of_point[corners] = np.repeat(owner, sizes)
    apart = (places[of_point], np.repeat(places, [len(p.high.data.vertices) for p in own], axis=0))
    images, strength = kit._bake(ob, folder / "textures", size, high=high, reach=reach, shade=shade, apart=apart)
    kit._lap("bake")
    used, overlap, count = kit._uv_coverage(ob.data)
    kit._save_pixels(folder / "uv.png", np.repeat((count > 0)[..., None] * 0.8, 3, axis=2))

    slots = list(dict.fromkeys(p.slot for p in own))
    materials = {}
    for slot in slots:
        materials[slot] = kit._game_material(f"{title}{slot}", images, strength)
    rig = _armature(title, bones)
    nodes = {}
    loose_points = 0
    for i, p in enumerate(own):
        for q in [p] + [m for m in pieces if getattr(m, "mirror_of", None) is p]:
            part = bpy.data.objects.new(q.name, ob.data.copy())
            scene.collection.objects.link(part)
            bm = bmesh.new()
            bm.from_mesh(part.data)
            layer = bm.faces.layers.int["piece"]
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[layer] != i], context="FACES")
            if q is not p:
                for v in bm.verts:
                    v.co.x = 2 * q.across - v.co.x
                bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.to_mesh(part.data)
            bm.free()
            part.data.materials.clear()
            part.data.materials.append(materials[q.slot])
            part.data.polygons.foreach_set("material_index", np.zeros(len(part.data.polygons), "i4"))
            other = (lambda n: n[:-2] + q.swap[1] if n.endswith(q.swap[0]) else n) if q is not p else (lambda n: n)
            if q.bone:
                part.vertex_groups.new(name=other(q.bone)).add(range(len(part.data.vertices)), 1.0, "REPLACE")
            else:
                far_side = p.swap[1] if any(getattr(m, "mirror_of", None) is p for m in pieces) else None
                chosen = [other(n) for n in (q.only or bones) if not (far_side and n.endswith(far_side))]
                if q.weights:
                    given = q.weights(_points(part.data))
                    names, weights = list(given), np.stack(list(given.values()), 1).astype("f4")
                else:
                    weights, names = share(_points(part.data), bones, chosen)
                weights = _spread(part.data, weights, spread)
                top = np.argsort(-weights, axis=1)[:, :4]
                kept = np.zeros_like(weights)
                np.put_along_axis(kept, top, np.take_along_axis(weights, top, 1), 1)
                kept[kept < 0.01] = 0
                total = kept.sum(1, keepdims=True)
                loose_points += int((total < 1e-6).sum())
                kept /= np.maximum(total, 1e-6)
                for k, bone in enumerate(names):
                    where = np.nonzero(kept[:, k])[0]
                    if len(where):
                        group = part.vertex_groups.new(name=bone)
                        for v in where:
                            group.add((int(v),), float(kept[v, k]), "REPLACE")
            nodes.setdefault(q.node, []).append(part)
    bpy.data.objects.remove(ob)
    exported = []
    for node, group in nodes.items():
        if len(group) > 1:
            with bpy.context.temp_override(active_object=group[0], object=group[0], selected_objects=group, selected_editable_objects=group):
                bpy.ops.object.join()
        body = group[0]
        body.name = body.data.name = node
        for key in ("piece", "sharp_edge"):
            if key in body.data.attributes:
                body.data.attributes.remove(body.data.attributes[key])
        body.parent = rig
        body.modifiers.new("Skeleton", "ARMATURE").object = rig
        exported.append(body)
    kit._lap("skin")
    faults = _animate(rig, bones, clips)
    kit._lap("animations")
    glb = folder / f"{name}.glb"
    for o in bpy.context.view_layer.objects:
        o.select_set(o in exported or o is rig)
    bpy.context.view_layer.objects.active = rig
    for track in rig.animation_data.nla_tracks:
        track.mute = False
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True, export_apply=False, export_tangents=True,
                              export_animations=True, export_animation_mode="NLA_TRACKS", export_influence_nb=4,
                              export_optimize_animation_size=True, export_force_sampling=True, export_frame_step=1)
    bpy.context.preferences.filepaths.save_version = 0
    kit._lap("export")

    # Everything below looks only at the exported file, loaded into a clean scene.
    kit.reset()
    bpy.context.scene.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=str(glb))
    bpy.context.view_layer.update()
    got = [o for o in kit.parts() if not o.name.startswith("Icosphere")]
    skeleton = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    issues, tris, degenerate, unheld = list(faults), 0, 0, 0
    for o in got:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
        degenerate += sum(t.area < 1e-12 for t in o.data.loop_triangles)
        unheld += sum(sum(g.weight for g in v.groups) < 0.98 for v in o.data.vertices)
    names = {a.name for a in bpy.data.actions}
    missing = [c for c in clips if not any(c == n or n.startswith(c + "_") for n in names)]
    textures = [f"{i.name} {i.size[0]}x{i.size[1]}" for i in bpy.data.images if i.size[0]]
    if tris > max_tris:
        issues.append(f"over the triangle budget of {max_tris}")
    if degenerate:
        issues.append(f"{degenerate} zero-area triangles")
    if unheld or loose_points:
        issues.append(f"{max(unheld, loose_points)} points without a bone")
    if overlap > 0.002:
        issues.append(f"{overlap:.1%} of used UV space overlaps")
    if missing:
        issues.append(f"animations missing: {', '.join(missing)}")
    if len(skeleton.data.bones) != len(bones):
        issues.append(f"{len(skeleton.data.bones)} bones instead of {len(bones)}")
    report = [f"# {title}", "", f"- Triangles: {tris}", f"- Meshes: {', '.join(o.name for o in got)}",
              f"- Materials: {', '.join(sorted({m.name for o in got for m in o.data.materials if m}))}",
              f"- Textures: {', '.join(textures)}", f"- Bones: {len(skeleton.data.bones)}",
              f"- Animations: {', '.join(f'{n} {c.seconds:.1f} s' for n, c in clips.items())}",
              f"- UV islands: {charts}, space used: {used:.0%}, overlapping: {overlap:.2%}",
              f"- File: {glb.stat().st_size / 1e6:.1f} MB", f"- Issues: {'; '.join(issues) or 'none'}"]
    (folder / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    for line in report[2:]:
        log(line[2:])

    def rest(_):
        skeleton.data.pose_position = "REST"

    cell = 900 if kit.LARGE else 560
    look(got, folder / "preview.png", views, cell, 24 if kit.DRAFT else 48, setup=rest)
    if pose_views:
        moments, cameras = zip(*[((clip, t), view) for clip, t, view in pose_views])

        def strike(i):
            clip, t = moments[i]
            skeleton.data.pose_position = "POSE"
            show(skeleton, clip, t)
        look(got, folder / "poses.png", cameras, cell, 24 if kit.DRAFT else 48, setup=strike)
    kit._lap("pictures")
    if kit.DRAFT:
        log(f"draft: source/{name}/preview.png and poses.png (assets/models not touched)")
        return
    kit.MODELS.mkdir(parents=True, exist_ok=True)
    kit.os.replace(glb, kit.MODELS / f"{name}.glb")
    log(f"published: assets/models/{name}.glb")


def show(skeleton, clip, t):
    """Puts a loaded skeleton into one moment of a clip."""
    action = next(a for a in bpy.data.actions if a.name == clip or a.name.startswith(clip + "_"))
    skeleton.animation_data_create()
    for track in skeleton.animation_data.nla_tracks:
        track.mute = True
    skeleton.animation_data.action = action
    if action.slots:
        skeleton.animation_data.action_slot = action.slots[0]
    bpy.context.scene.frame_set(int(t * FPS), subframe=t * FPS % 1)
