"""Paints over the finished skin of a creature: bruises, rust, the stains of a whole life. A material colours one cloth or one skin and knows nothing
about the rest. This comes last, when the picture is baked, and it knows where on the body each of its points is.

What somebody gets stands in skins/<name>.py: def paint(skin), and skin is a Skin from below. Every build paints by itself. To try colours out on
the last full build, in less than a minute and with little memory:

    blender -b --python art/creature_toolkit/reclip.py -- slat_slab
"""
import runpy
from pathlib import Path

import bpy
import numpy as np
import sculpt
from character import log

BARE = "bare_"                                                            # the picture as it was before the paint, so that nothing is painted twice


def apply(name, rig, bones):
    """Paints the creature in the scene, if there is something to paint. bones: {name: Bone}."""
    path = Path(__file__).with_name("skins") / f"{name}.py"
    if path.is_file():
        skin = Skin(rig, bones)
        runpy.run_path(str(path))["paint"](skin)
        log(f"painted over {skin.write():.0%} of the skin")


class Skin:
    """All points of the picture that lie on the body. Each of these has one value or one row for each of them:
    rgb: the colour, 0 to 1. where: the place on the body in metres. bone and slot: numbers, on() knows their names."""

    def __init__(self, rig, bones):
        body = max((o for o in bpy.data.objects if o.type == "MESH" and o.parent is rig), key=lambda o: len(o.data.polygons))
        me, self.bones = body.data, bones
        self._groups, self._slots = [g.name for g in body.vertex_groups], [m.name.rstrip("0123456789.") for m in me.materials]
        self._picture = next(i for i in bpy.data.images if "basecolor" in i.name.lower() and not i.name.startswith(BARE))
        self.size = size = self._picture.size[0]
        self._pixels = bare(self._picture)
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        loops, corners, mats = np.empty(n * 3, "i4"), np.empty(n * 3, "i4"), np.empty(n, "i4")
        me.loop_triangles.foreach_get("loops", loops)
        me.loop_triangles.foreach_get("vertices", corners)
        me.loop_triangles.foreach_get("material_index", mats)
        uv, co = np.empty(len(me.loops) * 2, "f4"), np.empty(len(me.vertices) * 3, "f4")
        me.uv_layers.active.data.foreach_get("uv", uv)
        me.vertices.foreach_get("co", co)
        corners = corners.reshape(-1, 3)
        owner, share = self._lie_on(uv.reshape(-1, 2)[loops].reshape(-1, 3, 2) * size)
        self._here = np.flatnonzero(owner >= 0)
        face, share = owner[self._here], share[self._here]
        holds = np.array([max(v.groups, key=lambda g: g.weight).group if len(v.groups) else -1 for v in me.vertices])
        self.where = np.einsum("nk,nkd->nd", share, co.reshape(-1, 3)[corners[face]])
        self.bone, self.slot = holds[corners[face, share.argmax(1)]], mats[face]
        self.rgb = self._pixels[self._here, :3].copy()

    def _lie_on(self, corners):
        """For each point of the picture the triangle that it lies on, or -1, and how close it is to each of the three corners."""
        size = self.size
        owner, share = np.full(size * size, -1, "i4"), np.zeros((size * size, 3), "f4")
        for start in range(0, len(corners), 3000):
            t = corners[start:start + 3000]
            low, high = np.floor(t.min(1)).astype("i4") - 1, np.ceil(t.max(1)).astype("i4") + 1
            wide = np.maximum(high - low, 1)
            many = wide[:, 0] * wide[:, 1]
            i = np.repeat(np.arange(len(t)), many)
            k = np.arange(many.sum()) - np.repeat(np.cumsum(many) - many, many)
            x, y = low[i, 0] + k % wide[i, 0], low[i, 1] + k // wide[i, 0]
            a, b, c = t[i, 0], t[i, 1] - t[i, 0], t[i, 2] - t[i, 0]
            p = np.stack((x + 0.5, y + 0.5), 1).astype("f4") - a
            whole = b[:, 0] * c[:, 1] - c[:, 0] * b[:, 1]
            whole = np.where(np.abs(whole) < 1e-9, 1e-9, whole)
            v, w = (p[:, 0] * c[:, 1] - c[:, 0] * p[:, 1]) / whole, (b[:, 0] * p[:, 1] - p[:, 0] * b[:, 1]) / whole
            good = (v > -0.02) & (w > -0.02) & (v + w < 1.02) & (x >= 0) & (y >= 0) & (x < size) & (y < size)
            at = y[good] * size + x[good]
            owner[at] = start + i[good]
            share[at] = np.stack((1 - v[good] - w[good], v[good], w[good]), 1)
        return owner, share

    def on(self, *bones, of=None):
        """Which points hang on these bones, and have the material whose name ends with of. A * at the end: all bones that begin like that."""
        wanted = [i for i, g in enumerate(self._groups) if any(g == w or w.endswith("*") and g.startswith(w[:-1]) for w in bones)]
        return np.isin(self.bone, wanted) & np.isin(self.slot, [i for i, s in enumerate(self._slots) if of is None or s.endswith(of)])

    def lay(self, points, color, amount, keep=0.75):
        """Lays a colour over these points, as strongly as amount says (one number, or one for each point). keep: how much of the light and shade
        below it stays."""
        k = np.where(points, np.clip(amount, 0, 1), 0).astype("f4")
        light = self.rgb.max(1)
        shade = 1 - keep + keep * np.clip(light / max(np.median(light[points]) if points.any() else 1.0, 0.05), 0, 1.7)
        self.rgb = self.rgb + (tone(color) * shade[:, None] - self.rgb) * k[:, None]

    def noise(self, scale, seed, stretch=(1, 1, 1)):
        """Mostly between -0.5 and 0.5, and the larger the scale, the finer. stretch: below 1 it is drawn out along that axis."""
        q = self.where * np.array(stretch, "f4")
        return np.asarray(sculpt.noise(q[:, 0], q[:, 1], q[:, 2], scale, seed))

    def away(self, point):
        """Metres from that point."""
        return np.linalg.norm(self.where - np.array(point, "f4"), axis=1)

    def write(self):
        """Puts the colours back into the picture, and over the edge of each piece too, or the seams would show. Returns how much is different."""
        different = (np.abs(self.rgb - self._pixels[self._here, :3]).max(1) > 0.02).mean()
        self._pixels[self._here, :3] = np.clip(self.rgb, 0, 1)
        full, filled = self._pixels.reshape(self.size, self.size, 4), np.zeros(self.size ** 2, bool)
        filled[self._here] = True
        filled = filled.reshape(self.size, self.size)
        for _ in range(5):
            for axis, way in ((0, 1), (0, -1), (1, 1), (1, -1)):
                other, ok = np.roll(full, way, axis), np.roll(filled, way, axis)
                new = ok & ~filled
                full[new] = other[new]
                filled = filled | new
        self._picture.pixels.foreach_set(full.ravel())
        self._picture.update()
        self._picture.pack()
        return different


def tone(color):
    """"#225254" as three numbers, just as they stand in the picture."""
    return np.array([int(color.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)], "f4")


def bare(picture):
    """The points of a picture as they were before any paint. The first time, a copy of it is put aside in the same file."""
    kept = bpy.data.images.get(BARE + picture.name)
    if not kept:
        picture.pack()                                                    # a copy only takes along what is packed
        kept = picture.copy()
        kept.name, kept.use_fake_user = BARE + picture.name, True
    pixels = np.empty(kept.size[0] * kept.size[1] * 4, "f4")
    kept.pixels.foreach_get(pixels)
    return pixels.reshape(-1, 4)
