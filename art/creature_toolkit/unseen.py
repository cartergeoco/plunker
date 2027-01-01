"""Skin that no player gets to see, such as the inside of a boot or what is under the coat, gets half the picture points for its size, and the rest gets
more: `import unseen` is enough. It asks from 24 places around the alien how much of each piece of the texture layout is in sight."""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import kit
import rescue

LESS, NEVER = 0.5, 0.04                                                # how large hidden pieces become, and how much of the best view still counts as hidden
_mend = rescue.mend


def in_sight(me, far=2.6, heights=(0.5, 1.65, 2.7), around=8):
    """For each face, how well the player sees it, on average of all places: 1 would be from the front everywhere."""
    me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3, "f4")
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tree = BVHTree.FromPolygons(co.tolist(), [tuple(p.vertices) for p in me.polygons])
    centre, normal = np.empty(len(me.polygons) * 3, "f4"), np.empty(len(me.polygons) * 3, "f4")
    me.polygons.foreach_get("center", centre)
    me.polygons.foreach_get("normal", normal)
    centre, normal = centre.reshape(-1, 3), normal.reshape(-1, 3)
    middle = (co.min(0) + co.max(0)) / 2
    seen, places = np.zeros(len(centre)), 0
    for k, high in enumerate(heights):
        for j in range(around):
            turn = 2 * math.pi * (j + k / len(heights)) / around
            eye = np.array((middle[0] + far * math.cos(turn), middle[1] + far * math.sin(turn), high), "f4")
            way = eye - centre
            long = np.linalg.norm(way, axis=1)
            way /= long[:, None]
            facing = (way * normal).sum(1)
            places += 1
            for i in np.flatnonzero(facing > 0.08).tolist():
                if tree.ray_cast(Vector(centre[i] + normal[i] * 0.0015), Vector(way[i]), float(long[i]))[0] is None:
                    seen[i] += facing[i]
    return seen / places


def pieces(me):
    """The number of the piece of the layout of each face."""
    edge, many, seam = np.empty(len(me.loops), "i4"), np.empty(len(me.polygons), "i4"), np.empty(len(me.edges), bool)
    me.loops.foreach_get("edge_index", edge)
    me.polygons.foreach_get("loop_total", many)
    me.edges.foreach_get("use_seam", seam)
    face = np.repeat(np.arange(len(many)), many)
    order = np.argsort(edge, kind="stable")
    edge, face = edge[order], face[order]
    shared = (edge[1:] == edge[:-1]) & ~seam[edge[1:]]
    a, b, home = face[:-1][shared], face[1:][shared], np.arange(len(many))
    while True:
        new, low = home.copy(), np.minimum(home[a], home[b])
        np.minimum.at(new, a, low)
        np.minimum.at(new, b, low)
        new = new[new]
        if (new == home).all():
            return np.unique(home, return_inverse=True)[1]
        home = new


def mend(me):
    """After rescue.mend: the hidden pieces shrink. It runs before the pieces are packed, so the rest becomes larger."""
    count = _mend(me)
    skin, piece, many = np.empty(len(me.polygons), "f4"), pieces(me), np.empty(len(me.polygons), "i4")
    me.polygons.foreach_get("area", skin)
    me.polygons.foreach_get("loop_total", many)
    share = np.bincount(piece, skin * in_sight(me)) / np.maximum(np.bincount(piece, skin), 1e-12)
    hidden = share < NEVER
    uv = np.empty(len(me.loops) * 2, "f4")
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2) * np.where(hidden[np.repeat(piece, many)], LESS, 1)[:, None]
    me.uv_layers.active.data.foreach_set("uv", uv.astype("f4").ravel())
    kit.log(f"  {hidden.sum()} of {len(share)} pieces of the skin are hidden ({(skin * hidden[piece]).sum() / skin.sum():.0%}), they get fewer picture points")
    return count


rescue.mend = mend
