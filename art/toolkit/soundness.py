"""Finds faults that make a model look cheap: loose parts that touch nothing, holes that
show the inside, small bits of one part poking through another, and surfaces that lie in
the same plane and flicker. finish() runs it on the parts before they are joined."""
import math
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DIRECTIONS = 40
RAYS_ACROSS = 110
MAX_LISTED = 8


class _Surface:
    """All parts as triangles in world space, split into islands of connected faces."""

    def __init__(self, objects):
        deps = bpy.context.evaluated_depsgraph_get()
        points, tris, part, self.names, self.is_open = [], [], [], [], []
        start = 0
        for number, ob in enumerate(objects):
            shown = ob.evaluated_get(deps)
            me = shown.to_mesh()
            me.transform(ob.matrix_world)
            me.calc_loop_triangles()
            co = np.empty(len(me.vertices) * 3, "f")
            me.vertices.foreach_get("co", co)
            index = np.empty(len(me.loop_triangles) * 3, "i")
            me.loop_triangles.foreach_get("vertices", index)
            index = index.reshape(-1, 3)
            if ob.matrix_world.determinant() < 0:
                index = index[:, ::-1]
            points.append(co.reshape(-1, 3))
            tris.append(index + start)
            part.append(np.full(len(index), number))
            start += len(me.vertices)
            shown.to_mesh_clear()
            self.names.append(ob.name)
            self.is_open.append(bool(ob.get("open")))
        self.points, self.tris, self.part = np.concatenate(points), np.concatenate(tris), np.concatenate(part)
        corners = self.points[self.tris]
        cross = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        length = np.linalg.norm(cross, axis=1)
        keep = length > 1e-12
        self.tris, self.part, corners = self.tris[keep], self.part[keep], corners[keep]
        self.normals = cross[keep] / length[keep][:, None]
        self.areas = length[keep] / 2
        self.centres = corners.mean(1)
        self.point_island = self._label_islands()
        self.island = self.point_island[self.tris[:, 0]]
        self.vectors = [Vector(p) for p in self.points.tolist()]
        self.size = float(np.linalg.norm(np.ptp(self.points, axis=0)))
        self.tree = BVHTree.FromPolygons(self.vectors, self.tris.tolist())

    def _label_islands(self):
        label = np.arange(len(self.points))
        a = np.concatenate((self.tris[:, 0], self.tris[:, 1]))
        b = np.concatenate((self.tris[:, 1], self.tris[:, 2]))
        while True:
            low = np.minimum(label[a], label[b])
            new = label.copy()
            np.minimum.at(new, a, low)
            np.minimum.at(new, b, low)
            new = new[new]
            if np.array_equal(new, label):
                return np.unique(label, return_inverse=True)[1].reshape(-1)
            label = new

    def name(self, tri):
        return self.names[self.part[tri]]


def _place(p):
    return "(%.2f, %.2f, %.2f)" % tuple(p)


def _loose_parts(s, touch, ground=None):
    count = int(s.point_island.max()) + 1
    parent = list(range(count))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    island = s.island
    for a, b in s.tree.overlap(s.tree):
        if island[a] != island[b]:
            parent[root(island[a])] = root(island[b])
    for v, where in enumerate(s.vectors):
        mine = root(s.point_island[v])
        for _, _, tri, _ in s.tree.find_nearest_range(where, touch):
            other = root(island[tri])
            if other != mine:
                parent[mine] = other
                mine = other
    area = defaultdict(float)
    members = defaultdict(list)
    for tri, own in enumerate(island):
        group = root(own)
        area[group] += s.areas[tri]
        members[group].append(tri)
    if not area:
        return []
    body = max(area, key=area.get)
    if ground is not None:                    # separate things that stand on the ground do not float
        members = {g: m for g, m in members.items() if s.points[s.tris[m].ravel(), 2].min() > ground}
    return [(area[g], f"{s.name(m[0])} floats at {_place(s.centres[m].mean(0))}")
            for g, m in members.items() if g != body]


def _looks(s):
    """What can be seen from outside, a little below the horizon and up: (triangle, point, direction)."""
    middle = Vector((s.points.min(0) + s.points.max(0)) / 2)
    radius = s.size / 2 * 1.02
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(DIRECTIONS):
        z = 1 - 1.12 * (i + 0.5) / DIRECTIONS
        flat = math.sqrt(max(0, 1 - z * z))
        toward = -Vector((flat * math.cos(golden * i), flat * math.sin(golden * i), z))
        side = toward.orthogonal().normalized()
        up = toward.cross(side)
        for a in range(RAYS_ACROSS):
            for b in range(RAYS_ACROSS):
                x, y = 2 * (a + 0.5) / RAYS_ACROSS - 1, 2 * (b + 0.5) / RAYS_ACROSS - 1
                if x * x + y * y > 1:
                    continue
                hit, _, tri, _ = s.tree.ray_cast(middle + (side * x + up * y) * radius - toward * radius * 1.5, toward)
                if hit is not None:
                    yield tri, hit, toward


def _holes_and_flicker(s):
    inside, flicker = defaultdict(list), defaultdict(list)
    near = s.size * 0.0002
    for tri, hit, toward in _looks(s):
        normal = Vector(s.normals[tri])
        if not s.is_open[s.part[tri]] and normal.dot(toward) > 0.08:
            inside[s.part[tri]].append(hit)
            continue
        for _, other_normal, other, _ in s.tree.find_nearest_range(hit, near):
            if s.island[other] != s.island[tri] and abs(other_normal.dot(normal)) > 0.998:
                flicker[tuple(sorted((s.name(tri), s.name(other))))].append(hit)
                break
    holes = [(len(p), f"inside of {s.names[part]} shows near {_place(np.median(np.array(p), axis=0))}, {len(p)} looks")
             for part, p in inside.items() if len(p) >= 4]
    planes = [(len(p), f"{a} and {b} share a plane near {_place(np.median(np.array(p), axis=0))}, {len(p)} looks")
              for (a, b), p in flicker.items() if len(p) >= 4]
    return holes, planes


def _is_inside(tree, where):
    votes = 0
    for direction in (Vector((0.31, 0.17, 0.93)), Vector((-0.72, 0.61, 0.33)), Vector((0.12, -0.95, 0.28))):
        start, crossings = where, 0
        while crossings < 40:
            hit, _, _, _ = tree.ray_cast(start, direction)
            if hit is None:
                break
            crossings += 1
            start = hit + direction * 1e-5
        votes += crossings % 2
    return votes >= 2


def _pokes(s):
    """Small patches of a part that stick out of the closed part they are buried in."""
    count = int(s.point_island.max()) + 1
    tris_of = [[] for _ in range(count)]
    for tri, own in enumerate(s.island):
        tris_of[own].append(tri)
    boxes = []
    for own in range(count):
        p = s.points[s.point_island == own]
        boxes.append((p.min(0), p.max(0)))
    trees = {}
    found = []
    for own in range(count):
        if len(tris_of[own]) < 8 or s.is_open[s.part[tris_of[own][0]]]:
            continue
        own_points = np.nonzero(s.point_island == own)[0]
        hidden = np.zeros(len(own_points), bool)
        cover = {}
        for other in range(count):
            if other == own or len(tris_of[other]) < 12:
                continue
            other_part = s.part[tris_of[other][0]]
            if s.is_open[other_part] or other_part == s.part[tris_of[own][0]]:
                continue
            lo, hi = boxes[other]
            within = np.nonzero(~hidden & np.all((s.points[own_points] > lo) & (s.points[own_points] < hi), axis=1))[0]
            if not len(within):
                continue
            if other not in trees:
                trees[other] = BVHTree.FromPolygons(s.vectors, s.tris[tris_of[other]].tolist())
            for i in within:
                if _is_inside(trees[other], s.vectors[own_points[i]]):
                    hidden[i] = True
                    cover[i] = other
        if not hidden.any() or hidden.all():
            continue
        out = {int(p) for p, h in zip(own_points, hidden) if not h}
        links = defaultdict(set)
        for tri in tris_of[own]:
            a, b, c = (int(v) for v in s.tris[tri])
            for v, w in ((a, b), (b, c), (c, a)):
                links[v].add(w)
                links[w].add(v)
        patches = []
        while out:
            stack, patch = [out.pop()], []
            while stack:
                v = stack.pop()
                patch.append(v)
                for w in links[v] & out:
                    out.discard(w)
                    stack.append(w)
            patches.append(patch)
        biggest = max(len(p) for p in patches)
        blocker = s.names[s.part[tris_of[next(iter(cover.values()))][0]]]
        for patch in patches:
            extent = float(np.linalg.norm(np.ptp(s.points[patch], axis=0)))
            is_minor = len(patch) < biggest or hidden.mean() > 0.9
            if is_minor and extent < s.size * 0.045:
                found.append((extent, f"{s.names[s.part[tris_of[own][0]]]} pokes through {blocker} at "
                                      f"{_place(s.points[patch].mean(0))}, {extent * 1000:.0f} mm"))
    return found


def check(objects, ground=None):
    """Returns {kind: [description, ...]}, the worst first. ground: height of the ground, for
    models made of several things that stand next to each other."""
    s = _Surface(objects)
    holes, planes = _holes_and_flicker(s)
    results = {"loose": _loose_parts(s, s.size * 0.0025, ground), "holes": holes, "flicker": planes, "pokes": _pokes(s)}
    return {kind: [text for _, text in sorted(items, key=lambda i: -i[0])] for kind, items in results.items()}


def lines(results):
    """The results as short lines for the log and the report."""
    out = []
    for kind, items in results.items():
        out.append(f"{kind}: {len(items) or 'none'}")
        out += [f"  {item}" for item in items[:MAX_LISTED]]
    return out
