"""A pine of 6 m. The game scales and turns it, so that one model makes the wood."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

import random as _random

bark = paint("Bark", "#6a4a34", light="#a07a56", dark="#35221a", zenith=0.1, rough=0.9)
fir = paint("Needles", "#3f6b3c", light="#8fae5a", dark="#173224", dab=7, zenith=0.75, rough=0.9, relief=0.02, radius=0.04,
            grain=(1, 1, 1))
rng = _random.Random(3)
tube("Trunk", [(0, 0, 0), (0.02, 0, 1.2), (0.05, 0.02, 3.2), (0.04, 0, 5.4)], [0.23, 0.17, 0.11, 0.03], bark, sides=9, smooth=2)
tiers = [(0.95, 1.75, 1.5, 11), (1.85, 1.5, 1.45, 10), (2.7, 1.22, 1.35, 9), (3.5, 0.95, 1.25, 8), (4.25, 0.68, 1.1, 7), (4.95, 0.42, 1.05, 6)]
for t, (z, radius, tall, points) in enumerate(tiers):
    bm = bmesh.new()
    turn = t * 0.7
    top = bm.verts.new((0.04, 0, z + tall))
    under = bm.verts.new((0.04, 0, z + 0.2))
    rim, mid = [], []
    n = points * 2
    for k in range(n):
        a = turn + math.tau * k / n
        tip = k % 2 == 0
        r = radius * (rng.uniform(0.92, 1.1) if tip else rng.uniform(0.66, 0.76))
        drop = -0.1 * radius if tip else 0.12 * radius
        rim.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z + drop + rng.uniform(-0.05, 0.05))))
        m = radius * (0.5 if tip else 0.4)
        mid.append(bm.verts.new((m * math.cos(a), m * math.sin(a), z + tall * (0.42 if tip else 0.36))))
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((rim[k], rim[j], mid[j], mid[k]))
        bm.faces.new((mid[k], mid[j], top))
        bm.faces.new((rim[j], rim[k], under))
    add(f"Tier{t}", bm, fir)
finish("pine", texture_size=1024, sharp_angle=40, max_tris=1500, bleed=8)
