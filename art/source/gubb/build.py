"""Gubb, the swamp plumber: a droopy catfish of a man in rubber waders, with a lamp that grows on his forehead.
He faces -Y, and stands 1.75 m tall without the lamp."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from character import *

kit.reset()

# ------------------------------------------------------------------- colours

HIDE = dict(color="#b06f92", light="#dfa3b1", dark="#5d3560", flush="#d2586a", rough=0.46)
hide = flesh("Hide", dab=26, contrast=1.3, spots="#6d3f74", spot_size=0.05, pores=0.0006, **HIDE)
limb_hide = flesh("LimbHide", dab=30, contrast=1.3, spots="#6d3f74", spot_size=0.04, pores=0.0005, **HIDE)
lid_hide = flesh("LidHide", "#a0628c", light="#d08fa8", dark="#5d3560", flush="#c5566c", dab=40, contrast=1.2, rough=0.42)
rubber = fabric("Waders", "#71803a", light="#a9b25c", dark="#333f22", accent="#5b4426", rough=0.55, dab=20, weave=0, wear=0.6,
                amount=0.3, relief=0.0012, contrast=1.6)
cotton = fabric("Vest", "#d9ccaa", light="#f3ead0", dark="#8d7a5c", accent="#a78a4e", rough=0.92, dab=24, weave=900, amount=0.4,
                contrast=1.5)
boot = fabric("Boots", "#4a3b35", light="#8a7263", dark="#1f1816", accent="#6d6a35", rough=0.42, dab=24, weave=0, wear=0.8, amount=0.35,
              relief=0.0010, contrast=1.5)
leather = fabric("Belt", "#7a4a2a", light="#b3793f", dark="#331b10", rough=0.6, dab=30, weave=0, wear=0.9, contrast=1.5)
brass = fabric("Brass", "#c08f3a", light="#f4d998", dark="#5a3d18", rough=0.34, dab=50, weave=0, wear=1.0, metal=0.9, relief=0.0004)
cup = fabric("Plunger", "#b5402c", light="#e27a53", dark="#5a1712", rough=0.5, dab=30, weave=0, contrast=1.5)
stick = fabric("Stick", "#c8965a", light="#e6c28a", dark="#70451f", rough=0.7, dab=36, weave=0, contrast=1.8)
bone_white = flesh("Teeth", "#e8d9a8", light="#fbf3d2", dark="#9c7f42", flush="#b98a4c", rough=0.28, dab=60, pores=0.0001)
tongue_skin = flesh("Tongue", "#7d2b3f", light="#a84a58", dark="#481425", rough=0.3, dab=50)
eye_mat = eyeball("Eye")
bulb = kit.glow("Lure", "#ffd37a", 3.0)

# ---------------------------------------------------------------------- head

V = Vector
EYES = {".R": (V((-0.064, -0.118, 1.600)), 0.060), ".L": (V((0.066, -0.120, 1.586)), 0.068)}


def mouth_height(x):
    return 1.437 - 2.9 * x * x


head = Clay((-0.24, -0.29, 1.12), (0.24, 0.20, 1.84), 0.0027)
head.add(ball((0, 0.012, 1.625), (0.122, 0.128, 0.128)))
head.add(ball((0, 0.0, 1.50), (0.140, 0.138, 0.11)), 0.10)
head.add(ball((0.0, -0.018, 1.425), (0.165, 0.140, 0.088)), 0.06)              # jowls
for side in (-1, 1):
    head.add(ball((side * 0.120, -0.045, 1.395), (0.062, 0.085, 0.066)), 0.05)
head.add(limb((0, 0.025, 1.50), 0.100, (0, 0.03, 1.16), 0.098), 0.09)           # neck
head.add(ball((0, 0.0, 1.335), (0.125, 0.112, 0.042)), 0.035)                    # chins
head.add(ball((0, 0.005, 1.268), (0.118, 0.108, 0.034)), 0.025)
head.add(ball((0, -0.112, 1.487), (0.108, 0.082, 0.050)), 0.045)                 # muzzle
head.add(ball((0, -0.092, 1.380), (0.105, 0.088, 0.046)), 0.035)                 # lower jaw
across = np.linspace(-0.118, 0.118, 15)
front = lambda x, bulge: -0.188 * math.sqrt(max(0.0, 1 - (abs(x) / 0.158) ** 2.3)) - bulge
inside = Clay(head.low, head.low + head.voxel * (head.count - 1), head.voxel)
inside.add(ball((0, -0.070, 1.424), (0.088, 0.085, 0.030)))
for x in np.linspace(-0.116, 0.116, 60):
    inside.add(limb((x, front(x, 0.022), mouth_height(x)), 0.0034, (x * 0.75, -0.06, 1.425), 0.012), 0.003)
upper = [(x, front(x, 0.004), mouth_height(x) + 0.0145) for x in across]
lower = [(x * 0.97, front(x, 0.006), mouth_height(x) - 0.0150) for x in across]
head.add(rope([(*p, 0.0165 - 0.05 * abs(p[0])) for p in upper], 0, 3), 0.018)
head.add(rope([(*p, 0.0170 - 0.05 * abs(p[0])) for p in lower], 0, 3), 0.018)
head.without(inside, 0, 0.006)
folds = [[(s * 0.055, front(0.055, -0.01), 1.505), (s * 0.110, -0.150, 1.475), (s * 0.140, -0.108, 1.425), (s * 0.142, -0.085, 1.375)]
         for s in (-1, 1)]                                                      # from the nose round the mouth
folds += [[(s * 0.040, -0.150, 1.352), (s * 0.085, -0.120, 1.340), (s * 0.118, -0.075, 1.352)] for s in (-1, 1)]
folds += [[(-0.075, -0.098 - 0.002 * k, 1.700 + 0.021 * k), (-0.03, -0.116 + 0.008 * k, 1.694 + 0.021 * k), (0.03, -0.116 + 0.008 * k, 1.698 + 0.021 * k),
           (0.078, -0.092 - 0.002 * k, 1.692 + 0.021 * k)] for k in range(3)]                                                    # forehead
for eye, (c, r) in EYES.items():
    head.add(ball(c + V((0, 0.036, 0)), r + 0.013), 0.022)                        # sockets
    s = -1 if eye == ".R" else 1
    for k, (drop, thick) in enumerate(((0.012, 0.0125), (0.030, 0.010))):          # bags
        arc_ = [c + V((math.cos(a) * (r + 0.006 + 0.010 * k), -0.030 + 0.012 * k + 0.030 * abs(math.cos(a)), math.sin(a) * (r + drop * 0.6) - drop * 0.55))
                for a in np.linspace(math.pi + 0.35, math.tau - 0.35, 9)]
        head.add(rope(arc_, thick, 3), 0.012)
    head.cut(ball(c, r + 0.0015), 0.003)
for s in (-1, 1):
    head.cut(ball((s * 0.021, -0.190, 1.502), (0.0062, 0.016, 0.0125), (25, 0, s * 24)), 0.008)     # nostrils
    for k in range(3):                                                            # gills
        folds.append([(s * (0.108 - 0.003 * k), 0.010 + 0.026 * k, 1.262 + 0.004 * k), (s * (0.128 - 0.004 * k), 0.022 + 0.026 * k, 1.300),
                      (s * (0.132 - 0.006 * k), 0.034 + 0.026 * k, 1.342 + 0.004 * k)])
surface_folds = []
for line in folds:                                                              # put every line onto the skin
    path = []
    for p in curve(line, 5):
        origin = np.array((0, 0.02, p[2]), "f4")
        way = np.array((p[0], p[1] - 0.02, 0), "f4")
        way /= np.linalg.norm(way)
        ray = origin + way * np.linspace(0.05, 0.26, 260)[:, None]
        d = head.distance(ray)
        path.append(ray[len(ray) - 1 - int(np.argmax(d[::-1] < 0))])
    surface_folds.append(path)
for path in surface_folds:
    head.cut(rope(path, 0.0026, 1), 0.011)
x, y, z = head.grid()
head.d = head.d + fbm(x, y, z, 13, 2, 7) * 0.0045                               # nothing is even
detail = head.copy()
x, y, z = detail.grid()
detail.d = detail.d - np.exp(-(noise(x, y, z * 1.7, 75, 21) / 0.22) ** 2) * 0.0010 + noise(x, y, z, 190, 23) * 0.0004


def in_mouth(p):
    return 1 - smoothstep(0.0, 0.010, inside.distance(p))


mouth_line = [(x, front(x, 0.0), mouth_height(x)) for x in across]
rosy = near(((0, -0.19, 1.50), 0.055), ((-0.13, -0.10, 1.41), 0.06), ((0.13, -0.10, 1.41), 0.06), *[(p, 0.028) for p in upper + lower])
under_eyes = near(*[(c + V((0, -0.03, -r - 0.014)), 0.05) for c, r in EYES.values()])


def crown(p):
    return smoothstep(1.56, 1.70, p[:, 2]) * smoothstep(-0.12, -0.02, p[:, 1]) * 0.9 + smoothstep(0.02, 0.10, p[:, 1]) * 0.6


JAW = V((0, 0.005, 1.425))


def head_weights(p):
    x, y, z = p.T
    edge = mouth_height(np.clip(x, -0.13, 0.13))
    below = 1 - smoothstep(-0.0025, 0.0025, z - edge)
    ahead = 1 - smoothstep(-0.095, 0.0, y)
    corner = 1 - smoothstep(0.105, 0.155, np.abs(x))
    chin = smoothstep(1.285, 1.350, z)
    jaw = below * ahead * corner * chin
    neck = 1 - smoothstep(1.28, 1.40, z)
    chest = (1 - smoothstep(1.17, 1.25, z)) * neck
    rest = 1 - jaw
    return {"jaw": jaw, "head": rest * (1 - neck), "neck": rest * (neck - chest), "chest": rest * chest}


pieces = [Piece("Head", head, hide, 6500, "Skin", {"flush": lambda p: np.maximum(np.maximum(rosy(p), under_eyes(p) * 0.8) * 0.75, in_mouth(p)),
                                                  "line": lambda p: np.maximum(along(surface_folds, 0.006)(p) * 0.7, in_mouth(p) * 0.9),
                                                  "deep": in_mouth, "spots": crown}, fine=detail, weights=head_weights, grain=2, thin=True)]

for side, (c, r) in EYES.items():
    s = -1 if side == ".R" else 1
    look_way = V((s * 0.10, -1, -0.02)).normalized()
    eye = Clay(c - V((r, r, r)) * 1.15, c + V((r, r, r)) * 1.15, 0.0022)
    eye.add(ball(c, r))
    angle = lambda p, c=c, w=look_way: np.degrees(np.arccos(np.clip((p - np.array(c)) @ np.array(w) / np.maximum(np.linalg.norm(p - np.array(c), axis=1), 1e-6), -1, 1)))
    pieces.append(Piece("Eye" + side, eye, eye_mat, 420, "Eye",
                        {"iris": lambda p, a=angle: 1 - smoothstep(15.5, 17.5, a(p)), "pupil": lambda p, a=angle: 1 - smoothstep(10.0, 11.5, a(p)),
                         "back": lambda p, a=angle: smoothstep(38, 95, a(p))}, bone="eye" + side))
    lid = Clay(c - V((r, r, r)) * 1.35, c + V((r, r, r)) * 1.35, 0.0018)
    lid.add(ball(c, r + 0.0085))
    tilt = V((-s * 0.24, -0.30 if side == ".R" else -0.12, -1)).normalized()
    lid.cut(half_space(c + V((0, 0, 0.014 if side == ".R" else 0.026)), -tilt), 0.007)
    lid.cut(ball(c, r + 0.0012))
    lid_fine = lid.copy()
    for k in (0.55, 0.85):
        ring_line = [c + V((math.cos(a) * math.cos(k), -math.sin(a) * math.cos(k), math.sin(k))) * (r + 0.0087) for a in np.linspace(0.3, math.pi - 0.3, 14)]
        lid_fine.cut(rope(ring_line, 0.0010, 2), 0.004)
    pieces.append(Piece("Lid" + side, lid, lid_hide, 520, "Skin", {"flush": lambda p, z0=c.z + 0.024: (1 - smoothstep(0, 0.016, p[:, 2] - z0)) * 0.7}, fine=lid_fine,
                        bone="lid" + side, thin=True))

teeth = Clay((-0.09, -0.21, 1.37), (0.09, -0.08, 1.47), 0.0013)
for x, tall, wide in ((-0.047, 0.020, 0.0115), (-0.020, 0.012, 0.0095), (0.031, 0.024, 0.0125), (0.058, 0.011, 0.009)):
    y = front(x, -0.014)
    teeth.add(limb((x, y + 0.004, 1.400), wide, (x * 1.02, y - 0.002, mouth_height(x) - 0.004 + tall * 0.75), wide * 0.72))
teeth.add(rope([(x * 0.6, front(x * 0.6, -0.016) + 0.004, 1.400) for x in across], 0.008, 2), 0.004)
pieces.append(Piece("Teeth", teeth, bone_white, 420, "Skin", {"flush": lambda p: 1 - smoothstep(1.405, 1.422, p[:, 2])}, bone="jaw"))
tongue = Clay((-0.08, -0.19, 1.36), (0.08, 0.02, 1.45), 0.002)
tongue.add(ball((0, -0.085, 1.400), (0.055, 0.075, 0.014)))
tongue.cut(rope([(0, -0.17, 1.414), (0, -0.09, 1.4165), (0, -0.02, 1.414)], 0.002, 3), 0.006)
pieces.append(Piece("Tongue", tongue, tongue_skin, 160, "Skin", bone="jaw"))

# The lamp on his forehead, the feelers and the side fins
STALK = [(0, -0.045, 1.728, 0.034), (-0.002, -0.082, 1.80, 0.0135), (0.002, -0.125, 1.862, 0.0105), (0.012, -0.185, 1.878, 0.009), (0.022, -0.232, 1.845, 0.008)]
stalk = Clay((-0.05, -0.30, 1.69), (0.07, -0.01, 1.92), 0.0017)
stalk.add(rope(STALK, 0, 6))
for k in range(3, 22, 2):
    p = curve(STALK, 6)[k]
    q = curve(STALK, 6)[k + 1]
    stalk.cut(ring(p[:3], q[:3] - p[:3], float(p[3]) + 0.001, 0.0008, 14), 0.003)
stalk.add(ball((0.024, -0.238, 1.836), (0.015, 0.015, 0.010)), 0.006)
pieces.append(Piece("Stalk", stalk, lid_hide, 520, "Skin", {"flush": near(((0.024, -0.238, 1.84), 0.05))}, only=["head", "lure1", "lure2", "lure3"]))
bulb_clay = Clay((-0.02, -0.29, 1.77), (0.07, -0.19, 1.85), 0.0016)
bulb_clay.add(ball((0.025, -0.241, 1.810), (0.026, 0.026, 0.029)))
pieces.append(Piece("Bulb", bulb_clay, bulb, 260, "Glow", bone="lure3"))

WHISKER = [(-0.128, -0.112, 1.410, 0.0145), (-0.158, -0.135, 1.385, 0.0105), (-0.176, -0.140, 1.325, 0.0085), (-0.168, -0.150, 1.262, 0.0062), (-0.182, -0.165, 1.222, 0.0035)]
whisker = Clay((-0.21, -0.19, 1.20), (-0.09, -0.07, 1.44), 0.0016)
whisker.add(rope(WHISKER, 0, 6))
feeler = Piece("Whisker", whisker, lid_hide, 260, "Skin", only=["head", "whisker1.R", "whisker2.R"])
fin = Clay((-0.235, -0.03, 1.40), (-0.09, 0.14, 1.62), 0.0018)
root = np.array((-0.125, 0.030, 1.500), "f4")
tips = [np.array((-0.185 - 0.010 * (k % 2), 0.030 + dy, 1.500 + dz), "f4")
        for k, (dy, dz) in enumerate(((0.050, 0.092), (0.082, 0.050), (0.088, 0.000), (0.064, -0.046)))]
for tip in tips:
    fin.add(limb(root, 0.012, tip, 0.0055), 0.012)
for one, two in zip(tips, tips[1:]):                                             # the skin between the rays
    for t in np.linspace(0.1, 0.9, 14):
        fin.add(limb(root, 0.006, root + (one + (two - one) * t - root) * (0.93 - 0.55 * t * (1 - t)), 0.0034), 0.005)
fin_piece = Piece("Fin", fin, lid_hide, 420, "Skin", {"flush": lambda p: smoothstep(0.045, 0.10, p[:, 1]) * 0.8}, bone="head", thin=True)
paired = [feeler, fin_piece]

# --------------------------------------------------------------------- torso

vest = Clay((-0.36, -0.27, 0.72), (0.36, 0.24, 1.34), 0.0034)
vest.add(ball((0, 0.0, 1.10), (0.170, 0.140, 0.165)))
vest.add(ball((0, -0.046, 0.93), (0.204, 0.176, 0.205)), 0.09)                    # the belly
vest.add(limb((-0.155, 0.012, 1.200), 0.072, (0.155, 0.012, 1.200), 0.072), 0.07)
for s in (-1, 1):
    vest.add(limb((s * 0.165, 0.012, 1.200), 0.066, (s * 0.262, 0.016, 1.065), 0.071), 0.04)
vest.add(limb((0, 0.03, 1.20), 0.112, (0, 0.03, 1.262), 0.108), 0.04)
x, y, z = vest.grid()
vest.d = vest.d - (np.exp(-(noise(x * 0.8, y * 0.8, z * 1.6 + np.abs(x) * 0.8, 13, 31) / 0.32) ** 2) - 0.4) * 0.0065
for s in (-1, 1):
    away = V((s * 0.585, 0.02, -0.81)).normalized()
    end = V((s * 0.243, 0.016, 1.092))
    vest.cut(both(half_space(end, -away), ball(end + away * 0.09, 0.14)), 0.002)
    vest.add(ring(end - away * 0.003, away, 0.0715, 0.0065, 26), 0.004)
    vest.cut(limb(end - away * 0.02, 0.054, end + away * 0.1, 0.060), 0.003)
vest.cut(half_space((0, 0.03, 1.262), (0, 0.10, -1)), 0.003)
vest.add(ring((0, 0.028, 1.260), (0, -0.10, 1), 0.113, 0.0075, 30), 0.004)
vest.cut(half_space((0, 0, 0.80), (0, 0, 1)))
pieces.append(Piece("Vest", vest, cotton, 2400, only=["spine", "chest", "clavicle.R", "clavicle.L", "upperarm.R", "upperarm.L"], grain=2))

waders = Clay((-0.30, -0.31, 0.20), (0.30, 0.25, 1.24), 0.0038)
waders.add(ball((0, -0.052, 0.905), (0.236, 0.208, 0.215)))
waders.add(ball((0, 0.0, 1.08), (0.190, 0.160, 0.165)), 0.09)
waders.add(ball((0, 0.045, 0.80), (0.205, 0.155, 0.125)), 0.07)                   # seat
for s in (-1, 1):
    waders.add(limb((s * 0.112, 0.012, 0.74), 0.118, (s * 0.132, -0.004, 0.46), 0.094), 0.05)
    waders.add(limb((s * 0.132, -0.004, 0.47), 0.095, (s * 0.138, 0.010, 0.36), 0.092), 0.03)
    waders.add(limb((s * 0.138, 0.010, 0.36), 0.088, (s * 0.138, 0.012, 0.24), 0.064), 0.03)
x, y, z = waders.grid()
leg = 1 - smoothstep(0.62, 0.78, z)
sag = np.exp(-(noise(x * 0.30, y * 0.30, z + np.abs(x) * 0.35, 15, 41) / 0.30) ** 2)
sag2 = np.exp(-(noise(x * 0.8, y * 0.8, z * 1.3 - y * 0.4, 25, 43) / 0.30) ** 2)
waders.d = waders.d - (sag - 0.4) * (0.005 + 0.009 * leg * smoothstep(0.28, 0.36, z)) - (sag2 - 0.4) * 0.0015
bib = 1.145 - 2.4 * np.maximum(np.abs(x) - 0.075, 0) ** 1.25 - 1.15 * np.clip(y + 0.10, 0, 0.16)
waders.d = np.maximum(waders.d, (z - bib) * 0.8)
rim_line = []
for a in np.linspace(0, math.tau, 48, False):
    way = np.array((math.sin(a), -math.cos(a), 0), "f4")
    out = np.linspace(0.06, 0.29, 240)
    px, py = way[0] * out, way[1] * out
    pz = 1.145 - 2.4 * np.maximum(np.abs(px) - 0.075, 0) ** 1.25 - 1.15 * np.clip(py + 0.10, 0, 0.16) - 0.004
    d = waders.distance(np.stack((px, py, pz), 1))
    k = len(out) - 1 - int(np.argmax(d[::-1] < 0.001))
    rim_line.append((px[k], py[k], pz[k]))
waders.add(rope(rim_line, 0.0085, 2, True), 0.005)
wader_fine = waders.copy()
seams = [[(0, -0.30, zz) for zz in np.linspace(0.76, 1.13, 12)]] + \
        [[(s * 0.30, 0.0, zz) for zz in np.linspace(0.30, 0.96, 18)] for s in (-1, 1)]
seam_lines = []
for line in seams:
    path = []
    for p in line:
        axis = np.array((0.0 if p[0] == 0 else math.copysign(0.10, p[0]), 0.0, p[2]), "f4")
        ray = axis + (np.array(p, "f4") - axis) * np.linspace(0.05, 1, 260)[:, None]
        d = waders.distance(ray)
        path.append(ray[len(ray) - 1 - int(np.argmax(d[::-1] < 0))])
    seam_lines.append(path)
for path in seam_lines:
    wader_fine.add(rope(path, 0.0030, 2), 0.004)
    for off in (-0.007, 0.007):
        wader_fine.cut(rope([np.array(p) + (off if abs(p[0]) < 0.02 else 0, 0 if abs(p[0]) < 0.02 else off, 0) for p in path], 0.0012, 2), 0.004)
wader_piece = Piece("Waders", waders, rubber, 4200, fine=wader_fine, grain=2,
                    only=["hips", "spine", "chest", "thigh.R", "thigh.L", "shin.R", "shin.L"])
pieces.append(wader_piece)


def on_body(points, out, lift=0.0):
    """Lays a line onto the clothes: each point goes outwards from the middle of the body until it is in the open."""
    path = []
    for p in points:
        axis = np.array((p[0] * 0.25, 0.0, min(p[2], 1.12)), "f4")
        ray = axis + (np.array(p, "f4") - axis) * np.linspace(0.1, 1.6, 420)[:, None]
        d = np.min([c.distance(ray) for c in out], axis=0)
        k = len(ray) - 1 - int(np.argmax(d[::-1] < 0))
        step = (ray[-1] - ray[0]) / np.linalg.norm(ray[-1] - ray[0])
        path.append(ray[k] + step * lift)
    return path


strap_line = on_body([(-0.092, -0.17, 1.105), (-0.098, -0.16, 1.17), (-0.116, -0.10, 1.25), (-0.126, -0.05, 1.29), (-0.130, 0.0, 1.30), (-0.128, 0.05, 1.29), (-0.120, 0.09, 1.26),
                      (-0.090, 0.16, 1.18), (-0.066, 0.18, 1.08), (-0.050, 0.18, 1.00), (-0.044, 0.18, 0.92)], [vest, waders], 0.010)
strap = Clay((-0.19, -0.25, 0.88), (0.0, 0.26, 1.36), 0.0022)
flat = curve(strap_line, 5)
for a, b in zip(flat, flat[1:]):
    for w in np.linspace(-0.017, 0.017, 7):
        strap.add(limb(a + (w, 0, 0), 0.0050, b + (w, 0, 0), 0.0050), 0.002)
strap_piece = Piece("Strap", strap, rubber, 420, only=["spine", "chest", "clavicle.R"], grain=1)
p = np.array(strap_line[0], "f4") + (0, -0.006, 0.006)
buckle = Clay(p - 0.035, p + 0.035, 0.0011)
buckle.add(block(p, (0.046, 0.010, 0.036), 0.004, (-8, 0, 0)))
buckle.cut(block(p + (0, -0.004, 0), (0.028, 0.012, 0.017), 0.003, (-8, 0, 0)), 0.002)
buckle.add(ball(p + (0, -0.004, -0.0125), 0.0055), 0.002)
paired += [strap_piece, Piece("StrapBuckle", buckle, brass, 130, bone="chest")]

belt_line = on_body([(0.28 * math.sin(a), -0.28 * math.cos(a), 0.775 - 0.018 * math.cos(a)) for a in np.linspace(0, math.tau, 40, False)], [waders], 0.002)
belt = Clay((-0.30, -0.31, 0.68), (0.30, 0.27, 0.86), 0.0026)
ringed = curve(belt_line, 2, True)
for a, b in zip(ringed, ringed[1:]):
    for w in np.linspace(-0.019, 0.019, 6):
        belt.add(limb(a + (0, 0, w), 0.0058, b + (0, 0, w), 0.0058), 0.002)
pieces.append(Piece("Belt", belt, leather, 640, bone="hips", grain=0))
p = np.array(belt_line[0], "f4") + (0, -0.007, 0)
plate = Clay(p - 0.045, p + 0.045, 0.0013)
plate.add(block(p, (0.066, 0.011, 0.052), 0.005))
plate.cut(block(p + (0, -0.004, 0), (0.043, 0.012, 0.030), 0.003), 0.002)
plate.add(limb(p + (-0.024, -0.004, 0), 0.0036, p + (0.024, -0.005, 0), 0.0030), 0.001)
pieces.append(Piece("BeltBuckle", plate, brass, 180, bone="hips"))
p = np.array(belt_line[33], "f4")                                                # a pouch on his right hip
q = p + (-0.022, -0.012, -0.040)
turn_z = math.degrees(math.atan2(p[0], -p[1]))
pouch = Clay(q - 0.09, q + 0.09, 0.0018)
pouch.add(block(q, (0.088, 0.044, 0.094), 0.017, (0, 0, turn_z)))
pouch.add(block(q + (-0.004, -0.004, 0.026), (0.096, 0.052, 0.048), 0.014, (0, 0, turn_z)), 0.003)
pouch.add(ball(q + np.array((math.sin(math.radians(turn_z)), -math.cos(math.radians(turn_z)), 0)) * 0.030 + (0, 0, 0.010), 0.0075), 0.002)
pieces.append(Piece("Pouch", pouch, leather, 380, bone="hips"))
p = np.array(belt_line[8], "f4") + (0.026, 0.0, -0.010)                          # and the plunger on his left
handle = Clay(p - (0.06, 0.06, 0.30), p + (0.07, 0.06, 0.20), 0.0019)
handle.add(limb(p + (0.018, 0, -0.27), 0.0105, p + (0.004, 0, 0.15), 0.0118))
handle.add(ball(p + (0.004, 0, 0.155), 0.0165), 0.008)
pieces.append(Piece("Handle", handle, stick, 240, bone="plunger", grain=2))
low = p + np.array((0.0190, 0, -0.300), "f4")
bell = Clay(low - (0.09, 0.09, 0.07), low + (0.09, 0.09, 0.09), 0.0021)
bell.add(ball(low, (0.066, 0.066, 0.056)))
bell.cut(half_space(low + (0, 0, -0.020), (0, 0, 1)), 0.003)
bell.add(ring(low + (0, 0, -0.018), (0, 0, 1), 0.0630, 0.0075, 28), 0.004)
bell.add(limb(low + (0, 0, 0.035), 0.021, low + (0, 0, 0.066), 0.0155), 0.012)
bell.cut(ball(low + (0, 0, -0.026), (0.054, 0.054, 0.044)), 0.004)
pieces.append(Piece("Bell", bell, cup, 420, bone="plunger"))
loop = Clay(p - 0.05, p + 0.05, 0.0015)
loop.add(ring(p + (0.010, 0, 0.012), (0.03, 0, 1), 0.0165, 0.0050, 18))
pieces.append(Piece("Loop", loop, leather, 130, bone="hips"))

# --------------------------------------------------------------- arms and legs

SHOULDER, LEAN = V((-0.172, 0.014, 1.190)), 36
turned = Matrix.Rotation(math.radians(LEAN), 3, "Y")


def arm_at(x, y, z):
    """Along the right arm: z is the way down from the shoulder, -y is ahead, x points to the body."""
    return SHOULDER + turned @ V((x, y, -z))


ELBOW, WRIST = arm_at(0, 0.016, 0.255), arm_at(0, -0.002, 0.500)
PALM = 0.585
DIGITS = {"index": [(0.004, -0.030, PALM), (0.010, -0.040, PALM + 0.052), (0.016, -0.043, PALM + 0.100)],
          "middle": [(0.002, 0.002, PALM + 0.006), (0.006, 0.003, PALM + 0.064), (0.012, 0.003, PALM + 0.116)],
          "ring": [(0.004, 0.033, PALM - 0.002), (0.010, 0.043, PALM + 0.044), (0.016, 0.047, PALM + 0.086)],
          "thumb": [(0.012, -0.030, PALM - 0.055), (0.026, -0.062, PALM - 0.018), (0.034, -0.076, PALM + 0.026)]}
THICK = {"index": 0.0165, "middle": 0.0175, "ring": 0.0155, "thumb": 0.0185}
arm = Clay((-0.68, -0.13, 0.50), (-0.12, 0.13, 1.28), 0.0024)
arm.add(limb(arm_at(0, 0, 0.02), 0.047, arm_at(0, 0.010, 0.17), 0.036))
arm.add(limb(arm_at(0, 0.010, 0.16), 0.036, ELBOW, 0.036), 0.02)
arm.add(ball(arm_at(0, 0.030, 0.258), 0.026), 0.02)
arm.add(limb(ELBOW, 0.037, arm_at(0, 0.004, 0.34), 0.043), 0.02)
arm.add(limb(arm_at(0, 0.004, 0.34), 0.043, WRIST, 0.029), 0.02)
arm.add(limb(WRIST, 0.029, arm_at(0.002, 0, 0.535), 0.031), 0.02)
arm.add(ball(arm_at(0.004, 0.002, 0.555), (0.024, 0.049, 0.050), (0, LEAN, 0)), 0.025)
for digit, joints in DIGITS.items():
    r, (a, b, c) = THICK[digit], (arm_at(*j) for j in joints)
    arm.add(limb(a, r * 1.05, b, r * 0.95), 0.013)
    arm.add(limb(b, r * 1.0, c, r * 1.06), 0.008)                                   # frog-like tips
    arm.add(ball(c, r * 1.18), 0.008)
for a, b in (("index", "middle"), ("middle", "ring")):                              # webs
    arm.add(limb(arm_at(*DIGITS[a][0]), 0.007, arm_at(*[(p + q) / 2 for p, q in zip(DIGITS[a][1], DIGITS[b][1])]), 0.0045), 0.022)
x, y, z = arm.grid()
arm.d = arm.d + fbm(x, y, z, 22, 2, 55) * 0.0028
arm_fine = arm.copy()
creases = []
for digit, joints in DIGITS.items():
    c, r = arm_at(*joints[1]), THICK[digit]
    way = (arm_at(*joints[2]) - arm_at(*joints[0])).normalized()
    for k in (-0.35, 0.0, 0.35):
        line = []
        for a in np.linspace(-0.9, 0.9, 6):
            out = (turned @ V((-math.cos(a), math.sin(a), 0)))
            out = (out - way * out.dot(way)).normalized()
            ray = np.array([c + way * r * k + out * q for q in np.linspace(r * 0.4, r * 1.9, 60)], "f4")
            line.append(ray[int(np.argmin(np.abs(arm.distance(ray))))])
        creases.append(line)
for k in range(4):
    creases.append([ELBOW + turned @ V((0.030 * math.sin(a), 0.048 * math.cos(a), -0.018 + 0.012 * k)) for a in np.linspace(-1.1, 1.1, 7)])
for line in creases:
    arm_fine.cut(rope(line, 0.0013, 2), 0.0045)
arm_piece = Piece("Arm", arm, limb_hide, 3000, "Skin", {
    "flush": near(*[(arm_at(*j[2]), 0.045) for j in DIGITS.values()], *[(arm_at(*j[1]), 0.026) for j in DIGITS.values()], (arm_at(0, 0.045, 0.258), 0.05)),
    "line": lambda p: along(creases, 0.003)(p) * 0.6,
    "spots": lambda p: smoothstep(-0.01, 0.03, -((p - np.array(SHOULDER)) @ np.array(turned @ V((1, 0, 0))))) * 0.9}, under=[(vest, 0.010)], fine=arm_fine)

FOOT = -0.139
boots = Clay((-0.27, -0.27, -0.004), (-0.01, 0.16, 0.38), 0.0026)
boots.add(limb((FOOT, 0.018, 0.10), 0.083, (FOOT + 0.002, 0.010, 0.32), 0.108))
boots.add(ball((FOOT, 0.020, 0.075), (0.086, 0.108, 0.080)), 0.04)
boots.add(ball((FOOT - 0.004, -0.115, 0.066), (0.097, 0.125, 0.068)), 0.06)
x, y, z = boots.grid()
wrinkle = np.exp(-(noise(x * 0.4, y * 0.6, z + y * 0.5, 30, 61) / 0.25) ** 2) - 0.4
boots.d = boots.d - wrinkle * 0.007 * smoothstep(0.07, 0.14, z) * smoothstep(-0.13, -0.05, y)
boots.cut(half_space((0, 0, 0.306), (0, 0, -1)), 0.002)
boots.add(ring((FOOT + 0.002, 0.011, 0.302), (0, 0, 1), 0.1065, 0.0105, 32), 0.004)
boots.cut(limb((FOOT, 0.011, 0.285), 0.090, (FOOT, 0.011, 0.36), 0.098), 0.004)
sole = Clay(boots.low, boots.low + boots.voxel * (boots.count - 1), boots.voxel)
sole.add(ball((FOOT, 0.020, 0.04), (0.096, 0.120, 0.12)))
sole.add(ball((FOOT - 0.004, -0.115, 0.04), (0.107, 0.137, 0.12)), 0.06)
sole.cut(half_space((0, 0, 0.034), (0, 0, -1)), 0.006)
boots.merge(sole, 0.003)
boots.cut(half_space((0, 0, 0.0), (0, 0, 1)), 0.004)
boots.cut(block((FOOT, -0.022, 0.002), (0.24, 0.045, 0.024), 0.008), 0.006)
boot_piece = Piece("Boot", boots, boot, 1500, only=["shin.R", "foot.R"], grain=1)
paired += [arm_piece, boot_piece]

pieces += paired + [p.mirrored(p.name + "Left") for p in paired]

# --------------------------------------------------------------------- bones

bones = {
    "root": Bone((0, 0, 0), (0, 0, 0.1), carries=False),
    "hips": Bone((0, 0.0, 0.76), (0, 0.0, 0.88), "root", 0.20, (0, -1, 0)),
    "spine": Bone((0, 0.0, 0.88), (0, 0.005, 1.05), "hips", 0.20, (0, -1, 0), soft=0.09),
    "chest": Bone((0, 0.005, 1.05), (0, 0.025, 1.235), "spine", 0.18, (0, -1, 0), soft=0.08),
    "neck": Bone((0, 0.025, 1.235), (0, 0.020, 1.385), "chest", 0.11, (0, -1, 0)),
    "head": Bone((0, 0.020, 1.385), (0, 0.0, 1.74), "neck", 0.15, (0, -1, 0)),
    "jaw": Bone(JAW, (0, -0.17, 1.375), "head", 0.08),
    "lure1": Bone(STALK[0][:3], STALK[1][:3], "head", 0.02, (0, -1, 0), soft=0.02),
    "lure2": Bone(STALK[1][:3], STALK[2][:3], "lure1", 0.015, (0, -1, 0), soft=0.02),
    "lure3": Bone(STALK[2][:3], STALK[4][:3], "lure2", 0.015, (0, 0, 1), soft=0.02),
    "plunger": Bone(np.array(belt_line[8]) + (0.026, 0, 0.0), np.array(belt_line[8]) + (0.044, 0, -0.27), "hips", 0.03, (0, -1, 0)),
}
for side, (c, r) in EYES.items():
    bones["eye" + side] = Bone(c, c + V((0, -r, 0)), "head", 0.05)
    bones["lid" + side] = Bone(c, c + V((0, -r * 1.2, 0)), "head", 0.05)
right = {
    "clavicle.R": Bone((-0.04, 0.014, 1.205), SHOULDER, "chest", 0.075, soft=0.05),
    "upperarm.R": Bone(SHOULDER, ELBOW, "clavicle.R", 0.055, (0, -1, 0), soft=0.045),
    "forearm.R": Bone(ELBOW, WRIST, "upperarm.R", 0.045, (0, -1, 0), soft=0.035),
    "hand.R": Bone(WRIST, arm_at(0.003, 0, PALM), "forearm.R", 0.045, (0, -1, 0), soft=0.025),
    "thigh.R": Bone((-0.108, 0.008, 0.755), (-0.132, -0.010, 0.435), "hips", 0.12, (0, -1, 0), soft=0.075),
    "shin.R": Bone((-0.132, -0.010, 0.435), (FOOT, 0.018, 0.105), "thigh.R", 0.10, (0, -1, 0), soft=0.055),
    "foot.R": Bone((FOOT, 0.018, 0.105), (FOOT, -0.17, 0.035), "shin.R", 0.09, soft=0.045),
    "whisker1.R": Bone(WHISKER[1][:3], WHISKER[2][:3], "head", 0.015, (0, -1, 0), soft=0.02),
    "whisker2.R": Bone(WHISKER[2][:3], WHISKER[4][:3], "whisker1.R", 0.015, (0, -1, 0), soft=0.025),
}
inward = turned @ V((-1, 0, 0))
for digit, joints in DIGITS.items():
    a, b, c = (arm_at(*j) for j in joints)
    tip = c + (c - b).normalized() * 0.018
    up = inward if digit != "thumb" else turned @ V((-0.6, -0.75, 0.2))
    right[digit + "1.R"] = Bone(a, b, "hand.R", THICK[digit], up, soft=0.014)
    right[digit + "2.R"] = Bone(b, tip, digit + "1.R", THICK[digit], up, soft=0.011)
bones.update(right)
mirror_bones(bones)

# ---------------------------------------------------------------- animations

HIP_HEIGHT = 0.76
FEET = {".R": V((FOOT, 0.018, 0.105)), ".L": V((-FOOT, 0.018, 0.105))}


def grip(pose, side, amount):
    way = 1 if side == ".R" else -1
    for i, digit in enumerate(("index", "middle", "ring")):
        pose.bend(f"{digit}1{side}", -55 * amount - 3 * i, side=way * (1 - i) * 4 * (1 - amount))
        pose.bend(f"{digit}2{side}", -70 * amount - 4 * i)
    pose.bend(f"thumb1{side}", -20 * amount)
    pose.bend(f"thumb2{side}", -40 * amount)


def stand(pose, sway=0.0, sink=0.0, nod=0.0, turn_head=0.0, tilt=0.0, breath=0.0):
    """Feet stay where they are, and everything above follows the hips."""
    pose.move("hips", 0.030 * sway, 0.0, -0.030 - 0.008 * abs(sway) - sink)
    pose.turn("hips", x=3, y=3.0 * sway, z=2 * sway)
    pose.turn("spine", x=4 + 1.0 * breath, y=-3.5 * sway)
    pose.turn("chest", x=5 - 1.6 * breath, y=-2.0 * sway)
    pose.turn("neck", x=6 + nod * 0.4, z=turn_head * 0.4, y=tilt * 0.4)
    pose.turn("head", x=-13 + nod * 0.6, z=turn_head * 0.6, y=tilt * 0.6)
    for side, foot in FEET.items():
        pose.reach("thigh" + side, "shin" + side, foot, (0.15 if side == ".L" else -0.15, -1, 0))
        pose.aim("foot" + side)


def lids(pose, close, gaze=(0.0, 0.0)):
    """close: 0 is as lazy as always, 1 shut. gaze: degrees to his left and up."""
    for side in (".R", ".L"):
        pose.turn("lid" + side, x=close * (58 if side == ".R" else 64) - gaze[1] * 0.5)
        pose.turn("eye" + side, x=-gaze[1], z=gaze[0])


def blink(t, *moments):
    return max([0.0] + [ease(t, m, m + 0.07) * (1 - ease(t, m + 0.12, m + 0.25)) for m in moments])


def dangle(pose, t, seconds, much=1.0):
    """The lamp, the whiskers and the plunger swing after everything else."""
    pose.turn("lure1", x=4 * much * wave(t, seconds, 0.10), y=5 * much * wave(t, seconds / 2, 0.2))
    pose.turn("lure2", x=6 * much * wave(t, seconds, 0.02), y=6 * much * wave(t, seconds / 2, 0.1))
    pose.turn("lure3", x=8 * much * wave(t, seconds, -0.08), y=7 * much * wave(t, seconds / 2, 0.0))
    for side, late in ((".R", 0.0), (".L", 0.17)):
        pose.turn("whisker1" + side, x=5 * much * wave(t, seconds / 2, late), y=4 * much * wave(t, seconds, late))
        pose.turn("whisker2" + side, x=8 * much * wave(t, seconds / 2, late - 0.12), y=6 * much * wave(t, seconds, late - 0.1))
    pose.turn("plunger", x=2.5 * much * wave(t, seconds / 2, 0.3), y=1.5 * much * wave(t, seconds, 0.3))


def arm_hang(pose, side, swing=0.0, out=0.0):
    way = 1 if side == ".R" else -1
    pose.turn("clavicle" + side, y=way * -4)
    pose.turn("upperarm" + side, y=way * -(24 - out), x=4 + swing)
    pose.turn("forearm" + side, x=-20 + swing * 0.6, y=way * -4)
    pose.turn("hand" + side, y=way * -4, x=-4)


def idle(pose, t):
    sway, breath = wave(t, 8), wave(t, 4)
    drift = 9 * ease(t, 2.2, 2.6) * (1 - ease(t, 4.4, 4.8)) - 7 * ease(t, 5.6, 5.9) * (1 - ease(t, 7.0, 7.4))
    stand(pose, sway, 0.003 * breath, 1.5 * breath, drift * 0.8, 3 * sway, breath)
    lids(pose, blink(t, 0.9, 2.25, 4.45, 6.9) + 0.05 * breath, (drift, 2 * wave(t, 8, 0.3)))
    pose.turn("jaw", x=1.5 + 1.2 * breath)
    for side in (".R", ".L"):
        arm_hang(pose, side, 1.5 * wave(t, 8, 0.1), 1.5 * breath)
        grip(pose, side, 0.32 + 0.04 * breath)
    dangle(pose, t, 4)


def babble(t):
    """An open and shut mouth that does not repeat within the clip."""
    return max(0.0, 0.42 + 0.38 * wave(t, 0.4) + 0.30 * wave(t, 0.25, 0.3) + 0.2 * wave(t, 4 / 7, 0.1)) * (0.35 + 0.65 * abs(wave(t, 4, 0.05)))


def talk(pose, t):
    beat = wave(t, 1)
    stand(pose, 0.5 * wave(t, 4), 0.006 * abs(beat), 5 * wave(t, 1, 0.1), 7 * wave(t, 4, 0.2), 5 * wave(t, 2), wave(t, 2))
    lids(pose, blink(t, 0.6, 2.5) - 0.15, (6 * wave(t, 4, 0.2), 3 * wave(t, 2)))
    pose.turn("jaw", x=2 + 19 * babble(t))
    arm_hang(pose, ".L", 3 * beat, 4)
    grip(pose, ".L", 0.35)
    pose.turn("clavicle.R", y=-2)
    pose.turn("upperarm.R", y=-14 - 4 * beat, x=-26 + 5 * beat)
    pose.turn("forearm.R", x=-68 + 12 * wave(t, 1, 0.15), z=-14 + 10 * wave(t, 2))
    pose.turn("hand.R", x=-10 + 12 * wave(t, 1, 0.05), y=20)
    grip(pose, ".R", 0.18 + 0.12 * wave(t, 1, 0.2))
    dangle(pose, t, 2, 1.7)


def greet(pose, t):
    """Lifts his right hand and waves it three times."""
    up = ease(t, 0.15, 0.7) * (1 - ease(t, 2.2, 2.8))
    shake = up * math.sin(math.tau * max(0.0, t - 0.6) / 0.5) * (1 - ease(t, 2.0, 2.4))
    mix = lambda a, b: a + (b - a) * up
    stand(pose, -0.6 * up, 0, -4 * up, 5 * up, -8 * up + 2 * shake, 0.6 * up)
    lids(pose, blink(t, 0.3, 2.3) - 0.35 * up, (0, 3 * up))
    pose.turn("jaw", x=1.5 + 10 * up * (0.6 + 0.4 * wave(t, 0.5)))
    arm_hang(pose, ".L")
    grip(pose, ".L", 0.32)
    pose.turn("clavicle.R", y=mix(-4, 10))
    pose.turn("upperarm.R", y=mix(-24, 38), x=mix(4, -12))
    pose.turn("forearm.R", x=mix(-20, -14), y=mix(-4, 92 + 16 * shake))
    pose.turn("hand.R", y=mix(-4, 8 + 14 * shake), x=mix(-4, 0))
    grip(pose, ".R", mix(0.32, 0.03))
    dangle(pose, t, 1, up * 1.5)


clips = {"idle": Clip(8, idle), "talk": Clip(4, talk), "greet": Clip(2.8, greet, loop=False)}

face = V((0, -0.05, 1.52))
views = [((0, -1, 0.02), (0, 0, 0.95), 2.05), ((1, 0, 0.02), (0, 0, 0.95), 2.05), ((0.6, -1, 0.15), face, 0.62),
         ((-0.15, -1, 0.0), face, 0.52), ((-0.55, 1, 0.25), (0, 0, 1.30), 1.15), ((-1, -0.7, 0.2), (0, 0, 0.72), 1.25)]
pose_views = [("idle", 1.5, ((0.45, -1, 0.1), (0, 0, 0.95), 2.05)), ("talk", 0.3, ((0.1, -1, 0.05), (0, -0.05, 1.35), 1.05)),
              ("greet", 1.2, ((-0.2, -1, 0.05), (-0.05, 0, 1.0), 2.1)), ("idle", 1.02, ((0.3, -1, 0), face, 0.55)),
              ("talk", 0.62, ((0.8, -1, 0.05), face, 0.6)), ("talk", 2.0, ((-1, -0.6, 0.2), (0, 0, 0.95), 2.05))]
finish_character("gubb", pieces, bones, clips, 4096, reach=0.002, max_tris=60000, shade=0.09, views=views, pose_views=pose_views, widest=57)
