"""What the Plunker models share: the palette, coopered (staved) shapes and foliage."""
from kit import *

OAK = dict(light="#c08a52", dark="#6d4022", worn="#e0b47c", grime="#2f1c10")
PALE_OAK = dict(light="#d3a467", dark="#8a5a30", worn="#eccb93", grime="#3a2414")
IRON = dict(base="#4d5157", shine="#c4c8cc", tarnish="#33261f")


def staved(name, rings, thick, count, mat, loc=(0, 0, 0), rot=(0, 0, 0), gap=0.004, bevel=0.004):
    """A coopered wall: count staves round Z that follow rings [(z, outer radius), ...]."""
    made = []
    for i in range(count):
        a0, a1 = math.tau * i / count, math.tau * (i + 1) / count
        bm = bmesh.new()
        loops = []
        for z, r in rings:
            trim = gap / 2 / r
            angles = (a0 + trim, (a0 + a1) / 2, a1 - trim)
            outer = [(r * math.cos(a), r * math.sin(a), z) for a in angles]
            inner = [((r - thick) * math.cos(a), (r - thick) * math.sin(a), z) for a in reversed(angles)]
            loops.append([bm.verts.new(p) for p in outer + inner])
        for low, high in zip(loops, loops[1:]):
            for k in range(6):
                bm.faces.new((low[k], low[(k + 1) % 6], high[(k + 1) % 6], high[k]))
        bm.faces.new(loops[0][::-1])
        bm.faces.new(loops[-1])
        made.append(add(f"{name}{i}", bm, mat, loc, rot, bevel=bevel, grain=2))
    return made


def hoop(name, z0, r0, z1, r1, thick, mat, loc=(0, 0, 0), rot=(0, 0, 0), sides=40, sink=0.006):
    """An iron band between two heights that follows the taper of the staves and sits sink deep in them."""
    profile = [(r0 - sink, z0), (r0 + thick, z0), (r1 + thick, z1), (r1 - sink, z1)]
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(math.tau * i / sides), r * math.sin(math.tau * i / sides), z))
              for i in range(sides)] for r, z in profile]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))
    return add(name, bm, mat, loc, rot, bevel=0.002)
