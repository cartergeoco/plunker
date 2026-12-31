"""The golden pail: chased brass with a pennant, so that it is seen from far away."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

gold = metal("Gold", base="#e2a932", shine="#fff0b4", tarnish="#8a5716", rough=0.3, dents=0.002)
deep = metal("DeepGold", base="#b47a1e", shine="#f5d37c", tarnish="#5d3a10", rough=0.4)
pole = wood("Pole", **PALE_OAK)
flag = paint("Flag", "#d8432f", light="#f07a55", rough=0.8)
BASE, RIM, HIGH = 0.42, 0.56, 0.7


def radius(z):
    return BASE + (RIM - BASE) * z / HIGH


wall = [(BASE - 0.03, 0.0), (BASE, 0.015), (radius(0.1), 0.1), (radius(0.13) + 0.015, 0.13), (radius(0.16), 0.16),
        (radius(0.46), 0.46), (radius(0.49) + 0.015, 0.49), (radius(0.52), 0.52), (RIM - 0.006, HIGH - 0.04),
        (RIM + 0.024, HIGH - 0.024), (RIM + 0.026, HIGH - 0.006), (RIM + 0.008, HIGH), (RIM - 0.014, HIGH - 0.014),
        (radius(0.3) - 0.02, 0.3), (BASE - 0.02, 0.05), (0, 0.04)]
lathe("Wall", [(0, 0.0)] + wall, gold, sides=44)
for i in range(12):
    a = 360 * i / 12
    t = math.radians(a)
    r = radius(0.31) + 0.004
    prism(f"Diamond{i}", [(0, 0.1), (0.05, 0), (0, -0.1), (-0.05, 0)], 0.018, deep,
          (r * math.cos(t), r * math.sin(t), 0.31), (0, 0, a + 90), bevel=0.008)
X = -(RIM + 0.035)
for z in (0.27, 0.6):  # from just inside the outer face of the wall to a little past the pole
    inner = -radius(z) + 0.008
    box(f"Clamp{z}", (inner - X + 0.035, 0.075, 0.05), deep, ((inner + X - 0.035) / 2, 0, z), bevel=0.008)
tube("Pole", [(X + 0.02, 0, 0.24), (X, 0, 0.7), (X - 0.012, 0, 1.1), (X - 0.015, 0, 1.62)], [0.017, 0.017, 0.015, 0.012],
     pole, sides=9, smooth=3)
lathe("Knob", [(0, 1.6), (0.028, 1.62), (0.034, 1.645), (0.022, 1.675), (0, 1.685)], gold, (X - 0.015, 0, 0), sides=14)


def cloth(u, v):
    tall = 0.17 * (1 - u * 0.96)
    return Vector((X - 0.012 + u * 0.56, 0.055 * math.sin(u * 5.5) * u, 1.42 + (v - 0.5) * 2 * tall - 0.05 * u * u))


sheet("Pennant", cloth, 14, 4, flag, thick=0.012)
low = min((o.matrix_world @ v.co).z for o in parts() for v in o.data.vertices)
deform(parts(), lambda p: p - Vector((0, 0, low)))
finish("gold_pail", texture_size=1024, max_tris=8000)
