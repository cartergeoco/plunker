"""Puff, the little one of the Gustlings: mostly loose skin, so the wind took him. He flies like a kite, tied to a brick, and loves it.
The brick stands on the ground at the origin. Puff hangs in the wind above and to the left of it: a head too large for him, limbs like sticks,
and between them a sail of his own veiny skin."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from gustlings import *

kit.reset()

# ------------------------------------------------------------------- colours

leather = fabric("Leather", "#8a4f2c", light="#c08148", dark="#41200f", rough=0.5, dab=34, weave=0, wear=0.8, relief=0.0009, contrast=1.0)
brass = fabric("Brass", "#c8963c", light="#f8dfa0", dark="#6a471c", rough=0.3, dab=60, weave=0, wear=1.0, metal=0.9, relief=0.0004)
wool = fabric("Scarf", "#c3201c", light="#e2452f", dark="#75101f", rough=0.9, dab=30, weave=1100, wear=0.3, contrast=0.8, relief=0.0008)
hemp = fabric("Rope", "#cfae6c", light="#f2e2b4", dark="#70502a", rough=0.9, dab=70, weave=0, contrast=1.5)
grey = fabric("Brick", "#84868f", light="#b6b9c0", dark="#40424b", accent="#6c6a55", rough=0.92, dab=20, weave=0, wear=0.7, amount=0.3, relief=0.0022,
              contrast=1.3, thread="#fbf8ee")

HIDE = dict(light="#eab0a0", dark="#552a5e", flush="#b3304c", rough=0.34, contrast=1.35, pores=0.0008)
raw = hide("RawHide", "#c26f7c", belly="#e6cf8c", stripes="#5b35a6", tips="#c79be0", spots="#7a2f66", spot_size=0.030, dab=34, **HIDE)
sail_skin = hide("SailSkin", "#dd8068", belly="#f2b36a", stripes="#9a4a86", spots="#a03a5a", spot_size=0.045, dab=22, **{**HIDE, "light": "#f8c79c", "dark": "#7c2448"})
spit = flesh("Drool", "#cfd98a", light="#f4f7cf", dark="#8a9a4a", flush="#cfd98a", rough=0.12, dab=40, contrast=0.6, pores=0.0001)


# ------------------------------------------------------------------- helpers

def frame(origin, x=0.0, y=0.0, z=0.0, size=1.0):
    """Coordinates of their own for something that sits askew: at(x, y, z) gives the place in the world, at.rot the turn for ball() and block()."""
    spin, o = Matrix(turn((x, y, z)).tolist()), V(origin)

    def at(a, b, c):
        return o + spin @ V((a, b, c)) * size
    at.rot, at.way, at.size = (x, y, z), lambda a, b, c: (spin @ V((a, b, c))).normalized(), size
    return at


def stand(origin, up, front, size=1.0):
    """The same, told by where its top and its front (-y) point."""
    z = V(up).normalized()
    y = -(V(front) - z * V(front).dot(z)).normalized()
    e = Matrix((y.cross(z), y, z)).transposed().to_euler("XYZ")
    return frame(origin, *(math.degrees(a) for a in e), size)


def even(line, step):
    """The same line with points at even distances."""
    p = np.array([tuple(q)[:3] for q in line], "f4")
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = np.linspace(0, far[-1], max(2, int(far[-1] / step)))
    return np.stack([np.interp(at, far, p[:, i]) for i in range(3)], 1)


def band(clay, line, wide, thick, across, melt=0.003):
    """Cloth or leather along a dense line. wide: half its width, across: the direction of its width; each one value or a function of 0..1."""
    for i, p in enumerate(line):
        t = i / (len(line) - 1)
        w, side = wide(t) if callable(wide) else wide, V(across(t) if callable(across) else across).normalized()
        clay.add(limb(V(p[:3]) - side * w, thick, V(p[:3]) + side * w, thick), melt)
    return clay


def twist(clay, line, thick, strands=3, pitch=0.045):
    """A laid rope: strands that wind round a line."""
    line, side, last = even(line, thick * 0.55), V((0, 1, 0)), [None] * strands
    for i, p in enumerate(line):
        way = V(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side = (side - way * side.dot(way)).normalized()
        for k in range(strands):
            a = math.tau * (k / strands + i * thick * 0.55 / pitch)
            q = V(p) + (side * math.cos(a) + way.cross(side) * math.sin(a)) * thick * 0.50
            if last[k] is not None:
                clay.add(limb(last[k], thick * 0.58, q, thick * 0.58), 0.0006)
            last[k] = q
    return clay


# ------------------------------------------------------------ brick and rope

def brick(turned=-14, big=1.15):
    """A grey brick with a chalk face: his best friend. Returns the pieces and the top of the knot."""
    at = frame((0, 0, 0), 0, 0, turned, big)
    clay = Clay((-0.23, -0.18, -0.01), (0.23, 0.18, 0.24), 0.0026)
    clay.add(block(at(0, 0, 0.062), (0.262 * big, 0.132 * big, 0.124 * big), 0.012, at.rot))
    clay.uneven(16, 0.006, 11).uneven(60, 0.0022, 12)
    for p, r in (((-0.135, -0.066, 0.126), 0.024), ((0.128, -0.070, 0.016), 0.020), ((0.134, 0.050, 0.128), 0.030), ((0.060, -0.072, 0.130), 0.010),
                 ((-0.128, 0.02, 0.0), 0.016), ((-0.02, 0.07, 0.126), 0.012)):
        clay.cut(ball(at(*p), (r, r * 0.8, r * 0.9), (20, 30, turned)), 0.004)
    clay.cut(half_space((0, 0, 0.001), (0, 0, 1)), 0.003)
    behind = lambda p: V(p) + at.way(0, 1, 0) * 0.10
    chalk = [onto(clay, [at(*p) for p in line], behind) for line in (
        [(-0.083, -0.1, 0.088), (-0.080, -0.1, 0.070)], [(-0.018, -0.1, 0.093), (-0.022, -0.1, 0.073)],
        [(-0.106, -0.1, 0.046), (-0.085, -0.1, 0.030), (-0.050, -0.1, 0.024), (-0.018, -0.1, 0.034), (-0.002, -0.1, 0.054)])]
    stone = Piece("Brick", clay, grey, 420, masks={"thread": lambda p: along(chalk, 0.0105)(p) * (0.85 + 0.15 * np.sign(noise(*p.T, 260, 5)))}, bone="brick")
    tie = Clay((-0.23, -0.18, -0.01), (0.23, 0.18, 0.32), 0.0023)
    for off, lean in ((0.052, 0.006), (0.074, -0.004)):                                       # twice round the brick
        loop = [at(off + lean * math.sin(a), 0.5 * math.cos(a), 0.062 + 0.5 * math.sin(a)) for a in np.linspace(0, math.tau, 48, False)]
        twist(tie, onto(clay, loop, at(off, 0, 0.062), 0.006, 1, True), 0.0088)
    knot = at(0.060, -0.004, 0.146)
    for k, (a, b) in enumerate((((-0.022, -0.016, -0.004), (0.022, 0.014, 0.004)), ((-0.018, 0.018, 0.002), (0.020, -0.018, 0.000)),
                                ((-0.006, -0.020, 0.012), (0.004, 0.020, 0.016)))):
        twist(tie, curve([knot + V(a) * 1.1, knot + V((0, 0, 0.014 + 0.003 * k)), knot + V(b) * 1.1], 6), 0.0092)
    twist(tie, curve([knot, knot + V((-0.028, -0.030, 0.008)), knot + V((-0.052, -0.050, -0.010)), knot + V((-0.060, -0.078, -0.040))], 8), 0.0085)
    return [stone, Piece("Lashing", tie, hemp, 700, bone="brick", thin=True)], knot + V((0, 0, 0.012))


def tether(line, thick=0.0085):
    """The rope from the brick to Puff, with its four bones."""
    path = curve(line, 10)
    fine = Clay(path.min(0) - 0.03, path.max(0) + 0.03, 0.0024)
    plain = fine.blank().add(rope(line, thick, 6))
    twist(fine, path, thick)
    bones = chain("rope", [path[int(k * (len(path) - 1) / 4)] for k in range(5)], "brick", 0.03, (0, -1, 0))
    return [Piece("Tether", plain, hemp, 420, fine=fine, only=list(bones), smooth=0)], bones


# ------------------------------------------------------------------- clothes

def goggles(eyes, way, on, middle, back, upright):
    """Flying goggles for three eyes. eyes: {side: (centre, radius of the lens)}; way: where they look; on: the clays the strap lies on;
    middle: a point inside the head; back: points of the strap behind the head, from his right to his left; upright: the way up of the face."""
    spots = list(eyes.values())
    low = np.min([np.array(c) - 2.2 * r for c, r in spots], 0)
    high = np.max([np.array(c) + 2.2 * r for c, r in spots], 0)
    cups, way, metal_ = Clay(low, high, 0.0022), V(way).normalized(), []
    for name, (c, r) in eyes.items():
        side, rims = way.cross(V((0, 0, 1))).normalized(), Clay(c - V((1.5 * r,) * 3), c + V((1.5 * r,) * 3), 0.0020)
        cups.add(ring(c - way * r * 0.06, way, r * 1.20, r * 0.27, 30), 0.006).add(ring(c + way * r * 0.20, way, r * 1.14, r * 0.15, 30), 0.008)
        rims.add(ring(c + way * r * 0.36, way, r * 1.10, r * 0.115, 34)).add(ring(c + way * r * 0.24, way, r * 1.17, r * 0.06, 34), 0.002)
        for a in (0.5, 1.9, 3.5, 5.2):                                                        # screws
            rims.add(ball(c + way * r * 0.40 + (side * math.cos(a) + V((0, 0, 1)) * math.sin(a)) * r * 1.13, r * 0.085), 0.001)
        metal_.append(Piece("Bezel" + name, rims, brass, 380, bone="head", thin=True))
    for (a, ra), (b, rb) in zip(spots, spots[1:]):                                            # what holds them together
        gap = (b - a).normalized()
        cups.add(limb(a + gap * ra * 1.1 + way * ra * 0.1, 0.011, b - gap * rb * 1.1 + way * rb * 0.1, 0.011), 0.008)
    for c, r in spots:
        cups.cut(limb(c - way * r * 0.5, r * 1.00, c + way * r * 2, r * 1.06), 0.003)
    cups.folds(60, 0.0016, 3)
    (a, ra), (b, rb) = spots[0], spots[1]
    gap = (b - a).normalized()
    path = even(onto(on, [a - gap * ra * 1.2, *back, b + gap * rb * 1.2], middle, 0.008, 8), 0.0045)
    strap = Clay(path.min(0) - 0.04, path.max(0) + 0.04, 0.0026)
    band(strap, path, 0.014, 0.0050, upright)
    return [Piece("Goggles", cups, leather, 900, bone="head", thin=True), *metal_, Piece("GoggleStrap", strap, leather, 380, bone="head", thin=True)]


def scarf(knot, on, middle, loop, tails, thick=0.0052):
    """A tiny red scarf: round the neck (loop: points), a knot, and two ends that stream away (tails: lists of points)."""
    points = np.array([*map(tuple, loop), tuple(knot), *[tuple(p)[:3] for t in tails for p in t]])
    clay = Clay(points.min(0) - 0.07, points.max(0) + 0.07, 0.0024)
    path = even(onto(on, loop, middle, 0.006, 8), 0.005)
    for off, lift in ((-0.012, 0.0), (0.003, 0.004), (0.015, 0.0)):                            # rolled up like a sausage, in three folds
        clay.add(rope([V(p) + V((0, 0, off)) + (V(p) - V(middle)).normalized() * lift for p in path[::3]], 0.0112, 2), 0.006)
    clay.add(ball(knot, (0.026, 0.020, 0.024)), 0.006)
    clay.cut(rope([knot + V((-0.010, -0.022, 0.018)), knot + V((0.002, -0.024, 0.0)), knot + V((-0.006, -0.020, -0.020))], 0.002, 3), 0.006)
    bones = {}
    for k, tail in enumerate(tails):
        line = even(curve(tail, 10), 0.0048)
        turns = lambda t, k=k: V((0.10 * math.sin(7 * t + k), 0.75 * math.sin(5.0 * t + 1.4 * k), 0.8 + 0.3 * math.cos(6 * t + k))).normalized()
        band(clay, line, lambda t: 0.008 + 0.014 * smoothstep(0, 0.3, t) + 0.003 * t, thick, turns)
        end, way, side = V(line[-1]), (V(line[-1]) - V(line[-6])).normalized(), turns(1)
        for j in range(6):                                                                     # fringe
            p, s = end + side * (-1 + 0.4 * j) * 0.021, -1 + 0.4 * j
            clay.add(rope([(*p, 0.0055), (*(p + way * 0.020 + side * 0.003 * s), 0.0050),
                           (*(p + way * 0.040 + V((0, 0.006 * math.sin(j * 2.1), 0.006 * math.cos(j * 1.7)))), 0.0032)], 0, 3), 0.002)
        bones.update(chain("scarf" if k == 0 else "scarfend", [tail[0], tail[len(tail) // 2], tail[-1]], "chest", 0.04, (0, -1, 0)))
    clay.uneven(40, 0.002, 3)
    return [Piece("Scarf", clay, wool, 1300, only=["chest", *bones], thin=True)], bones


def lashing(loops, on, middle, knot):
    """The rope goes round his waist a few times and is tied in front."""
    pts = np.array([tuple(p) for loop in loops for p in loop])
    laid = [onto(on, loop, middle, 0.002, 3, True) for loop in loops]
    every = np.concatenate([np.array(p) for p in laid])
    clay = Clay(every.min(0) - 0.05, every.max(0) + 0.05, 0.0022)
    for path in laid:
        twist(clay, path, 0.0085)
    for a, b in (((-0.020, -0.004, -0.016), (0.020, -0.006, 0.014)), ((-0.018, -0.008, 0.018), (0.018, -0.010, -0.016)), ((0.0, 0.004, -0.022), (0.004, -0.016, 0.020))):
        twist(clay, curve([knot + V(a), knot + V((0, -0.016, 0)), knot + V(b)], 6), 0.0088)
    twist(clay, curve([knot, knot + V((0.03, -0.018, -0.006)), knot + V((0.07, -0.022, -0.020)), knot + V((0.105, -0.018, -0.012))], 8), 0.0080)            # the loose end flies
    return Piece("Waist", clay, hemp, 700, bone="hips", thin=True)


def rat_tail(points, bows, size=0.036):
    """A bald tail with rings, and the bows that every kite needs. Its bones are kite1, kite2, kite3."""
    line = even(curve([p[:3] for p in points], 10), 0.005)
    thick = lambda t: 0.0165 * (1 - t) ** 1.3 + 0.0048
    low, high = line.min(0) - 0.08, line.max(0) + 0.08
    clay = Clay(low, high, 0.0025).add(rope([(*q, thick(i / (len(line) - 1))) for i, q in enumerate(line)][::3], 0, 2))
    fine = clay.copy()
    for i in range(4, len(line) - 2, 3):
        fine.cut(ring(line[i], line[i + 1] - line[i], thick(i / (len(line) - 1)) + 0.0006, 0.0010, 12), 0.0035)
    bones = chain("kite", [V(line[int(i * (len(line) - 1) / 3)]) for i in range(4)], "hips", 0.05, (0, -1, 0))
    out = [Piece("Tail", clay, raw, 420, "Skin", {"flush": lambda p: smoothstep(line[0][0] + 0.15, line[-1][0], p[:, 0]) * 0.8}, fine=fine, only=["hips", *bones], thin=True)]
    for k, t in enumerate(bows):
        i = int(t * (len(line) - 2))
        p, way, up = V(line[i]), V(line[i + 1] - line[i]).normalized(), V((0.25, 0.5 - 0.5 * (k % 2), 1))
        up, big = (up - way * way.dot(up)).normalized(), size * (1.15 - 0.12 * k)
        bow = Clay(p - V((0.07,) * 3), p + V((0.07,) * 3), 0.0022)
        for s in (-1, 1):
            for j in np.linspace(0, 1, 9):                                                     # each half opens like a fan
                q = p + up * s * big * (0.15 + 1.05 * j) + way * 0.010 * j
                bow.add(limb(q - way * big * (0.12 + 0.62 * j), 0.0052, q + way * big * (0.10 + 0.50 * j) + V((0, 0.006 * math.sin(6 * j), 0)), 0.0052), 0.003)
        bow.add(ball(p, thick(t) + 0.007), 0.003)
        out.append(Piece(f"Bow{k}", bow, wool, 200, bone=f"kite{min(3, 1 + int(t * 3))}", thin=True))
    return out, bones


def boot(at, side):
    """A clumsy little boot. at: a frame with the ankle at its origin, the toes towards -y and the sole down."""
    s, o = at.size, at(0, -0.03, -0.03)
    clay = Clay(o - V((0.15 * s,) * 3), o + V((0.15 * s,) * 3), 0.0021)
    b = lambda c, r, melt=0.0: clay.add(ball(at(*c), tuple(v * s for v in r), at.rot), melt * s)
    b((0, 0.004, -0.040), (0.037, 0.044, 0.038))
    b((0.003, -0.062, -0.046), (0.046, 0.056, 0.036), 0.03)
    clay.add(limb(at(0, 0.002, -0.03), 0.033 * s, at(0, 0.006, 0.030), 0.038 * s), 0.02 * s)
    clay.folds(42, 0.0030, 7, (0.6, 0.6, 1.3))
    clay.cut(half_space(at(0, 0, -0.070), at.way(0, 0, 1)), 0.004)
    b((0, 0.004, -0.074), (0.043, 0.050, 0.012), 0.012)
    b((0.003, -0.062, -0.074), (0.053, 0.063, 0.013), 0.012)
    clay.cut(half_space(at(0, 0, -0.083), at.way(0, 0, 1)), 0.002)
    clay.add(ring(at(0, 0.006, 0.030), at.way(0, 0.05, 1), 0.0365 * s, 0.0078 * s, 24), 0.003)
    clay.cut(limb(at(0, 0.006, 0.024), 0.030 * s, at(0, 0.008, 0.06), 0.033 * s), 0.003)
    clay.cut(rope([at(-0.047, -0.045, -0.060), at(-0.03, -0.060, -0.028), at(0.004, -0.064, -0.014), at(0.038, -0.060, -0.030), at(0.052, -0.045, -0.060)], 0.0016 * s, 5), 0.006)
    return Piece("Boot" + side, clay, leather, 620, bone="foot" + side)


# ---------------------------------------------------------------------- Puff

import gustlings

HEIGHT, LEAN, GIRTH = 0.56, 30, 1.0
EYES = (0.076, 0.108)
size = HEIGHT / 0.93
MIDDLE = V((0.52, 0.02, 1.00))
spin = Matrix.Rotation(math.radians(-LEAN), 3, "Y")
BASE = MIDDLE - spin @ V((0, 0, 0.45)) * size
M = lambda x, y, z: MIDDLE + V((x, y, z))
ARM = {".R": [None, M(-0.285, -0.02, 0.035), M(-0.470, -0.09, 0.165)], ".L": [None, M(0.255, 0.02, 0.265), M(0.395, -0.04, 0.455)]}      # shoulder, elbow, wrist
LEG = {".R": [None, M(0.115, -0.05, -0.330), M(0.150, 0.00, -0.515)], ".L": [None, M(0.330, 0.00, -0.235), M(0.455, 0.04, -0.350)]}        # hip, knee, ankle


class Little(Gustling):
    """A Gustling that is mostly skin: its own body, arms and legs, with the face, the ears and the fur of the others."""

    def mouth(self, x):
        xs = (-0.100, -0.06, 0.0, 0.06, 0.12, 0.18, 0.232)
        return (float(np.interp(x, xs, (-0.086, -0.108, -0.126, -0.131, -0.122, -0.100, -0.070))),
                float(np.interp(x, xs, (0.004, 0.030, 0.052, 0.062, 0.062, 0.050, 0.022))))

    def _block(self, points, pad, voxel):
        if len(points) == 2:                                                     # two corners of a box that leans: take all eight
            a, b = (self.face_back(p) for p in points)
            points = [self.on_face(x, y, z) for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)]
        return super()._block(points, pad, voxel)

    def tunnel(self, wall=0.0):
        """Shapes that fill the open mouth, and wall more all round."""
        for x in np.linspace(-0.095, 0.226, 30):
            z, h = self.mouth(x)
            yield self._ball((x, -0.075 + wall, z), (0.012 + wall, 0.105 + wall, h + wall))

    def throat(self):
        """The wall of the mouth, as the body behind it would look in through the back."""
        f, F = self.f, self.on_face
        clay = self._block([F(-0.13, -0.20, -0.24), F(0.26, 0.10, 0.02)], 0.02, 0.0026)
        for shape in self.tunnel(0.016):
            clay.add(shape, 0.008 * f)
        for shape in self.tunnel():
            clay.cut(shape, 0.004 * f)
        clay.cut(half_space(F(0, -0.050, 0), self.face_tilt @ V((0, 1, 0))), 0.004)
        deep = lambda p: smoothstep(0.045 * f, 0.15 * f, p[:, 1] - F(0, -0.13, 0).y)
        return Piece("Throat", clay, self.furs["skin"], 420, "Skin", {"belly": lambda p: np.ones(len(p)), "wet": lambda p: np.ones(len(p)), "deep": deep}, bone="head", thin=True)

    def _fur(self, *more):
        """Head, ribs, a waist that the rope pinches, a belly below it, and limbs like sticks. Fur only where the mange left some."""
        s, up, rot, f = self.s, self.up, (0, -self.lean, 0), self.f
        shoulder = {".R": up(-0.165, 0.0, 0.40), ".L": up(0.165, 0.0, 0.42)}
        hip = {".R": up(-0.085, 0.02, 0.01), ".L": up(0.105, 0.02, 0.01)}
        self.limbs = {side: ([shoulder[side], *ARM[side][1:]], [hip[side], *LEG[side][1:]]) for side in (".R", ".L")}
        ends = [V(p) for a, b in self.limbs.values() for p in (*a, *b)] + [up(x, y, z) for x in (-0.3, 0.3) for y in (-0.3, 0.3) for z in (-0.1, 0.9)]
        ends += [a[2] + (a[2] - a[1]).normalized() * 0.15 + V((x, 0, z)) for a, _ in self.limbs.values() for x in (-0.05, 0.05) for z in (-0.05, 0.05)]
        pts = np.array([tuple(p) for p in ends])
        bare = Clay(pts.min(0) - 0.05, pts.max(0) + (0.17, 0.05, 0.05), 0.0036)
        b = lambda c, r, melt: bare.add(ball(up(*c), tuple(v * s for v in r), rot), melt * s)
        b((0.0, 0.02, 0.60), (0.275, 0.245, 0.235), 0.0)                                       # the head
        b((0.06, 0.05, 0.70), (0.200, 0.200, 0.190), 0.10)                                     # with a lump on the lee side
        b((0.0, 0.03, 0.33), (0.175, 0.145, 0.160), 0.10)                                      # ribs
        b((0.01, 0.03, 0.18), (0.095, 0.090, 0.060), 0.05)                                     # waist
        b((0.03, 0.00, 0.045), (0.165, 0.150, 0.105), 0.05)                                    # belly
        b((-0.05, -0.03, 0.02), (0.100, 0.100, 0.080), 0.05)
        ribs = []
        for k in range(4):
            for side in (-1, 1):
                ribs.append(onto(bare, [up(side * 0.03, -0.5, 0.25 + 0.040 * k), up(side * 0.25, -0.4, 0.27 + 0.042 * k), up(side * 0.5, 0.0, 0.30 + 0.045 * k)], up(0, 0.03, 0.33), 0.0))
        bare.carve(ribs, 0.0030, 0.014)
        for side, (arm, leg) in self.limbs.items():
            w = -1 if side == ".R" else 1
            bare.add(rope([(*arm[0], 0.034), (*arm[0].lerp(arm[1], 0.5), 0.0185), (*arm[1], 0.0165), (*arm[1].lerp(arm[2], 0.45), 0.0175), (*arm[2], 0.0120)], 0, 5), 0.02)
            bare.add(ball(arm[1] + V((0, 0.006, -0.004)), 0.0225), 0.010).add(ball(arm[2], 0.0165), 0.010)             # knobbly joints
            bare.add(rope([(*leg[0], 0.042), (*leg[0].lerp(leg[1], 0.55), 0.0205), (*leg[1], 0.0190), (*leg[1].lerp(leg[2], 0.4), 0.0195), (*leg[2], 0.0130)], 0, 5), 0.022)
            bare.add(ball(leg[1] + V((0, -0.006, 0)), 0.0270), 0.012)
            self._claw(bare, arm[1], arm[2], w)
        bare.uneven(11, 0.010, 3).folds(26, 0.0045, 5, (0.55, 1, 1), 0.25)
        for shape in self.tunnel(0.012):
            bare.cut(shape, 0.004)
        face, clay = self.clays["face"], bare.copy()
        sore = scatter(bare, 46, 7, lambda p: smoothstep(0.006, 0.02, face.distance(p)), 0.035)
        clay.warts(sore, (0.0035, 0.0085), 4)
        tone, rng = gustlings._tone(bare), np.random.default_rng(self.seed)

        def patch(p):
            u, v, w = ((p - np.array(self.on_face(0, 0, 0), "f4")) @ np.array(self.face_tilt, "f4") / f).T
            x, y, z = ((p - np.array(up(0, 0, 0), "f4")) @ np.array(self.tilt, "f4") / s).T
            hairy = smoothstep(0.38, 0.50, z) * np.maximum(smoothstep(0.12, 0.2, w), smoothstep(0.06, 0.16, v)) + 0.5 * smoothstep(0.05, 0.12, y) * smoothstep(0.1, 0.2, z)
            return hairy * smoothstep(0.02, 0.035, face.distance(p)) * smoothstep(-0.10, 0.10, noise(*p.T, 9, 31))
        roots = scatter(bare, 70, self.seed, patch, 0.036)
        roots += [q for side, (arm, leg) in self.limbs.items() for q in (scatter(bare, 5, 3, lambda p, c=arm[1]: 1 - smoothstep(0.03, 0.05, np.linalg.norm(p - np.array(c), axis=1)), 0.02)
                                                                        + scatter(bare, 6, 4, lambda p, c=leg[2].lerp(leg[1], 0.25): 1 - smoothstep(0.03, 0.05, np.linalg.norm(p - np.array(c), axis=1)), 0.016))]
        for q in roots:
            lee = float(smoothstep(-0.25, 0.75, outward(bare, q).dot(WIND.normalized())))
            gustlings.clump(clay, tone, bare, q, (0.10 + 0.13 * lee) * rng.uniform(0.6, 1.3) * (1 if V(q).z > MIDDLE.z - 0.1 else 0.5), 0.0105 * rng.uniform(0.7, 1.2), rng, 0.007, 3,
                            lift=0.12 + 0.30 * lee, droop=0.1)
        fine = clay.copy().folds(75, 0.0012, 21, (0.7, 1, 1), 0.24)
        self.clays["bare"], self.clays["body"], self.tone = bare, clay, tone
        belly = near((up(0.02, -0.16, 0.06), 0.11), (up(0, -0.14, 0.33), 0.09))
        joints = [(q, 0.045) for a, b_ in self.limbs.values() for q in (a[1], a[2], b_[1])]
        self.add(Piece("Body", clay, raw, 9500, "Skin", {"stripes": lambda p: smoothstep(0.02, 0.10, tone.distance(p)), "tips": gustlings.tip_mask(tone, 0.5, 1.0), "belly": lambda p: belly(p) * 0.8,
                                                         "flush": lambda p: np.maximum(near(*joints, *[(q, 0.016) for q in sore])(p), 0.6 * smoothstep(0.05, 0.4, noise(*p.T, 12, 8))),
                                                         "spots": lambda p: smoothstep(-0.1, 0.3, noise(*p.T, 7, 9)), "line": lambda p: along(ribs, 0.006)(p) * 0.5},
                       fine=fine, thin=True, only=["hips", "spine", "chest", "head", "fur3", "fur4", *[b_ + side for side in (".R", ".L") for b_ in ("upperarm", "forearm", "hand", "thigh", "shin")]]))
        self.at.update({"crown": up(0, 0, 0.845), "neck": up(0, 0, 0.42)})

    def _claw(self, clay, elbow, wrist, w):
        """A hand with four fingers that are far too long."""
        way = (wrist - elbow).normalized()
        palm = (V((0.1 * w, -1, 0.1)) - way * way.dot(V((0.1 * w, -1, 0.1)))).normalized()
        across = way.cross(palm) * w
        at = lambda a, b, c: wrist + way * a + across * b + palm * c
        clay.add(limb(at(0.020, 0.010, 0), 0.0175, at(0.030, -0.012, 0), 0.0165), 0.012)
        for root, spread, long_ in ((0.020, 0.55, 0.9), (0.006, 0.16, 1.1), (-0.008, -0.20, 1.0), (-0.020, -0.62, 0.8)):
            a = at(0.034, root, 0)
            b = a + (way * math.cos(spread) + across * math.sin(spread)) * 0.046 * long_
            c = b + (way * math.cos(spread * 1.5) + across * math.sin(spread * 1.5) + palm * 0.45).normalized() * 0.046 * long_
            clay.add(limb(a, 0.0095, b, 0.0078), 0.008).add(ball(b, 0.0100), 0.006).add(limb(b, 0.0078, c, 0.0074), 0.004).add(ball(c, 0.0108), 0.005)

    def sail(self, side, seed):
        """The loose skin between arm and leg, blown out by the wind, with veins and a torn edge."""
        arm, leg = self.limbs[side]
        A, B = even(curve([arm[0], arm[1], arm[1].lerp(arm[2], 0.62)], 12), 0.008), even(curve([leg[0], leg[1], leg[1].lerp(leg[2], 0.55)], 12), 0.008)
        pick = lambda line, t: V(line[min(len(line) - 1, int(t * (len(line) - 1)))]).lerp(V(line[min(len(line) - 1, int(t * (len(line) - 1)) + 1)]), t * (len(line) - 1) % 1)
        blow, lee, ribs = WIND.normalized() * 0.050 + V((0, 0.085, 0)), side == ".L", (0.14, 0.37, 0.61, 0.85)

        def at(t, u):
            point = max(0.0, 1 - min(abs(u - r) for r in ribs) / 0.115) ** 1.6                   # the edge ends in rags where the gristle holds it
            mid = math.sin(math.pi * u) ** 0.7
            if not lee:
                t = t * (1 - mid * (0.30 - 0.14 * point) * t)
            p = pick(A, t).lerp(pick(B, t), u) + blow * mid * math.sin(math.pi * min(1, 0.15 + 0.75 * t)) + V((0, 0.012, 0)) * math.sin(u * 19 + seed) * t
            return p + WIND.normalized() * (0.06 + 0.105 * point + 0.03 * math.sin(9 * u + seed)) * mid * t ** 2.2 if lee else p
        pts = np.array([tuple(at(t, u)) for t in np.linspace(0, 1, 12) for u in np.linspace(0, 1, 44)])
        clay = Clay(pts.min(0) - 0.03, pts.max(0) + 0.03, 0.0030)
        across = [[at(t, u) for u in np.linspace(0, 1, 56)] for t in np.linspace(0, 1, 110)]
        for line in across:
            for p, q in zip(line, line[1:]):
                clay.add(limb(p, 0.0046, q, 0.0046), 0.003)
        for p, q in zip(across[-1], across[-1][1:]):                                            # a swollen hem
            clay.add(limb(p, 0.0066, q, 0.0066), 0.006)
        rng = np.random.default_rng(seed)
        for u in ribs:                                                                         # gristle
            clay.add(rope([(*at(t, u + 0.03 * math.sin(3 * t + seed)), 0.0092 - 0.0045 * t) for t in np.linspace(0.02, 1, 12)], 0, 2), 0.008)
        veins = []
        for k in range(11):
            t, u = rng.uniform(0.05, 0.3), rng.uniform(0.05, 0.95)
            line = []
            for _ in range(13):
                line.append(at(min(t, 1), min(max(u, 0), 1)))
                t, u = t + rng.uniform(0.03, 0.08), u + rng.normal(0, 0.035)
            veins.append(line)
            clay.add(rope([(*q, 0.0046 - 0.0002 * i) for i, q in enumerate(line)], 0, 2), 0.004)
        for t, u, r in ((0.78, 0.26, 0.017), (0.60, 0.49, 0.011), (0.86, 0.73, 0.021)):                        # holes
            clay.cut(ball(at(t, u), (r, r * 1.5, r * 0.8), (0, 30, 0)), 0.004)
        holes = near(*[(at(t, u), r * 2.4) for t, u, r in ((0.78, 0.26, 0.017), (0.60, 0.49, 0.011), (0.86, 0.73, 0.021))])
        edge = along([across[-1]], 0.030)
        return Piece("Sail" + side, clay, sail_skin, 2200, "Skin", {"line": lambda p: along(veins, 0.0058)(p) * 0.75, "flush": lambda p: np.maximum(holes(p), edge(p) * 0.75),
                                                                   "stripes": lambda p: smoothstep(0.1, 0.5, noise(*p.T, 9, seed)), "belly": lambda p: smoothstep(0.25, 0.6, noise(*p.T, 7, seed + 5)) * 0.7,
                                                                   "spots": lambda p: smoothstep(0, 0.3, noise(*p.T, 6, seed + 9))},
                     only=["hips", "spine", "chest", *[b + side for b in ("upperarm", "forearm", "thigh", "shin")]], thin=True)

    def _ears(self):
        straight, pivot, back = self.up, self.up(0, 0, 0.62), Matrix.Rotation(math.radians(self.lean - 15), 3, "Y")
        self.up = lambda x, y, z: pivot + back @ (straight(x, y, z) - pivot)
        super()._ears()
        del self.up


def bloodshot(pieces, centre, way, start, stop):
    """Lets the red veins of an eye creep closer to the iris."""
    me = pieces[0].high.data
    q = gustlings.character._points(me) - np.array(centre, "f4")
    angle = np.degrees(np.arccos(np.clip(q @ np.array(V(way).normalized(), "f4") / np.maximum(np.linalg.norm(q, axis=1), 1e-6), -1, 1)))
    me.attributes["back"].data.foreach_set("value", smoothstep(start, stop, angle).astype("f4"))
    return pieces


def sore_lid(name, c, r, open_, tilt, thick=0.15, wart=None):
    """A heavy upper lid with a swollen rim, folds and perhaps a wart (an angle on it)."""
    t, clay = r * thick, Clay(c - V((r * 1.55,) * 3), c + V((r * 1.55,) * 3), r / 34)
    clay.add(ball(c, r + t))
    for k, fat in ((0.30, 0.055), (0.62, 0.070), (0.98, 0.055)):
        arc = [c + V((math.cos(a) * math.cos(k), -math.sin(a) * math.cos(k), math.sin(k) + 0.05 * math.sin(3 * a + 5 * k))) * (r + t * 0.9) for a in np.linspace(0.1, math.pi - 0.1, 14)]
        clay.add(rope(arc, r * fat, 2), r * 0.10)
    clay.uneven(0.9 / r, r * 0.07, 5)
    n = -V((tilt[0], tilt[1], -1)).normalized()
    edge = c + V((0, 0, r * open_))
    clay.cut(half_space(edge, n), t * 0.8)
    far = (edge - c).dot(n)
    clay.add(ring(c + n * far, n, math.sqrt(max(1e-6, (r + t * 0.55) ** 2 - far ** 2)), t * 0.62, 30), t * 0.5)
    for a, k in wart or ():
        q = c + V((math.cos(a) * math.cos(k), -math.sin(a) * math.cos(k), math.sin(k))) * (r + t * 1.25)
        clay.add(ball(q, r * 0.13), r * 0.05)
    clay.cut(ball(c, r * 1.02), 0)
    piece = Piece("Lid" + name, clay, raw, 460, "Skin", {"flush": lambda p: 1 - smoothstep(0, r * 0.22, np.abs((p - np.array(edge)) @ np.array(n))), "wet": lambda p: np.ones(len(p)) * 0.6},
                  bone="lid" + name, thin=True)
    return [piece], {"lid" + name: Bone(c, c + V((0, -r * 1.2, 0)), "head", r)}


who = Little(height=HEIGHT, girth=GIRTH, lean=LEAN, legs=0, base=BASE, seed=5, eyes=EYES, lids=(0.45, 0.9), arms=False, third=0, cheeks=(0.3, 0.85))
at, up, bare, face, F, f = who.at, who.up, who.clays["bare"], who.clays["face"], who.on_face, who.f
for side, (arm, leg) in who.limbs.items():
    thick = {"upperarm": (arm[0], arm[1], "chest", 0.05), "forearm": (arm[1], arm[2], "upperarm" + side, 0.04), "hand": (arm[2], arm[2] + (arm[2] - arm[1]).normalized() * 0.08, "forearm" + side, 0.05),
             "thigh": (leg[0], leg[1], "hips", 0.05), "shin": (leg[1], leg[2], "thigh" + side, 0.04), "foot": (leg[2], leg[2] + (leg[2] - leg[1]).normalized() * 0.08, "shin" + side, 0.05)}
    who.bones.update({name + side: Bone(a, b, parent, r, (0, -1, 0)) for name, (a, b, parent, r) in thick.items()})
    who.add(who.sail(side, 3 if side == ".R" else 8))

# three eyes: a small one, one that the wind has squeezed out through its lens, and one on the forehead that nobody asked for
for name in ("Eye.R", "Eye.L", "Lid.L", "Low.L", "Low.R", "Lid.R", "Tear", "Snot", "Drool", "Brow.R"):
    who.swap(name)
(small, rs), (big, rb), (third, rt) = (at["eye.R"], EYES[0] * f), (at["eye.L"], EYES[1] * f), (F(-0.112, -0.050, 0.212), 0.052 * f)
out = big + who.face_tilt @ V((0.030, -0.085, 0.004)) * f
for side, c, r, look_, iris_, pupil_, red in ((".R", small, rs, (0.30, -1, 0.10), 21, 11, (20, 62)), (".L", out, rb * 1.06, (-0.10, -1, -0.10), 15, 5.5, (17, 55)), (".T", third, rt, (-0.35, -1, 0.35), 24, 9, (24, 60))):
    made, b = eye(side, c, r, white="#efe3c0", iris="#e0862a" if side != ".T" else "#8fb03a", vein="#b3242f", look=look_, iris_size=iris_, pupil_size=pupil_)
    who.add((bloodshot(made, c, look_, *red), b))
skin = raw
who.add(sore_lid(".R", small, rs, 0.36, (-0.30, -0.2), 0.17), lid(".R", small, rs, skin, -0.55, (0.15, -0.15), 0.16, lower=True))
who.add(sore_lid(".L", out, rb * 1.06, 0.55, (0.40, -0.1), 0.13, ((1.9, 0.75), (1.2, 0.95))), sore_lid(".T", third, rt, 0.30, (0.4, -0.2), 0.18))
lens = {".R": (small, rs), ".L": (big + who.face_tilt @ V((0.008, -0.022, 0)) * f, rb * 1.10), ".T": (third, rt)}
flesh_ = who._block([F(-0.1, -0.2, 0.0), F(0.22, 0.0, 0.22)], 0.01, 0.0026)                     # what came out with it
flesh_.add(ring(big + who.face_tilt @ V((0.018, -0.052, 0.002)) * f, V((0.15, -1, 0)), rb * 0.90, rb * 0.27, 26)).uneven(40, 0.004, 3).folds(60, 0.003, 5, (1, 1, 1))
who.add(Piece("Collar", flesh_, raw, 260, "Skin", {"flush": lambda p: np.ones(len(p)), "wet": lambda p: np.ones(len(p))}, bone="head", thin=True))
upright = who.face_tilt @ V((0, 0, 1))
who.add(goggles(lens, (0.0, -1, 0.03), [bare, face], F(-0.02, 0.20, 0.08), [F(-0.6, 0.12, 0.06), F(-0.5, 0.5, 0.05), F(0, 0.9, 0.07), F(0.5, 0.5, 0.08), F(0.6, 0.12, 0.09)], upright))

# too many teeth, none of them straight, and what runs out between them
for name, way, xs, tall in (("TeethUp", 1, (-0.045, -0.018, 0.012, 0.040, 0.072, 0.098, 0.130, 0.158, 0.190), 0.050), ("TeethLow", -1, (-0.030, 0.002, 0.030, 0.064, 0.092, 0.128, 0.160, 0.186), 0.042)):
    row = [F(*(who.face_back(gustlings.ahead_in(who, face, x, way)) + V((0, 0.014 + 0.010 * (k % 2), 0)))) for k, x in enumerate(xs)]
    gum = who._block([*row, row[0]], 0.05 * f, 0.0022)
    gum.add(rope([(*(p + V((0, 0.004, 0.006 * way)) * f), 0.0165 * f) for p in row], 0, 3)).uneven(50, 0.003, 4)
    who.swap(name + "Gum", Piece(name + "Gum", gum, raw, 200, "Skin", {"flush": lambda p: np.ones(len(p)) * 0.8, "wet": lambda p: np.ones(len(p))}, bone="head" if way > 0 else "jaw"))
    who.swap(name)
    for k, p in enumerate(row):
        h = tall * (1.25, 0.7, 1.0, 1.35, 0.6, 1.1, 0.85, 1.3, 0.75)[(k * 2 + (way < 0)) % 9]
        who.add(Piece(f"{name}{k}", teeth_row([p], h * f, 0.0135 * f, 11 * k + way + 1, 0.55, way > 0, 0.0014, (0.45, 0.8, 0.6)[k % 3]), who.furs["teeth"], 60, "Skin",
                      {"flush": lambda q, z=p.z, way=way: 1 - smoothstep(0.0, 0.012, np.abs(q[:, 2] - z))}, bone="head" if way > 0 else "jaw"))
who.add(who.throat())
corner = F(0.205, -0.105, -0.105)
drool = Clay(corner - V((0.05, 0.08, 0.14)), corner + V((0.42, 0.06, 0.12)), 0.0022)
drool.add(ball(corner, (0.016, 0.010, 0.012)))
for k, (long_, droop, thick_) in enumerate(((0.34, 0.10, 0.0052), (0.24, 0.45, 0.0060), (0.15, 0.85, 0.0048))):
    line = streamer(corner, long_, 1, droop, 0.014, 4 + k, 15, 1)
    drool.add(rope([(*p[:3], thick_ * (0.55 + 0.75 * max(0, math.sin(i * 1.7 + k)) ** 2)) for i, p in enumerate(line)], 0, 3), 0.004).add(ball(line[-1][:3], (thick_ * 2.3, thick_ * 1.7, thick_ * 1.7)), 0.006)
who.add(Piece("Drool", drool, spit, 320, "Skin", bone="cheek", thin=True))

# brick, rope, scarf, tail and boots
who.bones["brick"] = Bone((0, 0, 0), (0, 0, 0.1), "root", 0.1)
stone, knot = brick()
who.add(stone)
hub = up(0.01, 0.03, 0.18)
bow_knot = V(skin_point(bare, hub, up(-0.06, -0.5, 0.17), 0.010))
who.add(lashing([[up(0.5 * math.sin(a), 0.03 - 0.5 * math.cos(a), 0.18 + off + 0.02 * math.sin(a + off * 90)) for a in np.linspace(0, math.tau, 26, False)] for off in (-0.030, 0.0, 0.030)], bare, hub, bow_knot))
end = bow_knot + V((-0.004, -0.014, -0.006))
who.add(tether([knot.lerp(end, t) + V((0.055 * math.sin(math.pi * t) * (1 - 0.3 * t), 0, -0.055 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 8)]))
who.bones["hips"].parent = "rope4"
throat = F(0.0, 0.18, -0.20)
N = V(skin_point([bare, face], throat, F(0.16, -0.5, -0.275), 0.012))
who.add(scarf(N, [bare, face], throat, [F(-0.6, 0.25, -0.20), F(-0.5, -0.1, -0.23), F(-0.2, -0.45, -0.265), F(0.1, -0.5, -0.275), F(0.4, -0.35, -0.26), F(0.6, 0.1, -0.20)],
              [[N, N + V((0.06, -0.03, 0.005)), N + V((0.13, -0.02, -0.02)), N + V((0.20, -0.05, 0.020)), N + V((0.28, -0.02, 0.005))],
               [N, N + V((0.035, -0.03, -0.035)), N + V((0.075, -0.02, -0.040)), N + V((0.11, -0.045, -0.075)), N + V((0.15, -0.02, -0.075))]]))
B = up(0.06, 0.14, 0.02)
who.add(rat_tail([B + V(q) for q in ((0, 0, 0), (0.10, 0.02, -0.07), (0.22, 0.0, -0.05), (0.32, -0.02, -0.10), (0.43, -0.03, -0.06), (0.54, -0.02, -0.12), (0.65, -0.03, -0.07), (0.75, -0.02, -0.11))], (0.50, 0.66, 0.82, 0.98)))
for side, top, toes in ((".R", (-0.18, 0.05, 0.95), (-0.8, -0.8, -0.3)), (".L", (-0.70, -0.1, 0.65), (0.5, -0.9, 0.1))):
    who.add(boot(stand(who.limbs[side][1][2], top, toes, 1.05), side))

who.face = (F(0.05, 0, -0.01), 0.80 * f)
who.finish("gustling_puff", more_views={"puff": ((0.25, -1, 0.05), MIDDLE + V((0.08, 0, -0.03)), 1.25), "shoes": ((0.2, -1, 0.1), MIDDLE + V((0.1, 0, -0.26)), 0.5),
                                       "stone": ((0.1, -1, 0.35), (0.03, 0, 0.09), 0.42)})
