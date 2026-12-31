"""Mallard drake, swimming. It faces -Y, and the water line is 0.12 m above its base."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from plunker import *

reset()

grey = paint("Flank", "#b9b3a6", light="#e6e0d2", dark="#75695c", dab=22, rough=0.8)
brown = paint("Breast", "#74422a", light="#a4683f", dark="#3f2115", rough=0.75)
green = paint("Head", "#1f6a43", light="#46a56a", dark="#0c3324", rough=0.38, dab=20)
white = plain("Collar", "#f0ece0", rough=0.7, variation=0.08)
bill = paint("Bill", "#dfa52e", light="#f6cf62", dark="#99641a", rough=0.45)
tail = paint("Tail", "#2a2a2e", light="#54545c", dark="#141417", rough=0.7)
black = plain("Eye", "#0a0908", rough=0.12, variation=0)
wing = paint("Wing", "#8a7a68", light="#b9a88f", dark="#4d4136", dab=20, rough=0.8)
blue = paint("Speculum", "#3c62ad", light="#6e93d8", dark="#1f3464", rough=0.4)

blob("Body", [((0, 0.02, 0.15), (0.2, 0.34, 0.15)), ((0, 0.26, 0.2), 0.1, (0, 0.42, 0.28), 0.035)], grey, voxel=0.016, keep=0.3)
blob("Breast", [((0, -0.2, 0.17), (0.172, 0.17, 0.145)), ((0, -0.24, 0.24), 0.09, (0, -0.27, 0.32), 0.07)], brown, voxel=0.014, keep=0.3)
blob("Tail", [((0, 0.35, 0.252), 0.068, (0, 0.49, 0.3), 0.014), ((0, 0.4, 0.285), 0.03, (0, 0.42, 0.36), 0.018),
              ((0, 0.42, 0.36), 0.018, (0, 0.375, 0.385), 0.01)], tail, voxel=0.008, keep=0.4)
lathe("Collar", [(0.068, 0), (0.079, 0.012), (0.078, 0.026), (0.066, 0.036)], white, (0, -0.272, 0.318), (6, 0, 0), sides=20)
blob("Head", [((0, -0.272, 0.335), 0.066, (0, -0.285, 0.44), 0.066), ((0, -0.3, 0.47), (0.086, 0.1, 0.084))], green, voxel=0.01, keep=0.35)
blob("Bill", [((0, -0.375, 0.452), (0.036, 0.04, 0.026)), ((0, -0.38, 0.45), 0.026, (0, -0.47, 0.436), 0.02),
              ((0, -0.475, 0.436), (0.04, 0.03, 0.013))], bill, voxel=0.006, keep=0.35)
for side in (-1, 1):
    lathe(f"Eye{side}", [(0.0135, -0.004), (0.0135, 0.003), (0.008, 0.008), (0, 0.0095)], black,
          (side * 0.073, -0.338, 0.492), (0, 90 * side, -14 * side), sides=14)
    blob(f"Wing{side}", [((side * 0.165, -0.02, 0.2), (0.05, 0.19, 0.085)),
                         ((side * 0.15, 0.1, 0.22), 0.05, (side * 0.075, 0.36, 0.265), 0.014)], wing, voxel=0.011, keep=0.3)
    box(f"Patch{side}", (0.02, 0.13, 0.05), blue, (side * 0.203, 0.07, 0.2), (0, 0, side * 10), bevel=0.008, segments=2)
low = min((o.matrix_world @ v.co).z for o in parts() for v in o.data.vertices)
deform(parts(), lambda p: p - Vector((0, 0, low)))
finish("duck", texture_size=1024, max_tris=9000)
