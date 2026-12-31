"""Small tin pail with a painted band and a wire handle."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

tin = metal("Tin", base="#aab2b8", shine="#eef1f2", tarnish="#6d6a66", rough=0.38, dents=0.003)
red = paint("Red", "#c4402f", accent="#8d8f90", amount=0.12, rough=0.5)
grip = wood("Grip", **PALE_OAK)
BASE, RIM, HIGH = 0.36, 0.5, 0.66


def radius(z):
    return BASE + (RIM - BASE) * z / HIGH


wall = [(BASE - 0.02, 0.0), (BASE, 0.012), (radius(0.05), 0.05), (radius(0.3), 0.3), (radius(0.33) + 0.012, 0.33),
        (radius(0.36), 0.36), (radius(HIGH - 0.03), HIGH - 0.03), (RIM + 0.016, HIGH - 0.02), (RIM + 0.02, HIGH - 0.006),
        (RIM + 0.008, HIGH), (RIM - 0.012, HIGH - 0.012), (radius(0.3) - 0.018, 0.3), (BASE - 0.018, 0.04), (0, 0.035)]
lathe("Wall", [(0, 0.0)] + wall, tin, sides=40)
hoop("Band", 0.42, radius(0.42), 0.55, radius(0.55), 0.005, red, sink=0.004)
for side in (-1, 1):
    box(f"Lug{side}", (0.022, 0.11, 0.1), tin, (side * (radius(0.57) + 0.012), 0, 0.585), (0, side * 12, 0), bevel=0.006)
    lathe(f"Pin{side}", [(0.02, 0), (0.02, 0.02), (0.012, 0.028), (0, 0.028)], tin,
          (side * (radius(0.57) + 0.02), 0, 0.59), (0, 90 * side, 0), sides=12)
wire = [(-0.52, -0.01, 0.59), (-0.47, -0.27, 0.45), (-0.27, -0.47, 0.35), (0, -0.55, 0.32), (0.27, -0.47, 0.35),
        (0.47, -0.27, 0.45), (0.52, -0.01, 0.59)]
tube("Wire", wire, 0.009, tin, sides=7, smooth=5)
tube("Grip", [(-0.13, -0.53, 0.327), (-0.06, -0.547, 0.321), (0, -0.55, 0.32), (0.06, -0.547, 0.321), (0.13, -0.53, 0.327)],
     [0.02, 0.026, 0.028, 0.026, 0.02], grip, sides=10, smooth=3)
jitter(parts(), 0.004, 4.0)
low = min((o.matrix_world @ v.co).z for o in parts() for v in o.data.vertices)
deform(parts(), lambda p: p - Vector((0, 0, low)))
finish("pail", texture_size=1024, max_tris=6000)
