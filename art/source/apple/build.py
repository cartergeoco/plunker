"""The apple that the mortar throws. Its middle is 0.16 m above its base."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

s = Shader("Skin")
streak = s.noise(14, 4, 0.6, stretch=(5, 5, 0.35))
blush = s.noise(3.2, 2, 0.5)
speck = s.cells(60).step(0.16, 0.08)
skin = s.mix(rgb("#8f1d16"), rgb("#d8412a"), streak.step(0.35, 0.7))
skin = s.mix(skin, rgb("#e8b23c"), blush.step(0.52, 0.72) * 0.75)
skin = s.mix(skin, rgb("#f3d58a"), speck * 0.5)
skin = s.mix(skin, rgb("#6d6a22"), s.cavity(0.05) * 0.6)
red = s.done(skin, rough=streak * 0.12 + 0.3, height=streak, depth=0.0008)
stem = wood("Stem", light="#7a5630", dark="#3d2614", worn="#94703f")
leaf = paint("Leaf", "#5d8a35", light="#9cc25a", dark="#2b4a1e", rough=0.55)

lathe("Apple", [(0, 0.022), (0.03, 0.012), (0.06, 0.0), (0.105, 0.03), (0.143, 0.09), (0.16, 0.16), (0.155, 0.215),
                (0.128, 0.268), (0.09, 0.292), (0.052, 0.288), (0.026, 0.262), (0, 0.245)], red, sides=28)
deform(parts(), lambda p: Vector((p.x, p.y, p.z)) * 1.0 + Vector((p.x, p.y, 0)) * 0.045 *
       math.cos(5 * math.atan2(p.y, p.x)) * (1 - min(1, p.z / 0.2)))
tube("Stem", [(0, 0, 0.24), (0.004, 0, 0.29), (0.018, 0.004, 0.335), (0.032, 0.006, 0.352)], [0.007, 0.0065, 0.007, 0.011],
     stem, sides=7, smooth=3)


def blade(u, v):
    wide = 0.036 * math.sin(math.pi * min(1, u * 0.94 + 0.06)) ** 0.8
    return Vector((0.008 + u * 0.12, (v - 0.5) * 2 * wide, 0.318 + 0.045 * math.sin(u * 2.4) + 0.01 * abs(v - 0.5)))


sheet("Leaf", blade, 8, 4, leaf, thick=0.006)
low = min((o.matrix_world @ v.co).z for o in parts() for v in o.data.vertices)
deform(parts(), lambda p: p - Vector((0, 0, low)))
finish("apple", texture_size=512, max_tris=2500)
