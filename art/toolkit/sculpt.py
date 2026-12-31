"""Digital clay for characters: soft shapes that melt into each other, folds, wrinkles and carved lines.

A Clay is a block of space cut into small cubes (voxels). Each cube knows how far it is from the
surface: negative inside, positive outside. That makes soft joins and clean cuts simple sums.
clay.mesh() turns it into the detailed mesh, retopo() into the light one that the game gets.

Same conventions as kit.py: metres, Z up, front faces -Y.
"""
import math

import bmesh
import bpy
import numpy as np
import openvdb
from mathutils import Matrix, Vector

FAR = 1.0


def _v(p):
    return np.array(p, dtype="f4")


def smoothstep(low, high, x):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def noise(x, y, z, scale, seed=0):
    """Smooth random bumps from -1 to 1, about 1/scale metres wide."""
    table = np.random.default_rng(seed).uniform(-1, 1, 4096).astype("f4")
    x, y, z = np.broadcast_arrays(x * scale, y * scale, z * scale)
    ix, iy, iz = (np.floor(a).astype("i4") for a in (x, y, z))
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = (f * f * (3 - 2 * f) for f in (fx, fy, fz))

    def corner(a, b, c):
        return table[((ix + a) * 73856093 ^ (iy + b) * 19349663 ^ (iz + c) * 83492791) & 4095]

    def along(b, c):
        low = corner(0, b, c)
        return low + (corner(1, b, c) - low) * fx

    near = along(0, 0) + (along(1, 0) - along(0, 0)) * fy
    far = along(0, 1) + (along(1, 1) - along(0, 1)) * fy
    return near + (far - near) * fz


def fbm(x, y, z, scale, octaves=3, seed=0):
    total, size, weight = 0, 1.0, 0
    for i in range(octaves):
        total = total + noise(x, y, z, scale * 2 ** i, seed + i) * size
        weight += size
        size *= 0.5
    return total / weight


def turn(rot):
    """Rotation matrix from degrees round X, Y and Z, as in Blender."""
    return np.array(Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[1]), 3, "Y")
                    @ Matrix.Rotation(math.radians(rot[0]), 3, "X"), dtype="f4")


# ------------------------------------------------------------------- shapes
# Each one returns (lowest corner, highest corner, distance function of x, y, z).

def ball(centre, radius, rot=None):
    c = _v(centre)
    r = _v(radius if isinstance(radius, (tuple, list)) else (radius,) * 3)
    m = turn(rot) if rot else np.eye(3, dtype="f4")
    reach = np.abs(m) @ r if rot else r

    def distance(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        if rot:
            x, y, z = (m[0, i] * x + m[1, i] * y + m[2, i] * z for i in range(3))
        k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
        k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
        return np.where(k0 < 1e-4, -r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-6))
    return c - reach, c + reach, distance


def limb(p0, r0, p1, r1):
    """A capsule that is r0 thick at p0 and r1 thick at p1."""
    a, b = _v(p0), _v(p1)
    ab = b - a
    length2 = float(ab @ ab)

    def distance(x, y, z):
        x, y, z = x - a[0], y - a[1], z - a[2]
        t = np.clip((x * ab[0] + y * ab[1] + z * ab[2]) / length2, 0, 1)
        return np.sqrt((x - ab[0] * t) ** 2 + (y - ab[1] * t) ** 2 + (z - ab[2] * t) ** 2) - (r0 + (r1 - r0) * t)
    r = max(r0, r1)
    return np.minimum(a, b) - r, np.maximum(a, b) + r, distance


def curve(points, steps=6, closed=False):
    """A smooth line through points, as a list of points. Extra numbers such as a radius come along."""
    p = np.array(points, "f4")
    n = len(p)
    pick = (lambda i: p[i % n]) if closed else (lambda i: p[min(max(i, 0), n - 1)])
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (pick(i + k) for k in (-1, 0, 1, 2))
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(out[0] if closed else p[-1])
    return np.array(out)


def rope(points, radius, steps=6, closed=False):
    """A tube along points: (x, y, z) or (x, y, z, radius)."""
    line = curve(points, steps, closed)
    radii = line[:, 3] if line.shape[1] > 3 else np.full(len(line), radius)
    pieces = [limb(line[i, :3], float(radii[i]), line[i + 1, :3], float(radii[i + 1])) for i in range(len(line) - 1)
              if np.linalg.norm(line[i + 1, :3] - line[i, :3]) > 1e-6]

    def distance(x, y, z):
        out = None
        for _, _, one in pieces:
            d = one(x, y, z)
            out = d if out is None else np.minimum(out, d)
        return out
    return np.min([s[0] for s in pieces], 0), np.max([s[1] for s in pieces], 0), distance


def block(centre, size, rounding=0.005, rot=None):
    c, half = _v(centre), _v(size) / 2 - rounding
    m = turn(rot) if rot else np.eye(3, dtype="f4")
    reach = np.abs(m) @ (half + rounding)

    def distance(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        if rot:
            x, y, z = (m[0, i] * x + m[1, i] * y + m[2, i] * z for i in range(3))
        qx, qy, qz = np.abs(x) - half[0], np.abs(y) - half[1], np.abs(z) - half[2]
        outside = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
        return outside + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - rounding
    return c - reach, c + reach, distance


def disc(centre, axis, radius, half, rounding=0.002):
    """A short round drum with soft edges."""
    c, n = _v(centre), _v(axis) / np.linalg.norm(axis)
    r = radius + half

    def distance(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        along = x * n[0] + y * n[1] + z * n[2]
        out = np.sqrt(np.maximum(x * x + y * y + z * z - along * along, 0))
        qa, qr = np.abs(along) - half + rounding, out - radius + rounding
        return np.sqrt(np.maximum(qa, 0) ** 2 + np.maximum(qr, 0) ** 2) + np.minimum(np.maximum(qa, qr), 0) - rounding
    return c - r, c + r, distance


def both(a, b):
    """Only where two shapes overlap."""
    return np.maximum(a[0], b[0]), np.minimum(a[1], b[1]), lambda x, y, z: np.maximum(a[2](x, y, z), b[2](x, y, z))


def ring(centre, axis, radius, thick, steps=20):
    """A hoop of thick tube. radius: a number, or one for each of the two directions across the axis."""
    c, n = _v(centre), Vector(axis).normalized()
    u = n.cross(Vector((0, 0, 1))) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    u.normalize()
    v = u.cross(n)
    ru, rv = radius if isinstance(radius, (tuple, list)) else (radius, radius)
    return rope([c + _v(u) * ru * math.cos(math.tau * i / steps) + _v(v) * rv * math.sin(math.tau * i / steps)
                 for i in range(steps)], thick, steps=1, closed=True)


def half_space(point, normal):
    """Everything on the side of a plane that normal points away from."""
    p, n = _v(point), _v(normal) / np.linalg.norm(normal)
    return np.full(3, -1e3), np.full(3, 1e3), lambda x, y, z: (x - p[0]) * n[0] + (y - p[1]) * n[1] + (z - p[2]) * n[2]


def outermost(clays, start, toward, reach=0.4, lift=0.0):
    """The last point of the clays on the way from start towards another point: where something laid on top of them touches."""
    start = _v(start)
    way = _v(toward) - start
    way /= np.linalg.norm(way)
    ray = start + way * np.linspace(0, reach, 500)[:, None]
    d = np.min([c.distance(ray) for c in clays], axis=0)
    return ray[len(ray) - 1 - int(np.argmax(d[::-1] < 0))] + way * lift


# --------------------------------------------------------------------- clay

def _melt(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


class Clay:
    def __init__(self, low, high, voxel):
        self.low, self.voxel = _v(low), voxel
        self.count = np.ceil((_v(high) - self.low) / voxel).astype(int) + 1
        self.d = np.full(self.count, FAR, "f4")

    def grid(self, window=None):
        """The x, y and z of the cubes, ready for broadcasting."""
        window = window or (slice(None),) * 3
        axes = [(self.low[i] + np.arange(self.count[i], dtype="f4") * self.voxel)[window[i]] for i in range(3)]
        return axes[0][:, None, None], axes[1][None, :, None], axes[2][None, None, :]

    def _window(self, low, high, margin):
        a = np.clip(np.floor((low - margin - self.low) / self.voxel).astype(int), 0, self.count)
        b = np.clip(np.ceil((high + margin - self.low) / self.voxel).astype(int) + 1, 0, self.count)
        return tuple(slice(int(p), int(q)) for p, q in zip(a, b))

    def add(self, shape, melt=0.0, reach=None):
        """Put a shape on, melted into what is there over about melt metres."""
        low, high, distance = shape
        window = self._window(low, high, max(melt * 2, self.voxel * 4) if reach is None else reach)
        if any(s.stop <= s.start for s in window):
            return self
        self.d[window] = _melt(self.d[window], distance(*self.grid(window)), melt)
        return self

    def cut(self, shape, melt=0.0):
        """Take a shape away, with an edge rounded over about melt metres."""
        low, high, distance = shape
        window = self._window(low, high, max(melt * 2, self.voxel * 4))
        if any(s.stop <= s.start for s in window):
            return self
        self.d[window] = -_melt(-self.d[window], distance(*self.grid(window)), melt)
        return self

    def keep(self, shape, melt=0.0):
        """Take everything away that is not inside the shape."""
        self.d = -_melt(-self.d, -shape[2](*self.grid()), melt)
        return self

    def merge(self, other, melt=0.0):
        self.d = _melt(self.d, other.d, melt)
        return self

    def without(self, other, gap=0.0, melt=0.0):
        """Take another clay in the same block away, and gap metres more."""
        self.d = -_melt(-self.d, other.d - gap, melt)
        return self

    def within(self, other, melt=0.0):
        self.d = -_melt(-self.d, -other.d, melt)
        return self

    def swell(self, amount):
        """Grow by a number, or by an amount for each cube (a function of x, y, z)."""
        self.d = self.d - (amount(*self.grid()) if callable(amount) else amount)
        return self

    def copy(self):
        new = object.__new__(Clay)
        new.low, new.voxel, new.count, new.d = self.low, self.voxel, self.count, self.d.copy()
        return new

    def add_mesh(self, ob, melt=0.0, band=14):
        """Put on a closed mesh object, such as a base mesh."""
        deps = bpy.context.evaluated_depsgraph_get()
        me = ob.evaluated_get(deps).to_mesh()
        me.transform(ob.matrix_world)
        me.calc_loop_triangles()
        co, tri = np.empty(len(me.vertices) * 3, "f4"), np.empty(len(me.loop_triangles) * 3, "i4")
        me.vertices.foreach_get("co", co)
        me.loop_triangles.foreach_get("vertices", tri)
        # OpenVDB wants the points in cubes, and triangles that turn the other way round.
        points = (co.reshape(-1, 3) - self.low) / self.voxel
        solid = openvdb.FloatGrid.createLevelSetFromPolygons(
            points, triangles=tri.reshape(-1, 3).astype("u4"), transform=openvdb.createLinearTransform(1.0), halfWidth=band)
        part = np.empty(self.count, "f4")
        solid.copyToArray(part)
        self.d = _melt(self.d, part * self.voxel, melt)
        return self

    def distance(self, points):
        """How far points (n, 3) are from the surface."""
        at = (np.asarray(points, "f4") - self.low) / self.voxel
        base = np.clip(np.floor(at).astype(int), 0, self.count - 2)
        f = np.clip(at - base, 0, 1)
        total = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                    total = total + w * self.d[base[:, 0] + a, base[:, 1] + b, base[:, 2] + c]
        return total

    def mesh(self, name, smooth=0, biggest=True):
        """The surface as a dense mesh object. biggest: drop crumbs that are not joined to the body."""
        d = self.d.copy()
        for axis in range(3):  # close it at the walls of the block
            edge = [slice(None)] * 3
            for end in (0, -1):
                edge[axis] = end
                d[tuple(edge)] = np.maximum(d[tuple(edge)], self.voxel)
        limit = self.voxel * 4
        grid = openvdb.FloatGrid(limit)
        grid.copyFromArray(np.clip(d, -limit, limit))
        points, quads = grid.convertToQuads(isovalue=0.0)
        me = bpy.data.meshes.new(name)
        me.from_pydata((points * self.voxel + self.low).tolist(), [], quads[:, ::-1].tolist())
        me.update()
        bm = bmesh.new()
        bm.from_mesh(me)
        if biggest:
            _keep_biggest(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for _ in range(smooth):
            bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        return ob


def _keep_biggest(bm):
    seen, groups = set(), []
    for start in bm.verts:
        if start in seen:
            continue
        stack, group = [start], []
        seen.add(start)
        while stack:
            v = stack.pop()
            group.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        groups.append(group)
    groups.sort(key=len)
    for group in groups[:-1]:
        bmesh.ops.delete(bm, geom=group, context="VERTS")


def _only(ob):
    view = bpy.context.view_layer
    for o in view.objects:
        o.select_set(o is ob)
    view.objects.active = ob


def thin_out(high, faces, name=None):
    """A light mesh that keeps the shape exactly, for thin walls and narrow gaps that even faces would tear.
    Its triangles are less regular than those of retopo()."""
    low = high.copy()
    low.data = high.data.copy()
    low.name = low.data.name = name or high.name + "_low"
    bpy.context.scene.collection.objects.link(low)
    fewer = low.modifiers.new("Fewer", "DECIMATE")
    fewer.ratio = min(1.0, faces * 2 / max(1, sum(p.loop_total - 2 for p in high.data.polygons)))
    fewer.use_collapse_triangulate = True
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(low.evaluated_get(deps), depsgraph=deps)
    low.modifiers.clear()
    low.data = me
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    return low


def retopo(high, faces, name=None):
    """A light mesh of even four-sided faces over a detailed one, pulled back onto its surface."""
    low = high.copy()
    low.data = high.data.copy()
    low.name = low.data.name = name or high.name + "_low"
    bpy.context.scene.collection.objects.link(low)
    _only(low)
    before = len(low.data.polygons)
    bm = bmesh.new()
    bm.from_mesh(low.data)
    for _ in range(3):  # QuadriFlow refuses meshes with edges of almost no length
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.scale(bm, vec=(100, 100, 100), verts=bm.verts)
    bm.to_mesh(low.data)
    bm.free()
    bpy.ops.object.quadriflow_remesh(mode="FACES", target_faces=faces, use_mesh_symmetry=False, seed=1)
    if len(low.data.polygons) in (0, before):
        raise RuntimeError(f"{high.name} could not be rebuilt with {faces} faces")
    low.data.transform(Matrix.Scale(0.01, 4))
    snap = low.modifiers.new("Snap", "SHRINKWRAP")
    snap.target, snap.wrap_method = high, "NEAREST_SURFACEPOINT"
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(low.evaluated_get(deps), depsgraph=deps)
    low.modifiers.clear()
    low.data = me
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    return low
