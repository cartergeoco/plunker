"""The landing stage: 5 m wide, 4.6 m deep. Its deck is 0 in the game and 1.9 m above its base."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

import random as _random

plank = wood("Plank", light="#a88a66", dark="#5f4a35", worn="#cbb592", grime="#2a2018")
beam = wood("Beam", light="#7f6247", dark="#3f2d20", worn="#a58c6c", grime="#1d140d")
iron = metal("Iron", **IRON)
rope = plain("Rope", "#c4a672", rough=0.88, variation=0.35)
rng = _random.Random(7)
DECK, W, D = 1.9, 5.0, 4.6
count = 16
pitch = D / count
for i in range(count):
    y = -D / 2 + pitch * (i + 0.5)
    box(f"Plank{i}", (W + rng.uniform(-0.12, 0.08), pitch - 0.018, 0.075), plank,
        (rng.uniform(-0.03, 0.03), y, DECK - 0.0375 - rng.uniform(0, 0.008)), (0, 0, rng.uniform(-0.25, 0.25)), bevel=0.008, cuts=6)
    for x in (-1.9, 1.9):
        for dy in (-0.07, 0.07):
            rivet(f"Nail{i}{x}{dy}", 0.014, iron, (x + rng.uniform(-0.02, 0.02), y + dy, DECK - 0.006), (0, 0, 0), sides=6)
for x in (-1.9, 0, 1.9):
    box(f"Joist{x}", (0.16, D - 0.1, 0.2), beam, (x, 0, DECK - 0.17), bevel=0.012, cuts=4)
for x in (-2.38, 2.38):
    for y in (-2.05, 0, 2.05):
        tall = DECK + (0.62 if y > -2 else 0.5) + rng.uniform(-0.05, 0.05)
        lathe(f"Post{x}{y}", [(0, 0), (0.12, 0), (0.125, tall * 0.5), (0.115, tall - 0.03), (0.09, tall), (0, tall)], beam,
              (x, y, 0), sides=14, grain=2)
        hoop(f"Ring{x}{y}", tall - 0.17, 0.117, tall - 0.11, 0.116, 0.008, iron, (x, y, 0), sides=20)
for y in (-2.05, 0, 2.05):
    box(f"Cross{y}", (4.7, 0.15, 0.17), beam, (0, y, DECK - 0.34), bevel=0.012, cuts=4)
for x in (-2.38, 2.38):
    for y0, y1 in ((-2.05, 0), (0, 2.05)):
        z = DECK + 0.3
        pts = [(x, y0 + (y1 - y0) * t, z - 0.24 * math.sin(math.pi * t)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]
        tube(f"Rope{x}{y0}", pts, 0.028, rope, sides=8, smooth=3)
    for y in (-2.05, 0, 2.05):
        loop = [(x + 0.135 * math.cos(math.tau * k / 10), y + 0.135 * math.sin(math.tau * k / 10), DECK + 0.3) for k in range(10)]
        tube(f"Loop{x}{y}", loop, 0.026, rope, sides=8, smooth=2, closed=True)
finish("dock", texture_size=2048, max_tris=20000)
