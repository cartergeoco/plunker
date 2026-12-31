"""Slatted crate, heaped with apples. It stands on the dock."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

import random as _random

pine = wood("Slat", **PALE_OAK)
post = wood("Post", **OAK)
nail = metal("Nail", **IRON)
red = paint("Red", "#c23a26", light="#e88a4c", dark="#6d1511", rough=0.36, dab=9)
gold = paint("Gold", "#d9a137", light="#f1d27c", dark="#96601d", accent="#c7452a", rough=0.36, dab=9)
stem = wood("Stem", light="#7a5630", dark="#3d2614", worn="#94703f")
W, D, H = 0.95, 0.68, 0.46
for sx in (-1, 1):
    for sy in (-1, 1):
        box(f"Post{sx}{sy}", (0.055, 0.055, H), post, (sx * (W / 2 - 0.05), sy * (D / 2 - 0.05), H / 2), bevel=0.005)
for i in range(3):
    z = 0.08 + i * 0.15
    for side in (-1, 1):
        box(f"Long{i}{side}", (W, 0.024, 0.115), pine, (0, side * (D / 2 - 0.0125), z), bevel=0.004, cuts=4)
        box(f"End{i}{side}", (0.024, D - 0.052, 0.115), pine, (side * (W / 2 - 0.0135), 0, z), bevel=0.004, cuts=3)
        for x in (-1, 1):
            rivet(f"Nail{i}{side}{x}", 0.009, nail, (x * (W / 2 - 0.05), side * (D / 2 - 0.0005), z), (90 if side < 0 else -90, 0, 0))
box("Floor", (W - 0.06, D - 0.06, 0.03), pine, (0, 0, 0.05), bevel=0.003)
rng = _random.Random(4)
profile = [(0, 0.012), (0.045, 0.0), (0.1, 0.045), (0.125, 0.12), (0.115, 0.185), (0.075, 0.22), (0.03, 0.212), (0, 0.19)]
# Every apple keeps clear of the slats: its middle is at least its own radius away from them.
spots = [(x * 0.3, y * 0.165, 0.27) for x in (-1, 0, 1) for y in (-1, 1)] + \
        [(x * 0.155, y * 0.1, 0.45) for x in (-1, 1) for y in (-1, 1)] + [(0.3, 0.02, 0.44), (-0.31, 0.0, 0.43), (0.0, 0.0, 0.6)]
for i, (x, y, z) in enumerate(spots):
    at = (x + rng.uniform(-0.008, 0.008), y + rng.uniform(-0.008, 0.008), z - 0.11 + rng.uniform(-0.01, 0.01))
    tilt = (rng.uniform(-16, 16), rng.uniform(-16, 16), rng.uniform(0, 360))
    ob = lathe(f"Apple{i}", profile, gold if i in (3, 7, 10) else red, at, tilt, sides=18)
    top = ob.matrix_world @ Vector((0, 0, 0.18))
    tube(f"Stem{i}", [(0, 0, 0), (0.004, 0, 0.04), (0.014, 0, 0.075)], 0.006, stem, top, tilt, sides=5, smooth=2)
low = min((o.matrix_world @ v.co).z for o in parts() for v in o.data.vertices)
deform(parts(), lambda p: p - Vector((0, 0, low)))
finish("crate", texture_size=1024, max_tris=12000)
