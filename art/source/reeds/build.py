"""A stand of cattails for the edge of the pond. The roots reach 0.3 m under its origin."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

import random as _random

green = paint("Blade", "#6b8f3c", light="#b6c766", dark="#30501f", dab=9, rough=0.8, zenith=0.2)
stalk = paint("Stalk", "#7f8f45", light="#aab565", dark="#465525", rough=0.8)
brown = paint("Head", "#6a3f22", light="#97643a", dark="#381f12", dab=26, rough=0.95)
rng = _random.Random(9)
for i in range(6):
    a, r = rng.uniform(0, math.tau), rng.uniform(0.04, 0.32)
    x, y, tall = r * math.cos(a), r * math.sin(a), rng.uniform(1.25, 1.85)
    lx, ly = x * 0.5 + rng.uniform(-0.06, 0.06), y * 0.5 + rng.uniform(-0.06, 0.06)
    top = (x + lx, y + ly, tall)
    tube(f"Stalk{i}", [(x, y, -0.3), (x + lx * 0.3, y + ly * 0.3, tall * 0.5), top], [0.014, 0.011, 0.008], stalk, sides=5, smooth=3)
    lathe(f"Head{i}", [(0, -0.01), (0.03, 0.005), (0.036, 0.05), (0.036, 0.2), (0.028, 0.245), (0.007, 0.26), (0.005, 0.36), (0, 0.365)],
          brown, (top[0], top[1], tall - 0.05), sides=9)
for i in range(22):
    a, r = rng.uniform(0, math.tau), rng.uniform(0.02, 0.36)
    base = Vector((r * math.cos(a), r * math.sin(a), -0.3))
    tall, lean, turn = rng.uniform(0.8, 1.6), rng.uniform(0.1, 0.5), a + rng.uniform(-0.7, 0.7)
    out, side = Vector((math.cos(turn), math.sin(turn), 0)), Vector((-math.sin(turn), math.cos(turn), 0))
    sheet(f"Blade{i}", lambda u, v, base=base, tall=tall, lean=lean, out=out, side=side:
          base + Vector((0, 0, (tall + 0.3) * (v - 0.12 * lean * v ** 3))) + out * lean * v ** 2.2
          + side * (u - 0.5) * 0.045 * (1 - v ** 3 * 0.94) + out * 0.008 * (1 - abs(u - 0.5) * 2) * (1 - v), 2, 6, green, thick=0.005)
finish("reeds", texture_size=1024, max_tris=4500, below=0.3, ground=-0.2)
