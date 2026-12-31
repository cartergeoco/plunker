"""The Plunker: an oak mortar on a carriage. It fires towards +Y, which is -Z in Godot.
Barrel is its own node and turns about the trunnions, 0.72 m up."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

oak = wood("Oak", **OAK)
pale = wood("PaleOak", **PALE_OAK)
iron = metal("Iron", **IRON)
brass = metal("Brass", base="#c08f3a", shine="#f4d998", tarnish="#5a3d18", rough=0.34)
black = plain("Bore", "#0d0a08", rough=0.95)
PIVOT = Vector((0, 0, 0.72))
AHEAD = (-90, 0, 0)     # turns the +Z of a lathe towards +Y

# ---- barrel, built along Z and laid down towards +Y
before = set(parts())
rings = [(-0.42, 0.25), (-0.3, 0.3), (0.0, 0.31), (0.35, 0.285), (0.7, 0.275), (0.98, 0.31)]
staved("Stave", rings, 0.07, 14, pale, PIVOT, AHEAD, gap=0.005, bevel=0.007)
lathe("Liner", [(0.205, -0.38), (0.232, -0.38), (0.232, 0.9), (0.205, 0.93), (0.2, 0.9), (0.2, -0.3), (0, -0.3), (0, -0.38)][:7],
      black, PIVOT, AHEAD, sides=28)
lathe("Breech", [(0, -0.5), (0.08, -0.5), (0.2, -0.47), (0.262, -0.43), (0.262, -0.37), (0, -0.37)], iron, PIVOT, AHEAD, sides=28)
lathe("Button", [(0, -0.64), (0.045, -0.63), (0.062, -0.59), (0.045, -0.55), (0.035, -0.52), (0.07, -0.49), (0, -0.48)], brass,
      PIVOT, AHEAD, sides=20)
for name, z, w0, r0, r1 in (("Rear", -0.24, 0.09, 0.303, 0.306), ("Mid", 0.1, 0.08, 0.304, 0.298),
                            ("Fore", 0.5, 0.07, 0.281, 0.28)):
    hoop(name, z, r0, z + w0, r1, 0.014, iron, PIVOT, AHEAD, sides=36, sink=0.012)
hoop("Muzzle", 0.9, 0.302, 0.995, 0.318, 0.02, brass, PIVOT, AHEAD, sides=36, sink=0.03)
for side in (-1, 1):
    lathe(f"Trunnion{side}", [(0.075, 0.2), (0.075, 0.44), (0.066, 0.452), (0, 0.452)], iron, PIVOT, (0, 90 * side, 0), sides=22)
barrel = [o for o in parts() if o not in before]
separate("Barrel", barrel, PIVOT)

# ---- carriage: two cheeks, cross beams and a turntable
cheek = [(-0.62, 0.17), (0.5, 0.17), (0.5, 0.33), (0.3, 0.44), (0.19, 0.66), (0.12, 0.735), (0.09, 0.735)] + \
        arc(0.088, 0.088, 0, -180, 10, cz=0.72) + [(-0.09, 0.735), (-0.12, 0.735), (-0.22, 0.62), (-0.36, 0.43), (-0.62, 0.32)]
for side in (-1, 1):
    # An outline lies in X/Z, so a quarter turn about Z lays it along Y.
    prism(f"Cheek{side}", cheek, 0.1, oak, (side * 0.385, 0, 0), (0, 0, 90), bevel=0.012, segments=2)
    strap = arc(0.108, 0.108, 0, 180, 10, cz=0.72) + arc(0.077, 0.077, 180, 0, 10, cz=0.72)
    prism(f"Cap{side}", strap, 0.07, iron, (side * 0.385, 0, 0), (0, 0, 90), bevel=0.004)
    for y in (-0.5, -0.2, 0.2, 0.42):
        rivet(f"Bolt{side}{y}", 0.026, iron, (side * 0.434, y, 0.25), (0, 90 * side, 0), sides=6)
for y in (-0.5, 0.4):
    box(f"Beam{y}", (0.7, 0.11, 0.12), oak, (0, y, 0.26), bevel=0.01)
lathe("Table", [(0, 0.055), (0.72, 0.055), (0.74, 0.07), (0.74, 0.165), (0.72, 0.18), (0, 0.18)], oak, sides=40, grain=1)
hoop("Tyre", 0.078, 0.738, 0.158, 0.738, 0.012, iron, sides=44)
lathe("Foot", [(0, 0), (0.56, 0), (0.58, 0.012), (0.58, 0.07), (0, 0.07)], iron, sides=36)
for i in range(10):
    a = math.radians(36 * i + 18)
    rivet(f"Stud{i}", 0.02, brass, (0.655 * math.cos(a), 0.655 * math.sin(a), 0.179), (0, 0, 0), sides=10)

jitter([o for o in parts() if o not in barrel], 0.004, 3.0)
low = min((o.matrix_world @ v.co).z for o in parts() for v in o.data.vertices)
deform(parts(), lambda p: p - Vector((0, 0, low)))
finish("mortar", texture_size=2048, max_tris=16000)
