"""Slab, bouncer, the widest man in the Crack. Everything he ever lifted went into one shoulder: a hump with an arm like a wrecking ball, and next to it
a head that was left over, hanging low. The other arm has withered. Seen from the side he is as thick as a door, like everybody there."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
import slats
from slats import *

kit.reset()

# ------------------------------------------------------------------- colours

wool = fabric("Vest", "#cbc4a2", light="#ebe5cc", dark="#6f6644", accent="#927a38", rough=0.85, dab=22, weave=900, amount=0.55, contrast=1.3,
              thread="#5c6f9a")
tweed = fabric("Cap", "#7b4a3b", light="#ad775a", dark="#351c1c", rough=0.95, dab=40, weave=1100, contrast=1.7, thread="#d0a566")
cloth = fabric("Trousers", "#3f3b4b", light="#6f6a80", dark="#1b1825", rough=0.88, dab=24, weave=900, contrast=1.5, thread="#8f879f")
leather = fabric("Belt", "#6b3f26", light="#a9713f", dark="#2a150d", rough=0.55, dab=30, weave=0, wear=0.9, contrast=1.5)
brass = fabric("Brass", "#c59238", light="#f8dd98", dark="#5a3d18", rough=0.3, dab=50, weave=0, wear=1.0, metal=0.9, relief=0.0004)
gold = fabric("Gold", "#e0a52e", light="#ffe79a", dark="#8a5a14", rough=0.18, dab=60, weave=0, wear=0.8, metal=0.9, relief=0.0002)
shine = fabric("Shoes", "#25222b", light="#5a5568", dark="#0f0d13", rough=0.22, dab=24, weave=0, wear=0.6, contrast=1.4)
strip = fabric("Plaster", "#e5ab82", light="#f8d3ae", dark="#a56c4b", rough=0.7, dab=40, weave=0, contrast=1.0, thread="#b9785a")
bristle = fabric("Brow", "#2b2440", light="#55497a", dark="#120e1e", rough=0.8, dab=60, weave=0, contrast=1.6)
ivory = flesh("Tusks", "#dcc787", light="#f8efc8", dark="#7d5c26", flush="#8a4a3a", rough=0.20, dab=60, pores=0.0001)
guts = flesh("Guts", "#c9604f", light="#ffc98a", dark="#571a3c", flush="#8c2a6a", rough=0.10, dab=50, contrast=1.5, pores=0.0)
melt_ = sculpt._melt

# -------------------------------------------------------------- his own body

OUTLINE = [(-0.17, 1.235), (-0.265, 1.222), (-0.322, 1.188), (-0.338, 1.155), (-0.316, 1.138), (-0.385, 1.130), (-0.424, 1.100), (-0.398, 1.066),
           (-0.462, 1.058), (-0.496, 1.008),
           (-0.455, 0.966), (-0.385, 0.964), (-0.368, 0.950), (-0.435, 0.925), (-0.485, 0.885), (-0.500, 0.825), (-0.462, 0.768), (-0.418, 0.742),
           (-0.470, 0.765), (-0.555, 0.735),
           (-0.600, 0.655), (-0.565, 0.545), (-0.460, 0.435), (-0.340, 0.330), (-0.235, 0.240), (-0.160, 0.185), (0.0, 0.17), (0.16, 0.18),
           (0.24, 0.235), (0.35, 0.325),
           (0.49, 0.45), (0.62, 0.61), (0.72, 0.79), (0.745, 0.98), (0.70, 1.15), (0.60, 1.28), (0.46, 1.35), (0.31, 1.345), (0.19, 1.285),
           (0.095, 1.225), (0.03, 1.205), (-0.06, 1.232)]
BROW = [(-0.322, 1.112, 0.016), (-0.262, 1.146, 0.023), (-0.185, 1.180, 0.027), (-0.105, 1.176, 0.022), (-0.055, 1.146, 0.014)]
STRAP = [(0.235, 0.905), (0.300, 1.04), (0.326, 1.18), (0.318, 1.31)], [(0.392, 1.27), (0.398, 1.16), (0.382, 1.03), (0.425, 0.905), (0.53, 0.825),
                                                                        (0.64, 0.785)]
RIBS = [[(0.165 + 0.012 * k, 1.235 - 0.078 * k), (0.27, 1.285 - 0.078 * k), (0.41, 1.275 - 0.076 * k), (0.54, 1.215 - 0.070 * k)] for k in range(4)]
STRAY = (0.215, 0.610), 0.041                                                     # the eye that is not where it should be
VEINS = [[(0.30, 1.30), (0.345, 1.22), (0.325, 1.14), (0.375, 1.06)], [(0.345, 1.22), (0.43, 1.19), (0.49, 1.21), (0.56, 1.17)],
         [(0.43, 1.19), (0.46, 1.12), (0.53, 1.08)],
         [(0.14, 1.24), (0.155, 1.14), (0.135, 1.04), (0.165, 0.95)], [(0.155, 1.14), (0.20, 1.09)],
         [(-0.35, 0.48), (-0.30, 0.42), (-0.315, 0.36), (-0.26, 0.31)],
         [(0.42, 0.47), (0.36, 0.41), (0.31, 0.40), (0.27, 0.34)], [(-0.05, 1.10), (-0.02, 1.03), (-0.045, 0.97), (0.0, 0.93)],
         [(-0.02, 1.03), (0.03, 1.00)]]
GUT = [(-0.285, 0.425), (-0.265, 0.385), (-0.235, 0.372), (-0.218, 0.410), (-0.205, 0.450), (-0.178, 0.456), (-0.160, 0.410), (-0.150, 0.358),
       (-0.120, 0.340), (-0.097, 0.375), (-0.090, 0.430),
       (-0.064, 0.462), (-0.034, 0.438), (-0.030, 0.385), (-0.010, 0.345), (0.022, 0.345), (0.040, 0.390), (0.046, 0.435), (0.074, 0.458),
       (0.101, 0.430), (0.104, 0.380), (0.130, 0.345),
       (0.160, 0.362), (0.170, 0.410), (0.194, 0.448), (0.226, 0.430), (0.233, 0.390)]
# His back is the blind side of a flatfish: white, and one looks into him. A crooked spine, ribs, and up in the head a brain like a walnut.
SPINE = [(0.070, 1.170), (0.125, 1.080), (0.168, 0.975), (0.150, 0.865), (0.085, 0.760), (0.032, 0.650), (0.048, 0.540), (0.018, 0.440),
         (-0.024, 0.335)]
BACK_RIBS = [[(x, z), (x + 0.10, z + 0.052), (x + 0.24, z + 0.062), (x + 0.36, z + 0.014), (x + 0.44, z - 0.064 - 0.02 * n)]
             for n, (x, z) in enumerate(((0.105, 1.115), (0.140, 1.040), (0.166, 0.962), (0.158, 0.885)))]
BACK_RIBS += [[(0.020, 0.450), (-0.11, 0.474), (-0.25, 0.462), (-0.37, 0.425)], [(0.004, 0.395), (-0.10, 0.414), (-0.20, 0.400), (-0.27, 0.368)],
              [(0.020, 0.450), (0.13, 0.482), (0.27, 0.462), (0.36, 0.430)], [(0.004, 0.395), (0.09, 0.418), (0.145, 0.414)],
              [(0.180, 0.400), (0.25, 0.385), (0.30, 0.352)]]
BRAIN = (-0.105, 1.088)


def behind(clay, who, line, steps=4):
    """Lays a line of (x, z) onto the back."""
    out = []
    for p in curve([q[:2] for q in line], steps):
        m = float(who.middle(p[0], p[1]))
        out.append(np.array(skin_point([clay], (float(p[0]), m, float(p[1])), (float(p[0]), m + 1, float(p[1])), 0, 0.3)))
    return out


def links(line, gap):
    """Places along a line, always as far from each other, and which way it runs there."""
    line = curve(line, 12)
    done = np.concatenate(((0,), np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))))
    at_ = lambda s: np.array([np.interp(s, done, line[:, k]) for k in (0, 1)])
    return [(at_(s), (at_(s + 0.01) - at_(s - 0.01)) / 0.02) for s in np.arange(0.012, done[-1] - 0.01, gap)]


def carve(clay, who):
    """What the shared body does not have: the belly, a brow like a beam, a nose that was broken twice, folds between head and hump,
    flesh that wells out of the vest, and on the back all his bones."""
    y = lambda x, z: float(who.surface(x, z))
    on = lambda line, lift=0.0: [(p[0], y(p[0], p[1]) - lift, *p[1:]) for p in line]
    clay.add(ball((0.0, y(0, 0.38) + 0.022, 0.390), (0.30, 0.060, 0.088)), 0.04)
    clay.add(ball((0.46, y(0.46, 1.10) + 0.020, 1.10), (0.27, 0.070, 0.24), (0, 20, 0)), 0.05)                      # the hump
    laid = lambda line, radius: rope([(*p, radius) for p in who._lay(clay, line)], 0, 1)
    for line in RIBS:
        clay.add(laid(line, 0.0125), 0.018)
    clay.add(laid(GUT, 0.0130), 0.018)
    for line, off in zip(STRAP, (-0.026, 0.028)):
        clay.add(laid([(x + off, z) for x, z in line], 0.019), 0.030)
    for k in range(3):                                                             # neck: one roll after the other
        line = [(0.070 + 0.050 * k, 1.200 + 0.018 * k), (0.095 + 0.052 * k, 1.09), (0.080 + 0.050 * k, 0.97), (0.030 + 0.048 * k, 0.86 - 0.02 * k)]
        clay.add(laid([(x + 0.024, z) for x, z in line], 0.019), 0.020)
        clay.cut(laid(line, 0.0080), 0.020)
    clay.add(rope(on(BROW, 0.018), 0, 5), 0.022)
    clay.add(ball((-0.440, y(-0.44, 1.006) + 0.002, 1.004), (0.036, 0.022, 0.030)), 0.014)
    clay.cut(ball((-0.462, y(-0.46, 1.00) - 0.004, 0.992), (0.019, 0.030, 0.011), (0, 20, 0)), 0.008)
    clay.add(ball((-0.390, y(-0.38, 1.11) + 0.006, 1.108), (0.034, 0.026, 0.024)), 0.018)
    clay.carve([who._lay(clay, line) for line in ([(-0.415, 1.074), (-0.375, 1.066), (-0.335, 1.074)],
                                                  [(-0.15, 0.322), (-0.02, 0.312), (0.14, 0.325)])], 0.0040, 0.016)
    for line in VEINS:
        clay.add(laid(line, 0.0062), 0.016)
    (x, z), r = STRAY
    c = (x, y(x, z) + 0.012, z)
    clay.add(ball((x, c[1] + 0.004, z), (r * 1.42, r * 1.0, r * 1.32)), 0.03)
    clay.cut(ball(c, r * 1.02), 0.004)
    clay.add(rope([(x, y + 0.012, z, 0.030) for x, y, z in behind(clay, who, [(-0.33, 0.895), (-0.20, 0.885), (-0.09, 0.855), (0.03, 0.835)])], 0, 1),
             0.030)  # a cheek
    for line in BACK_RIBS:
        clay.add(rope([(*p, 0.0118) for p in behind(clay, who, line)], 0, 1), 0.012)
    who.vertebrae = []
    for n, (q, way) in enumerate(links(SPINE, 0.047)):
        x, y, z = behind(clay, who, [q, q], 1)[0]
        wide, tip = 0.027 + 0.005 * math.sin(n * 2.1), (0.007 * math.sin(n * 1.7), 0.014 + 0.005 * math.sin(n * 2.7))
        clay.add(limb((x - way[1] * -wide, y, z + way[0] * -wide), 0.0095, (x - way[1] * wide, y, z + way[0] * wide), 0.0095), 0.008)
        clay.add(ball((x, y + 0.002, z), (0.0185, 0.0190, 0.0175)), 0.008)
        clay.add(limb((x, y + 0.008, z), 0.0095, (x + tip[0], y + 0.010 + tip[1], z - 0.014), 0.0055), 0.006)
        who.vertebrae.append((x, y, z))
    bx, bz = BRAIN
    by = behind(clay, who, [BRAIN, BRAIN], 1)[0][1]
    for s in (-1, 1):
        clay.add(ball((bx + s * 0.021, by + 0.002, bz + s * 0.004), (0.024, 0.016, 0.034), (0, 8 * s, 0)), 0.004)
    lumps = scatter(clay, 34, 21, lambda p: (p[:, 1] < who.middle(p[:, 0], p[:, 2])) * np.maximum(smoothstep(0.12, 0.26, p[:, 0]) * smoothstep(0.95,
            1.05, p[:, 2]), smoothstep(0.50, 0.46, p[:, 2]) * 0.5), 0.045)
    who.lumps = lumps
    clay.warts(lumps, (0.005, 0.015), 22, 0.7)


def fin(angle):
    """Along his sides and the crest of the hump. Under arm, strap and trousers only as much as holds it together, none at cap and face."""
    a = (angle + 90) % 360 - 90
    bits = (0.006 * (smoothstep(84, 81, a) if a < 130 else smoothstep(179, 183, a)), 0.055 * smoothstep(-64, -50, a) * smoothstep(2, -10, a),
            0.058 * smoothstep(182, 192, a) * smoothstep(244, 230, a),
            0.085 * smoothstep(24, 34, a) * smoothstep(57, 53, a), 0.055 * smoothstep(62, 66, a) * smoothstep(82, 76, a))
    return float(max(bits))


class Bouncer(Slat):
    """Somebody whose head hangs low in front of the hump, and who has a few joints more: to breathe with, and for the belly."""

    def _bones(self):
        c, r = self.eyes[".L"]
        self.eyes[".L"] = c + V((0, -0.34 * r, 0)), r                              # the small one bulges
        super()._bones()

    def _eye(self, side, c, r, iris, look, pupil_size):
        """The large one has not slept since the Crack opened. In the small one nobody is at home."""
        (ball,), bones = super()._eye(side, c, r, iris, look, pupil_size)
        ball.high.data.materials[0] = eyeball("EyeMat" + side, *(("#edcfa4", iris, "#a5121c") if side == ".R" else ("#d8c65e", "#a9a98a", "#7c5a1e")))
        return [ball], bones

    def hold(self, p):
        """His lip is as thick as an arm. All of it goes with the jaw, and only the throat below gives way."""
        x = p[:, 0]
        below = np.interp(x, self.gap[:, 0], self.gap[:, 1]) - p[:, 2]
        jaw = smoothstep(-0.003, 0.003, below) * (1 - smoothstep(0.105, 0.250, below)) * self.hinge(x)
        return {**{name: w * (1 - jaw) for name, w in self.drape(p).items()}, "jaw": jaw}

    def hinge(self, x):
        """Less and less of the jaw near the corner of the mouth."""
        return 1 - smoothstep(-0.076, 0.020, x - self.corner[0])

    def drape(self, p):
        x, z = p[:, 0], p[:, 2]
        u, v = self.share(x, z)
        head = smoothstep(-0.05, 0.05, melt_(z - 0.772, 0.105 - x, 0.07))          # above the chin, and left of the hump
        chest, spine = smoothstep(0.27, 0.44, v), smoothstep(0.09, 0.26, v)
        side = smoothstep(0.13, 0.33, np.abs(u)) * smoothstep(0.02, 0.16, v) * (1 - head)
        belly = 0.85 * np.exp(-(x / 0.30) ** 2 - ((z - 0.395) / 0.105) ** 2) * (1 - head)
        hump = 0.80 * np.exp(-((x - 0.40) / 0.24) ** 2 - ((z - 1.14) / 0.20) ** 2) * (1 - head)
        rest = (1 - side) * (1 - belly - hump)
        side = side * (1 - belly - hump)
        return {"hips": (1 - spine) * (1 - head) * rest, "spine": spine * (1 - chest) * (1 - head) * rest, "chest": spine * chest * (1 - head) * rest,
                "head": head * rest,
                "flap.R": side * (u < 0), "flap.L": side * (u >= 0), "belly": belly, "hump": hump}


who = Bouncer(width=1.35, height=1.18, thick=0.085, outline=OUTLINE, legs=0.17, seed=4, eyes=(0.083, 0.055), lids=(0.22, 0.50),
              eye_at=((-0.130, 0.783), (-0.236, 0.714)),
           look=((0.02, -1, -0.04), (-0.50, -1, 0.30)), nose=0, mouth=0.56, smile=-0.75, mouth_long=0.325, mouth_up=0.622, lips=(0.019, 0.060),
           teeth=0, fin=fin, arms=False, pupil_size=(6.5, 10.0),
           tongue=True, shape=carve)
who.swap("Leg.R").swap("Leg.L")
who.face = ((-0.16, 0, 0.98), 0.78)
skin, body = who.skin, who.clays["body"]
level = lambda x, z: float(who.middle(np.float32(x), np.float32(z)))
who.bones["head"] = Bone((-0.08, level(-0.08, 0.80), 0.80), (-0.16, level(-0.16, 1.2), 1.20), "chest", 0.22, (0, -1, 0))
who.bones.update(belly=Bone((0.0, level(0, 0.395), 0.395), (0.0, level(0, 0.395) - 0.1, 0.395), "spine"),
                 hump=Bone((0.40, level(0.4, 1.1), 1.10), (0.40, level(0.4, 1.1) - 0.1, 1.10), "chest"),
                 belt=Bone((0, level(0, 0.25), 0.250), (0, level(0, 0.25), 0.320), "hips", up=(0, -1, 0)))


def piece(name):
    return next(p for p in who.pieces if p.name == name)


def read(one, key):
    """What a mask has on it so far."""
    out = np.zeros(len(one._points), "f4")
    if key in one.high.data.attributes:
        one.high.data.attributes[key].data.foreach_get("value", out)
    return out


def paint(one, **masks):
    """More of a mask on something that is there already."""
    for key, fn in masks.items():
        one._write(key, np.clip(np.maximum(read(one, key), fn(one._points)), 0, 1))

# ------------------------------------------------------------- flat things


class Flat(Clay):
    """Clay for somebody without depth: lay() joins shapes as seen from the front, rise() then makes them as thick as they get."""

    def __init__(self, low, high, voxel):
        super().__init__(low, high, voxel)
        self.f = np.full((self.count[0], 1, self.count[2]), 1.0, "f4")

    def lay(self, shape, melt=0.0):
        x, _, z = self.grid()
        self.f = melt_(self.f, shape[2](x, np.zeros_like(x), z), melt)
        return self

    def rise(self, middle, thick, cushion=0.02, rounding=0.025, wide=0.10):
        _, y, _ = self.grid()
        out, deep = self.f + rounding, np.abs(y - middle) - thick / 2 - cushion * smoothstep(0, wide, -self.f) + rounding
        self.d = np.sqrt(np.maximum(out, 0) ** 2 + np.maximum(deep, 0) ** 2) + np.minimum(np.maximum(out, deep), 0) - rounding
        return self

    def seen(self, p):
        """How far points are inside the outline."""
        i = np.clip(((p[:, 0] - self.low[0]) / self.voxel).round().astype(int), 0, self.f.shape[0] - 1)
        k = np.clip(((p[:, 2] - self.low[2]) / self.voxel).round().astype(int), 0, self.f.shape[2] - 1)
        return -self.f[i, 0, k]


def at(x, z):
    return (x, 0.0, z)


def between(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def smooth(outline, steps=5):
    return [tuple(float(v) for v in p[:2]) for p in curve([(x, z, 0) for x, z in outline], steps, True)]


def part_of(clay, low, high, voxel=None):
    """The same shape in a block of its own: cut out as it is, or with finer cubes."""
    if voxel:
        new = Clay(low, high, voxel)
        new.d = clay.distance(np.stack(np.broadcast_arrays(*new.grid()), -1).reshape(-1, 3)).reshape(new.count).astype("f4")
        return new
    window = clay._window(np.array(low, "f4"), np.array(high, "f4"), 0.0)
    new = clay.copy()
    new.d = clay.d[window].copy()
    new.low, new.count = (clay.low + np.array([w.start for w in window]) * clay.voxel).astype("f4"), np.array(new.d.shape)
    return new


def garment(outline, lift=0.009, rim=0.008, soft=0.006, voxel=None):
    """Cloth on the body inside an outline (x, z), with a thick hem along its edge. Returns it, and how far each place is from the edge."""
    points = np.array(smooth(outline))
    low, high = points.min(0) - 0.03, points.max(0) + 0.03
    clay = part_of(body, (max(low[0], body.low[0]), body.low[1], max(low[1], body.low[2])),
                   tuple(np.minimum((high[0], 9, high[1]), body.low + body.voxel * (body.count - 1))), voxel)
    x, _, z = clay.grid()
    edge = plate(points, 0, 9.0, 0.0)[2](x, np.zeros_like(x), z)
    out = clay.d - lift
    clay.d = -melt_(-out, -np.broadcast_to(edge, out.shape), soft)
    if rim:
        clay.d = melt_(clay.d, np.sqrt((edge + rim * 0.5) ** 2 + (out + rim * 0.1) ** 2) - rim, rim * 0.6)
    return clay, edge


def drawn(lines, width, middle):
    """Mask of lines (x, z) on the front."""
    one = along([[(x, 0, z) for x, z in line] for line in lines], width)
    return lambda p: one(p * np.array((1, 0, 1), "f4")) * (p[:, 1] < middle)


def filled(outline, middle):
    shape = plate(outline, 0, 9.0, 0.0)[2]
    return lambda p: (1 - smoothstep(-0.002, 0.002, shape(p[:, 0], np.zeros(len(p), "f4"), p[:, 2]))) * (p[:, 1] < middle)


# ---------------------------------------------------------------- the face

y_at = lambda x, z: float(who.surface(x, z))
ahead = lambda p: p[:, 1] < who.middle(p[:, 0], p[:, 2])
gap = lambda i: tuple(float(np.interp(i, range(len(who.gap)), who.gap[:, j])) for j in range(3))
rng = np.random.default_rng(5)


def gum(i, up):
    """A place for a tooth: on the lower lip, or under the upper one."""
    x, z, w = gap(i)
    return x, y_at(max(x, who.mouth_edge[0] + 0.012), z) - (0.012 if up else 0.022), z + (w + 0.006 if up else -w - 0.014)


def teeth(name, places, up, tall, wide, seed, bone, faces):
    spots = [gum(i + rng.uniform(-0.3, 0.3), up) for i in places]
    clay = teeth_row(spots, tall, wide, seed, 0.75, down=up, pointed=0.28)
    clay.add(rope(spots, 0.0065, 3), 0.004)                                        # a gum, or only the biggest tooth would stay
    root = lambda p: smoothstep(0.016, 0.0, np.abs(p[:, 2] - np.interp(p[:, 0], [q[0] for q in spots], [q[2] for q in spots])))
    who.add(Piece(name, clay, ivory, faces, "Skin", {"flush": root, "line": lambda p: root(p) * 0.4}, bone=bone))


who.bones["tongue"] = Bone((gap(12)[0], y_at(*gap(12)[:2]) + 0.03, gap(12)[1]), (gap(3.6)[0],
                                                                                 y_at(max(gap(3.6)[0], who.mouth_edge[0] + 0.02), gap(3.6)[1]) + 0.03,
                                                                                 gap(3.6)[1]), "jaw", up=(0, -1, 0))
piece("Tongue").bone = "tongue"
teeth("Needles", (1.3, 2.1, 2.9, 3.6, 4.4, 5.3, 7.5, 8.3, 9.1, 10.0, 10.9), False, 0.056, 0.0100, 8, "jaw", 560)
teeth("UpperNeedles", (1.7, 2.6, 3.8, 4.9, 6.0, 7.1, 8.3, 9.5), True, 0.038, 0.0085, 9, "head", 400)
x, y, z = gum(6.4, False)
tooth = Clay((x - 0.04, y - 0.04, z - 0.03), (x + 0.04, y + 0.04, z + 0.08), 0.0014)
tooth.add(limb((x, y, z), 0.0150, (x - 0.006, y - 0.002, z + 0.046), 0.0120), 0).add(block((x - 0.004, y - 0.001, z + 0.030), (0.030, 0.022, 0.040),
                                                                                           0.008, (0, -8, 0)), 0.004)
who.add(Piece("GoldTooth", tooth, gold, 140, bone="jaw"))

maw = Clay((who.mouth_edge[0] - 0.04, y_at(-0.3, 0.9) - 0.04, 0.77), (0.03, y_at(-0.3, 0.9) + 0.15, 1.00), 0.0024)
for i in np.linspace(0.5, 13.4, 64):                                               # a curtain at the back of the mouth. It stretches when the jaw drops
    x, z, w = gap(i)
    y = y_at(max(x, who.mouth_edge[0] + 0.020), z) + 0.055 + 0.0035 * math.sin(i * 4.3) + 0.002 * math.sin(i * 9.1)
    maw.add(limb((x, y, z + w + 0.016), 0.0066, (x + 0.004 * math.sin(i * 2.3), y, z - w - 0.018), 0.0066), 0.003)
gullet = flesh("Maw", "#84263c", light="#c9506a", dark="#2c0a1e", flush="#e0566a", rough=0.14, dab=44, contrast=1.5, pores=0.0)


def stretches(p):
    """The upper edge hangs on the head, the lower one on the jaw."""
    x, wide = p[:, 0], np.interp(p[:, 0], who.gap[:, 0], who.gap[:, 2])
    lower = smoothstep(-0.9 * wide, 0.9 * wide, np.interp(x, who.gap[:, 0], who.gap[:, 1]) - p[:, 2]) * who.hinge(x)
    return {"head": 1 - lower, "jaw": lower}


far_in = lambda p: np.abs(p[:, 2] - np.interp(p[:, 0], who.gap[:, 0], who.gap[:, 1]))                # how far from the middle of the opening
who.add(Piece("Maw", maw, gullet, 260, "Skin", {"deep": lambda p: 0.55 * (1 - smoothstep(0.0, 0.05, far_in(p))), "wet": lambda p: np.ones(len(p))},
              weights=stretches, thin=True))
for which, side in (("LipLower", -1), ("LipUpper", 1)):
    rim_ = who.lip_lines["lower" if side < 0 else "upper"]
    cracks = []
    for i in rng.uniform(1.5, 11.5, 11 if side < 0 else 7):
        x, z, r = (float(np.interp(i, range(15), [q[j] for q in rim_])) for j in range(3))
        y, up = y_at(max(x, who.mouth_edge[0] + 0.012), z) - r * 0.95, rng.uniform(-0.3, 0.3)
        cracks.append([(x + 0.10 * r * math.sin(5 * a + i), y + 0.5 * r * (a + up) ** 2, z + (a + up) * r * 0.62) for a in (-0.8, -0.3, 0.2, 0.7)])
    x, z, r = rim_[9 if side < 0 else 3]
    blister = (x, y_at(max(x, who.mouth_edge[0] + 0.012), z) - r * 0.85, z + side * r * 0.35)
    paint(piece(which), line=along(cracks, 0.0042), deep=lambda p: along(cracks, 0.0030)(p) * 0.6,
          flush=lambda p: np.maximum(near((blister, 0.040))(p), along(cracks, 0.013)(p) * 0.7))

slime = flesh("Slime", "#c4d69c", light="#f6f8e2", dark="#8aa566", flush="#d8c27a", rough=0.05, dab=30, pores=0.0)
drool = Clay((who.mouth_edge[0] - 0.12, y_at(-0.3, 0.9) - 0.17, 0.45), (0.12, y_at(-0.3, 0.9) + 0.06, 0.98), 0.0021)
lip_ = [(x, y_at(max(x, who.mouth_edge[0] + 0.012), z), z, r) for x, z, r in who.lip_lines["lower"]]
drool.add(rope([(x, y - r * 0.25, z, 0.0055) for x, y, z, r in lip_[1:13]], 0, 2))
for i, long in ((1.2, 0.245), (1.9, 0.10), (2.8, 0.050), (5.3, 0.165), (6.1, 0.060), (9.6, 0.045), (11.2, 0.130)):
    x, y, z, r = (float(np.interp(i, range(15), [q[j] for q in lip_])) for j in range(4))
    y -= r * 0.80
    drool.add(rope([(x, y + r * 0.5, z, 0.008), (x, y - r * 0.18, z + r * 0.30, 0.016), (x, y - r * 0.22, z - r * 0.45, 0.0135),
                    (x + 0.004, y + 0.006, z - r * 1.1, 0.0080), (x + 0.007, y + 0.006, z - r - long * 0.45, 0.0052),
                    (x - 0.002, y + 0.006, z - r - long * 0.82, 0.0050), (x + 0.002, y + 0.005, z - r - long, 0.0125)], 0, 4), 0.004)
for i, lean in ((2.9, 0.014), (7.2, -0.016), (9.2, 0.006)):                         # strings in the mouth
    x, z, w = gap(i)
    y = y_at(max(x, who.mouth_edge[0] + 0.012), z)
    drool.add(rope([(x, y - 0.016, z + w + 0.010, 0.0060), (x + lean * 0.5, y - 0.022, z, 0.0030), (x + lean, y - 0.032, z - w - 0.010, 0.0060),
                    (x + lean, y - 0.014, z - w - 0.036, 0.0060)], 0, 4), 0.003)
spit = y_at(-0.28, 0.80) - 0.03
who.bones["drip"] = Bone((-0.28, spit, 0.800), (-0.28, spit, 0.640), "jaw", up=(0, -1, 0))      # moved to the side, it lets all strings swing
who.add(Piece("Drool", drool, slime, 540, "Skin", weights=lambda p: {"jaw": 1 - np.clip((0.815 - p[:, 2]) / 0.26, 0, 1),
                                                                     "drip": np.clip((0.815 - p[:, 2]) / 0.26, 0, 1)}, thin=True))

hair = Clay((-0.38, y_at(-0.2, 1.16) - 0.13, 1.06), (0.01, y_at(-0.2, 1.16) + 0.05, 1.26), 0.0022)
line = curve([(x, y_at(x, z) - 0.018 - r * 0.55, z + 0.004, r * 0.70) for x, z, r in BROW], 7)
hair.add(rope(line, 0, 1))
for x, y, z, r in line[1:-1]:
    for _ in range(2):
        hair.add(limb((x, y - r * 0.2, z + rng.uniform(-0.5, 0.5) * r), r * 0.5, (x + rng.uniform(0.005, 0.030), y - r * rng.uniform(0.2, 0.9),
                                                                                  z + r * rng.uniform(-1.2, 1.2)), 0.0022), 0.003)
who.bones["brow"] = Bone((-0.185, line[20][1], 1.172), (-0.300, line[20][1], 1.130), "head", up=(0, -1, 0))
who.add(Piece("Brow", hair, bristle, 480, bone="brow", thin=True))

(x, z), r = STRAY
c = V((x, y_at(x, z) + 0.012, z))
who.add(eye(".X", c, r, white="#f0e6c0", iris="#e9b02e", vein="#b8322f", look=(0.30, -1, -0.25), iris_size=19, pupil_size=7, parent="chest",
            faces=110),
        lid(".X", c, r, who.lid_skin, 0.30, (-0.25, -0.1), parent="chest", faces=110), lid(".X", c, r, who.lid_skin, -0.62, (0.1, -0.1), lower=True,
                                                                                           parent="chest", faces=90))
for side, least in ((".R", 0.20), (".L", 0.34), (".X", 0.34)):                     # nobody here sleeps enough
    (x, y, z), sore = piece("Eye" + side)._points.mean(0), 0.9 if side == ".L" else 0.6
    paint(piece("Eye" + side), back=lambda p: least + sore * smoothstep(0.25, 1.0, -(p[:, 0] - x + p[:, 2] - z) / r / (2 if side == ".R" else 1.3)))

mouth_far = lambda p: slats._stroke(who.gap, p[:, 0], p[:, 2])
jaw = lambda p: smoothstep(0.165, 0.10, mouth_far(p)) * smoothstep(0.945, 0.915, p[:, 2]) * ahead(p)
dots = np.array(scatter(body, 300, 12, jaw, 0.0105), "f4")
veins = along([who._lay(body, line) for line in VEINS], 0.0095)
coil = [who.front(*q, -0.013) for q in curve(GUT, 4)]
glow_near = along([coil], 0.050)


def beard(p):
    out = jaw(p) * 0.20
    close = np.argwhere(out > 0)[:, 0]
    for some in np.array_split(close, max(1, len(close) // 4000)):
        out[some] = np.maximum(out[some], 1.1 - 1.1 * smoothstep(0.0022, 0.0046, np.sqrt(((p[some][:, None] - dots[None]) ** 2).sum(2)).min(1)))
    return out


ribs = [who._lay(body, line) for line in RIBS]
chest_ = near((who.front(0.36, 1.13), 0.33))
organs = near((who.front(0.20, 0.395), 0.085), (who.front(-0.08, 0.40), 0.07), (who.front(-0.24, 0.40), 0.06))
pale = lambda p: smoothstep(0.52, 0.46, p[:, 2]) * smoothstep(0.02, 0.07, -who.rim(p[:, 0], p[:, 2])[0]) * ahead(p)


def xray(lines, white=0.0, soft=0.005):
    """How far each place is inside bones that shine through, and how far in the dark round them. lines of (x, z, half as thick)."""
    def fn(p):
        x, z = p[:, 0], p[:, 2]
        far = np.min([slats._stroke(curve(line, 4), x, z) for line in lines], 0)
        ragged = 0.022 * noise(x, z * 0, z, 9.0, 91) + 0.010 * noise(x, z * 0, z, 24.0, 92)
        return 1 - smoothstep(white - soft, white + soft, far), 1 - smoothstep(0.022, 0.062, far + ragged)
    return fn


skin_of = piece("Body")
points = skin_of._points
bones_ = along(ribs, 0.019)(points) * ahead(points)
sore = 1 - smoothstep(0.085, 0.120, np.hypot(points[:, 0] - STRAY[0][0], points[:, 2] - STRAY[0][1]) + 0.012 * noise(points[:, 0], points[:, 1] * 0,
        points[:, 2], 30.0, 8))
sore = sore * ahead(points)
paint(skin_of, line=lambda p: np.max([beard(p), veins(p) * 0.55, along([coil], 0.024)(p) * 0.55, sore * 0.42], 0),
      flush=lambda p: np.max([veins(p) * 0.75, near(*[(q, 0.022) for q in who.lumps])(p), organs(p) * 0.6 * ahead(p), sore], 0),
      belly=lambda p: np.maximum(pale(p), bones_), deep=lambda p: np.max([glow_near(p) * 0.5, organs(p) * 0.45, chest_(p) * 0.55 * (1 - bones_)],
                                                                         0) * ahead(p))
stripes = read(skin_of, "stripes") * (1 - np.maximum(pale(points),
                                                     smoothstep(0.1, 0.5,
                                                                chest_(points)) * ahead(points))) * (1 - sore)     # none where one looks into him

# the back: the colour creeps in from the rim, and in the middle one sees bones, a few organs and not much of a brain
blind = who._pale(points)
x, z = points[:, 0], points[:, 2]
from_rim = -who.rim(x, z)[0] + 0.050 * noise(x, z * 0, z, 6.5, 93) + 0.018 * noise(x, z * 0, z, 17.0, 94)
coloured = (1 - smoothstep(0.045, 0.072, from_rim)) * blind
as_front = points.copy()
as_front[:, 1] = who.middle(x, z) - 0.05
spine_ = near(*[(q, 0.034) for q in who.vertebrae])(points)
white, dark_ = xray([*[[(*q, 0.0125) for q in line] for line in BACK_RIBS], [(0.020, 0.905, 0.011), (0.000, 0.850, 0.014), (-0.075, 0.812, 0.017),
                                                                             (-0.200, 0.800, 0.014), (-0.330, 0.812, 0.018),
                     (-0.372, 0.835, 0.012)], *[[(a, 0.822, 0.0065), (a - 0.006, 0.846 + 0.006 * math.sin(a * 90), 0.0045)] for a in (-0.335, -0.298,
                             -0.262, -0.215, -0.180)]])(points)   # with the jaw
white = np.maximum(white, smoothstep(0.25, 0.55, spine_)) * blind
dark_ = np.maximum(dark_, xray([[(*q, 0.022) for q in SPINE]])(points)[1]) * blind
organs_ = [[(-0.135, 0.425, 0.030), (-0.165, 0.395, 0.036), (-0.140, 0.365, 0.026)], [(0.115, 0.440, 0.022), (0.150, 0.415, 0.032),
                                                                                      (0.130, 0.375, 0.024)],             # kidneys
           [(0.305, 0.990, 0.050), (0.335, 1.080, 0.064), (0.320, 1.165, 0.040)], [(0.490, 1.030, 0.036), (0.505, 1.110, 0.052),
                                                                                   (0.470, 1.175, 0.032)]]                # lungs
shade = xray(organs_, soft=0.022)(points)[0] * blind
thinks = blind * (1 - smoothstep(0.050, 0.085, np.hypot(x - BRAIN[0], z - BRAIN[1]) + 0.012 * noise(x, z * 0, z, 26.0, 95)))
squiggle = np.exp(-(np.sin((x - BRAIN[0]) * 210 + 2.4 * np.sin((z - BRAIN[1]) * 150)) / 0.42) ** 2) * (1 - smoothstep(0.030, 0.044,
        np.hypot((x - BRAIN[0]) * 0.86, z - BRAIN[1])))
skin_of._write("stripes", np.clip(np.maximum(stripes, who.stripes(as_front) * coloured * (1 - dark_)), 0, 1))
skin_of._write("belly", np.clip(read(skin_of, "belly") * (1 - sore) * (1 - coloured) * (1 - 0.9 * dark_ * blind) * (1 - 0.8 * thinks) + white, 0, 1))
skin_of._write("deep", np.clip(np.maximum(read(skin_of, "deep"), np.max([dark_ * 0.42, shade * 0.72, thinks * 0.25], 0) * (1 - white)), 0, 1))
skin_of._write("line", np.clip(np.maximum(read(skin_of, "line") * (1 - white), np.max([shade * 0.55 * (1 - white), squiggle * thinks * 0.8], 0)), 0,
                               1))
skin_of._write("flush", np.clip(np.maximum(read(skin_of, "flush") * (1 - 0.7 * white), thinks * 0.95), 0, 1))
gut = Clay(np.min(coil, 0) - 0.04, np.max(coil, 0) + 0.04, 0.0022)
gut.add(rope([(*q, 0.0180 + 0.0040 * math.sin(k * 1.1)) for k, q in enumerate(coil)], 0, 1))
for n, cx in ((1, -0.155), (2, 0.105)):
    who.bones[f"gut{n}"] = Bone((cx, level(cx, 0.4) - 0.02, 0.400), (cx, level(cx, 0.4) - 0.10, 0.400), "belly", 0.1, (0, 0, 1))


def turns(p):
    """The gut hangs on the belly, and each half of it does what it wants."""
    halves = [0.75 * np.exp(-((p[:, 0] - cx) / 0.105) ** 2) for cx in (-0.155, 0.105)]
    left = 1 - halves[0] - halves[1]
    return {**{name: w * left for name, w in who.drape(p).items()}, "gut1": halves[0], "gut2": halves[1]}


who.add(Piece("Gut", gut, guts, 520, "Skin", {"flush": lambda p: smoothstep(0.3, 1.0, np.sin(p[:, 0] * 130 + p[:, 2] * 90)) * 0.7}, weights=turns))
glow = Clay(np.min(coil, 0) - 0.04, np.max(coil, 0) + 0.04, 0.0022)
glow.add(rope(coil[9:97], 0.0045, 1))
for k, r in ((9, 0.023), (30, 0.020), (46, 0.025), (66, 0.021), (83, 0.024), (96, 0.020)):
    glow.add(ball(coil[k] + np.array((0, -0.001, 0)), (r, 0.0215, r * 0.9)), 0.004)
who.add(Piece("Supper", glow, kit.glow("Supper", "#e8742c", 0.7), 300, "Glow", weights=turns))          # it does not agree with him

ex, ez = 0.018, 1.060
ey = y_at(ex, ez) + 0.004
ear = Clay((ex - 0.14, ey - 0.09, ez - 0.14), (ex + 0.14, ey + 0.07, ez + 0.14), 0.0022)
ear.add(ball((ex, ey, ez), (0.056, 0.030, 0.070), (0, 12, 0)))
ear.add(rope([(ex - 0.022, ey - 0.012, ez + 0.055, 0.019), (ex + 0.026, ey - 0.016, ez + 0.062, 0.026), (ex + 0.060, ey - 0.014, ez + 0.012, 0.026),
              (ex + 0.040, ey - 0.014, ez - 0.044, 0.029),
               (ex - 0.012, ey - 0.012, ez - 0.066, 0.022)], 0, 5), 0.011)
LUMPS = (((ex + 0.002, ey - 0.030, ez + 0.018), 0.024), ((ex + 0.024, ey - 0.028, ez - 0.020), 0.020), ((ex - 0.018, ey - 0.028, ez - 0.026), 0.016),
         ((ex + 0.056, ey - 0.020, ez + 0.040), 0.021))
for q, r in LUMPS:
    ear.add(ball(q, r), 0.010)
ear.uneven(28, 0.007, 71)
who.add(Piece("Ear", ear, skin, 420, "Skin", {"flush": near(*[(q + np.array((0, -0.02, 0)), r * 2.6) for q, r in LUMPS])}, bone="ear"))
who.bones["ear"] = Bone((ex + 0.02, ey, ez - 0.05), (ex - 0.02, ey, ez + 0.07), "head", up=(0, -1, 0))

for k, (x0, z0, lean, long) in enumerate(((-0.402, 1.084, 62, 0.072), (-0.392, 1.088, -20, 0.068))):
    c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    corners = [(x0 + u * c - v * s, z0 + u * s + v * c) for u, v in ((-long, -0.017), (long, -0.017), (long + 0.008, 0), (long, 0.017),
                                                                     (-long, 0.017), (-long - 0.008, 0))]
    band, _ = garment(corners, 0.0050 + 0.003 * k, 0.0, 0.002, 0.0024)
    who.add(Piece(f"Plaster{k}", band, strip, 150, masks={"thread": lambda p: (np.sin(p[:, 0] * 420) * np.sin(p[:, 2] * 420) > 0.55) * 0.8},
                  bone="head", under=[(body, 0.003)]))

# ------------------------------------------------ one arm for two, and the other

top, elbow, wrist, fist = at(0.600, 0.990), at(0.800, 0.655), at(0.775, 0.380), at(0.750, 0.205)
mid = level(0.60, 0.99) - 0.030


def great_arm():
    """A flat ham that reaches the ground, with one finger too many."""
    clay = Flat((0.30, mid - 0.15, -0.01), (1.12, mid + 0.10, 1.27), 0.0034)
    bulge, thick = between(top, elbow, 0.48), between(elbow, wrist, 0.30)
    clay.lay(ball(top, 0.205)).lay(limb(top, 0.190, bulge, 0.205), 0.06).lay(limb(bulge, 0.200, elbow, 0.128), 0.06)
    clay.lay(ball((elbow[0] + 0.050, 0, elbow[2] + 0.020), 0.105), 0.05)
    clay.lay(limb(elbow, 0.120, thick, 0.172), 0.07).lay(limb(thick, 0.170, wrist, 0.088), 0.06).lay(limb(wrist, 0.090, fist, 0.115), 0.05)
    clay.rise(mid, 0.060, 0.026, 0.028, 0.13)
    x, y, z = clay.grid()                                                          # the fin
    way = np.clip((elbow[2] + 0.11 - z) / (elbow[2] + 0.115 - wrist[2]), 0, 1)
    wide = 0.085 * np.clip(np.sin(way * math.pi), 0, 1) ** 0.55 * (1 + 0.18 * np.sin(z * 130 + 1)) * (x > elbow[0] - 0.02)
    flap = np.maximum(clay.f - wide, np.abs(y - mid - 0.004 - 0.013 * np.sin(z * 50)) - 0.0062 - 0.0028 * np.sin(z * 130 + 1))
    clay.d = melt_(clay.d, flap, 0.016)
    fx, fz, front = fist[0], fist[2], mid - 0.028                                   # four rolled fingers, the thumb across
    clay.add(ball((fx, mid, fz + 0.012), (0.142, 0.060, 0.120)), 0.04)
    knuckles = []
    for dx, long, r in ((-0.108, 0.070, 0.041), (-0.036, 0.096, 0.0465), (0.040, 0.088, 0.0440), (0.110, 0.060, 0.0385)):
        a, b = (fx + dx * 0.92, front - 0.006, fz + 0.018), (fx + dx * 1.04, front + 0.004, fz - long)
        clay.add(limb(a, r, b, r * 0.98), 0.006)
        clay.add(limb((b[0], b[1] + 0.03, b[2] + 0.004), r * 0.95, (b[0], mid + 0.035, fz + 0.01), r * 0.8), 0.012)
        knuckles += [(b, 0.06), ((a[0], a[1] - 0.02, a[2] - 0.03), 0.055)]
    clay.add(rope([(fx - 0.130, front + 0.012, fz + 0.090, 0.046), (fx - 0.070, front - 0.030, fz + 0.078, 0.045),
                   (fx + 0.012, front - 0.040, fz + 0.046, 0.042), (fx + 0.055, front - 0.038, fz + 0.026, 0.039)], 0, 4), 0.008)
    clay.add(ball((top[0] + 0.040, mid - 0.030, top[2] + 0.010), (0.165, 0.048, 0.160)), 0.035)                     # shoulder, biceps, forearm
    clay.add(ball((bulge[0] - 0.024, mid - 0.032, bulge[2] - 0.022), (0.145, 0.054, 0.150), (0, 32, 0)), 0.022)
    clay.add(ball((thick[0] + 0.042, mid - 0.030, thick[2] + 0.006), (0.096, 0.048, 0.132), (0, -8, 0)), 0.030)
    clay.add(ball((thick[0] - 0.066, mid - 0.028, thick[2] - 0.006), (0.066, 0.042, 0.112), (0, 10, 0)), 0.025)
    lay = lambda line, lift=0.0: onto(clay, [(a, mid - 0.2, b) for a, b in line], lambda p: (p[0], mid, p[2]), lift)
    ex, ez, wx, wz = elbow[0], elbow[2], wrist[0], wrist[2]
    cuts = [lay(line) for line in ([(ex - 0.125, ez + 0.045), (ex - 0.04, ez + 0.012), (ex + 0.055, ez + 0.026)],
                                   [(ex - 0.128, ez + 0.010), (ex - 0.065, ez - 0.026)],
                                   [(wx - 0.082, wz + 0.016), (wx, wz - 0.004), (wx + 0.075, wz + 0.014)],
                                   [(wx - 0.086, wz - 0.014), (wx - 0.012, wz - 0.030)], [(wx - 0.02, wz + 0.040), (wx + 0.072, wz + 0.046)])]
    clay.carve(cuts, 0.0050, 0.022).uneven(8, 0.013, 6)
    pipes = [lay(line) for line in ([(ex + 0.02, ez - 0.04), (ex + 0.062, ez - 0.10), (ex + 0.014, ez - 0.17), (wx + 0.03, wz + 0.03)],
                                    [(ex + 0.062, ez - 0.10), (ex + 0.105, ez - 0.155)],
                                    [(ex + 0.016, ez - 0.17), (ex - 0.05, ez - 0.215)], [(top[0] + 0.10, top[2] + 0.10),
                                                                                         (top[0] + 0.155, top[2] + 0.01),
                                                                                         (top[0] + 0.14, top[2] - 0.08), (ex + 0.085, ez + 0.14)],
                                    [(top[0] + 0.155, top[2] + 0.01), (top[0] + 0.19, top[2] - 0.05)])]
    for line in pipes:                                                             # veins like garden hoses
        clay.add(rope(line, 0.0070, 1), 0.016)
    lumps = scatter(clay, 20, 33, lambda p: (p[:, 1] < mid - 0.02) * smoothstep(0.30, 0.40,
                                                                                p[:, 2]) * (np.linalg.norm(p[:,
                                                                                                             [0, 2]] - np.array((spot[0], spot[2])),
                                                                                                             axis=1) > 0.16), 0.06)
    clay.warts(lumps, (0.005, 0.014), 34, 0.7)
    fine = clay.copy()
    fine.d = fine.d + (who._scales(x, z, 0.034) * smoothstep(0.03, 0.07, -clay.f) * (z > wrist[2]) * 0.0013).astype("f4")
    fine.folds(30, 0.0014, 9, (1, 1, 1.6))
    wavy = lambda p, deep, wide: 1 - smoothstep(wide * 0.5, wide, np.abs(clay.seen(p) - deep - 0.009 * np.sin(p[:, 2] * 31 + p[:, 0] * 24)))
    outside = lambda p: smoothstep(-0.02, 0.03, p[:, 0] - (top[0] + (p[:, 2] - top[2]) * (elbow[0] - top[0]) / (elbow[2] - top[2]))) * (p[:,
            2] > wrist[2])
    away = lambda p: smoothstep(0.02, 0.06, np.abs(p[:, 2] - bulge[2]) - 0.09)     # from the heart
    blood = along(pipes, 0.0105)
    masks = {"flush": lambda p: np.maximum(near(*knuckles, ((ex + 0.07, mid, ez + 0.01), 0.08), *[(q, 0.020) for q in lumps])(p), blood(p) * 0.65),
             "line": lambda p: np.maximum(along(cuts, 0.006)(p) * 0.6, blood(p) * 0.55),
             "tips": lambda p: smoothstep(0.020, 0.055, -clay.seen(p)) * (p[:, 2] > fist[2] + 0.12),
             "belly": lambda p: smoothstep(0.012, 0.026, p[:, 1] - mid),
             "stripes": lambda p: np.maximum(wavy(p, 0.038, 0.015), away(p) * wavy(p, 0.092, 0.011)) * outside(p) * (p[:, 1] < mid + 0.02)}
    masks["seen"] = clay.seen
    return clay, fine, masks


def small_arm():
    """The one he never uses: skin and bone, with long fingers that feel about."""
    a, b, c, palm = at(-0.530, 0.690), at(-0.715, 0.485), at(-0.668, 0.285), at(-0.664, 0.232)
    y = level(-0.53, 0.69) - 0.024
    clay = Flat((-0.84, y - 0.09, 0.0), (-0.44, y + 0.08, 0.79), 0.0026)
    clay.lay(ball(a, 0.066)).lay(limb(a, 0.058, between(a, b, 0.55), 0.036), 0.03).lay(limb(between(a, b, 0.55), 0.036, b, 0.034),
                                                                                       0.02).lay(ball((b[0] - 0.008, 0, b[2]), 0.045), 0.02)
    clay.lay(limb(b, 0.032, between(b, c, 0.35), 0.037), 0.02).lay(limb(between(b, c, 0.35), 0.036, c, 0.023),
                                                                   0.02).lay(ball((c[0] - 0.012, 0, c[2] + 0.004), 0.028), 0.012)
    clay.lay(ball(palm, 0.043), 0.025)
    clay.lay(limb(between(a, b, 0.25), 0.030, (between(a, b, 0.55)[0] + 0.034, 0, between(a, b, 0.55)[2] - 0.040), 0.024),
             0.04)                 # skin that hangs
    ends = []
    for (kx, kz), (tx, tz), r in (((-0.738, 0.168), (-0.752, 0.072), 0.0125), ((-0.694, 0.142), (-0.700, 0.034), 0.0130),
                                  ((-0.646, 0.146), (-0.640, 0.046), 0.0125), ((-0.606, 0.172), (-0.576, 0.100), 0.0115)):
        root = between(palm, at(kx, kz), 0.45)
        clay.lay(limb(root, r * 1.15, at(kx, kz), r), 0.010).lay(ball(at(kx, kz), r * 1.45), 0.006).lay(limb(at(kx, kz), r, at(tx, tz), r * 0.72),
                                                                                                        0.004).lay(ball(at(tx, tz), r * 1.25), 0.008)
        ends.append((tx, tz))
    clay.rise(y, 0.034, 0.016, 0.015, 0.035)
    clay.uneven(20, 0.005, 51).folds(34, 0.0030, 52, (1, 1, 1.7))
    lay = lambda line, lift=0.0: onto(clay, [(p, y - 0.2, q) for p, q in line], lambda p: (p[0], y, p[2]), lift)
    cuts = [lay(line) for line in ([(-0.752, 0.498), (-0.720, 0.488), (-0.684, 0.496)], [(-0.748, 0.478), (-0.716, 0.470), (-0.688, 0.474)],
                                   [(-0.692, 0.292), (-0.648, 0.288)])]
    clay.carve(cuts, 0.0026, 0.010)
    vein = lay([(-0.600, 0.640), (-0.640, 0.590), (-0.655, 0.545), (-0.700, 0.500), (-0.706, 0.420), (-0.690, 0.350)])
    clay.add(rope(vein, 0.0038, 1), 0.008)
    fine = clay.copy().folds(70, 0.0010, 53, (1, 1, 1.5))
    masks = {"flush": lambda p: np.maximum(near(*[((q[0], y - 0.01, q[1]), 0.030) for q in ends], ((b[0] - 0.02, y - 0.02, b[2]), 0.05))(p),
                                           along([vein], 0.007)(p) * 0.6),
             "line": lambda p: np.maximum(along(cuts, 0.004)(p) * 0.6, along([vein], 0.006)(p) * 0.5),
             "belly": lambda p: smoothstep(0.004, 0.014, p[:, 1] - y),
             "stripes": lambda p: smoothstep(0.72, 0.9, np.sin(p[:, 2] * 88 + 1.2 * np.sin(p[:, 0] * 50))) * (p[:, 2] > 0.30) * (p[:, 1] < y)}
    return clay, fine, masks, (a, b, c, at(-0.672, 0.165)), y


def drawing(centre, lean, size):
    """Places a little drawing (u to the right, v up) on an arm."""
    c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    return lambda line: [(centre[0] + (u * c - v * s) * size, centre[1] + (u * s + v * c) * size) for u, v in line]


def anchor(put):
    ring_ = [(0.16 * math.cos(a), 0.80 + 0.16 * math.sin(a)) for a in np.linspace(0, math.tau, 14)]
    bow = [(0.68 * math.sin(a), -0.02 - 0.72 * math.cos(a)) for a in np.linspace(-1.25, 1.25, 12)]
    hooks = [[(s * 0.42, -0.22), (s * 0.68, 0.04), (s * 0.84, -0.30)] for s in (-1, 1)]
    return [put(l) for l in (ring_, [(0, 0.64), (0, -0.74)], [(-0.42, 0.42), (0.42, 0.42)], bow, *hooks)]


def heart(put):
    tall = lambda a: 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
    shape = [(0.95 * math.sin(a) ** 3, 0.062 * tall(a) + 0.06) for a in np.linspace(0, math.tau, 32, False)]
    high = lambda u: -0.06 + 0.10 * math.sin(u * 2.6)
    us = np.linspace(-1.15, 1.15, 12)
    band = [(u, high(u) + 0.27) for u in us] + [(u, high(u) - 0.27) for u in us[::-1]]
    letters = [[(u - 0.21, high(u) - 0.16), (u - 0.21, high(u) + 0.16), (u, high(u) - 0.06), (u + 0.21, high(u) + 0.16),
                (u + 0.21, high(u) - 0.16)] for u in (-0.72, 0.72)]
    letters.append([(-0.19, high(0) + 0.16), (-0.19, high(0) - 0.08), (-0.10, high(0) - 0.16), (0.10, high(0) - 0.16), (0.19, high(0) - 0.08),
                    (0.19, high(0) + 0.16)])
    return put(shape), put(band), [put(l) for l in letters]


spot = between(top, elbow, 0.48)
nights = lambda p: np.maximum(who.veins(p[:, 0], p[:, 2]) * 0.8, who._bruise(p))
clay, fine, masks = great_arm()
heart_at = (spot[0] - 0.020, spot[2] - 0.010)


def swell(p):
    """Elbow and wrist bend as usual, and the muscle under the heart has a bone of its own, to beat with."""
    x, z = p[:, 0], p[:, 2]
    lower = smoothstep(-0.085, 0.085, (x - elbow[0]) * 0.222 - (z - elbow[2]) * 0.975)
    hand_ = smoothstep(wrist[2] + 0.050, wrist[2] - 0.040, z)
    beat = 0.9 * (1 - smoothstep(0.050, 0.180, np.hypot(x - heart_at[0], z - heart_at[1]))) * (1 - lower)
    return {"upperarm.L": 1 - lower - beat, "heart": beat, "forearm.L": lower * (1 - hand_), "hand.L": lower * hand_}


shape, band, letters = heart(drawing((spot[0] - 0.020, spot[2] - 0.010), 20, 0.122))
ink = drawn(anchor(drawing((elbow[0] + 0.004, elbow[2] - 0.118), 6, 0.082)), 0.0085, mid)
edge, rim = drawn([shape + shape[:1]], 0.0085, mid), drawn([band + band[:1]], 0.0070, mid)
ribbon, words, red = filled(band, mid), drawn(letters, 0.0075, mid), filled(shape, mid)
inside_ = masks.pop("seen")
near_rim = lambda q: -inside_(q)
before = dict(masks)
arm_bones = xray([[(0.610, 0.985, 0.040), (0.650, 0.925, 0.022), (0.725, 0.795, 0.019), (0.775, 0.700, 0.024), (0.790, 0.672, 0.036)],
                  [(0.768, 0.628, 0.022), (0.752, 0.520, 0.013), (0.752, 0.405, 0.017)],
                  [(0.822, 0.632, 0.020), (0.826, 0.520, 0.011), (0.800, 0.400, 0.015)], *[[(0.775 + 0.20 * u, 0.345, 0.010),
                                                                                            (0.752 + u, 0.235, 0.014),
                                                                                            (0.752 + 1.1 * u, 0.170, 0.011)] for u in (-0.10, -0.035,
                                                                                                    0.035, 0.10)]])


def see_through(bones, back, inner, p):
    """The blind side of an arm: white, colour at the rim, and bones in a dark window."""
    light, gloom = bones(p)
    rim_ = 1 - smoothstep(0.020, 0.050, inner(p) + 0.030 * noise(p[:, 0], p[:, 2] * 0, p[:, 2], 8.0, 96))
    return back(p) * np.clip((1 - rim_) * (1 - 0.9 * gloom) + light, 0, 1), back(p) * gloom * (1 - light)


far_side = before["belly"]
masks["belly"] = lambda p: np.maximum(see_through(arm_bones, far_side, lambda q: -near_rim(q), p)[0], ribbon(p))
masks["deep"] = lambda p: see_through(arm_bones, far_side, lambda q: -near_rim(q), p)[1] * 0.5
masks["flush"] = lambda p: np.maximum(before["flush"](p), red(p) * 1.5) * (1 - ribbon(p))
bruised = near((elbow, 0.15), (wrist, 0.12), (top, 0.17))
masks["spots"] = lambda p: np.maximum(before["spots"](p) if "spots" in before else 0, bruised(p) * (1 - ribbon(p)))     # purple where it bends
masks["wet"] = who._wet
masks["line"] = lambda p: np.max([before["line"](p), nights(p) * (1 - np.maximum(ribbon(p), red(p))), edge(p) * (1 - ribbon(p)) * 1.25, rim(p) * 1.25,
                                  words(p) * 1.25, ink(p) * 1.25], 0)
who.add(Piece("Arm.L", clay, skin, 3200, "Skin", masks, fine=fine, weights=swell))
thin_clay, fine, masks, joints, y = small_arm()
bony = masks["line"]
thin_bones = xray([[(-0.545, 0.672, 0.016), (-0.620, 0.590, 0.010), (-0.695, 0.508, 0.013)],
                   [(-0.712, 0.455, 0.010), (-0.690, 0.380, 0.007), (-0.668, 0.305, 0.009)], [(-0.655, 0.245, 0.012), (-0.668, 0.215, 0.012)]],
                   soft=0.003)
blank_ = masks["belly"]
masks.update(wet=who._wet, line=lambda p: np.maximum(bony(p), nights(p)),
             belly=lambda p: blank_(p) * np.clip(1 - 0.85 * thin_bones(p)[1] + thin_bones(p)[0], 0, 1),
             deep=lambda p: blank_(p) * thin_bones(p)[1] * (1 - thin_bones(p)[0]) * 0.5)
who.add(Piece("Arm.R", thin_clay, skin, 1500, "Skin", masks, fine=fine, only=["upperarm.R", "forearm.R", "hand.R", "fingers.R"], thin=True))
for side, (a, b, c, d), depth, thick in ((".L", (top, elbow, wrist, fist), mid, 0.17), (".R", joints, y, 0.05)):
    a, b, c, d = (V((q[0], depth, q[2])) for q in (a, b, c, d))
    who.bones.update({"upperarm" + side: Bone(a, b, "flap" + side, thick, (0, -1, 0)), "forearm" + side: Bone(b, c, "upperarm" + side, thick * 0.85,
                                                                                                              (0, -1, 0)),
                  "hand" + side: Bone(c, d, "forearm" + side, thick * 0.8, (0, -1, 0))})
who.bones["fingers.R"] = Bone((-0.672, y, 0.165), (-0.672, y, 0.050), "hand.R", 0.05, (0, -1, 0))
who.bones["heart"] = Bone((heart_at[0], mid + 0.02, heart_at[1]), (heart_at[0], mid - 0.08, heart_at[1]), "upperarm.L")

# ---------------------------------------------------- a vest that shrank

VEST = [(-0.80, 0.520), (-0.46, 0.515), (-0.28, 0.485), (-0.08, 0.510), (0.12, 0.480), (0.33, 0.512), (0.52, 0.500), (0.85, 0.520), (0.90, 0.74),
        *STRAP[1][::-1], (0.392, 1.47),
        (0.318, 1.47), *STRAP[0][::-1], (0.10, 0.800), (-0.05, 0.735), (-0.22, 0.712), (-0.40, 0.690), (-0.56, 0.655), (-0.82, 0.640)]
vest, hem = garment(VEST, 0.011, 0.0080)
vest.folds(7, 0.013, 31, (0.35, 1, 1.5), 0.25)
on_vest = lambda line: onto(vest, [(x, level(x, z) - 0.25, z) for x, z in line], lambda p: (p[0], level(p[0], p[2]), p[2]))
for line in ([(0.61, 0.765), (0.49, 0.665), (0.345, 0.560), (0.215, 0.515)], [(0.515, 0.835), (0.37, 0.755), (0.19, 0.708), (0.02, 0.660), (-0.13, 0.628)],
             [(0.44, 0.915), (0.335, 0.852), (0.215, 0.808), (0.11, 0.770)]):        # the big shoulder pulls at it
    valley, ridge = on_vest(line), on_vest([(x + 0.006, z + 0.021) for x, z in line])
    vest.add(rope([(*p, 0.0085) for p in ridge], 0, 1), 0.030)
    vest.cut(rope([(*p, 0.0068) for p in valley], 0, 1), 0.024)
vest.cut(ball((STRAY[0][0], y_at(*STRAY[0]) + 0.01, STRAY[0][1]), (0.064, 0.060, 0.056), (0, 20, 0)), 0.004)
for a in np.linspace(0, math.tau, 9, False):                                       # it was torn, not cut
    vest.cut(limb((STRAY[0][0] + 0.055 * math.cos(a), y_at(*STRAY[0]) - 0.01, STRAY[0][1] + 0.048 * math.sin(a)), 0.011,
                  (STRAY[0][0] + 0.078 * math.cos(a + 0.12), y_at(*STRAY[0]) - 0.02, STRAY[0][1] + 0.070 * math.sin(a + 0.12)), 0.003), 0.003)
vest_fine = vest.copy()
x, y, z = vest_fine.grid()
vest_fine.d = vest_fine.d + np.cos(x * (1 - 0.25 * (z - 0.45)) * 330) * 0.0013 * smoothstep(0.010, 0.020, -hem)
DARN = (-0.245, 0.600)
stitches = drawn([[(DARN[0] + u, DARN[1] - 0.030), (DARN[0] + u + 0.006, DARN[1] + 0.032)] for u in np.linspace(-0.032, 0.030, 5)]
                 + [[(DARN[0] - 0.040, DARN[1] + v), (DARN[0] + 0.042, DARN[1] + v + 0.004)] for v in np.linspace(-0.022, 0.024, 4)], 0.0052, 0.0)
who.add(Piece("Vest", vest, wool, 2600, masks={"thread": stitches}, fine=vest_fine, weights=who.drape, under=[(body, 0.004)]))

# ------------------------------------------------- the legs of another man

LEGS = {".R": -0.104, ".L": 0.112}
DOWN = level(0, 0.2)
waist, _ = garment([(-0.45, 0.288), (-0.2, 0.278), (0.2, 0.284), (0.45, 0.296), (0.45, 0.12), (-0.45, 0.12)], 0.010, 0.0, 0.004, 0.003)
legs = Clay((-0.36, DOWN - 0.10, 0.03), (0.36, DOWN + 0.10, 0.32), 0.003)
legs.d = slats._like(waist, legs).d
for side, cx in LEGS.items():
    legs.add(limb((cx * 0.94, DOWN, 0.215), 0.078, (cx, DOWN, 0.075), 0.055), 0.025)
legs.keep(block((0, DOWN, 0.20), (2, 0.108, 0.290), 0.018), 0.012)
legs.folds(20, 0.011, 41, (0.5, 1, 1.5), where=lambda x, y, z: 1 - smoothstep(0.12, 0.24, z))
legs.folds(13, 0.007, 43, (1.6, 1, 0.7))
for side, cx in LEGS.items():
    legs.add(block((cx, DOWN, 0.062), (0.124, 0.104, 0.026), 0.011, (0, 5 if side == ".R" else -4, 0)), 0.006)
satin = lambda p: np.max([1 - smoothstep(0.008, 0.011, np.abs(p[:, 0] - cx - (p[:, 2] - 0.07) * 0.03)) for cx in LEGS.values()],
                         0) * (p[:, 1] < DOWN) * (p[:, 2] < 0.275)


def sags(p):
    """The waist goes with the belt, each leg with its own thigh."""
    waist, left = smoothstep(0.165, 0.250, p[:, 2]), smoothstep(-0.030, 0.038, p[:, 0])
    return {"belt": waist, "thigh.R": (1 - waist) * (1 - left), "thigh.L": (1 - waist) * left}


who.add(Piece("Trousers", legs, cloth, 1300, masks={"thread": satin}, under=[(body, 0.004)], weights=sags))
for side, cx in LEGS.items():
    who.bones.update({"thigh" + side: Bone((cx, DOWN, 0.225), (cx, DOWN, 0.062), "hips", 0.08, (0, -1, 0)),
                      "foot" + side: Bone((cx, DOWN, 0.062), (cx - 0.13, DOWN, 0.03), "thigh" + side, 0.06, (0, 0, 1))})
    shoe = Clay((cx - 0.20, DOWN - 0.07, -0.005), (cx + 0.08, DOWN + 0.07, 0.11), 0.0025)
    if side == ".L":                                                               # the other one got lost in a fight
        shoe.add(rope([(cx + 0.016, DOWN, 0.034, 0.030), (cx - 0.035, DOWN, 0.036, 0.030), (cx - 0.072, DOWN, 0.028, 0.029)], 0,
                      5)).add(limb((cx, DOWN, 0.045), 0.028, (cx, DOWN, 0.095), 0.028), 0.02)
        tips = [(cx - 0.072 - long, DOWN + 0.029 * (n - 1), 0.014) for n, long in enumerate((0.058, 0.078, 0.050))]
        for (x, y, z) in tips:
            shoe.add(rope([(cx - 0.065, y, 0.026, 0.0155), ((x + cx - 0.065) / 2, y, 0.034, 0.0115), (x, y, z, 0.0135)], 0, 4), 0.006)
        shoe.cut(half_space((0, 0, 0), (0, 0, 1)), 0.004)
        who.add(Piece("Foot.L", shoe, skin, 300, "Skin", {"flush": near(*[(q, 0.03) for q in tips]),
                                                          "line": lambda p: smoothstep(0.016, 0.010, p[:, 2]) * 0.4}, bone="foot.L"))
        continue
    shoe.add(rope([(cx + 0.022, DOWN, 0.040, 0.038), (cx - 0.035, DOWN, 0.041, 0.037), (cx - 0.085, DOWN, 0.034, 0.034),
                   (cx - 0.120, DOWN, 0.029, 0.026)], 0, 5))
    shoe.add(limb((cx - 0.002, DOWN, 0.05), 0.040, (cx, DOWN, 0.08), 0.042), 0.02)
    shoe.cut(half_space((0, 0, 0.010), (0, 0, 1)), 0.003)
    shoe.add(block((cx - 0.046, DOWN, 0.008), (0.196, 0.080, 0.016), 0.007), 0.001)
    shoe.add(block((cx + 0.034, DOWN, 0.010), (0.036, 0.078, 0.022), 0.005), 0.001)
    who.add(Piece("Shoe" + side, shoe, shine, 240, bone="foot" + side))

belt, _ = garment([(-0.5, 0.262), (-0.2, 0.250), (0.2, 0.258), (0.5, 0.268), (0.5, 0.314), (0.2, 0.303), (-0.2, 0.296), (-0.5, 0.308)], 0.021, 0.004,
                  0.004, 0.003)
who.add(Piece("Belt", belt, leather, 400, bone="belt", under=[(body, 0.004)]))
p = np.array((-0.02, y_at(-0.02, 0.277) - 0.025, 0.277), "f4")
buckle = Clay(p - 0.07, p + 0.07, 0.0016)
buckle.add(block(p, (0.096, 0.014, 0.070), 0.007, (0, 3, 0))).cut(block(p, (0.064, 0.04, 0.038), 0.005, (0, 3, 0)), 0.002)
buckle.add(limb(p + (-0.038, -0.006, 0.0), 0.0050, p + (0.038, -0.008, 0.003), 0.0045), 0.002)
who.add(Piece("Buckle", buckle, brass, 180, bone="belt"))

p = np.array((0.006, DOWN - 0.066, 0.218), "f4")
button = Clay(p - 0.05, p + 0.05, 0.0013)
button.add(limb(p + (0, 0.010, 0), 0.0215, p + (0, -0.004, 0), 0.0215), 0).add(ring(p + (0, -0.006, 0), (0, 1, 0), 0.0185, 0.0042, 24), 0.002)
for a in (0.8, 2.37, 3.94, 5.51):
    button.cut(limb(p + (0.0068 * math.cos(a), -0.03, 0.0068 * math.sin(a)), 0.0026, p + (0.0068 * math.cos(a), 0.0, 0.0068 * math.sin(a)), 0.0026),
               0.001)
who.bones["button"] = Bone(p, p + np.array((0, -0.05, 0)), "belt")
who.add(Piece("Button", button, brass, 110, bone="button"))

# ---------------------------------------- what the job gave him: cap, radio, wire

CAP = [(-0.345 + (x + 0.345) * 0.68, 1.203 + (z - 1.315) * 0.74) for x, z in ((-0.300, 1.300), (-0.345, 1.315), (-0.345, 1.360), (-0.24, 1.415),
                                                                              (-0.06, 1.457), (0.13, 1.455), (0.255, 1.410), (0.315, 1.325),
       (0.300, 1.260), (0.230, 1.237), (0.05, 1.285), (-0.13, 1.310))]
cap = Flat((-0.50, level(-0.15, 1.2) - 0.12, 1.09), (0.17, level(-0.15, 1.2) + 0.12, 1.37), 0.0028)
cap.lay(plate(smooth(CAP), 0.0, 9.0, 0.0))
x, y, z = cap.grid()
bow = who.middle(x, z)
cap.rise(bow, 0.112, 0.010, 0.040).uneven(9, 0.012, 61).folds(10, 0.012, 63, (0.6, 1, 1.5))
peak = Flat(cap.low, cap.low + cap.voxel * (cap.count - 1), 0.0028)
peak.voxel, peak.count, peak.d, peak.f = cap.voxel, cap.count, cap.blank().d, np.full_like(cap.f, 1.0)
peak.lay(plate(smooth([(-0.29, 1.182), (-0.35, 1.178), (-0.430, 1.146), (-0.458, 1.152), (-0.436, 1.180), (-0.35, 1.216), (-0.29, 1.216)]), 0.0, 9.0,
               0.0)).rise(bow, 0.108, 0.0, 0.010)
cap.merge(peak, 0.003)
cap.add(rope([(a, level(a, b) - 0.060, b) for a, b in ((-0.325, 1.203), (-0.20, 1.212), (-0.08, 1.198), (0.045, 1.162))], 0.006, 6), 0.006)
cap.add(ball((-0.12, level(-0.1, 1.3), 1.314), (0.020, 0.020, 0.011)), 0.004)


def check(p):
    u, v = p[:, 0] * 0.97 + p[:, 2] * 0.24 + p[:, 1], p[:, 2] * 0.97 - p[:, 0] * 0.24 + p[:, 1]
    line = lambda a, wide: 1 - smoothstep(wide * 0.5, wide, np.abs((a / 0.050) % 1 - 0.5) * 0.050)
    return np.maximum(np.maximum(line(u, 0.0035), line(v, 0.0035)), np.maximum(line(u + 0.011, 0.0025), line(v + 0.011, 0.0025)) * 0.6)


who.add(Piece("Cap", cap, tweed, 1100, masks={"thread": lambda p: check(p) * 0.38}, bone="cap"))
who.bones["cap"] = Bone((0.060, level(0.06, 1.18), 1.190), (-0.360, level(-0.36, 1.18), 1.190), "head", up=(0, -1, 0))

WIRE = [(0.052, 1.052), (0.060, 0.995), (0.040, 0.935), (0.070, 0.875),
        (0.085, 0.800)]                       # coiled, as far as that is possible here
line = curve(WIRE, 14)
across = np.gradient(line, axis=0)
across = np.stack((-across[:, 1], across[:, 0]), 1) / np.linalg.norm(across, axis=1)[:, None]
swing = np.sin(np.arange(len(line)) * math.pi / 2) * 0.011 * smoothstep(0, 8, np.arange(len(line)))
path = [who.front(*(q + a * w), 0.006) for q, a, w in zip(line, across, swing)]
wire = Clay(np.min(path, 0) - (0.03, 0.07, 0.03), np.max(path, 0) + 0.03, 0.0017)
wire.add(rope(path, 0.0046, 2)).add(ball(path[0] + np.array((0, -0.030, 0)), (0.015, 0.026, 0.017)), 0.004)
who.add(Piece("Wire", wire, shine, 240, weights=who.drape, thin=True))

p = np.array((0.225, y_at(0.225, 0.285) - 0.036, 0.300), "f4")
radio = Clay(p - (0.05, 0.05, 0.08), p + (0.05, 0.05, 0.15), 0.0018)
radio.add(block(p, (0.062, 0.026, 0.100), 0.007, (0, 6, 0))).add(limb(p + (0.024, 0, 0.045), 0.0065, p + (0.038, 0, 0.125), 0.0048), 0.002)
for k in range(4):
    radio.cut(limb(p + (-0.016 + 0.003 * k, -0.013, 0.008 + 0.010 * k), 0.0018, p + (0.018 + 0.002 * k, -0.013, 0.005 + 0.010 * k), 0.0018), 0.001)
who.add(Piece("Radio", radio, shine, 200, bone="belt"))
lamp = Clay(p - 0.05, p + 0.06, 0.0012)
lamp.add(ball(p + (-0.018, -0.012, 0.040), (0.0055, 0.005, 0.0055)))
who.add(Piece("Lamp", lamp, kit.glow("Busy", "#ff5a3c", 0.9), 40, "Glow", bone="belt"))

FEELERS = ([(-0.215, 1.225, 0.013), (-0.235, 1.330, 0.0105), (-0.310, 1.405, 0.0090), (-0.405, 1.415, 0.0080), (-0.455, 1.365, 0.0075)],
           [(-0.085, 1.235, 0.012), (-0.060, 1.345, 0.0100), (-0.110, 1.440, 0.0085), (-0.070, 1.520, 0.0075)])
for n, points in enumerate(FEELERS, 1):                                            # they had to get out somewhere, so the cap has holes
    points = [(x, level(-0.15, 1.2) - 0.012 * k, z, r) for k, (x, z, r) in enumerate(points)]
    clay = Clay(np.min(points, 0)[:3] - 0.05, np.max(points, 0)[:3] + 0.05, 0.0020)
    clay.add(rope(points, 0, 6)).add(ball(points[-1][:3], (0.0120, 0.0115, 0.0125)), 0.006)
    way = np.subtract(points[-1][:3], points[-2][:3]) / np.linalg.norm(np.subtract(points[-1][:3], points[-2][:3]))
    for lean, long in ((-0.9, 0.034), (0.0, 0.044), (0.8, 0.030)):                 # with little fingers, to feel with
        to = np.array((way[0] * math.cos(lean) - way[2] * math.sin(lean), 0.15 * lean, way[0] * math.sin(lean) + way[2] * math.cos(lean)))
        clay.add(limb(points[-1][:3], 0.0075, np.add(points[-1][:3], to * long), 0.0046), 0.005).add(ball(np.add(points[-1][:3], to * long), 0.0064),
                                                                                                     0.003)
    line = curve(points, 6)
    for k in range(3, len(line) - 3, 2):
        clay.add(ring(line[k][:3], line[k + 1][:3] - line[k][:3], float(line[k][3]) * 0.96, 0.0028, 12), 0.004)
    clay.uneven(40, 0.003, 80 + n)
    bones = chain(f"feeler{n}_", points, "head", 0.03)
    who.add(Piece(f"Feeler{n}", clay, skin, 300, "Skin", {"flush": near((points[-1][:3], 0.055))}, only=["head", *bones]))
    who.bones.update(bones)

who.bury(vest, legs, belt, depth=0.008, pieces=("Body", "Fin"))
who.finish("slat_slab", more_views={"belly": ((0.25, -1, 0.05), (0.02, 0, 0.50), 0.80), "arm": ((0.35, -1, 0.1), (0.72, 0, 0.60), 1.15)})
