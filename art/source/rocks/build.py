"""Two mossy boulders and pebbles for the bank. They reach 0.25 m into the ground."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

grey = stone("Stone", light="#a9a397", dark="#66625b", moss="#66782f")
mnoise.seed_set(5)


def boulder(name, at, size, seed):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts:
        d = v.co.normalized()
        lump = 1 + 0.28 * mnoise.noise(d * 1.3 + Vector((seed, 0, 0))) + 0.09 * mnoise.noise(d * 3.4 + Vector((0, seed, 0)))
        for axis in (Vector((0.6, 0.3, 0.74)), Vector((-0.7, 0.5, 0.5)), Vector((0.1, -0.9, 0.4)), Vector((0.9, -0.3, 0.1))):
            lump = min(lump, 0.86 / max(0.2, d.dot(axis.normalized())))
        v.co = Vector((d.x * size[0], d.y * size[1], d.z * size[2])) * lump
    return add(name, bm, grey, at)


boulder("Big", (0, 0, 0.3), (0.85, 0.68, 0.62), 2.0)
boulder("Small", (0.95, -0.25, 0.08), (0.45, 0.4, 0.36), 7.0)
boulder("Pebble", (-0.72, -0.5, 0.0), (0.26, 0.22, 0.2), 11.0)
low = min((o.matrix_world @ v.co).z for o in parts() for v in o.data.vertices)
deform(parts(), lambda p: p - Vector((0, 0, low + 0.25)))
finish("rocks", texture_size=1024, sharp_angle=35, max_tris=4500, below=0.25, ground=0.0)
