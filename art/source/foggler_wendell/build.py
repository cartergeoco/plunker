"""Wendell, Assistant Deputy Overlooker of Soup. Above the fog he is dressed for the office: a tie as long as his neck, a collar without
a shirt, half-moon glasses, three hairs combed over. Below it nobody looks: boxer shorts with hearts, one bunny slipper, one bare foot.
He faces -Y and stands 2.5 m tall."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from fogglers import *

kit.reset()
who = Foggler(path=[(0, 0.02, 0.80), (0.060, 0.100, 1.06), (0.098, 0.015, 1.38), (-0.078, -0.035, 1.74), (-0.036, 0.055, 2.06), (-0.004, -0.005, 2.265),
                    (0.008, -0.145, 2.33), (0.006, -0.285, 2.25)],
              lids=(0.08, 0.25), brows=(0.30, 0.0), age=0.6, gape=0.48, blood=0.8, drool=0.0, seed=4, hands=((-0.365, -0.030, 0.450), (0.370, 0.010, 0.495)))
body, skin, head, at = who.clays["body"], who.clays["skin"], who.clays["head"], who.at
X = V((1, 0, 0))

# ------------------------------------------------------------------- colours


def printed(name, color, rough=0.84, dab=34, weave=900, relief=0.0006, pale=0.32, wear=0.35, **prints):
    """Painted cloth with patterns: each mask in prints paints its own colour, with a clean edge where it passes a half."""
    s = Shader(name)
    broad, fine, mottle = s.dabs(dab, (0.45, 1, 1), 0.3), s.dabs(dab * 2.6, (0.4, 1, 1), 0.25), s.noise(dab * 0.25, 4, 0.55)
    tone = (broad * 0.32 + fine * 0.2 + mottle * 0.6 - 0.52) * 1.35 + 0.5

    def shades(base):
        c = s.mix(rgb(shift(base, -0.42)), rgb(base), tone.step(-0.05, 0.5))
        return s.mix(c, rgb(shift(base, pale)), tone.step(0.5, 1.05) * 0.7)
    c = shades(color)
    for key, other in prints.items():
        c = s.mix(c, shades(other), s.mask(key).step(0.44, 0.56))
    c = s.mix(c, rgb(shift(color, 0.55)), s.edges() * fine.step(0.05, 0.6) * wear)
    c = s.mix(c, rgb(shift(color, -0.65)), s.cavity() * 0.6)
    height = broad * 0.5 + fine * 0.35
    if weave:
        height = height * 0.7 + s.node("ShaderNodeTexWave", {"Vector": s.coords(), "Scale": weave / 20, "Distortion": 1.5, "Detail": 1.0},
                                       bands_direction="DIAGONAL") * 0.3
    return s.done(c, rough=fine * 0.14 + rough - 0.07, height=height, depth=relief)


NAVY, MUSTARD, RED = "#1a2158", "#f0a014", "#e02d1f"
tie_cloth = printed("TieCloth", NAVY, rough=0.62, pale=0.14, wear=0.06, print=MUSTARD, stain="#5c5a1f")
linen = printed("Linen", "#ebe3d0", rough=0.8, dab=30, pale=0.6, yellow="#d6b569")
cotton = printed("Hearts", "#f1ebdf", pale=0.14, print=RED, stain="#b7a56c")
patch_cloth = printed("PatchCloth", "#7ea3b8", print=NAVY)
plush = printed("Plush", "#8f8d99", rough=0.95, dab=60, weave=0, relief=0.0016, pink="#e88f9c", white="#e6dcc4", sole="#4b4754", mud="#57562f")
bead = fabric("Bead", "#17141c", light="#5c5668", rough=0.18, weave=0, dab=60)
brass = fabric("Brass", "#c98f2c", light="#f3d083", dark="#6b4717", accent="#3f8d78", amount=0.34,
               rough=0.28, dab=60, weave=0, wear=0.3, metal=0.9, relief=0.0002, contrast=0.9)
hair_mat = fabric("Hair", "#4a342c", light="#7d5a48", dark="#241713", rough=0.4, dab=70, weave=0, wear=0.15)
card = printed("Card", "#f4eedf", rough=0.35, pale=0.12, wear=0.1, weave=0, relief=0.0002, band="#1f7f86", print=NAVY, photo="#ef6f3c", eyes="#fffdf5")
tooth = flesh("Teeth", "#d3b65c", light="#eedd9a", dark="#6e4d1c", flush="#6b3f1c", rough=0.25, dab=90, pores=0.0001)
slime = flesh("Slime", "#c3dba0", light="#f3ffd9", dark="#86a860", flush="#c3dba0", rough=0.06, dab=90, pores=0.0)
mole = flesh("Mole", "#8a3d2c", light="#c8735a", dark="#43201a", flush="#8a3d2c", rough=0.35, dab=80)
vein = flesh("Veins", "#8a4f93", light="#c07fae", dark="#4b2a63", flush="#a8405c", rough=0.33, dab=60)
cord = fabric("Cord", "#1f7f86", light="#63b8b4", rough=0.8, dab=80, weave=1600)

# --------------------------------------------------------------- flat cloth


class Strip:
    """A soft flat band along a line: points, the direction across at each, and half its width there. hollow: how much it bends round
    what it lies on, in 1/metres."""

    def __init__(self, line, sides, halves, thick, hollow=0.0):
        self.line = [V(p[:3]) for p in line]
        self.halves, self.thick, self.hollow = halves, thick, hollow if hasattr(hollow, "__len__") else [hollow] * len(line)
        self.parts, run = [], 0.0
        for i, (a, b) in enumerate(zip(self.line, self.line[1:])):
            way = b - a
            d = way.normalized()
            s = (V(sides[i]) + V(sides[i + 1])).normalized()
            s = (s - d * s.dot(d)).normalized()
            self.parts.append((np.array(a, "f4"), np.array(d, "f4"), np.array(s, "f4"), np.array(s.cross(d), "f4"), way.length, run))
            run += way.length
        self.length = run

    def _local(self, i, x, y, z):
        a, d, s, n, length, run = self.parts[i]
        x, y, z = x - a[0], y - a[1], z - a[2]
        w = x * d[0] + y * d[1] + z * d[2]
        t = np.clip(w / length, 0, 1)
        return t, w - t * length, x * s[0] + y * s[1] + z * s[2], x * n[0] + y * n[1] + z * n[2]

    def lay(self, clay, melt=0.003):
        for i in range(len(self.parts)):
            h0, h1, k = self.halves[i], self.halves[i + 1], (self.hollow[i] + self.hollow[i + 1]) / 2

            def distance(x, y, z, i=i, h0=h0, h1=h1, k=k):
                t, past, u, v = self._local(i, x, y, z)
                over = np.maximum(np.abs(u) - (h0 + (h1 - h0) * t), 0)
                return np.sqrt(over ** 2 + past ** 2 + (v + k * u * u) ** 2) - self.thick
            a, b, s = np.array(self.line[i]), np.array(self.line[i + 1]), self.parts[i][2]
            ends = np.array([a - s * h0, a + s * h0, b - s * h1, b + s * h1])
            pad = self.thick + k * max(h0, h1) ** 2
            clay.add((ends.min(0) - pad, ends.max(0) + pad, distance), melt)
        return clay

    def where(self, p):
        """For points: how far along the band they are, and how far across."""
        best, along_, across = np.full(len(p), 1e9, "f4"), np.zeros(len(p), "f4"), np.zeros(len(p), "f4")
        for i in range(len(self.parts)):
            t, past, u, v = self._local(i, *p.T)
            far = past ** 2 + v ** 2 + np.maximum(np.abs(u) - 0.08, 0) ** 2
            closer = far < best
            best[closer], across[closer] = far[closer], u[closer]
            along_[closer] = self.parts[i][5] + t[closer] * self.parts[i][4]
        return along_, across


def evenly(line, step):
    """The same line with points at even distances."""
    p = np.array([tuple(q)[:3] for q in line], "f4")
    run = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))))
    at_ = np.linspace(0, run[-1], max(2, round(run[-1] / step) + 1))
    return np.stack([np.interp(at_, run, p[:, i]) for i in range(3)], 1)


def soften(line, times=3):
    """Cloth does not follow every wrinkle."""
    p = np.array(line, "f4")
    for _ in range(times):
        p[1:-1] = p[1:-1] * 0.5 + (p[:-2] + p[2:]) * 0.25
    return p


def rest_on(line, clays, lift):
    """Moves points that lie too deep out of the clays."""
    out = []
    for p in line:
        p = V(p)
        for _ in range(4):
            deep, clay = min(((float(c.distance(np.array([p], "f4"))[0]), c) for c in clays), key=lambda one: one[0])
            if deep >= lift - 0.0002:
                break
            p = p + outward(clay, p) * (lift - deep)
        out.append(p)
    return out


def frame(t):
    """A place on the neck: point, way up the neck, front, his left."""
    p, way, _ = who.neck_at(t)
    return p, way, who.neck_side(t, 0), who.neck_side(t, 90)


def degrees_of(right, out, up):
    """Turns the axes of a block into the three angles that the shapes want. Its front looks along out."""
    return [math.degrees(a) for a in Matrix((right, -out, up)).transposed().to_euler("XYZ")]


# --------------------------------------------------------- above the fog

TOP = who.collar - 0.040


def make_tie():
    line = []
    for t in np.linspace(TOP - 0.02, 0.06, 70):
        p, way, front, _ = frame(t)
        line.append(skin_point(skin, p, p + front, 0.0065, 0.20))
    foot, low = V(line[-1]), at["belly"].z + 0.05
    line += [skin_point(skin, (0, 0.02, z), (0.030 * k, -1, z - 0.05), 0.0070) for k, z in zip(np.linspace(0.1, 1, 12), np.linspace(foot.z - 0.02, low, 12))]
    line = np.array(rest_on(soften(evenly(line, 0.022), 6), [skin], 0.0060), "f4")
    sides, halves, hollow = [], [], []
    count = len(line)
    for i, p in enumerate(line):
        d = V(line[min(i + 1, count - 1)] - line[max(i - 1, 0)]).normalized()
        lean = 0.10 * math.sin(i * 0.23 + 0.5)
        front = X.cross(-d).normalized()
        sides.append((X - d * X.dot(d)).normalized() + front * lean)
        left = (count - 1 - i) * 0.022
        k = i / (count - 1)
        halves.append(min(0.020 + 0.006 * smoothstep(0.0, 0.2, k) + 0.036 * smoothstep(0.62, 0.97, k), 0.002 + left * 0.86))
        hollow.append(4.6 * (1 - smoothstep(0.55, 0.8, k)) + 1.2)
    strip = Strip(line, sides, halves, 0.0055, hollow)
    low_, high_ = line.min(0) - 0.09, line.max(0) + 0.09
    clay = Clay(low_, high_, 0.0027)
    strip.lay(clay)
    clay.cut(rope([line[i] + np.array(X.cross(V(line[0] - line[1]).normalized())) * 0.007 for i in range(0, 6)], 0.003, 1), 0.012)       # the dimple
    clay.folds(16, 0.0035, 8, (0.6, 0.6, 1.5))

    def stripes(p):
        s, u = strip.where(p)
        phase = (s + u * 0.9) / 0.118
        wide = np.abs((phase % 1) - 0.5) - 0.20
        slim = np.abs(((phase + 0.5) % 1) - 0.5) - 0.035
        return 0.5 - np.minimum(wide, slim) * 14
    def soup(p):
        """What the planet is called after, and it does not wash out."""
        s, u = strip.where(p)
        spots = ((0.60, 0.012, 0.022), (0.635, -0.010, 0.012), (0.80, -0.020, 0.030), (0.845, 0.014, 0.016), (0.24, 0.006, 0.015), (0.93, 0.020, 0.020))
        rough = noise(*p.T, 70, 3) * 0.009 + noise(*p.T, 190, 4) * 0.004 - 0.004
        return 0.5 + (np.max([r - np.hypot(s - k * strip.length, u - v) for k, v, r in spots], 0) + rough) * 120
    tie = Piece("Tie", clay, tie_cloth, 1300, masks={"print": stripes, "stain": soup}, only=[f"tie{i}" for i in range(1, 9)], thin=True)
    joints = [line[round(k)] for k in np.linspace(0, count - 1, 9)]
    return tie, chain("tie", joints, "neck8", 0.06), line


tie, tie_bones, tie_line = make_tie()


def make_collar():
    """Stiff, a size too large, yellow inside, and there is no shirt to go with it."""
    p, way, front, side = frame(TOP)
    clay = Clay(p - V((0.25,) * 3), p + V((0.25,) * 3), 0.0029)
    edge = []
    for a in np.linspace(12, 348, 220):
        near_front, lopsided = min(a, 360 - a), 1.06 if a < 180 else 0.94
        out = who.neck_side(TOP, a)
        foot = V(who.round_neck(TOP, a, 0.010))
        high = foot + way * (0.034 + 0.007 * math.cos(math.radians(a * 2))) + out * 0.005
        clay.add(limb(foot - way * 0.012, 0.0046, high, 0.0058), 0.001)                                          # the band, and what is turned down over it
        drop = float(np.interp(near_front, (12, 33, 72, 180), (0.026, 0.150 * lopsided, 0.060, 0.046)))
        off = 0.036 * float(np.interp(near_front, (12, 33, 72, 180), (0.40, 1.0, 0.75, 0.60)))
        bulge, low = high - way * drop * 0.30 + out * (off * 0.7 + 0.004), high - way * drop + out * off
        clay.add(limb(high, 0.0066, bulge, 0.0052), 0.002).add(limb(bulge, 0.0052, low, 0.0046), 0.002)
        edge.append(low + way * 0.011 + out * 0.0030)
    clay.uneven(9, 0.006, 3)
    fine = clay.copy().carve([edge], 0.0013, 0.004)
    inside = lambda p: 0.5 + (0.0175 - who.clays["neck"].distance(p)) * 120
    return Piece("Collar", clay, linen, 640, fine=fine, masks={"yellow": inside}, only=["neck7", "neck8", "head"], thin=True), V(who.round_neck(TOP, 0, 0.0))


collar, knot_at = make_collar()


def make_knot():
    """Fat, and never quite straight."""
    _, way, front, side = frame(TOP)
    k, lean = knot_at + front * 0.030 + way * 0.002 + side * 0.006, math.radians(13)
    way, side = way * math.cos(lean) + side * math.sin(lean), side * math.cos(lean) - way * math.sin(lean)
    clay = Clay(k - V((0.095,) * 3), k + V((0.095,) * 3), 0.0020)
    for w in np.linspace(-1, 1, 11):
        clay.add(limb(k + way * 0.028 + side * w * 0.038 + front * (0.004 - 0.010 * w * w), 0.0205, k - way * 0.040 + side * (w * 0.018 + 0.002), 0.0150),
                 0.010)
    fine = clay.copy()
    for shift_ in (-0.014, 0.014):
        fine.cut(rope([k + side * (-0.050 + 0.033 * i) + way * (0.026 - 0.019 * i + shift_) + front * (0.021 - 0.007 * abs(i - 1.5)) for i in range(4)],
                      0.0022, 4), 0.008)

    def stripes(p_):
        q = p_ - np.array(k)
        phase = (q @ np.array(side) * 0.9 - q @ np.array(way) * 0.55) / 0.060
        return 0.5 - (np.abs((phase % 1) - 0.5) - 0.22) * 12
    return Piece("Knot", clay, tie_cloth, 340, masks={"print": stripes}, fine=fine, only=["neck7", "neck8", "head"])


knot = make_knot()

bulk = head.copy()                                                               # the head with its eyes, to lay things round it
for c, r in who.eyes.values():
    bulk.add(ball(c, r * 1.15))
MID = V(at["face"])


def make_glasses():
    """Half-moons: flat above, round below. They hang on his lower lids."""
    clay = Clay(MID - V((0.25, 0.20, 0.22)), MID + V((0.25, 0.30, 0.14)), 0.0022)
    ends = {}
    for side_, (c, r) in who.eyes.items():
        s, lean = (-1 if side_ == ".R" else 1), math.radians(24)
        out = V((s * 0.10, -math.cos(lean), -math.sin(lean))).normalized()
        right = (X - out * out.x).normalized()
        up = out.cross(right) * -1 if out.cross(right).z < 0 else out.cross(right)
        q = c + out * (r * 1.17 + 0.007) + right * (-s * 0.006) - up * (0.025 if s < 0 else 0.031)
        size = 0.056 if s < 0 else 0.060
        half = [q + right * (size * math.cos(a)) + up * (size * 0.95 * math.sin(a) + 0.012) for a in np.linspace(math.pi, math.tau, 17)]
        clay.add(rope(half, 0.0050, 1))
        clay.add(rope([half[0], q + up * 0.0135, half[-1]], 0.0050, 4))
        ends[side_] = (half[0], half[-1], up)
    a, b = ends[".R"][1], ends[".L"][0]
    clay.add(rope([a, a + (b - a) * 0.3 + V((0, -0.006, 0.012)), a + (b - a) * 0.7 + V((0, -0.006, 0.012)), b], 0.0048, 4), 0.002)
    for side_, k in ((".R", 0), (".L", 1)):
        s = -1 if k == 0 else 1
        start, c, ear = ends[side_][k], who.eyes[side_][0], V(at["ear" + side_])
        rise = ear.z + 0.020 - start.z                                            # from the lens up to the ear, and down behind it
        arm_line = [start, *[skin_point([bulk], (c.x * 0.4, y, z), (c.x * 0.4 + s, y, z), 0.0045) for y, z in
                             ((c.y - 0.010, start.z + rise * 0.12), (c.y + 0.035, start.z + rise * 0.45), (c.y + 0.080, start.z + rise * 0.85),
                              (ear.y - 0.004, ear.z + 0.022),
                              (ear.y + 0.022, ear.z + 0.010), (ear.y + 0.032, ear.z - 0.018))]]
        clay.add(rope([start, *rest_on(soften(evenly(arm_line, 0.008), 5)[1:], [bulk], 0.0045)], 0.0036, 1), 0.002)
    return Piece("Glasses", clay, brass, 640, bone="glasses", thin=True)


glasses = make_glasses()


def make_hair():
    """Three hairs, parted above his right ear and combed over the crown to his left brow. The last one never stays down."""
    middle, pieces, bones = (V(at["ear.R"]) + V(at["ear.L"])) / 2, [], {}
    over = ((-1.00, 0.12, 0.42), (-0.86, 0.06, 0.85), (-0.40, 0.00, 1.25), (0.10, -0.06, 1.35), (0.55, -0.22, 1.10), (0.84, -0.46, 0.80), (0.98, -0.62, 0.52))
    for k, (back, rise, count) in enumerate(((-0.30, 0.010, 7), (0.04, 0.016, 7), (0.38, 0.014, 5)), 1):
        line = []
        for i, (x, y, z) in enumerate(over[:count]):
            high = rise * math.sin(math.pi * min(i / 5, 1)) + 0.003
            line.append(V(skin_point([bulk, skin], middle, middle + V((x, y + back * (1 - 0.5 * abs(x)), z)), high, 0.5)))
        if k == 3:
            line += [line[-1] + V((0.040, -0.012, 0.014)), line[-1] + V((0.066, -0.010, 0.060)), line[-1] + V((0.058, 0.010, 0.108))]
        radii = np.interp(np.linspace(0, 1, len(line)), (0, 0.2, 0.7, 1), (0.0072, 0.0068, 0.0056, 0.0022))
        line = curve([(*p, r) for p, r in zip(line, radii)], 7)
        clay = Clay(line[:, :3].min(0) - 0.02, line[:, :3].max(0) + 0.02, 0.0021)
        clay.add(rope([tuple(p) for p in line], 0, 1), 0.002).add(ball(line[0][:3], (0.012, 0.012, 0.010)), 0.006)
        pieces.append(Piece(f"Hair{k}", clay, hair_mat, 110, only=["head", f"hair{k}"]))
        bones[f"hair{k}"] = Bone(line[len(line) * 5 // 9][:3], line[-1][:3], "head", 0.03, (0, -1, 0), soft=0.03)
    return pieces, bones


hair, hair_bones = make_hair()

def make_badge():
    """His name on a string round the foot of his neck. The string lies over the tie."""
    spot = V(skin_point([body], (0.02, 0.0, 0.65), (0.66, -1, 0.65), 0.013))
    out = (outward(body, spot) + V((0, -0.4, 0.1))).normalized()
    up = (V((0.10, 0, 1)) - out * V((0.10, 0, 1)).dot(out)).normalized()
    right = up.cross(out) * -1 if up.cross(out).x < 0 else up.cross(out)
    wide, high = 0.136, 0.092
    clay = Clay(spot - V((0.10,) * 3), spot + V((0.10,) * 3), 0.0016)
    clay.add(block(spot, (wide, 0.009, high), 0.004, degrees_of(right, out, up)))
    clip_at = spot + up * (high / 2 + 0.006)
    clay.cut(block(spot + up * (high / 2 - 0.009), (0.022, 0.03, 0.006), 0.0025, degrees_of(right, out, up)), 0.001)
    local = lambda p: ((p - np.array(spot)) @ np.array(right), (p - np.array(spot)) @ np.array(up))
    box = lambda p, u0, v0, half, tall: np.minimum(half - np.abs(local(p)[0] - u0), tall - np.abs(local(p)[1] - v0))

    def band(p):
        return 0.5 + (local(p)[1] - 0.018) * 200

    def photo(p):
        """His portrait: two eyes on a neck."""
        u, v = local(p)
        return 0.5 + np.maximum(0.0165 - np.sqrt((u + 0.043) ** 2 + (v + 0.004) ** 2), box(p, -0.043, -0.028, 0.0070, 0.022)) * 200

    def eyes_(p):
        u, v = local(p)
        return 0.5 + np.maximum(0.0066 - np.sqrt((u + 0.0500) ** 2 + (v + 0.002) ** 2), 0.0076 - np.sqrt((u + 0.0360) ** 2 + (v + 0.002) ** 2)) * 200

    def name_(p):
        u, v = local(p)
        dots = np.maximum(0.0030 - np.sqrt((u + 0.0490) ** 2 + (v + 0.003) ** 2), 0.0032 - np.sqrt((u + 0.0365) ** 2 + (v + 0.003) ** 2))
        return 0.5 + np.maximum(np.maximum(box(p, 0.020, -0.002, 0.036, 0.0075), box(p, 0.012, -0.025, 0.028, 0.0035)), dots) * 200
    badge = Piece("Badge", clay, card, 140, masks={"band": band, "photo": photo, "eyes": eyes_, "print": name_}, bone="badge")
    right_side = [(0.0, 0.16, 0.910), (-0.10, 0.11, 0.900), (-0.14, 0.0, 0.875), (-0.11, -0.12, 0.83), (-0.02, -0.20, 0.775), (0.07, -0.24, 0.735)]
    left_side = [(0.0, 0.16, 0.910), (0.10, 0.11, 0.900), (0.135, 0.0, 0.875), (0.16, -0.12, 0.81)]
    string = Clay((-0.28, -0.38, 0.60), (0.30, 0.28, 1.02), 0.0027)
    for path in (right_side, left_side):
        line = [skin_point(skin, (0, 0.02, q[2] - 0.02), q, 0.004) for q in curve(path, 5)[:-1]]                # one side goes under the tie
        string.add(rope(rest_on(soften(evenly([*line, clip_at], 0.012), 4), [skin], 0.0035), 0.0050, 1), 0.001)
    clip = Clay(clip_at - V((0.03,) * 3), clip_at + V((0.03,) * 3), 0.0013)
    clip.add(ring(clip_at - up * 0.006, right, 0.010, 0.0026, 16)).add(ball(clip_at + up * 0.006, 0.0068), 0.002)
    return [badge, Piece("String", string, cord, 320, only=["neck1", "hips", "belly"]), Piece("Clip", clip, brass, 90, bone="badge")], \
        {"badge": Bone(clip_at, spot - up * high / 2, "belly", 0.05, (0, -1, 0))}


badge, badge_bones = make_badge()

# --------------------------------------------------------- below the fog

WAIST = V(at["waist"])


def belt_height(y):
    """Pulled up at the back, and slid down in front, where the belly lies on it."""
    return WAIST.z + 0.050 + 0.47 * (y - WAIST.y)


def heart(p, spot, out, size, spin):
    """1 inside a heart on the cloth, a half on its edge."""
    up = V((math.sin(spin), 0, math.cos(spin)))
    up = (up - out * up.dot(out)).normalized()
    right = up.cross(out)
    q = p - np.array(spot, "f4")
    close = np.linalg.norm(q, axis=1) < size * 2
    value = np.zeros(len(p), "f4")
    x, y = q[close] @ np.array(right, "f4") / size, q[close] @ np.array(up, "f4") / size
    value[close] = 0.5 + size * 90 * (1 - np.sqrt(x ** 2 + (1.22 * y + 0.16 - 0.75 * np.sqrt(np.abs(x))) ** 2))
    return value


def make_shorts():
    """Boxer shorts like two bells, with hearts, and a patch on the seat."""
    clay = Clay((-0.37, -0.42, 0.17), (0.37, 0.36, 0.70), 0.0038)
    x, y, z = np.broadcast_arrays(*clay.grid())
    points = np.stack([a.ravel() for a in (x, y, z)], 1)
    clay.d = (np.concatenate([body.distance(points[i:i + 1000000]) for i in range(0, len(points), 1000000)]).reshape(clay.count) - 0.013).astype("f4")
    clay.add(ball((0, 0.080, WAIST.z - 0.03), (0.205, 0.165, 0.130)), 0.06)                # the seat hangs
    clay.folds(9, 0.014, 12, (0.8, 0.8, 0.7)).folds(20, 0.005, 15, (1, 1, 0.5))
    hems = []
    for s, drop in ((-1, 0.226), (1, 0.208)):
        a, b = V((s * 0.100, 0.0, WAIST.z - 0.03)), V((s * 0.170, -0.030, WAIST.z - drop))
        d = (b - a).normalized()
        down, round_ = (x - b.x) * d.x + (y - b.y) * d.y + (z - b.z) * d.z, np.arctan2(x - b.x, -(y - b.y))
        bell = limb(a, 0.094, b + d * 0.05, 0.150)[2](x, y, z) + np.sin(round_ * 5 + 1.3 * s) * 0.010 * smoothstep(-0.17, 0.0, down)
        bell = bell - 0.0045 * np.exp(-((down + 0.006) / 0.013) ** 2) + 0.0030 * np.exp(-((down + 0.029) / 0.005) ** 2)            # a hem
        clay.d = sculpt._melt(clay.d, bell.astype("f4"), 0.05)
        hems.append((b, d))
    hollow = np.maximum(clay.d + 0.0115, z - (WAIST.z - 0.125))
    for b, d in hems:
        clay.cut(both(half_space(b, -d), limb(b + d * 0.05, 0.19, b + d * 0.25, 0.19)), 0.003)
    clay.d = -sculpt._melt(-clay.d, hollow.astype("f4"), 0.004)
    around, top = np.arctan2(x, -y), belt_height(y)
    clay.d = clay.d + 0.0045 * np.sin(around * 30 + 2 * np.sin(around * 3)) * np.exp(-((z - top + 0.05) / 0.035) ** 2).astype("f4")           # gathered
    clay.d = np.maximum(clay.d, (z - top) * 0.90)
    band_line = []
    for a in np.linspace(0, math.tau, 64, False):
        way = V((math.sin(a), -math.cos(a), 0))
        best = None
        for _ in range(4):
            h = belt_height(best.y if best else WAIST.y + way.y * 0.18)
            best = V(skin_point([body], (WAIST.x, WAIST.y, h), V((WAIST.x, WAIST.y, h)) + way, 0.012))
        band_line.append(best)
    belt = clay.blank()
    ringed = band_line + band_line[:1]
    Strip(ringed, [V((0, 0.25, 1))] * len(ringed), [0.018] * len(ringed), 0.0070).lay(belt)
    belt.d = belt.d + 0.0020 * np.sin(around * 54).astype("f4")
    clay.merge(belt, 0.004)
    patch_at = V(skin_point([clay], (-0.05, 0.05, WAIST.z + 0.01), (-0.24, 0.60, WAIST.z + 0.01), 0.002))
    places, rng = [], np.random.default_rng(7)
    wanted = [(hems[k][0] - hems[k][1] * up_, turn_) for k, up_,
              turn_ in ((0, 0.085, -6), (0, 0.090, -100), (0, 0.085, 168), (1, 0.080, 14), (1, 0.085, 104), (1, 0.085, 190))]
    spots = [skin_point([clay], m, m + V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))) for m, a in wanted]
    spots += list(scatter(clay, 60, 5, lambda p: p[:, 2] < belt_height(p[:, 1]) - 0.060))
    for p in spots:
        if np.linalg.norm(np.array(p) - np.array(patch_at)) > 0.085 and all(np.linalg.norm(np.array(p) - np.array(q[0])) > 0.108 for q in places):
            places.append((V(p), outward(clay, p, 0.012), rng.uniform(0.031, 0.037), rng.uniform(-0.4, 0.4)))

    def red(p):
        """Hearts, and a line round the elastic."""
        line = (0.0042 - np.abs(p[:, 2] - belt_height(p[:, 1]) - 0.001)) * 100 - 60 * np.maximum(belt.distance(p) - 0.004, 0)
        return np.maximum(np.max([heart(p, *place) for place in places], 0), 0.5 + line)
    def grime(p):
        low = np.min([np.abs((p - np.array(b)) @ np.array(d)) + 9 * (np.sign(p[:, 0]) != np.sign(b.x)) for b, d in hems], 0)
        sweat = np.where(belt.distance(p) < 0.005, noise(*p.T, 16, 21) + noise(*p.T, 50, 22) * 0.4 - 0.12, -1)                # the elastic has seen summers
        return 0.5 + np.maximum((0.012 - low + noise(*p.T, 45, 8) * 0.012 + noise(*p.T, 120, 9) * 0.005) * 90, sweat * 2)
    out = outward(clay, patch_at, 0.012)
    up = (V((0.25, 0, 1)) - out * V((0.25, 0, 1)).dot(out)).normalized()
    right = up.cross(out)
    patch = Clay(patch_at - V((0.07,) * 3), patch_at + V((0.07,) * 3), 0.0021)
    q = np.stack([a.ravel() for a in np.broadcast_arrays(*patch.grid())], 1)
    u, v = (q - np.array(patch_at)) @ np.array(right), (q - np.array(patch_at)) @ np.array(up)
    square = (np.maximum(np.abs(u), 0) ** 6 + np.abs(v) ** 6) ** (1 / 6) - 0.037
    patch.d = np.maximum(np.abs(clay.distance(q) - 0.0015) - 0.0052, square).reshape(patch.count).astype("f4")

    def stitches(p):
        u, v = (p - np.array(patch_at)) @ np.array(right), (p - np.array(patch_at)) @ np.array(up)
        edge = (np.abs(u) ** 6 + np.abs(v) ** 6) ** (1 / 6) - 0.030
        dash = np.where(np.abs(u) > np.abs(v), v, u) % 0.0125
        return 0.5 + np.minimum(0.0016 - np.abs(edge), 0.0036 - np.abs(dash - 0.006)) * 250
    who.under.append((clay, 0.010))
    holders = ["hips", "belly", "thigh.R", "thigh.L"]
    return [Piece("Shorts", clay, cotton, 1800, masks={"print": red, "stain": grime}, only=holders, thin=True),
            Piece("Patch", patch, patch_cloth, 110, masks={"print": stitches}, only=holders, thin=True)]


shorts = make_shorts()


def make_slipper():
    """A bunny that has seen better days: one ear has given up, one eye is only a cross of thread."""
    heel, tip = V(who.bones["foot.L"].head), V(who.bones["foot.L"].tail)
    ahead = V((tip.x - heel.x, tip.y - heel.y, 0)).normalized()
    beside = V((-ahead.y, ahead.x, 0))                                             # to his left
    base = V((heel.x, heel.y, who.lift)) + ahead * 0.075
    at_ = lambda x, y, z: base + beside * x - ahead * y + V((0, 0, z))               # as if the foot pointed straight ahead
    spin = (0, 0, math.degrees(math.atan2(beside.y, beside.x)))
    tilted = lambda x, z=0: (x, 0, spin[2] + z)
    clay = Clay(base + V((-0.22, -0.28, -0.004)), base + V((0.24, 0.27, 0.42)), 0.0034)
    clay.add(ball(at_(0, -0.105, 0.070), (0.108, 0.128, 0.094), spin)).add(ball(at_(0, 0.060, 0.045), (0.090, 0.130, 0.060), spin), 0.07)
    clay.add(ball(at_(0, -0.080, 0.020), (0.114, 0.152, 0.032), spin), 0.02).add(ball(at_(0, 0.080, 0.020), (0.094, 0.122, 0.030), spin), 0.02)
    clay.add(block(at_(0.002, -0.232, 0.036), (0.032, 0.014, 0.036), 0.005, spin),
             0.002).cut(limb(at_(0.002, -0.243, 0.01), 0.0022, at_(0.002, -0.243, 0.05), 0.0022), 0.003)
    for s in (-1, 1):
        clay.add(ball(at_(s * 0.033, -0.208, 0.064), (0.039, 0.036, 0.032), spin), 0.010)                     # its cheeks
    clay.add(ball(at_(0, -0.240, 0.090), (0.020, 0.014, 0.014), spin), 0.003)                                   # and nose
    for toe in at["toes.L"]:
        clay.add(ball(V(toe) + V((0, 0, 0.012)), 0.050), 0.05)
    clay.cut(half_space((0, 0, who.lift), (0, 0, 1)), 0.004)
    hole = V((heel.x, heel.y, who.lift + 0.105))
    clay.cut(ball(hole, (0.055, 0.068, 0.062), spin), 0.01)
    clay.add(ring(hole + V((0, 0, -0.008)), -ahead * 0.3 + V((0, 0, 1)), (0.064, 0.074), 0.0175, 24), 0.010)
    clay.add(ball(at_(0, 0.200, 0.066), 0.036), 0.008)
    ears = []
    for s, points, halves in (
            (1, [(0.048, -0.090, 0.140), (0.062, -0.104, 0.200), (0.078, -0.110, 0.260), (0.084, -0.130, 0.312), (0.072, -0.168, 0.332)],
             (0.020, 0.033, 0.039, 0.031, 0.010)),
            (-1, [(-0.048, -0.090, 0.140), (-0.082, -0.094, 0.208), (-0.130, -0.108, 0.206), (-0.154, -0.130, 0.142), (-0.150, -0.152, 0.078)],
             (0.020, 0.034, 0.040, 0.034, 0.011))):
        line = curve([(*at_(*p), h) for p, h in zip(points, halves)], 5)
        across = beside if s > 0 else (ahead - beside * 0.35).normalized()
        strip = Strip(line[:, :3], [across] * len(line), line[:, 3], 0.0100, 0)
        strip.lay(clay, 0.006)
        ears.append((strip, [at_(*p) for p in points]))
    clay.uneven(22, 0.006, 4)
    fine = clay.copy()
    fine.uneven(90, 0.0045, 6, 2, (1, 1, 0.6)).folds(70, 0.0016, 9, (1, 1, 0.5))
    nose, tail, rim = at_(0, -0.248, 0.092), at_(0, 0.205, 0.066), hole + V((0, 0, -0.008))

    def pink(p):
        out = 0.5 + (0.021 - np.linalg.norm((p - np.array(nose)) * (1, 1, 1.25), axis=1)) * 150
        for (strip, _), front in zip(ears, (1, 1)):
            s, u = strip.where(p)
            i = np.clip((s / strip.length * (len(strip.parts) - 1)).astype(int), 0, len(strip.parts) - 1)
            normal, start = np.array([part[3] for part in strip.parts])[i], np.array([part[0] for part in strip.parts])[i]
            inner = np.einsum("ij,ij->i", p - start, normal) * front > 0.001
            inside = np.interp(s, np.linspace(0, strip.length, len(strip.halves)), strip.halves) * 0.62 - np.abs(u)
            out = np.maximum(out, np.where(inner & (s > 0.025) & (np.linalg.norm(p - start, axis=1) < 0.06), 0.5 + inside * 120, 0))
        return out

    def white(p):
        q = p - np.array(rim)
        fluff = (0.0225 - np.sqrt((np.linalg.norm(q[:, :2], axis=1) - 0.069) ** 2 + q[:, 2] ** 2)) * 100
        jowls = np.max([0.037 - np.linalg.norm(p - np.array(at_(s * 0.033, -0.212, 0.060)), axis=1) for s in (-1,
                                                            1)] + [0.024 - np.linalg.norm(p - np.array(at_(0.002, -0.236, 0.032)), axis=1)], 0)
        return 0.5 + np.maximum(np.maximum(0.041 - np.linalg.norm(p - np.array(tail), axis=1), jowls) * 100, fluff)
    def mud(p):
        return 0.5 + (who.lift + 0.030 - p[:, 2] + noise(*p.T, 26, 11) * 0.022 + noise(*p.T, 80, 12) * 0.010) * 90
    slipper = Piece("Slipper", clay, plush, 1250, masks={"pink": pink, "white": white, "mud": mud,
                                                         "sole": lambda p: 0.5 + (0.013 + who.lift - p[:, 2]) * 200}, fine=fine,
                    only=["foot.L", "bunnya1", "bunnya2", "bunnyb1", "bunnyb2"], thin=True)
    who.under.append((clay, 0.012))
    face = []
    for name, s in (("Button", -1), ("Cross", 1)):
        p = V(skin_point([clay], at_(0, -0.09, 0.06), at_(s * 0.052, -0.190, 0.150), 0.001 if s < 0 else 0.004))
        one = Clay(p - V((0.03,) * 3), p + V((0.03,) * 3), 0.0016)
        if s < 0:
            one.add(ball(p, 0.0165))
        else:
            out = outward(clay, p, 0.01)
            high = (V((0, 0, 1)) - out * out.z).normalized()
            wide = high.cross(out)
            for d in (-1, 1):
                one.add(limb(p - wide * 0.016 - high * 0.016 * d, 0.0040, p + wide * 0.016 + high * 0.016 * d, 0.0040))
        face.append(Piece("Bunny" + name, one, bead, 70, bone="foot.L"))
    bones = {}
    for key, (_, pts) in zip("ab", ears):
        bones.update(chain("bunny" + key, [pts[0], pts[2], pts[4]], "foot.L", 0.035))
    return [slipper, *face], bones


slipper, slipper_bones = make_slipper()

# ------------------------------------------------- what thirty years of fog do


def loose(clay):
    """Keeps all parts of a clay, also those that do not touch each other."""
    clay.mesh = lambda name, smooth=0: sculpt.Clay.mesh(clay, name, smooth, biggest=False)
    return clay


def bristles(name, roots, size, voxel, faces, seed, **more):
    """Wiry hairs. roots: (point, direction); size: (shortest, longest, thickness)."""
    rng, lines = np.random.default_rng(seed), []
    for p, way in roots:
        p, way = V(p), V(way).normalized()
        bend, long = V(rng.normal(0, 0.6, 3)) + V((0, 0, -0.35)), rng.uniform(size[0], size[1])
        q = p + way * long * 0.45 + bend * long * 0.10
        lines.append([(*(p - way * 0.004), size[2] * 1.25), (*q, size[2]), (*(q + way * long * 0.25 + bend * long * 0.38), size[2] * 0.8),
                      (*(q + way * long * 0.15 + bend * long * 0.75), size[2] * 0.45)])
    ends = np.array([q[:3] for line in lines for q in line])
    clay = Clay(ends.min(0) - 0.012, ends.max(0) + 0.012, voxel)
    for line in lines:
        clay.add(rope(line, 0, 4))
    return Piece(name, loose(clay), hair_mat, faces, thin=True, **more)


def make_ugly():
    F, out = who.FACE, []
    edge = lambda x: -0.124 - 9 * x * x - 0.07 * x                                 # the line of his mouth, as in fogglers.py
    uppers, lower = Clay(F + V((-0.05, -0.16, -0.18)), F + V((0.06, -0.05, -0.09)), 0.0013), Clay(F + V((-0.05, -0.16, -0.19)), F + V((0.06, -0.05, -0.10)),
                                                            0.0013)
    for x, long, wide, lean in ((-0.017, 0.016, 0.0062, -0.003), (0.009, 0.030, 0.0078, 0.004)):
        uppers.add(limb(F + V((x, -0.104, edge(x) + 0.006)), wide, F + V((x + lean, -0.114, edge(x) + 0.006 - long)), wide * 0.72), 0.002)
    lower.add(limb(F + V((0.030, -0.088, edge(0.03) - 0.022)), 0.0064, F + V((0.036, -0.106, edge(0.03) - 0.002)), 0.0042), 0.002)
    roots = lambda p: smoothstep(-0.006, 0.006, p[:, 2] - F.z + 0.124)
    out += [Piece("Teeth", loose(uppers), tooth, 110, "Skin", {"flush": roots}, bone="head"),
            Piece("LowerTooth", lower, tooth, 50, "Skin", {"flush": lambda p: 1 - roots(p + np.array((0, 0, 0.014)))}, bone="jaw")]
    corner = V(skin_point(head, F + V((0.02, 0, -0.160)), F + V((0.046, -0.14, -0.163)), 0.001))
    drool = [(*(corner + V(d)), r) for d, r in (((-0.004, 0, 0.012), 0.0040), ((0, -0.002, -0.006), 0.0036), ((0.002, -0.004, -0.045), 0.0021),
                                                ((0.001, -0.004, -0.090), 0.0020),
                                                ((0.002, -0.005, -0.122), 0.0044), ((0.002, -0.005, -0.134), 0.0070))]
    spit = Clay(corner - V((0.02, 0.02, 0.15)), corner + V((0.02, 0.02, 0.03)), 0.0012)
    out.append(Piece("Drool", spit.add(rope(drool, 0, 5), 0.002), slime, 90, "Eye", bone="jaw"))
    wart_at = V(skin_point(head, F + V((0, 0, -0.105)), F + V((-0.085, -0.11, -0.108))))
    away = outward(head, wart_at, 0.012)
    wart = Clay(wart_at - V((0.025,) * 3), wart_at + V((0.025,) * 3), 0.0014)
    wart.add(ball(wart_at, 0.0115)).add(ball(wart_at + away * 0.007 + V((0.003, 0, 0.003)), 0.0070), 0.003).add(ball(wart_at + V((-0.008, 0, 0.007)), 0.0055),
                                                            0.003)
    out.append(Piece("Wart", wart, mole, 90, "Skin", bone="head"))
    rng, hairs = np.random.default_rng(3), [(wart_at + away * 0.011, away + V((0.3 * k, 0, 0.3))) for k in (-1, 0, 1)]
    for side, s in ((".R", -1), (".L", 1)):
        for _ in range(7):
            hairs.append((V(at["ear" + side]) + V((0, *rng.normal(0, 0.007, 2))), V((s, *rng.normal(-0.1, 0.5, 2)))))
    out.append(bristles("EarHair", hairs, (0.024, 0.052, 0.0020), 0.0014, 200, 5, bone="head"))
    curls, rng = [], np.random.default_rng(12)                                     # and round his navel, each with a will of its own
    for k in range(8):
        a, far = math.tau * (k + rng.uniform(-0.3, 0.3)) / 8, rng.uniform(0.036, 0.062)
        q = V((0.012 + math.cos(a) * far * 1.25, 0, V(at["belly"]).z - 0.016 + math.sin(a) * far))
        q = V(skin_point(skin, (q.x * 0.4, 0, q.z), (q.x, -1, q.z)))
        off = outward(skin, q, 0.012)
        by = (V((math.cos(a + 1.1), 0, math.sin(a + 1.1) - 0.5)) - off * V((math.cos(a + 1.1), 0, math.sin(a + 1.1) - 0.5)).dot(off)).normalized()
        size = rng.uniform(0.8, 1.35)
        curls.append([(*(q + (off * up_ + by * away_) * size), r) for up_, away_, r in
                      ((-0.004, 0, 0.0029), (0.012, 0.001, 0.0027), (0.023, 0.009, 0.0024), (0.021, 0.020, 0.0021), (0.011, 0.023, 0.0018),
                       (0.009, 0.015, 0.0012))])
    pts = np.array([q[:3] for line in curls for q in line])
    fuzz = Clay(pts.min(0) - 0.01, pts.max(0) + 0.01, 0.0015)
    for line in curls:
        fuzz.add(rope(line, 0, 4))
    out.append(Piece("BellyHair", loose(fuzz), hair_mat, 260, only=["belly", "hips"], thin=True))

    foot, leg = who.bones["foot.R"], who.clays["leg.R"]
    ahead = V((foot.tail.x - foot.head.x, foot.tail.y - foot.head.y, 0)).normalized()
    beside = V((-ahead.y, ahead.x, 0))
    toes = [V(t) for t in at["toes.R"]]
    nails = Clay(np.min(toes, 0) - 0.07, np.max(toes, 0) + 0.07, 0.0016)
    for toe, long in zip(toes, (0.024, 0.036, 0.016)):
        p = V(skin_point(leg, toe, toe + ahead * 0.55 + V((0, 0, 0.84)), 0.0))
        up = outward(leg, p, 0.01)
        on = (ahead - up * ahead.dot(up)).normalized()
        for w in np.linspace(-1, 1, 7):
            a, b = p + beside * w * 0.013 - up * (0.001 + 0.006 * w * w), \
                p + on * long * (1 - 0.25 * abs(w - 0.2)) + beside * w * 0.014 - up * (0.003 + 0.006 * w * w)
            nails.add(limb(a - on * 0.008, 0.0036, a.lerp(b, 0.6) + up * 0.002, 0.0044),
                      0.002).add(limb(a.lerp(b, 0.6) + up * 0.002, 0.0044, b - up * 0.006, 0.0040), 0.002)
    dirt = lambda p: smoothstep(0.018, 0.034, np.max([(p - np.array(t)) @ np.array(ahead) * (np.linalg.norm(p - np.array(t), axis=1) < 0.055) for t in toes],
                                                     0)) * 0.9
    out.append(Piece("Toenails", loose(nails), tooth, 180, "Skin", {"flush": dirt}, bone="foot.R", thin=True))

    for side, s, seed in ((".R", -1, 1), (".L", 1, 2)):                               # knots in the veins of his shins
        knee, ankle, rng = V(who.bones["shin" + side].head), V(who.bones["shin" + side].tail), np.random.default_rng(seed)
        leg, lines = who.clays["leg" + side], []
        for start, turn_, stop in ((0.02, -0.5, 0.95), (0.30, 0.9, 0.80), (0.45, 1.9, 0.90)):
            line = []
            for k in np.linspace(start, stop, 11):
                a, m = turn_ + 0.45 * math.sin(k * 15 + seed * 2 + turn_ * 3), knee.lerp(ankle, k)
                line.append((*skin_point(leg, m, m + V((math.sin(a) * s, -math.cos(a), 0)), 0.0005), rng.uniform(0.0034, 0.0062)))
            lines.append(line)
        pts = np.array([q[:3] for line in lines for q in line])
        net = Clay(pts.min(0) - 0.012, pts.max(0) + 0.012, 0.0019)
        for line in lines:
            net.add(rope(line, 0, 4), 0.004)
        net.add(rope([lines[0][5], lines[1][4]], 0, 3), 0.004).add(rope([lines[1][5], lines[2][4]], 0, 3), 0.004)
        out.append(Piece("Veins" + side, loose(net), vein, 200, "Skin", only=["thigh" + side, "shin" + side, "foot" + side], thin=True))
    return out


def make_worm():
    """Something from the soup. It has lived on his tie since last week."""
    k = len(tie_line) * 69 // 100
    crawl = [tie_line[k + j] + np.array((dx, 0, 0)) for j, dx in ((5, 0.016), (4, 0.022), (3, 0.006), (3, -0.016), (1, -0.022), (0, -0.004), (-1, 0.012))]
    line = [V(skin_point(tie.clay, (q[0], q[1] + 0.05, q[2]), (q[0], q[1] - 1, q[2]), 0.0050, 0.2)) for q in crawl]
    out = V((0.1, -1, 0.25)).normalized()
    line += [line[-1] + out * 0.012 + V((0.006, 0, 0.012)), line[-1] + out * 0.030 + V((0.008, 0, 0.022))]
    line = curve([(*q, r) for q, r in zip(line, (0.0030, 0.0058, 0.0070, 0.0076, 0.0078, 0.0076, 0.0074, 0.0076, 0.0092))], 5)
    clay = Clay(line[:, :3].min(0) - 0.02, line[:, :3].max(0) + 0.02, 0.0016)
    clay.add(rope([tuple(q) for q in line], 0, 1), 0.002)
    fine = clay.copy()
    for q, way in zip(line[2:-3:2], np.gradient(line[:, :3], axis=0)[2:-3:2]):
        fine.cut(ring(q[:3], way, float(q[3]) + 0.0006, 0.0008, 12), 0.003)
    tip = V(line[-1][:3])
    beads = Clay(tip - V((0.02,) * 3), tip + V((0.02,) * 3), 0.0009)
    for s, r in ((-1, 0.0034), (1, 0.0027)):
        beads.add(ball(tip + out * 0.0072 + V((s * 0.0045, 0, 0.0040)), r))
    bone = Bone(line[-16][:3], line[-1][:3], "tie6", 0.02, (0, 0, 1), soft=0.012)
    pale = flesh("WormSkin", "#e6c79a", light="#fff3cf", dark="#a8734a", flush="#d77f78", rough=0.22, dab=80)
    return [Piece("Worm", clay, pale, 130, "Skin", {"flush": near((tip, 0.03))}, fine=fine, only=["tie5", "tie6", "tie7", "worm"]),
            Piece("WormEyes", loose(beads), bead, 40, bone="worm")], {"worm": bone}


worm, worm_bones = make_worm()
who.add(*make_ugly(), *worm)
who.add(tie, collar, knot, glasses, *hair, *badge, *shorts, *slipper)
for more in (tie_bones, worm_bones, hair_bones, badge_bones, slipper_bones, {"glasses": Bone(MID, MID + V((0, -0.1, 0)), "head", 0.1)}):
    who.bones.update(more)
who.finish("foggler_wendell", more_views={"bust": ((0.12, -1, 0.0), (0.0, -0.1, 2.16), 0.80),
                                          "foot": ((0.5, -1, 0.35), V(who.bones["foot.L"].head) + V((0, -0.08, 0.08)), 0.55), "hair": ((0.3, -1, 0.5),
                                                            at["crown"], 0.5), "badge": ((0.35, -1, 0.1), (0.03, -0.2, 0.68), 0.5)})
