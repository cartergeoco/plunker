"""Faces that the unwrapping collapses to a point or a line get no picture points, and show as pale, glossy smears: up to 13 % of a skin.
And faces without any size in the world stay as large as a metre: fifty of them took two thirds of Bertha's picture, and all her skin was blurred.
Here both are laid flat again, each along the axis it faces most. In lay_flat(), in object mode, after average_islands_scale() and before pack_islands():
    import rescue
    rescue.mend(ob.data)"""
import numpy as np


def rescue(co, corner, face_of, uv, poor=0.06, rich=50):
    """co: points. corner, face_of: point and face of each loop, in order. uv: of each loop. Gives back the new uv and how many faces were mended.
    poor, rich: less or more than this many times the usual share of the picture is a mistake."""
    start = np.flatnonzero(np.r_[True, face_of[1:] != face_of[:-1]])
    after = np.arange(len(corner)) + 1
    after[np.r_[start[1:], len(corner)] - 1] = start
    a, b, faces = co[corner], co[corner[after]], face_of.max() + 1
    way = np.stack([np.bincount(face_of, c, faces) for c in np.cross(a, b).T], 1) / 2
    area = np.linalg.norm(way, axis=1)
    flat = np.abs(np.bincount(face_of, uv[:, 0] * uv[after, 1] - uv[after, 0] * uv[:, 1], faces)) / 2
    share = flat / np.maximum(area, 1e-12)
    order = np.argsort(share)
    usual = share[order][np.searchsorted(np.cumsum(area[order]), area.sum() / 2)]
    lost = (share < poor * usual) | (share > rich * usual)
    axis = np.abs(way).argmax(1)
    sign = np.sign(way[np.arange(faces), axis])
    one, two = np.array((1, 2, 0))[axis], np.array((2, 0, 1))[axis]
    loops = np.arange(len(corner))
    new = np.stack([a[loops, one[face_of]] * sign[face_of], a[loops, two[face_of]]], 1) * np.sqrt(usual)
    return np.where(lost[face_of][:, None], new, uv), int(lost.sum())


def mend(me):
    """For Blender: the same on a mesh, in object mode."""
    co, corner, many, uv = np.empty(len(me.vertices) * 3, "f4"), np.empty(len(me.loops), "i4"), np.empty(len(me.polygons), "i4"), np.empty(len(me.loops) * 2,
                                                                                                                                           "f4")
    me.vertices.foreach_get("co", co)
    me.loops.foreach_get("vertex_index", corner)
    me.polygons.foreach_get("loop_total", many)
    me.uv_layers.active.data.foreach_get("uv", uv)
    new, count = rescue(co.reshape(-1, 3), corner, np.repeat(np.arange(len(many)), many), uv.reshape(-1, 2))
    me.uv_layers.active.data.foreach_set("uv", new.astype("f4").ravel())
    return count
