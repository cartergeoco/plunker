"""The player's whole body, 1.80 m tall. The origin is on the ground straight below the eyes, and he faces -Y.

The player looks down on the node Body. Head and Arms are nodes of their own, because the camera sits in the head and
has its own arms: those two only throw shadows in first person."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from worker import *

kit.reset()

BACK = 0.15                                      # from the eyes to the middle of the body
V = Vector


def b(x, y, z):
    return V((x, y + BACK, z))


canvas = fabric("SuitCanvas", CANVAS, light="#efc566", dark="#7d4d17", accent="#8f5a22", rough=0.9, dab=40, weave=0, amount=0.15, contrast=1.1)
olive = fabric("Trousers", "#4f5a45", light="#8a9470", dark="#232a22", accent="#5b4a30", rough=0.92, dab=38, weave=0, amount=0.18, contrast=1.05)
teal = fabric("Piping", GLOVE, light="#63bdb2", dark="#15494f", accent="#1b5257", rough=0.82, dab=40, contrast=1.7)
pad = fabric("KneePad", PAD, light="#f5a45c", dark="#8f3a19", rough=0.6, dab=36, weave=0, wear=0.6, relief=0.0006, contrast=1.5)
hide = fabric("BootLeather", LEATHER, light="#b07a45", dark="#2f1810", rough=0.55, dab=34, weave=0, wear=0.9, amount=0.2, contrast=1.1)
sole_mat = fabric("Sole", "#3b3734", light="#6f675e", dark="#1b1817", accent="#6b5a3c", rough=0.85, dab=34, weave=0, amount=0.5, contrast=1.5)
steel = fabric("Steel", STEEL, light="#d8dde0", dark="#3f4144", accent="#7a4b2c", rough=0.36, dab=60, weave=0, wear=0.9, metal=0.85, relief=0.0003)
shell = fabric("Shell", "#d9d2bf", light="#f6f1e2", dark="#8b8069", accent="#a2632d", rough=0.45, dab=26, weave=0, wear=0.7, amount=0.15, relief=0.0005, contrast=1.0)
glass = fabric("Visor", "#1d4b55", light="#57a2a0", dark="#0c2028", rough=0.12, dab=9, weave=0, wear=0, amount=0.05, relief=0.0001, contrast=0.7)

# --------------------------------------------------------------- arms and shoulders

SHOULDER, LEAN = b(-0.178, 0.012, 1.395), 36
LENGTH = 0.52
# The shared arm lies along Y with the wrist at 0. Here it hangs from the shoulder, with the thumb ahead.
down = Matrix.Rotation(math.radians(LEAN), 4, "Y")
hang = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # fingers down, back of the hand out, thumb ahead
ARM = Matrix.Translation(SHOULDER) @ down @ Matrix.Translation((0, 0, -LENGTH)) @ hang


def on_arm(from_shoulder, x=0.0, y=0.0):
    return SHOULDER + down.to_3x3() @ V((x, y, -from_shoulder))


# ------------------------------------------------------------------- jacket

jacket = Clay(b(-0.36, -0.24, 0.88), b(0.36, 0.24, 1.56), 0.0030)
jacket.add(ball(b(0, -0.005, 1.27), (0.182, 0.128, 0.175)))
jacket.add(limb(b(0, -0.012, 1.10), 0.132, b(0, -0.006, 1.00), 0.136), 0.09)
jacket.add(ball(b(0, 0.0, 0.965), (0.176, 0.136, 0.085)), 0.05)
jacket.add(limb(b(-0.13, 0.012, 1.375), 0.066, b(0.13, 0.012, 1.375), 0.066), 0.07)
jacket.add(limb(b(0, 0.02, 1.38), 0.085, b(0, 0.012, 1.47), 0.070), 0.05)
for s in (-1, 1):
    flip = lambda p, s=s: V((p.x * -s, p.y, p.z))
    jacket.add(limb(b(s * 0.030, 0.014, 1.448), 0.052, b(s * 0.140, 0.014, 1.402), 0.050), 0.05)
    jacket.add(limb(flip(on_arm(0.012)), 0.066, flip(on_arm(0.105)), 0.071), 0.06)
x, y, z = jacket.grid()
jacket.d = np.maximum(jacket.d, -(z - 0.925))
slack = 1 - smoothstep(1.10, 1.30, z)
rolls = np.exp(-(noise(x * 0.4, y * 0.4, z + np.abs(x) * 0.4, 21, 71) / 0.32) ** 2)
drape = np.exp(-(noise(x * 0.9 + z * 0.5, y * 0.9, z * 0.9, 11, 73) / 0.30) ** 2)
jacket.d = jacket.d - (rolls - 0.4) * (0.003 + 0.007 * slack) - (drape - 0.4) * 0.0045
for s in (-1, 1):
    away = V((s * math.sin(math.radians(LEAN)), 0, -math.cos(math.radians(LEAN))))
    end = on_arm(0.105)
    end.x *= -s
    jacket.cut(both(half_space(end, -away), ball(end + away * 0.09, 0.14)), 0.003)
    jacket.add(ring(end - away * 0.004, away, 0.0755, 0.0070, 26), 0.004)
    jacket.cut(limb(end - away * 0.012, 0.064, end + away * 0.1, 0.070), 0.003)
jacket.cut(half_space(b(0, 0.012, 1.492), (0, 0.18, -1)), 0.003)
jacket.add(ring(b(0, 0.012, 1.488), (0, -0.18, 1), 0.083, 0.0105, 28), 0.006)                 # collar
jacket.cut(limb(b(0, 0.012, 1.46), 0.066, b(0, 0.012, 1.56), 0.076), 0.004)


def round_the_waist(clays, z, reach=0.3, lift=0.0, steps=40, dip=0.0):
    return [outermost(clays, b(0, -0.005, z - dip * math.cos(a)), b(math.sin(a), -0.005 - math.cos(a), z - dip * math.cos(a)), reach, lift)
            for a in np.linspace(0, math.tau, steps, False)]


hem = round_the_waist([jacket], 0.945)
jacket.add(rope([p + (0, 0, k) for k in (0.0,) for p in hem], 0.0125, 1, True), 0.006)
jacket.add(rope([p + np.array((0, 0, -0.016), "f4") for p in hem], 0.0105, 1, True), 0.006)
jacket.cut(half_space(b(0, 0, 0.918), (0, 0, 1)), 0.004)
jacket_fine = jacket.copy()
for i in range(len(hem)):                                                                 # ribs of the waistband
    p, q = hem[i], hem[(i + 1) % len(hem)]
    for t in (0.0, 0.5):
        m = p + (q - p) * t
        out = np.array((m[0], m[1] - BACK, 0), "f4") / np.linalg.norm((m[0], m[1] - BACK))
        jacket_fine.cut(limb(m + out * 0.0125 + (0, 0, 0.010), 0.0016, m + out * 0.0115 + (0, 0, -0.026), 0.0016), 0.004)
front = [outermost([jacket], b(0, 0, z), b(0, -1, z), 0.3) for z in np.linspace(0.97, 1.462, 16)]
threads = []
jacket_fine.add(rope([p + np.array((0.012, 0.001, 0), "f4") for p in front], 0.0045, 2), 0.010)      # the flap over the zip
jacket_fine.cut(rope([p + np.array((-0.004, 0, 0), "f4") for p in front], 0.0018, 2), 0.004)


def sewn(line, clay, thick=0.0013):
    """Presses a seam in, with a row of stitches."""
    path = curve(line, 3)
    clay.cut(rope(line, thick, 1), 0.004)
    for i in range(0, len(path) - 2, 3):
        clay.add(limb(path[i], 0.0013, path[i + 1] + (path[i + 2] - path[i + 1]) * 0.5, 0.0013), 0.0004)
        threads.append([path[i], path[i + 1]])


def on_chest(x, z, y=-1):
    return outermost([jacket], b(x * 0.6, 0, z), b(x * 0.6 + x * 0.4, y * 0.14, z), 0.3)


for s in (-1, 1):
    sewn([on_chest(s * x, 1.372 - 0.10 * (x - 0.03)) for x in np.linspace(0.03, 0.150, 12)], jacket_fine)
    sewn([on_chest(s * x, 1.350 - 0.06 * (x - 0.03), 1) for x in np.linspace(0.0, 0.150, 14)], jacket_fine)
    x0, z0 = 0.088, 1.262                                                                  # breast pockets
    corners = [(-0.040, 0.036), (0.040, 0.036), (0.040, -0.044), (0.0, -0.056), (-0.040, -0.044), (-0.040, 0.036)]
    edge = [(np.array(p) + (np.array(q) - p) * t) for p, q in zip(corners, corners[1:]) for t in (0, 0.25, 0.5, 0.75)]
    sewn([on_chest(s * (x0 + dx), z0 + dz) for dx, dz in edge], jacket_fine)
    for dx in np.linspace(-0.040, 0.040, 13):
        jacket_fine.add(limb(on_chest(s * (x0 + dx), z0 + 0.034), 0.0050, on_chest(s * (x0 + dx), z0 + 0.012 - 0.008 * (1 - abs(dx) / 0.04)), 0.0046), 0.004)
pieces = [Piece("Jacket", jacket, canvas, 3600, "Cloth", {"thread": along(threads, 0.0016)}, fine=jacket_fine, grain=2, node="Body",
                only=["hips", "spine", "chest", "clavicle.R", "clavicle.L", "upperarm.R", "upperarm.L"])]
for name, x in (("PocketButtonR", -0.088), ("PocketButtonL", 0.088)):
    p = on_chest(x, 1.272)
    stud = Clay(p - 0.016, p + 0.016, 0.0008)
    stud.add(ball(p + (0, -0.0050, 0), (0.0068, 0.0040, 0.0068)))
    pieces.append(Piece(name, stud, steel, 60, "Cloth", bone="chest", node="Body"))
pull = Clay(front[13] - 0.03, front[13] + 0.03, 0.0008)
pull.add(block(front[13] + (-0.004, -0.0065, -0.008), (0.0085, 0.0045, 0.026), 0.002))
lining = Clay(b(-0.09, -0.08, 1.44), b(0.09, 0.10, 1.50), 0.0018)                           # closes the neck when the head is hidden
lining.add(disc(b(0, 0.012, 1.470), (0, -0.18, 1), 0.074, 0.007, 0.005))
pieces.append(Piece("Lining", lining, teal, 160, "Cloth", bone="chest", node="Body"))
pieces.append(Piece("ZipPull", pull, steel, 60, "Cloth", bone="chest", node="Body"))

# ----------------------------------------------------------------- trousers

HIP, KNEE, ANKLE = b(-0.088, 0.0, 0.915), b(-0.104, -0.014, 0.500), b(-0.112, 0.014, 0.095)
trousers = Clay(b(-0.24, -0.21, 0.17), b(0.24, 0.22, 1.02), 0.0030)
trousers.add(ball(b(0, 0.004, 0.945), (0.160, 0.122, 0.095)))
trousers.add(ball(b(0, 0.030, 0.885), (0.152, 0.112, 0.090)), 0.05)
for s in (-1, 1):
    k = V((-s, 1, 1))
    side = lambda p, k=k: V((p.x * k.x, p.y, p.z))
    trousers.add(limb(side(HIP + V((0, 0, -0.03))), 0.095, side(KNEE), 0.074), 0.04)
    trousers.add(limb(side(KNEE), 0.074, side(b(-0.110, 0.012, 0.32)), 0.072), 0.03)
    trousers.add(limb(side(b(-0.110, 0.012, 0.32)), 0.072, side(b(-0.111, 0.014, 0.20)), 0.050), 0.03)
    trousers.add(block(side(b(-0.172, 0.010, 0.690)), (0.026, 0.125, 0.150), 0.012, (0, 0, 0)), 0.010)     # cargo pockets
    trousers.add(block(side(b(-0.177, 0.010, 0.748)), (0.032, 0.134, 0.048), 0.010, (0, 0, 0)), 0.003)
x, y, z = trousers.grid()
bend = 1 - smoothstep(0.09, 0.20, np.abs(z - 0.47))
rolls = np.exp(-(noise(x * 0.35, y * 0.35, z + np.abs(x) * 0.3 + y * 0.35, 21, 81) / 0.32) ** 2)
drape = np.exp(-(noise(x, y, z * 0.5, 13, 83) / 0.30) ** 2)
trousers.d = trousers.d - (rolls - 0.4) * (0.0035 + 0.006 * bend) - (drape - 0.4) * 0.0035
trousers.d = np.maximum(trousers.d, z - 0.955)
trouser_fine = trousers.copy()
leg_threads = []
threads = leg_threads
for s in (-1, 1):
    for y0 in (-1, 1):
        line = []
        for z in np.linspace(0.31, 0.60, 14):
            middle = b(s * np.interp(z, (0.3, 0.5, 0.9), (0.110, 0.104, 0.088)), np.interp(z, (0.3, 0.5, 0.9), (0.012, -0.014, 0)), z)
            line.append(outermost([trousers], middle, middle + V((s, 0, 0)) if y0 > 0 else middle - V((s, 0, 0)), 0.088))
        sewn(line, trouser_fine)
sewn([outermost([trousers], b(0, 0, z), b(0, -1, z), 0.3) for z in np.linspace(0.80, 0.875, 8)], trouser_fine)
pieces.append(Piece("Trousers", trousers, olive, 3600, "Cloth", {"thread": along(leg_threads, 0.0016)}, under=[(jacket, 0.012)], fine=trouser_fine, grain=2,
                    only=["hips", "thigh.R", "thigh.L", "shin.R", "shin.L"], node="Body"))

belt_line = round_the_waist([trousers, jacket], 0.898, lift=0.003, dip=0.006)
belt = Clay(b(-0.23, -0.22, 0.84), b(0.23, 0.23, 0.95), 0.0022)
for p, q in zip(belt_line, belt_line[1:] + belt_line[:1]):
    for w in np.linspace(-0.0165, 0.0165, 6):
        belt.add(limb(p + (0, 0, w), 0.0052, q + (0, 0, w), 0.0052), 0.002)
pieces.append(Piece("Belt", belt, hide, 620, "Cloth", bone="hips", grain=0, node="Body"))
p = belt_line[0] + np.array((0, -0.006, 0), "f4")
buckle = Clay(p - 0.045, p + 0.045, 0.0012)
buckle.add(block(p, (0.060, 0.010, 0.048), 0.004))
buckle.cut(block(p + (0, -0.004, 0), (0.040, 0.012, 0.028), 0.003), 0.002)
buckle.add(limb(p + (-0.022, -0.004, 0), 0.0032, p + (0.022, -0.005, 0), 0.0028), 0.001)
pieces.append(Piece("BeltBuckle", buckle, steel, 160, "Cloth", bone="hips", node="Body"))
for name, i, wide in (("PouchR", 35, 0.078), ("PouchL", 6, 0.062)):
    p = belt_line[i]
    turn_z = math.degrees(math.atan2(p[0], -(p[1] - BACK)))
    out = np.array((math.sin(math.radians(turn_z)), -math.cos(math.radians(turn_z)), 0), "f4")
    q = p + out * 0.020 + (0, 0, -0.026)
    bag = Clay(q - 0.08, q + 0.08, 0.0016)
    bag.add(block(q, (wide, 0.040, 0.088), 0.014, (0, 0, turn_z)))
    bag.add(block(q + out * 0.003 + (0, 0, 0.022), (wide + 0.008, 0.044, 0.046), 0.012, (0, 0, turn_z)), 0.003)
    bag.add(ball(q + out * 0.027 + (0, 0, 0.006), 0.0068), 0.002)
    pieces.append(Piece(name, bag, hide, 300, "Cloth", bone="hips", node="Body"))

guard = Clay(b(-0.20, -0.13, 0.41), b(-0.01, 0.04, 0.60), 0.0017)
gx, gy, gz = np.broadcast_arrays(*guard.grid())
here = np.stack((gx, gy, gz), -1).reshape(-1, 3)
cloth = np.minimum(trousers.distance(here), trousers.distance(here * (-1, 1, 1))).reshape(guard.count)        # it has to fit both legs
guard.d = np.maximum(cloth - 0.0125, -cloth - 0.004).astype("f4")
guard.keep(ball(KNEE + V((0, -0.080, 0.004)), (0.066, 0.075, 0.082)), 0.008)
guard_fine = guard.copy()
for dz in (-0.028, 0.0, 0.028):
    guard_fine.cut(rope([outermost([guard], KNEE, KNEE + V((math.sin(a), -math.cos(a), dz / 0.09)), 0.14) for a in np.linspace(-0.62, 0.62, 9)], 0.0022, 2), 0.006)
knee_pad = Piece("KneePad", guard, pad, 420, "Cloth", fine=guard_fine, only=["thigh.R", "shin.R"], node="Body", thin=True)

# -------------------------------------------------------------------- boots

FX = -0.114
boots = Clay(b(-0.24, -0.24, -0.004), b(0.0, 0.14, 0.36), 0.0022)
boots.add(limb(b(FX, 0.014, 0.09), 0.060, b(FX + 0.002, 0.012, 0.28), 0.084))
boots.add(ball(b(FX, 0.022, 0.070), (0.058, 0.082, 0.070)), 0.035)
boots.add(ball(b(FX - 0.006, -0.105, 0.058), (0.068, 0.100, 0.055)), 0.055)
x, y, z = boots.grid()
crease = np.exp(-(noise(x * 0.4, (y - BACK) * 0.6, z + (y - BACK) * 0.5, 34, 91) / 0.28) ** 2) - 0.4
boots.d = boots.d - crease * 0.0045 * smoothstep(0.07, 0.13, z)
boots.cut(half_space((0, 0, 0.276), (0, 0, -1)), 0.002)
boots.add(ring(b(FX + 0.002, 0.012, 0.272), (0, 0, 1), 0.0825, 0.0095, 30), 0.004)
boots.cut(limb(b(FX, 0.012, 0.255), 0.068, b(FX, 0.012, 0.33), 0.078), 0.004)
boot_fine = boots.copy()
threads = boot_threads = []
toe = [outermost([boots], b(FX - 0.004, -0.095, 0.045), b(FX - 0.004 + math.cos(a), -0.095, 0.045 + math.sin(a)), 0.12) for a in np.linspace(0.05, math.pi - 0.05, 16)]
boot_fine.add(rope(toe, 0.0024, 2), 0.006)
sewn([p + np.array((0, 0.006, 0), "f4") for p in toe], boot_fine)
paired = [Piece("Boot", boots, hide, 1300, "Cloth", {"thread": along(boot_threads, 0.0016)}, fine=boot_fine, only=["shin.R", "foot.R", "toe.R"], grain=1, node="Body")]
sole = Clay(b(-0.24, -0.25, -0.004), b(0.0, 0.14, 0.06), 0.0020)
sole.add(ball(b(FX, 0.022, 0.03), (0.068, 0.094, 0.10)))
sole.add(ball(b(FX - 0.006, -0.105, 0.03), (0.078, 0.112, 0.10)), 0.05)
sole.cut(half_space((0, 0, 0.036), (0, 0, -1)), 0.006)
sole.cut(half_space((0, 0, 0.0), (0, 0, 1)), 0.004)
sole.cut(block(b(FX, -0.030, 0.0), (0.24, 0.040, 0.022), 0.008), 0.006)
for i in range(9):
    sole.cut(block(b(FX, -0.195 + 0.0165 * i, 0.0), (0.24, 0.0055, 0.011), 0.002), 0.002)
paired.append(Piece("Sole", sole, sole_mat, 520, "Cloth", only=["foot.R", "toe.R"], grain=1, node="Body"))
for n, (z0, tilt) in enumerate(((0.150, 0.10), (0.215, 0.0))):
    loop = [outermost([boots], b(FX, 0.012, z0), b(FX + math.sin(a), 0.012 - math.cos(a), z0 + tilt * math.cos(a)), 0.2, 0.0015) for a in np.linspace(0, math.tau, 28, False)]
    strap = Clay(b(-0.22, -0.12, z0 - 0.05), b(-0.01, 0.13, z0 + 0.05), 0.0017)
    for p, q in zip(loop, loop[1:] + loop[:1]):
        for w in np.linspace(-0.010, 0.010, 4):
            strap.add(limb(p + (0, 0, w), 0.0040, q + (0, 0, w), 0.0040), 0.002)
    paired.append(Piece(f"BootStrap{n}", strap, hide, 260, "Cloth", bone=None if n == 0 else "shin.R", only=["shin.R", "foot.R"], grain=0, node="Body"))
    p = loop[25]
    turn_z = math.degrees(math.atan2(p[0] - FX, -(p[1] - BACK - 0.012)))
    clasp = Clay(p - 0.03, p + 0.03, 0.0010)
    clasp.add(block(p, (0.026, 0.011, 0.031), 0.003, (0, 0, turn_z)))
    clasp.cut(block(p, (0.015, 0.03, 0.017), 0.002, (0, 0, turn_z)), 0.001)
    clasp.add(block(p, (0.005, 0.009, 0.028), 0.002, (0, 0, turn_z)), 0.001)
    paired.append(Piece(f"BootClasp{n}", clasp, steel, 90, "Cloth", bone="shin.R" if n else "foot.R", node="Body"))
paired.append(knee_pad)

# -------------------------------------------------------------------- helmet

HEAD = b(0, -0.022, 1.655)
helmet = Clay(HEAD - V((0.18, 0.20, 0.20)), HEAD + V((0.18, 0.20, 0.18)), 0.0022)
helmet.add(ball(HEAD, (0.132, 0.150, 0.142)))
helmet.add(limb(HEAD + V((0, 0.010, -0.06)), 0.112, HEAD + V((0, 0.018, -0.115)), 0.094), 0.04)
helmet.cut(half_space(HEAD + V((0, 0.018, -0.158)), (0, 0.05, 1)), 0.006)
helmet.add(ring(HEAD + V((0, 0.020, -0.156)), (0, -0.05, 1), 0.090, 0.0100, 30), 0.005)
opening = ball(HEAD + V((0, -0.095, -0.006)), (0.108, 0.095, 0.068))
visor = Clay(helmet.low, helmet.low + helmet.voxel * (helmet.count - 1), helmet.voxel)
visor.add(ball(HEAD + V((0, -0.002, 0)), (0.128, 0.149, 0.138)))
visor.keep(ball(HEAD + V((0, -0.095, -0.006)), (0.112, 0.100, 0.072)))
helmet.cut(opening, 0.004)
rim_points = []
for a in np.linspace(0, math.tau, 40, False):
    p = HEAD + V((0.108 * math.cos(a), 0, -0.006 + 0.068 * math.sin(a)))
    q = (p.x - HEAD.x) / 0.132, (p.z - HEAD.z) / 0.142
    rim_points.append((p.x, HEAD.y - 0.150 * math.sqrt(max(0.02, 1 - q[0] ** 2 - q[1] ** 2)), p.z))
helmet.add(rope(rim_points, 0.0080, 1, True), 0.005)
for s in (-1, 1):
    helmet.add(disc(HEAD + V((s * 0.128, 0.012, -0.012)), (1, 0, 0), 0.034, 0.012, 0.005), 0.004)
helmet_fine = helmet.copy()
ridge = [HEAD + V((0, -0.150 * math.cos(a), 0.142 * math.sin(a))) for a in np.linspace(0.75, math.pi - 0.1, 24)]
for s in (-1, 1):
    helmet_fine.cut(rope([p + V((s * 0.020, 0, 0)) for p in ridge], 0.0016, 1), 0.004)
pieces += [Piece("Helmet", helmet, shell, 1500, "Cloth", fine=helmet_fine, bone="head", node="Head", grain=2, thin=True),
           Piece("Visor", visor, glass, 300, "Cloth", bone="head", node="Head", thin=True)]
neck = Clay(b(-0.09, -0.08, 1.40), b(0.09, 0.10, 1.56), 0.0022)
neck.add(limb(b(0, 0.014, 1.43), 0.063, b(0, 0.004, 1.53), 0.061))
pieces.append(Piece("Neck", neck, teal, 200, "Cloth", only=["chest", "neck", "head"], node="Head"))

# --------------------------------------------------------------------- arms

arm = arm_clay(0.0010)
glove, glove_parts = glove_pieces(arm, 1500)
sleeve, sleeve_parts = sleeve_pieces(arm, 1100, end=0.475)
arm_parts = skin_piece(arm, "Skin", 2600, under=[(glove, 0.004), (sleeve, 0.004)]) + glove_parts + sleeve_parts
for part in arm_parts:
    part.node = "Arms"
    part.place(ARM)
paired += arm_parts
pieces += paired + [p.mirrored(p.name + "Left") for p in paired]

# -------------------------------------------------------------------- bones

ELBOW, WRIST = on_arm(LENGTH - 0.26, 0, 0.010), on_arm(LENGTH)
bones = {
    "root": Bone((0, 0, 0), (0, 0, 0.1), carries=False),
    "hips": Bone(b(0, 0.0, 0.93), b(0, 0.0, 1.04), "root", 0.17, (0, -1, 0)),
    "spine": Bone(b(0, 0.0, 1.04), b(0, 0.0, 1.20), "hips", 0.15, (0, -1, 0), soft=0.07),
    "chest": Bone(b(0, 0.0, 1.20), b(0, 0.014, 1.46), "spine", 0.17, (0, -1, 0), soft=0.07),
    "neck": Bone(b(0, 0.014, 1.46), b(0, 0.0, 1.535), "chest", 0.06, (0, -1, 0)),
    "head": Bone(b(0, 0.0, 1.535), b(0, 0.0, 1.80), "neck", 0.12, (0, -1, 0)),
    "clavicle.R": Bone(b(-0.035, 0.012, 1.40), SHOULDER, "chest", 0.075, soft=0.05),
    "upperarm.R": Bone(SHOULDER, ELBOW, "clavicle.R", 0.07, (0, -1, 0), soft=0.05),
    "forearm.R": Bone(ELBOW, WRIST, "upperarm.R", 0.055, (0, -1, 0), soft=0.045),
    "thigh.R": Bone(HIP, KNEE, "hips", 0.10, (0, -1, 0), soft=0.07),
    "shin.R": Bone(KNEE, ANKLE, "thigh.R", 0.08, (0, -1, 0), soft=0.05),
    "foot.R": Bone(ANKLE, b(FX - 0.003, -0.105, 0.030), "shin.R", 0.07, soft=0.04),
    "toe.R": Bone(b(FX - 0.003, -0.105, 0.030), b(FX - 0.006, -0.200, 0.030), "foot.R", 0.06, soft=0.025),
}
for name, bone in hand_bones(".R", "forearm.R").items():
    bones[name] = Bone(ARM @ bone.head, ARM @ bone.tail, bone.parent, bone.radius, ARM.to_3x3() @ bone.up, bone.soft)
mirror_bones(bones)

# --------------------------------------------------------------- animations
# The camera hangs at a fixed height, so every pose starts at the neck: it stays below the eyes, and the hips give way.

NECK_BELOW_EYES = 0.19
EYES, CROUCHED_EYES = 1.65, 1.0
SIDES = {".R": -1, ".L": 1}


def torso(pose, eyes=EYES, lean=0.0, twist=0.0, sway=0.0, yaw=0.0, back=BACK + 0.065, breath=0.0):
    """lean: degrees the back leans ahead. yaw: how far the hips turn away from where he looks. twist: shoulders against hips."""
    pose.turn("hips", x=lean * 0.5, y=sway, z=yaw - twist)
    pose.turn("spine", x=lean * 0.3 + breath * 0.6, y=-sway * 0.7, z=-yaw * 0.5 + twist)
    pose.turn("chest", x=lean * 0.2 - breath, y=-sway * 0.5, z=-yaw * 0.5 + twist)
    neck = pose.world("neck").translation
    pose.move("hips", 0, back - neck.y, eyes - NECK_BELOW_EYES - neck.z)
    pose.aim("neck", x=lean * 0.35)
    pose.aim("head")


def leg(pose, side, ankle, pitch=0.0, yaw=0.0, toe=0.0, out=0.12):
    """pitch: degrees the toes point down. toe: degrees the front of the foot stays behind, bent up."""
    way = math.radians(yaw)
    pole = V((SIDES[side] * out * math.cos(way) + math.sin(way), -math.cos(way) + SIDES[side] * out * math.sin(way), 0.05))
    pose.reach("thigh" + side, "shin" + side, ankle, pole)
    pose.aim("foot" + side, x=pitch, z=yaw)
    pose.turn("toe" + side, x=-toe)


def arms(pose, side, swing=0.0, elbow=20.0, close=0.35, out=0.0):
    """swing: degrees the upper arm goes ahead."""
    way = -SIDES[side]
    pose.turn("clavicle" + side, y=way * -3)
    pose.turn("upperarm" + side, x=-swing, y=way * -(28 - out))
    pose.bend("forearm" + side, elbow)
    curl(pose, side, close, spread=0.2, lead=0.1)


ANKLES = {side: V((s * -ANKLE.x, ANKLE.y, ANKLE.z)) for side, s in SIDES.items()}


def stride(pose, t, metres, ahead=(0, -1), stance=0.17, lift=0.16, eyes=EYES, lean=6.0, yaw=0.0, kick=34.0, bounce=0.014, elbow=75.0,
           swing=30.0, close=0.6, centre=0.0, wide=1.0, overshoot=0.16):
    """One second is one whole cycle of two steps, which carries him metres ahead.
    While a foot is down it stays where it is on the ground, so it moves back under him at his own speed."""
    way = V((*ahead, 0)).normalized()
    path = metres * stance
    torso(pose, eyes + bounce * wave(t, 0.5, 0.60), lean, 7 * wave(t, 1, 0.20) * (0.3 if yaw else 1), 2.0 * wave(t, 1, 0.05), yaw)
    for side, late in ((".R", 0.0), (".L", 0.5)):
        p = (t + late) % 1.0
        if p < stance:
            u = p / stance
            along_way, height = path * (0.5 - u), 0.0
            pitch = -10 * (1 - ease(u, 0, 0.35)) + kick * 0.9 * ease(u, 0.55, 1.0)
        else:
            u = (p - stance) / (1 - stance)
            along_way = -math.cos(math.pi * u) * path / 2 - overshoot * path * math.sin(math.tau * u)
            height = lift * math.sin(math.pi * u ** 0.75) ** 1.3
            pitch = kick * (0.9 + 0.5 * math.sin(math.pi * min(u * 2.2, 1))) * (1 - ease(u, 0.15, 0.75)) - 10 * ease(u, 0.6, 1.0)
        foot = ANKLES[side].copy()
        foot.x *= wide
        foot += way * along_way + V((0, centre, height))
        heel = max(pitch, 0.0)                                          # the heel lifts while the ball of the foot stays down
        foot.z += 0.13 * math.sin(math.radians(heel))
        foot.y -= 0.13 * (1 - math.cos(math.radians(heel)))
        if pitch < 0:
            foot.z += 0.075 * math.sin(math.radians(-pitch))
        leg(pose, side, foot, pitch, yaw, heel if p < stance else heel * max(0.0, 1 - u * 5))
        beat = wave(t + late, 1, 0.55)
        arms(pose, side, 4 + swing * beat, elbow + 12 * beat, close, 4)


def idle(pose, t):
    breath, sway = wave(t, 4), wave(t, 4, 0.2)
    torso(pose, EYES + 0.002 * breath, 1, 0, 0.6 * sway, breath=1.2 * breath)
    for side, s in SIDES.items():
        leg(pose, side, ANKLES[side] + V((s * 0.018, -0.03 if side == ".L" else 0.03, 0)), yaw=s * 9)
        arms(pose, side, 3 + 1.5 * breath, 22 + 2 * breath, 0.32 + 0.02 * breath, 2)


def crouch(pose, t):
    breath = wave(t, 4)
    torso(pose, CROUCHED_EYES + 0.002 * breath, 34, breath=1.2 * breath)
    leg(pose, ".L", ANKLES[".L"] + V((0.03, -0.10, 0)), yaw=8, out=0.25)
    leg(pose, ".R", ANKLES[".R"] + V((-0.02, 0.20, 0.085)), pitch=40, toe=40, yaw=-6, out=0.25)
    for side in SIDES:
        arms(pose, side, 38 + 1.5 * breath, 62, 0.25, 6)


def sneak(ahead, yaw=0.0):
    return lambda pose, t: stride(pose, t, 2.2, ahead, 0.30, 0.09, CROUCHED_EYES, 34, yaw, 30, 0.008, 62, 9, 0.3, 0.05, 1.15, 0.05)


def air(pose, t):
    sway = wave(t, 1.2)
    torso(pose, EYES, 8, 3 * sway)
    leg(pose, ".L", b(0.115, -0.20, 0.36) + V((0, 0.02 * sway, 0.01 * sway)), pitch=18, out=0.2)
    leg(pose, ".R", b(-0.115, 0.24, 0.27) - V((0, 0.02 * sway, 0.01 * sway)), pitch=48, out=0.2)
    for side in SIDES:
        arms(pose, side, 14 + 4 * sway * SIDES[side], 48, 0.2, 34)


def slide(pose, t):
    """Down on one folded leg, the other one stretched ahead."""
    shake = wave(t, 0.5)
    torso(pose, CROUCHED_EYES + 0.004 * shake, -20, -8)
    leg(pose, ".R", b(-0.10, -0.86, 0.12) + V((0, 0, 0.006 * shake)), pitch=-38, out=0.1)
    leg(pose, ".L", b(0.20, -0.08, 0.13), pitch=55, toe=30, yaw=10, out=1.1)
    arms(pose, ".R", 40, 50, 0.3, 14)
    arms(pose, ".L", -18, 30, 0.2, 40)


def march(metres, ahead=(0, -1), yaw=0.0, **more):
    return lambda pose, t: stride(pose, t, metres, ahead, yaw=yaw, **more)


clips = {"idle": Clip(4, idle), "walk": Clip(1, march(4.2)), "walk_back": Clip(1, march(4.2, (0, 1), lean=-1, stance=0.15, lift=0.12, kick=20)),
         "walk_left": Clip(1, march(4.2, (1, 0), 38, stance=0.13, lift=0.12, lean=3, kick=22, swing=16)),
         "walk_right": Clip(1, march(4.2, (-1, 0), -38, stance=0.13, lift=0.12, lean=3, kick=22, swing=16)),
         "sprint": Clip(1, march(5.5, stance=0.155, lift=0.30, lean=15, kick=46, bounce=0.020, elbow=92, swing=46, close=0.8, centre=0.05, overshoot=0.22)),
         "crouch": Clip(4, crouch), "crouch_walk": Clip(1, sneak((0, -1))), "crouch_back": Clip(1, sneak((0, 1))),
         "crouch_left": Clip(1, sneak((1, 0), 30)), "crouch_right": Clip(1, sneak((-1, 0), -30)),
         "air": Clip(1.2, air), "slide": Clip(0.5, slide)}

middle = b(0, 0, 0.92)
views = [((0, -1, 0.02), middle, 2.0), ((1, 0, 0.02), middle, 2.0), ((-0.5, 1, 0.2), middle, 2.0),
         ((0.5, -1, 0.25), b(0, 0, 1.18), 0.80), ((-0.8, -1, 0.35), b(-0.05, -0.03, 0.30), 0.85), ((0.35, -1, 0.1), HEAD, 0.5)]
side_on, three = ((1, -0.05, 0.03), b(0, 0, 0.9), 2.1), ((0.7, -1, 0.15), b(0, 0, 0.9), 2.1)
pose_views = [("idle", 0.0, three), ("walk", 0.08, side_on), ("walk", 0.35, side_on), ("sprint", 0.02, side_on), ("sprint", 0.30, side_on),
              ("walk_left", 0.05, three), ("crouch", 0.0, side_on), ("crouch_walk", 0.2, side_on), ("slide", 0.0, side_on),
              ("air", 0.0, three), ("walk_back", 0.05, side_on), ("crouch_right", 0.2, three)]
finish_character("player_body", pieces, bones, clips, 2048, reach=0.006, max_tris=60000, shade=0.07, views=views, pose_views=pose_views)
