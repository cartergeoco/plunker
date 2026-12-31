"""Floating oak bucket. The water line in the game is 0.30 m above its base."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

oak = wood("Oak", **OAK)
iron = metal("Iron", **IRON)
rope = plain("Rope", "#c9ac78", rough=0.85, variation=0.35)

BASE, RIM, HIGH, THICK = 0.55, 0.75, 0.86, 0.05


def radius(z):
    return BASE + (RIM - BASE) * z / HIGH


staved("Stave", [(0, BASE), (0.3, radius(0.3)), (0.6, radius(0.6)), (HIGH, RIM)], THICK, 18, oak, bevel=0.006)
# A thin shell inside the wall closes the gaps between the staves.
bm = bmesh.new()
rings = [[bm.verts.new((r * math.cos(math.tau * i / 36), r * math.sin(math.tau * i / 36), z)) for i in range(36)]
         for r, z in ((BASE - 0.03, 0.01), (RIM - 0.03, HIGH - 0.02), (RIM - 0.02, HIGH - 0.02), (BASE - 0.02, 0.01))]
for a, b in zip(rings, rings[1:] + rings[:1]):
    for i in range(36):
        j = (i + 1) % 36
        bm.faces.new((a[i], a[j], b[j], b[i]))
add("Shell", bm, oak, grain=2)
lathe("Floor", [(0, 0.03), (BASE - 0.04, 0.03), (BASE - 0.035, 0.08), (0, 0.08)], oak, sides=36, grain=0)
for name, z in (("Low", 0.1), ("High", 0.62)):
    hoop(name, z, radius(z), z + 0.075, radius(z + 0.075), 0.01, iron)
    for a in (40, 220):
        t = math.radians(a)
        r = radius(z + 0.037) + 0.009
        rivet(f"Rivet{name}{a}", 0.017, iron, (r * math.cos(t), r * math.sin(t), z + 0.037), (90, 0, a + 90))
# Two taller ears carry the rope.
for side in (-1, 1):
    r = RIM - THICK / 2
    box(f"Ear{side}", (0.055, 0.2, 0.22), oak, (side * r, 0, HIGH + 0.06), bevel=0.014, segments=2, grain=2)
    lathe(f"Eye{side}", [(0.034, 0), (0.034, 0.014), (0.02, 0.02), (0, 0.02)], iron,
          (side * (r + 0.024), 0, HIGH + 0.09), (0, 90 * side, 0), sides=14)
    tube(f"Knot{side}", [(side * (r + 0.05), 0.0, HIGH + 0.115), (side * (r + 0.055), 0.03, HIGH + 0.09),
                         (side * (r + 0.05), 0.0, HIGH + 0.065), (side * (r + 0.055), -0.03, HIGH + 0.09)],
         0.017, rope, sides=7, smooth=3, closed=True)
# The rope hangs down outside, so that nothing crosses the opening.
tube("Rope", [(-RIM - 0.02, -0.02, HIGH + 0.075), (-0.66, -0.5, HIGH - 0.13), (-0.3, -0.77, HIGH - 0.23),
              (0, -0.82, HIGH - 0.25), (0.3, -0.77, HIGH - 0.23), (0.66, -0.5, HIGH - 0.13),
              (RIM + 0.02, -0.02, HIGH + 0.075)], 0.018, rope, sides=7, smooth=5)

jitter(parts(), 0.005, 3.0)
low = min((o.matrix_world @ v.co).z for o in parts() for v in o.data.vertices)
deform(parts(), lambda p: p - Vector((0, 0, low)))
finish("bucket", texture_size=1024, max_tris=9000)
