"""Nan Tallow, the oldest of the Dribblings: a knee-high puddle as wide as a table that drags itself along on two bony arms.
Her face lies on top, and not all of it has stayed there: one eye swims in front of her, one in her tea, and her teeth have gone for a walk.
A shower cap, an ice bag, glasses that are sinking in and a walking stick that stands by itself. She faces -Y."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from dribblings import *

kit.reset()
SIDES = (".R", ".L")

# ------------------------------------------------------------------- colours

plastic = fabric("ShowerCap", "#8fb9cf", light="#cfe4ea", dark="#2f5570", accent="#8a8a2c", thread="#56602a", rough=0.30, dab=20, weave=0, wear=0.6,
                 amount=0.42, contrast=1.6)
frilly = fabric("Frill", "#a9c8d6", light="#e6eee6", dark="#3f6478", accent="#7f8a2c", thread="#efe0b0", rough=0.40, dab=30, weave=0, wear=0.8,
                amount=0.45, contrast=1.6)
check = fabric("IceBag", "#d6473a", light="#f08a6c", dark="#7c2028", thread="#f9ead0", rough=0.72, dab=26, weave=900, wear=0.4, contrast=1.3)
enamel = fabric("Enamel", "#efe4cc", light="#fffaf0", dark="#9d9078", accent="#b08a52", rough=0.28, dab=30, weave=0, wear=0.6, amount=0.15)
horn = fabric("Tortoiseshell", "#7d3517", light="#d9822f", dark="#32100c", accent="#f2a53a", rough=0.2, dab=70, weave=0, wear=0.35, amount=0.45, contrast=2.0)
wooden = fabric("Stick", "#a9673a", light="#dba56a", dark="#552a18", accent="#3c1d12", rough=0.5, dab=30, weave=0, wear=0.9, amount=0.25, contrast=1.8)
purple = fabric("Purse", "#6f3a72", light="#a86aa0", dark="#331637", rough=0.5, dab=34, weave=0, wear=0.8, contrast=1.5, thread="#e8c478")
brass = fabric("Brass", "#c08f3a", light="#f4d998", dark="#5a3d18", rough=0.3, dab=50, weave=0, wear=1.0, metal=0.9, relief=0.0004)
lace = fabric("Lace", "#ddcfa4", light="#f6eed2", dark="#7d6537", accent="#8a5a24", rough=0.95, dab=50, weave=900, wear=0.5, amount=0.45, contrast=1.5)
quilt = fabric("Slippers", "#6f9fd0", light="#bcd8ea", dark="#264a72", accent="#6d7a2a", amount=0.36, thread="#e6d9ae", rough=0.85, dab=34, weave=900,
               wear=0.5, contrast=1.5)
straw = fabric("Hair", "#e4dba6", light="#fbf6d8", dark="#8c7c3c", rough=0.5, dab=70, weave=0, wear=0.4)
fluff = fabric("Fluff", "#cfc49a", light="#f2e9c8", dark="#6d6236", accent="#6f7a2c", amount=0.5, rough=0.98, dab=60, weave=600, wear=0.6, contrast=1.3)


def blister(name):
    """A sac full of pus, as Gloopert has them: sore where it grows out of the skin, yellow on top (mask "ripe"), wet, and lit from inside."""
    s = Shader(name)
    ripe = s.mask("ripe")
    c = s.mix(s.mix(rgb("#8a2416"), rgb("#ff9420"), ripe.step(0.0, 0.40)), rgb("#ffe250"), ripe.step(0.35, 0.85))
    return s.done(c, rough=0.10, emit=c, strength=0.5)


# ----------------------------------------------------------- a place to sit at

class Seat:
    """A place with its own axes: x to her left, y to the back, z up. Shapes are made there and land where it is."""

    def __init__(self, at, rot=(0, 0, 0), axes=None):
        self.at = np.array(at, "f4")
        self.m = np.array(axes, "f4").T if axes is not None else turn(rot)

    def __call__(self, *p):
        p = p[0] if len(p) == 1 else p
        return (*(self.at + self.m @ np.array(p[:3], "f4")), *p[3:])

    def line(self, points):
        return [self(*p) for p in points]

    def local(self, p):
        return (p - self.at) @ self.m

    def put(self, shape):
        low, high, fn = shape
        ends = np.array((low, high), "f4")
        corners = np.array([(ends[i][0], ends[j][1], ends[k][2]) for i in (0, 1) for j in (0, 1) for k in (0, 1)]) @ self.m.T + self.at
        m, o = self.m, self.at

        def distance(x, y, z):
            x, y, z = x - o[0], y - o[1], z - o[2]
            return fn(*(m[0, i] * x + m[1, i] * y + m[2, i] * z for i in range(3)))
        return corners.min(0), corners.max(0), distance

    def clay(self, low, high, voxel):
        low, high, _ = self.put((np.array(low, "f4"), np.array(high, "f4"), None))
        return Clay(low, high, voxel)

    def grid(self, clay):
        x, y, z = clay.grid()
        x, y, z = x - self.at[0], y - self.at[1], z - self.at[2]
        return tuple(self.m[0, i] * x + self.m[1, i] * y + self.m[2, i] * z for i in range(3))


def facing(at, way, up=(0, 0, 1)):
    """A seat whose -y looks along way."""
    back = -V(way).normalized()
    side = back.cross(V(up)).normalized()
    return Seat(at, axes=(side, back, side.cross(back)))


# ------------------------------------------------------------- what she wears

def ruffle(r0, r1, z0, z1, waves, high, thick=0.008, seed=0.0):
    """A frill round the z axis, from radius r0 to r1 and height z0 to z1. Its waves grow outwards."""
    def distance(x, y, z):
        out, a = np.sqrt(x * x + y * y), np.arctan2(y, x)
        s = np.clip((out - r0) / (r1 - r0), 0, 1)
        beat = a * waves + 1.2 * np.sin(a * 3 + seed) + 0.9 * np.sin(a * 7 + seed * 2)
        size = high * (0.15 + 0.85 * s) * (1 + 0.35 * np.sin(a * 5 + seed * 3))
        steep = size * waves / np.maximum(out, 0.03) * np.cos(beat)
        flat = np.abs(z - z0 - (z1 - z0) * s ** 1.3 - size * np.sin(beat)) / np.sqrt(1 + steep ** 2) - thick / 2
        return np.maximum(flat, np.maximum(r0 - out, out - r1 - 0.005 * np.sin(beat * 2)))
    return np.array((-r1, -r1, min(z0, z1) - high)) * 1.35, np.array((r1, r1, max(z0, z1) + high)) * 1.35 + (0, 0, 0.01), distance


def shower_cap(seat, r=0.18, tall=0.15, bone="cap"):
    """Puffed-up plastic with a tight band and a frill that stands off it."""
    clay = seat.clay((-r * 1.75, -r * 1.7, -0.02), (r * 1.75, r * 1.7, tall * 1.35), 0.0032)
    for at, size in (((0.0, 0.01, tall * 0.42), (r * 1.30, r * 1.22, tall * 0.58)), ((r * 0.35, r * 0.1, tall * 0.60), (r * 0.95, r * 0.95, tall * 0.50)),
                     ((-r * 0.6, 0, tall * 0.40), (r * 0.75, r * 0.9, tall * 0.42))):
        clay.add(seat.put(ball(at, size)), 0.05)
    clay.cut(seat.put(half_space((0, 0, 0.004), (0, 0, 1))), 0.006)
    x, y, z = seat.grid(clay)
    a, high = np.arctan2(y, x), np.clip(z / tall, 0, 1)
    beat = a * 44 + 2.0 * np.sin(a * 3 + 1) + 1.3 * np.sin(a * 5 + 2)
    clay.d = clay.d - (np.abs(np.sin(beat * 0.5)) - 0.6) * 0.020 * (1 - smoothstep(0.02, 0.80, high))
    clay.d = clay.d + np.sin(beat * 0.25 + 1) * 0.0060 * (1 - smoothstep(0.4, 1.0, high))
    clay.uneven(9, 0.014, 4).folds(15, 0.0060, 9, (1, 1, 0.5))
    lower = lambda p: 1 - smoothstep(tall * 0.2, tall * 0.8, seat.local(p)[:, 2]) * 0.8
    mould = [(p, 0.010 + 0.020 * (i * 0.37 % 1)) for i, p in enumerate(scatter(clay, 60, 3, lower, 0.018))]
    band = seat.clay((-r * 1.75, -r * 1.7, -0.06), (r * 1.75, r * 1.7, 0.05), 0.0030)
    band.add(seat.put(ruffle(r * 0.86, r * 1.48, 0.012, -0.010, 25, 0.017)))
    band.add(seat.put(ring((0, 0, 0.012), (0, 0, 1), r * 0.99, 0.0085, 40)), 0.006)
    edge = lambda p: smoothstep(r * 1.37, r * 1.42, np.linalg.norm(seat.local(p)[:, :2], axis=1))
    return [Piece("Cap", clay, plastic, 900, masks={"thread": lambda p: near(*mould)(p) * 0.9}, bone=bone),
            Piece("Frill", band, frilly, 900, masks={"thread": edge}, bone=bone, thin=True)]


def ice_bag(seat, bone="icebag"):
    """A slumped bag of ice cubes, gathered under a big screw cap."""
    clay = seat.clay((-0.17, -0.16, -0.05), (0.17, 0.16, 0.14), 0.0026)
    clay.add(seat.put(ball((0, 0, 0.040), (0.125, 0.112, 0.050))))
    clay.add(seat.put(ball((-0.055, -0.045, 0.024), (0.075, 0.070, 0.042))), 0.04)
    for at, rot in (((0.070, -0.050, 0.046), (20, 10, 30)), ((-0.072, 0.030, 0.050), (5, 30, 10)), ((-0.030, -0.085, 0.036), (40, 5, 60)),
                    ((0.030, 0.070, 0.048), (10, 50, 20)), ((0.098, 0.026, 0.036), (30, 0, 75)), ((-0.100, -0.040, 0.030), (0, 20, 50))):
        clay.add(seat.put(block(at, (0.050, 0.050, 0.046), 0.007, rot)), 0.022)
    clay.add(seat.put(limb((0.006, 0, 0.066), 0.056, (0.016, 0.004, 0.112), 0.031)), 0.045)
    x, y, z = seat.grid(clay)
    a = np.arctan2(y - 0.003, x - 0.012)
    out = np.sqrt((x - 0.012) ** 2 + (y - 0.003) ** 2)
    clay.d = clay.d + np.sin(a * 13 + 1.5 * np.sin(a * 2)) * 0.0050 * (1 - smoothstep(0.035, 0.100, out)) * smoothstep(0.045, 0.075, z)
    clay.uneven(20, 0.004, 8).folds(26, 0.003, 4)
    lid_ = seat.clay((-0.05, -0.06, 0.09), (0.08, 0.07, 0.17), 0.0019)
    lid_.add(seat.put(disc((0.018, 0.004, 0.122), (0.12, 0.02, 1), 0.047, 0.013, 0.005)))
    for k in range(16):
        b = math.tau * k / 16
        c = V((0.018 + 0.049 * math.cos(b), 0.004 + 0.049 * math.sin(b), 0.122 - 0.006 * math.cos(b)))
        lid_.cut(seat.put(limb(c - V((0, 0, 0.02)), 0.0038, c + V((0, 0, 0.02)), 0.0038)), 0.002)
    lid_.add(seat.put(disc((0.020, 0.004, 0.137), (0.12, 0.02, 1), 0.027, 0.006, 0.004)), 0.003)

    def gingham(p):
        q = seat.local(p)
        b = np.arctan2(q[:, 1], q[:, 0]) * 11 / math.tau
        d = np.linalg.norm(q - (0.012, 0, 0.0), axis=1) / 0.034 + 0.6 * np.linalg.norm(q[:, :2], axis=1) / 0.034
        stripe = lambda v: smoothstep(-0.12, 0.12, np.sin(v * math.tau))
        return (stripe(b) + stripe(d * 0.5)) * 0.5
    return [Piece("IceBag", clay, check, 500, masks={"thread": gingham}, bone=bone), Piece("IceBagLid", lid_, enamel, 180, bone=bone, thin=True)]


def glasses(rims, bone="glasses"):
    """Big and round. rims: {side: (middle, radius, way it faces)}."""
    (a, ra, wa), (b, rb, wb) = ((V(c), r, V(w).normalized()) for c, r, w in (rims[".R"], rims[".L"]))
    points = [c + V(np.eye(3)[i] * s) * (r + 0.03) for c, r in ((a, ra), (b, rb)) for i in range(3) for s in (-1, 1)]
    back = V((0, 0.17, 0.0))
    low, high = np.min([*points, *[p + back for p in points]], 0), np.max([*points, *[p + back for p in points]], 0)
    clay = Clay(low - 0.01, high + 0.01, 0.0023)
    for c, r, w in ((a, ra, wa), (b, rb, wb)):
        for k, thick in ((-0.006, 0.0088), (0.004, 0.0098)):
            clay.add(ring(c + w * k, w, r, thick, 36), 0.006)
    side = (b - a).normalized()
    up = side.cross(-(wa + wb).normalized())
    up = up if up.z > 0 else -up
    p, q = a + side * ra, b - side * rb
    clay.add(rope([(*p, 0.010), (*((p + q) / 2 + up * 0.020 + wa * 0.004), 0.0085), (*q, 0.010)], 0, 6), 0.008)
    for c, r, w, s in ((a, ra, wa, -1), (b, rb, wb, 1)):
        hinge = c + side * s * (r + 0.006) + up * r * 0.30
        clay.add(ball(hinge, 0.0145), 0.008)
        clay.add(rope([(*hinge, 0.0085), (*(hinge - w * 0.05 + side * s * 0.010), 0.0075), (*(hinge - w * 0.13 + up * 0.012), 0.0075),
                       (*(hinge - w * 0.17 - up * 0.01), 0.010)], 0, 5), 0.004)
    return [Piece("Glasses", clay, horn, 800, bone=bone, thin=True)], clay


def walking_stick(foot, top, hook=0.060, r=0.0145, seed=5):
    """A knotty stick with a crook, the crook to her right. Returns the piece and the place where a bag hangs."""
    foot, top = V(foot), V(top)
    way = (top - foot).normalized()
    side = V((0, 1, 0)).cross(way).normalized()                                  # towards her left
    rng = np.random.default_rng(seed)
    line = []
    for t in np.linspace(0, 1, 9):
        sway_ = V(rng.normal(0, 0.0045, 3)) * math.sin(t * math.pi)
        line.append((*(foot + (top - foot) * t + sway_), r * rng.uniform(0.88, 1.14) * (1.12 - 0.12 * t)))
    for b in np.linspace(0.3, math.pi * 1.12, 8):
        line.append((*(top - side * (hook - hook * math.cos(b)) + way * hook * math.sin(b)), r * (1.04 + 0.12 * b / math.pi)))
    end = V(line[-1][:3])
    low, high = np.min([p[:3] for p in line], 0) - 0.03, np.max([p[:3] for p in line], 0) + 0.03
    clay = Clay(low, high, 0.0024)
    clay.add(rope(line, 0, 5))
    clay.add(ball(end, (r * 1.45, r * 1.45, r * 1.25)), 0.008)
    for t in (0.34, 0.58, 0.80):                                                  # knots
        c = foot + (top - foot) * t
        a = rng.uniform(0, math.tau)
        clay.add(ball(c + V((math.cos(a), math.sin(a), 0)) * r * 0.75, (r * 0.75, r * 0.75, r * 0.95)), 0.012)
    clay.uneven(45, 0.0018, seed)
    ferrule = Clay(top - V((0.04, 0.04, 0.05)), top + V((0.04, 0.04, 0.03)), 0.0016)
    ferrule.add(limb(top - way * 0.030, r * 1.24, top - way * 0.004, r * 1.24))
    ferrule.cut(half_space(top - way * 0.032, way), 0.002).cut(half_space(top - way * 0.002, -way), 0.002)
    hang = V(line[-3][:3])
    return [Piece("Stick", clay, wooden, 450, bone="stick", thin=True), Piece("StickRing", ferrule, brass, 60, bone="stick", thin=True)], hang, side


def purse(hang, side, drop=0.13, bone="bag"):
    """A little handbag with a clasp, hanging on its strap from a point of the crook."""
    hang = V(hang)
    seat = facing(hang - V((0, 0, drop)), (0.25, -1, 0))
    clay = seat.clay((-0.10, -0.06, -0.13), (0.10, 0.06, 0.05), 0.0022)
    clay.add(seat.put(ball((0, 0, -0.060), (0.078, 0.036, 0.052))))
    clay.add(seat.put(ball((0, -0.004, -0.085), (0.070, 0.041, 0.034))), 0.03)
    clay.add(seat.put(limb((-0.045, 0, -0.016), 0.014, (0.045, 0, -0.016), 0.014)), 0.03)
    x, y, z = seat.grid(clay)
    clay.d = clay.d + np.sin(x * 260 + 9 * y) * 0.0024 * smoothstep(-0.085, -0.02, z)
    clay.uneven(24, 0.004, 12)
    metal_ = seat.clay((-0.08, -0.04, -0.05), (0.08, 0.04, 0.04), 0.0016)
    bow = [(-0.062, 0, -0.034, 0.0062), (-0.055, 0, -0.008, 0.0066), (0, 0, 0.004, 0.0068), (0.055, 0, -0.008, 0.0066), (0.062, 0, -0.034, 0.0062)]
    metal_.add(seat.put(rope(bow, 0, 6)))
    for s in (-1, 1):
        metal_.add(seat.put(limb((s * 0.004, 0, 0.004), 0.004, (s * 0.009, -0.002, 0.018), 0.0045)), 0.002)
        metal_.add(seat.put(ball((s * 0.010, -0.002, 0.021), 0.0095)), 0.002)
    strap = Clay(hang - V((0.09, 0.09, drop + 0.05)), hang + V((0.09, 0.09, 0.05)), 0.0019)
    for s in (-1, 1):
        a = V(seat(s * 0.054, 0, -0.010))
        strap.add(rope([(*a, 0.0062), (*(a * 0.55 + hang * 0.45 + V((s * 0.010, 0, 0))), 0.0052), (*(hang + V((s * 0.006, -0.017 * s, 0.004))), 0.0056),
                        (*(hang + V((0, 0, 0.019))), 0.0056)], 0, 6), 0.002)
    return [Piece("Purse", clay, purple, 260, bone=bone, thin=True), Piece("Clasp", metal_, brass, 160, bone=bone, thin=True),
            Piece("Strap", strap, purple, 160, bone=bone, thin=True)]


def slipper(name, seat, bone, size=1.0):
    """A quilted slipper without a heel, with what is left of the fluff round its opening. Its sole is at z = 0, its toe at -y."""
    k = size
    toe, egg = V((0, -0.064, 0.020)) * k, V((0.058, 0.080, 0.066)) * k
    clay = seat.clay((-0.075 * k, -0.165 * k, -0.012), (0.075 * k, 0.145 * k, 0.11 * k), 0.0023)
    clay.add(seat.put(ball(toe, tuple(egg))))
    clay.add(seat.put(ball(toe + V((0.006, -0.040, 0.012)) * k, (0.044 * k, 0.042 * k, 0.044 * k))), 0.03)
    clay.cut(seat.put(ball(toe + V((0, 0.010, 0.0)) * k, tuple(egg - V((0.008,) * 3)))), 0.003)
    hem, lean = V((0, -0.004, 0.016)) * k, V((0, -0.80, -0.60))
    clay.cut(seat.put(half_space(hem, lean)), 0.003)
    sole = clay.blank()
    sole.add(seat.put(ball((0, -0.066 * k, 0.010 * k), (0.064 * k, 0.088 * k, 0.050 * k))))
    sole.add(seat.put(ball((0, 0.072 * k, 0.010 * k), (0.047 * k, 0.058 * k, 0.050 * k))), 0.06)
    sole.cut(seat.put(half_space((0, 0, 0.020 * k), (0, 0.06, -1))), 0.007).cut(seat.put(half_space((0, 0, 0), (0, 0, 1))), 0.006)
    sole.cut(seat.put(ball((0, 0.066 * k, 0.050 * k), (0.046 * k, 0.062 * k, 0.036 * k))), 0.008)                     # worn by a heel
    clay.merge(sole, 0.005)
    x, y, z = seat.grid(clay)
    quilted = np.exp(-(np.sin((x + y) * 105 / k) / 0.22) ** 2) + np.exp(-(np.sin((x - y) * 105 / k) / 0.22) ** 2)
    clay.d = clay.d + quilted * 0.0022 * smoothstep(0.030 * k, 0.040 * k, z)
    rim = []
    for a in np.linspace(-0.12, math.pi + 0.12, 15):                                 # where the opening cuts the upper
        way = V((math.cos(a), -0.60 * math.sin(a), 0.80 * math.sin(a)))
        p, w = [V((u[0] / egg.x, u[1] / egg.y, u[2] / egg.z)) for u in (hem - toe, way)]
        far = (-p.dot(w) + math.sqrt(max(0.0, p.dot(w) ** 2 - w.dot(w) * (p.dot(p) - 1)))) / w.dot(w)
        rim.append((*(hem + way * far), 0.0155 * k))
    down = seat.clay((-0.09 * k, -0.165 * k, -0.01), (0.09 * k, 0.05 * k, 0.16 * k), 0.0023)
    down.add(seat.put(rope(rim, 0, 4)))
    down.uneven(85 / k, 0.0085 * k, 7).uneven(190 / k, 0.0040 * k, 8)

    def inside(p):
        u, v, w = seat.local(p).T / k
        return smoothstep(0.004, 0.012, w) * (1 - smoothstep(0.030, 0.036, w)) * smoothstep(-0.02, 0.0, v) * (1 - smoothstep(0.034, 0.042, np.abs(u)))
    return [Piece("Slipper" + name, clay, quilt, 340, masks={"thread": inside}, bone=bone, thin=True),
            Piece("Fluff" + name, down, fluff, 220, bone=bone, thin=True)]


def doily(under, at, radius=0.16, spikes=16, only=None, over=0.0045):
    """A round lace doily that lies on a clay like a wet cloth."""
    cx, cy = at
    top = V(skin_point(under, (cx, cy, 0.01), (cx, cy, 1.0)))
    clay = Clay((cx - radius * 1.15, cy - radius * 1.15, max(0.0, top.z - 0.11)), (cx + radius * 1.15, cy + radius * 1.15, top.z + 0.09), 0.0021)
    x, y, z = clay.grid()
    full = np.broadcast_arrays(x, y, z)
    d = under.distance(np.stack([v.ravel() for v in full], 1)).reshape(clay.count)
    out, a = np.sqrt((x - cx) ** 2 + (y - cy) ** 2), np.arctan2(y - cy, x - cx)
    edge = radius * (0.94 + 0.06 * np.abs(np.cos(a * spikes / 2)) - 0.02)
    clay.d = np.maximum(np.abs(d - over) - 0.0032, out - edge)
    clay.d = np.broadcast_to(clay.d, tuple(clay.count)).astype("f4").copy()
    far = out * 0 + z * 0
    for count, place, size in ((spikes, 0.86, 0.0095), (spikes, 0.67, 0.0115), (spikes // 2, 0.44, 0.0120), (6, 0.22, 0.0080)):
        for k in range(count):
            b = math.tau * (k + (0.5 if place in (0.67, 0.22) else 0)) / count
            long = 1.6 if place == 0.67 else 1.0
            hx, hy = cx + radius * place * math.cos(b), cy + radius * place * math.sin(b)
            u, w = (x - hx) * math.cos(b) + (y - hy) * math.sin(b), -(x - hx) * math.sin(b) + (y - hy) * math.cos(b)
            clay.d = np.maximum(clay.d, size - np.sqrt((u / long) ** 2 + w ** 2) + far)
    round_ = lambda r: [(cx + r * math.cos(b), cy + r * math.sin(b), 0) for b in np.linspace(0, math.tau, 40)]
    rings = along([round_(radius * f) for f in (0.33, 0.56, 0.77)], 0.003)
    return Piece("Doily", clay, lace, 700, masks={"thread": lambda p: rings(p * (1, 1, 0)) * 0.6}, only=only, thin=True)


def teacup(seat, bone):
    """A cup on its saucer, half full."""
    clay = seat.clay((-0.075, -0.075, -0.005), (0.085, 0.075, 0.085), 0.0019)
    clay.add(seat.put(ball((0, 0, 0.030), (0.068, 0.068, 0.030)))).cut(seat.put(half_space((0, 0, 0.016), (0, 0, -1))), 0.002)
    clay.cut(seat.put(ball((0, 0, 0.040), (0.060, 0.060, 0.030))), 0.002)
    clay.add(seat.put(disc((0, 0, 0.005), (0, 0, 1), 0.030, 0.005, 0.002)), 0.006)
    cup = clay.blank()
    cup.add(seat.put(ball((0, 0, 0.060), (0.044, 0.044, 0.046)))).cut(seat.put(half_space((0, 0, 0.066), (0, 0, -1))), 0.002)
    cup.cut(seat.put(ball((0, 0, 0.064), (0.0385, 0.0385, 0.041))), 0.002)
    cup.add(seat.put(disc((0, 0, 0.016), (0, 0, 1), 0.020, 0.006, 0.002)), 0.004)
    clay.merge(cup, 0.002)
    clay.add(seat.put(ring((0.050, 0, 0.044), (0, 1, 0), 0.0155, 0.0042, 16)), 0.003)
    clay.add(seat.put(disc((0, 0, 0.052), (0, 0, 1), 0.041, 0.002, 0.001)))

    def tea(p):
        u, v, w = seat.local(p).T
        return (1 - smoothstep(0.0365, 0.0380, np.hypot(u, v))) * (1 - smoothstep(0.0560, 0.0575, w)) * smoothstep(0.046, 0.050, w)
    china = fabric("China", "#f4ead6", light="#fffdf4", dark="#a89a86", thread="#8a4a1e", rough=0.16, dab=30, weave=0, wear=0.3)
    return [Piece("Teacup", clay, china, 380, masks={"thread": tea}, bone=bone, thin=True)]


def beads(points, r=0.0075, name="Chain", **more):
    """A string of beads along points."""
    line = curve(points, 12)
    low, high = line.min(0) - 0.03, line.max(0) + 0.03
    clay = Clay(low, high, 0.0019)
    clay.add(rope(points, r * 0.38, 6))
    far, last = 0.0, line[0]
    for p in line:
        far += float(np.linalg.norm(p - last))
        last = p
        if far > r * 2.1:
            far = 0.0
            clay.add(ball(p, r), 0.001)
    return Piece(name, clay, check, 260, thin=True, **more)


class Bits(Clay):
    """Clay for many small things that do not touch each other."""

    def mesh(self, name, smooth=0, biggest=True):
        return super().mesh(name, smooth, False)


def false_teeth(seat, mat, bone, down=False, seed=3, size=1.0):
    """One plate of false teeth: a horseshoe of gum with a row of teeth, which point up, or down."""
    rng, k, s = np.random.default_rng(seed), size, -1 if down else 1
    clay = seat.clay((-0.065 * k, -0.075 * k, -0.035 * k), (0.065 * k, 0.040 * k, 0.035 * k), 0.0016)
    bow = [(0.044 * k * math.sin(a), -0.050 * k * math.cos(a), 0) for a in np.linspace(-1.9, 1.9, 13)]
    clay.add(seat.put(rope([(*p, 0.0115 * k) for p in bow], 0, 3)))
    clay.add(seat.put(ball((0, -0.004 * k, -s * 0.004 * k), (0.040 * k, 0.042 * k, 0.006 * k))), 0.006)
    for a in np.linspace(-1.72, 1.72, 11):
        long = 0.022 * k * rng.uniform(0.75, 1.2) * (1.15 if abs(a) < 0.4 else 1)
        clay.add(seat.put(block((0.046 * k * math.sin(a), -0.052 * k * math.cos(a), s * (0.006 * k + long * 0.5)), (0.0145 * k, 0.0105 * k, long), 0.0042 * k,
                                (rng.uniform(-8, 8), rng.uniform(-9, 9), math.degrees(a)))), 0.001)
    gum = lambda p: 1 - smoothstep(0.006 * k, 0.010 * k, seat.local(p)[:, 2] * s)
    return [Piece("Plate" + ("Up" if down else "Low"), clay, mat, 340, "Skin", {"flush": gum, "wet": lambda p: np.full(len(p), 0.6)}, bone=bone, thin=True)]


def fishbone(seat, mat, **more):
    """What is left of a fish: along x, looking out along -y."""
    clay = seat.clay((-0.18, -0.05, -0.08), (0.16, 0.03, 0.08), 0.0019)
    back = lambda x: (x, -0.010 - 0.006 * math.sin(x * 20), 0.014 * math.sin(x * 14))
    clay.add(seat.put(rope([(*back(x), 0.0068) for x in np.linspace(-0.115, 0.085, 9)], 0, 3)))
    for i, x in enumerate(np.linspace(-0.082, 0.050, 6)):
        px, py, pz = back(x)
        clay.add(seat.put(ball((px, py, pz), 0.0098)), 0.003)
        for s in (-1, 1):
            long = (0.030 + 0.030 * (i / 5)) * (0.9 if s > 0 else 1.05)
            rib = [(px, py, pz, 0.0050), (px - 0.010, py - 0.016, pz + s * long * 0.6, 0.0042), (px - 0.024, py - 0.004, pz + s * long, 0.0030)]
            clay.add(seat.put(rope(rib, 0, 4)), 0.003)
    for s in (-1, 0, 1):
        clay.add(seat.put(rope([(*back(-0.110), 0.006), (-0.140, -0.014, s * 0.022, 0.0052), (-0.160, -0.016, s * 0.040, 0.0034)], 0, 3)), 0.003)
    clay.add(seat.put(ball((0.112, -0.012, 0.012), (0.040, 0.020, 0.031))), 0.006)
    clay.cut(seat.put(ball((0.118, -0.034, 0.022), (0.0115, 0.022, 0.0115))), 0.003)
    clay.cut(seat.put(rope([(0.160, -0.02, -0.004, 0.005), (0.125, -0.022, -0.006, 0.0035)], 0, 3)), 0.003)
    return [Piece("Fishbone", clay, mat, 420, "Skin", thin=True, **more)]


# --------------------------------------------------------------- Nan herself

H, TABLE, STRAY = 0.46, (0.37, -0.47), V((-0.33, -0.48, 0.098))                     # STRAY: the eye that swims in front of her
BUBBLES = (("3", -0.13, -0.585, 0.036, None), ("4", -0.50, -0.36, 0.044, 0.25), ("6", 0.53, -0.22, 0.050, 0.40), ("7", -0.16, 0.50, 0.046, 0.35))
LEAN = V((0.06, 0.03, 0.68))
sick = wax("Wax", spots="#5a1d4a", spot_size=0.030)


def boil(who, p, r):
    """A swollen place with something glowing in it."""
    point = np.array(p, "f4")
    far = lambda c: abs(float(c.distance(point[None])[0]))
    clays = sorted((who.clays["face"], who.clays["body"]), key=far)
    way = outward(clays[0], p)
    for c in clays:
        if c is clays[0] or (far(c) < 0.03 and np.all(point - r * 3 > c.low) and np.all(point + r * 3 < c.low + c.voxel * (c.count - 1))):
            c.add(ball(p - way * r * 0.45, r * 1.50), r * 1.1)
    who.boils.append((p + way * r * 0.50, r, way))


def claws(arm, heart, way, palm, thumb, big=1.212, bent=0.55, seed=3):
    """Draws the four fingers of a hand out into roots that feel their way over the floor, and lets one too many grow. Returns a line for each."""
    rng, lines, flat = np.random.default_rng(seed), [], V((way.x, way.y, 0)).normalized()
    for across, far in ((0.040, 0.86), (0.015, 1.22), (-0.010, 0.98), (-0.034, 0.66)):                # where dribblings.py has put them
        a = heart + thumb * across * big + way * 0.015 * big
        b = a + (way + thumb * across * 2.5 + palm * (0.35 * bent - 0.12)).normalized() * 0.0825 * big * far
        c = b + (way * (1 - 0.5 * bent) + thumb * across * 2.0 + palm * (1.5 * bent + 0.10)).normalized() * 0.0858 * big * far
        c.z = max(c.z, 0.015)
        d = c + (flat + thumb * (across * 7 + rng.normal(0, 0.15))) * 0.050 * (0.5 + 0.5 * far) + V((0, 0, 0.011))
        e = d + (flat + thumb * (across * 12 + rng.normal(0, 0.35))) * 0.055 * (0.5 + 0.5 * far)
        lines.append([a, b, c, d, V((e.x, e.y, 0.005))])
    out = lambda u, v, z: V((*(heart - thumb * u - way * v).xy, z))
    lines.append([heart - thumb * 0.030, out(0.072, 0.000, 0.088), out(0.110, 0.012, 0.030), out(0.140, 0.000, 0.022), out(0.185, -0.022, 0.005)])
    for i, line in enumerate(lines):
        fat = (0.0165, 0.0180, 0.0150, 0.0118, 0.0042) if i == 4 else (0.010, 0.010, 0.0170, 0.0118, 0.0042)
        arm.add(rope([(*p, r) for p, r in zip(line, fat)], 0, 4), 0.010)
    arm.cut(half_space((0, 0, 0.001), (0, 0, 1)), 0.003)
    return lines


def held(plain, spots):
    """Weights like plain, but the skin round each spot goes with the bone of the spot. spots: (bone, centre, radius)."""
    def weights(p):
        out = dict(plain(p))
        for bone, c, r in spots:
            there = 1 - smoothstep(r * 1.15, r * 2.3, np.linalg.norm(p - np.array(c, "f4"), axis=1))
            out = {n: w * (1 - there) for n, w in out.items()}
            out[bone] = there
        return out
    return weights


def grip(bones, side, lines, tube, strings):
    """Weights of an arm whose fingers have bones of their own, and its drips too. tube: the bare arm. strings: (root, end) of every drip."""
    def weights(p):
        whole, names = character.share(p, bones, [n + side for n in ("arm1", "arm2", "arm3", "hand")])
        gaps = np.stack([rope(line, 0.001, 1)[2](*p.T) for line in lines])
        mine, out = gaps.argmin(0), {}
        for i, line in enumerate(lines):
            way = np.array((line[1] - line[0]).normalized(), "f4")
            out[f"finger{i + 1}{side}"] = (mine == i) * (1 - smoothstep(0.024, 0.040, gaps[i])) * smoothstep(0.0, 0.05, (p - np.array(line[0], "f4")) @ way)
        beside = np.stack([np.hypot(p[:, 0] - root.x, p[:, 1] - root.y) for root, _ in strings])
        loose, mine = smoothstep(0.002, 0.028, tube(*p.T)) * (1 - sum(out.values())), beside.argmin(0)
        for i, (root, _) in enumerate(strings):
            out[f"string{i + 1}{side}"] = (mine == i) * loose * (1 - smoothstep(0.036, 0.058, beside[i])) * (p[:, 2] < root.z + 0.01)
        rest = 1 - sum(out.values())
        return {**{n: whole[:, i] * rest for i, n in enumerate(names)}, **out}
    return weights


def spoil(who):
    """Everything that is wrong with her skin, before it is finished."""
    face, body, k = who.clays["face"], who.clays["body"], who.size
    who.locks = []
    for u, turn_, long in ((-0.215, 0.5, 0.30), (-0.185, 2.0, 0.22), (-0.03, 1.0, 0.15), (0.00, 3.2, 0.24), (0.195, 0.2, 0.33), (0.225, 1.4, 0.26),
                           (0.170, 2.6, 0.18), (-0.240, 3.0, 0.20)):
        strand = lambda t: who.on(u * k + (0.010 + 0.016 * t) * math.sin(6 * t + turn_), (0.335 - long * t) * k, 0.008 + 0.010 * math.sin(3.0 * t))
        who.locks.append([(*strand(t), 0.0056 - 0.0020 * t) for t in np.linspace(0, 1, 9)])
    # the glasses: the left rim is going under
    (cr, rr, wr), (cl, rl, wl) = who.eyes[".R"], who.eyes[".L"]
    who.rims = {".R": (cr + who.out * rr * 0.95 - who.across * 0.012, 0.094, (wr * 0.2 + who.out * 0.8).normalized()),
                ".L": (cl + who.out * rl * 0.40, rl * 1.07, (wl * 0.35 + who.out * 0.65).normalized())}
    c, r, w = who.rims[".L"]
    side = (who.across - w * who.across.dot(w)).normalized()
    upward = w.cross(side) if w.cross(side).dot(who.up) > 0 else -w.cross(side)
    edge = lambda a, out=0.0, lift=0.0: c + (side * math.cos(a) + upward * math.sin(a)) * (r + out) + w * lift
    face.add(rope([(*edge(a, 0.004, 0.002), 0.019 + 0.007 * math.sin(a * 5)) for a in np.linspace(math.pi * 1.12, math.pi * 1.78, 9)], 0, 3), 0.022)
    face.add(run([edge(1.15, 0.045, -0.035), edge(1.2, 0.010, 0.010), edge(1.25, -0.020, 0.024), edge(1.3, -0.055, 0.020)], 0.0125, 0.020), 0.012)
    # the eye that swims in the puddle
    body.add(ball((STRAY.x, STRAY.y, 0.02), (0.135, 0.120, 0.060)), 0.06).add(ball(STRAY - V((0, -0.006, 0.030)), 0.076), 0.04)
    body.cut(ball(STRAY, 0.0685), 0.004)
    who.eyeballs = []
    for name, x, y, r, open_ in BUBBLES:
        ground = skin_point([body], (x, y, 0.004), (x, y, 1.0))
        if ground[2] > 0.5:                                                       # no wax there
            continue
        c = V((x, y, float(ground[2]) + r * 0.25))
        body.add(ball(c - V((0, -r * 0.05, r * 0.40)), r * 1.16), r * 0.8)
        body.cut(ball(c, r * 1.02), 0.003)
        who.eyeballs.append((name, c, r, open_))
    for x, y, wide in ((*TABLE, 0.18), (0.04, -0.60, 0.10)):
        body.add(ball((x, y, 0.0), (wide, wide * 0.9, 0.054)), 0.05)
    for x, y in ((-0.40, -0.545), (0.11, -0.490)):                                 # the chin ends before the false teeth and behind the tongue
        above = both(half_space((0, y, 0.085), (0, 0.573, -0.819)), half_space((0, -0.43, 0), (0, 1, 0)))
        face.cut(both(above, half_space((x, 0, 0), (-1, 0, 0))), 0.012)
    # a collar round the stick
    who.foot = who.skin(125, 0.13, -0.05)
    lean = LEAN.normalized()
    body.add(limb(who.foot, 0.060, who.foot + lean * 0.12, 0.022), 0.05)
    # boils
    who.boils = []
    for u, v, r in ((-0.205, 0.00, 0.030), (-0.170, -0.065, 0.018), (-0.235, -0.070, 0.014), (0.225, -0.12, 0.024), (0.03, 0.24, 0.022)):
        boil(who, V(who.on(u * k, v * k, 0)), r)
    for angle, z, r in ((-112, 0.27, 0.040), (-126, 0.19, 0.025), (-98, 0.18, 0.020), (66, 0.20, 0.032), (80, 0.14, 0.020)):
        boil(who, V(who.skin(angle, z)), r)
    # veins that stand out
    who.veins = []
    for a, z0, z1 in ((-60, 0.30, 0.05), (-82, 0.24, 0.05), (-35, 0.16, 0.05), (48, 0.26, 0.05), (100, 0.28, 0.06), (150, 0.34, 0.06), (-150, 0.34, 0.06),
                      (72, 0.13, 0.04)):
        line = [who.skin(a + 9 * math.sin(7 * t + a) + 5 * math.sin(15 * t), z0 + (z1 - z0) * t, 0.0015) for t in np.linspace(0, 1, 9)]
        who.veins.append(line)
        m = line[3]
        who.veins.append([m, *[who.skin(a + 14 * t + 5 * math.sin(9 * t), z0 + (z1 - z0) * (0.37 + 0.30 * t), 0.0012) for t in (0.5, 1.0)]])
    for a in np.linspace(0.2, math.tau - 0.6, 8):                                  # round the big eye
        u, v = who._where(*cl)
        line = []
        for t in np.linspace(0, 1, 5):
            far, b = rl * (1.22 + 0.75 * t), a + 0.25 * math.sin(4 * t)
            line.append(who.on(u + math.cos(b) * far, v + math.sin(b) * far, 0.001))
        who.veins.append(line)
    for n, line in enumerate(who.veins):
        (face if n >= len(who.veins) - 8 else body).add(rope([(*p, 0.0064 - 0.0026 * i / len(line)) for i, p in enumerate(line)], 0, 3), 0.007)
    # warts, and the skin that hangs from her arms
    face.warts(scatter(face, 34, 5, lambda p: smoothstep(0.05, 0.10, p[:, 2]), 0.035), (0.004, 0.012), 3)
    body.warts(scatter(body, 60, 6, lambda p: smoothstep(0.03, 0.06, p[:, 2]), 0.045), (0.005, 0.014), 4)
    who.strings = {}
    for side, path in ARMS.items():
        arm, line = who.clays["arm" + side], curve([p[:4] for p in path], 8)
        who.strings[side] = rope(list(line), 0, 1)[2], []
        for i, (t, long) in enumerate(((0.16, 0.10), (0.27, 0.17), (0.36, 0.11), (0.47, 0.20), (0.58, 0.13), (0.70, 0.15), (0.82, 0.07))):
            p = line[int(t * (len(line) - 1))]
            long = min(long, p[2] - 0.075)
            if long > 0.03:
                down = [p[:3], p[:3] - (0.004, 0, p[3] + long * 0.5), p[:3] - (0, 0.004, p[3] + long)]
                arm.add(run(down, 0.0075 + 0.003 * (i % 2), 0.015 + 0.004 * (i % 3)), 0.020)
                who.strings[side][1].append((V(p[:3]) - V((0, 0, p[3])), V(down[-1])))
        arm.warts(scatter(arm, 16, 7, None, 0.03), (0.003, 0.008), 5).folds(46, 0.0022, 3, (1, 1, 1), 0.25)
    who.claws = {side: claws(who.clays["arm" + side], *who.hands[side], seed=seed) for side, seed in zip(SIDES, (3, 8))}
    for c, r, _ in who.boils:
        for clay in (face, body):
            clay.cut(ball(c, r * 1.02), 0.003)
    who.spots = [(f"boil{i}", c, r) for i, (c, r, _) in enumerate(who.boils, 1)]
    who.spots += [("stray", STRAY, 0.067)] + [("bubble" + name, c, r) for name, c, r, _ in who.eyeballs]
    plain = who._body_weights
    who._body_weights, who._face_weights = held(plain, who.spots), held(who._face_weights, who.spots)
    for i, (c, r, way) in enumerate(who.boils, 1):
        holds = {n: float(w[0]) for n, w in plain(np.array([c], "f4")).items()}
        who.bones[f"boil{i}"] = Bone(c, c + way * r, "face" if i <= 5 else max(holds, key=holds.get), r)
    sore = near(*[(c, r * 3.0) for c, r, _ in who.boils], (STRAY, 0.135), *[(c, r * 1.9) for name, c, r, open_ in who.eyeballs])
    vein = along(who.veins, 0.0095)
    who.sore = lambda p: np.maximum(sore(p), vein(p))
    who.masks["flush"] = who.sore
    who.masks["spots"] = lambda p: smoothstep(0.10, 0.24, p[:, 2]) * 0.9


ARMS = {".R": [(-0.16, 0.02, 0.25, 0.055), (-0.34, 0.05, 0.40, 0.027), (-0.49, 0.02, 0.485, 0.037), (-0.60, -0.18, 0.31, 0.024), (-0.66, -0.43, 0.105, 0.024)],
        ".L": [(0.20, 0.03, 0.20, 0.050), (0.40, 0.08, 0.29, 0.026), (0.60, 0.02, 0.36, 0.036), (0.68, -0.20, 0.24, 0.023), (0.66, -0.42, 0.105, 0.023)]}
REACH = {side: ((s * 0.10, -0.95, -0.22), (0, 0, -1), 0.55) for side, s in ((".R", -1), (".L", 1))}
who = Dribbling(height=H, puddle=0.72, oval=1.20, girth=0.66, lean=(0.02, 0.05), face=0.33, slide=0.17, tilt=13, eyes=(0.062, 0.116), lids=(0.12, 0.60),
                lid_lean=(0.26, -0.25), drips=26, melted=1.0, look_up=52, mouth=0.36, gape=0.042, smile=0.15, teeth=0, seed=6, arm_paths=ARMS, hand_pose=REACH,
                hand_size=1.35, face_size=0.96, look=(0, -8), skin=sick, faces={"arm": 2000}, more=spoil)
k = who.size
log(f"middle {tuple(round(v, 3) for v in who.middle)} size {k:.2f} round {who.round:.3f} out {tuple(round(v, 2) for v in who.out)}")
for side, (c, r, way) in who.eyes.items():
    log(f"eye{side} {tuple(round(v, 3) for v in c)} {r} {tuple(round(v, 2) for v in way)}")


def sore_eye(name, c, r, look_, iris_size, pupil_size, parent):
    return eye(name, c, r, look=look_, iris_size=iris_size, pupil_size=pupil_size, parent=parent)


(cr, rr, wr), (cl, rl, wl) = who.eyes[".R"], who.eyes[".L"]
for name in ("Eye.R", "Eye.L"):
    who.swap(name)
who.add(sore_eye(".R", cr, rr, (0.10, -0.90, 0.42), 23, 15, "face"), sore_eye(".L", cl, rl, (-0.06, -0.93, 0.36), 17, 6, "face"))
who.add(sore_eye(".Stray", STRAY, 0.067, (0.12, -0.86, 0.50), 21, 8, "stray"),
        who.lid(".Stray", STRAY, 0.067, 0.55, (0.25, -0.1), V((0.1, -0.75, 0.65)), parent="stray"))
who.bones["stray"] = Bone(STRAY - V((0, 0, 0.05)), STRAY + V((0, 0, 0.03)), "lobe4", 0.08, (0, -1, 0))
for n, (name, c, r, open_) in enumerate(who.eyeballs):
    behind = c.y > 0.2
    way = V((-c.x * 0.5, -1.9 - c.y, 1.15)).normalized() if not behind else V((-0.1, 1, 0.55)).normalized()      # all look at the same guest, one keeps watch
    who.add(sore_eye("." + name, c, r, way, 24 - n, 8 + 2 * (n % 3), "bubble" + name))
    lobe = ("lobe2" if c.x > 0 else "lobe3") if behind else "lobe1" if c.x > 0 else "lobe4"
    who.bones["bubble" + name] = Bone(c - V((0, 0, r)), c + V((0, 0, r * 0.5)), lobe, r * 1.3, (0, -1, 0))
    if open_ is not None:
        who.add(who.lid("." + name, c, r, open_, (0.25, -0.1), V((0.05, 0.75 if behind else -0.75, 0.65)), parent="bubble" + name))
for name in ("Face", "Body"):                                                     # sore places on the face too
    piece = next(p for p in who.pieces if p.name == name)
    old = np.empty(len(piece._points), "f4")
    piece.high.data.attributes["flush"].data.foreach_get("value", old)
    piece._write("flush", np.clip(np.maximum(old, who.sore(piece._points)), 0, 1))

# what glows in her, what swims in her, what hangs from her
sacs = np.array([c for c, r, _ in who.boils], "f4")
glowing = Bits(sacs.min(0) - 0.06, sacs.max(0) + 0.06, 0.0030)
for c, r, way in who.boils:
    glowing.add(ball(c + way * r * 0.22, (r, r, r * 0.95)))
nearest = lambda p: np.linalg.norm(p[:, None] - sacs[None], axis=2).argmin(1)
tops, sizes = np.array([way for _, _, way in who.boils], "f4"), np.array([r for _, r, _ in who.boils], "f4")
ripe = lambda p: smoothstep(0.50, 1.15, ((p - sacs[nearest(p)]) * tops[nearest(p)]).sum(1) / sizes[nearest(p)])
who.add(Piece("Boils", glowing, blister("Boils"), 400, "Glow", {"ripe": ripe}, thin=True,
              weights=lambda p: {f"boil{i + 1}": (nearest(p) == i).astype("f4") for i in range(len(sacs))}))
slime = flesh("Slime", "#cfe86a", light="#f4fbc4", dark="#7da03a", rough=0.14, dab=40, contrast=0.8, pores=0.0)
strings, threads = Bits(np.array(who.at["mouth"]) - (0.21, 0.14, 0.09), np.array(who.at["mouth"]) + (0.25, 0.24, 0.18), 0.0021), []
for t, fat in ((-0.78, 0.8), (-0.52, 1.2), (-0.20, 0.7), (0.14, 1.0), (0.44, 0.8), (0.70, 1.3)):
    a, b = who.lip(t, 1, 0.004), who.lip(t + 0.05, -1, 0.006)
    strings.add(rope([(*(a + who.up * 0.010), 0.0100 * fat), (*a.lerp(b, 0.25), 0.0060 * fat), (*(a.lerp(b, 0.62) + who.out * 0.004), 0.0048 * fat),
                      (*(b - who.up * 0.008), 0.0105 * fat)], 0, 4), 0.004)
    threads.append((a, b))


def stretch(p):
    """The strings hang between the lips: above they go with the face, below with the jaw."""
    share_ = np.stack([np.clip((p - np.array(a, "f4")) @ np.array(b - a, "f4") / (b - a).length ** 2, 0, 1) for a, b in threads])
    gap = np.stack([np.linalg.norm(p - np.array(a, "f4") - s[:, None] * np.array(b - a, "f4"), axis=1) for s, (a, b) in zip(share_, threads)])
    jaw = smoothstep(0.06, 0.94, np.take_along_axis(share_, gap.argmin(0)[None], 0)[0])
    return {"face": 1 - jaw, "jaw": jaw}


who.add(Piece("Drool", strings, slime, 420, "Skin", {"wet": lambda p: np.ones(len(p))}, weights=stretch, thin=True))
rng = np.random.default_rng(21)
for name, up, count, bone in (("Up", 1, 11, "face"), ("Low", -1, 8, "jaw")):               # too many, and none straight
    row, gums = Bits(np.array(who.at["mouth"]) - (0.21, 0.14, 0.09), np.array(who.at["mouth"]) + (0.25, 0.24, 0.19), 0.0021), []
    for i in range(count):
        t = -0.88 + 1.76 * (i + rng.uniform(0.25, 0.75)) / count
        p, wide = who.lip(t, up, rng.uniform(-0.016, 0.000) * k), rng.uniform(0.0080, 0.0135) * k
        d = (who.up * -up + who.across * rng.normal(0, 0.26) + who.out * rng.uniform(-0.10, 0.30)).normalized()
        row.add(limb(p - d * 0.012, wide * 1.25, p + d * rng.uniform(0.016, 0.042) * (1.15 - 0.6 * t * t) * k, wide * rng.uniform(0.35, 0.75)), 0.001)
        row.add(ball(p - d * 0.004, wide * 1.45), 0.004)
        gums.append((p - d * 0.004, wide * 2.3))
    who.add(Piece("Teeth" + name, row, who.teeth_mat, 380, "Skin", {"flush": near(*gums)}, bone=bone, thin=True))
over = lambda x, y, lift: V(skin_point([who.clays["body"]], (x, y, 0.004), (x, y, 1.0), lift))
path = [(*(who.lip(0.02, -1, -0.075 * k) + who.up * 0.012), 0.030), (*(who.lip(0.16, -1, -0.020 * k) + who.up * 0.020), 0.033),
        (*(who.lip(0.24, -1, 0.040 * k) + who.up * 0.006), 0.032), (*(who.lip(0.30, -1, 0.045 * k) - who.up * 0.070), 0.030),
        (*over(0.175, -0.49, 0.018), 0.026), (*over(0.245, -0.50, 0.018), 0.022), (*over(0.298, -0.490, 0.050), 0.016), (0.322, -0.482, 0.128, 0.011)]
tongue = Clay(np.min([q[:3] for q in path], 0) - 0.045, np.max([q[:3] for q in path], 0) + 0.045, 0.0023)
tongue.add(rope(path, 0, 5))
line = curve(path, 5)
tongue.cut(rope([q[:3] + np.array((0, -0.25, 0.95), "f4") * q[3] for q in line[6:-4]], 0.0030, 2), 0.011)
tongue.warts(scatter(tongue, 90, 9, None, 0.009), (0.0016, 0.0034), 2)
who.swap("Tongue")
licks = flesh("Tongue", "#d02a5e", light="#f48aa0", dark="#5e0f30", flush="#8f1c46", rough=0.14, dab=40, contrast=1.4)
who.add(Piece("Tongue", tongue, licks, 460, "Skin", only=["jaw", "tongue1", "tongue2", "tongue3", "tongue4", "tongue5"], thin=True))
who.bones.update(chain("tongue", path[2:], "jaw", [0.035, 0.034, 0.030, 0.026, 0.022]))
loose = Bits((-0.50, -0.68, 0.0), (0.52, -0.18, 0.14), 0.0022)
rng = np.random.default_rng(4)
for x, y in ((-0.16, -0.56), (-0.10, -0.50), (0.17, -0.55), (-0.20, -0.44), (0.22, -0.60), (-0.44, -0.40)):
    p = V(skin_point(who.clays["body"], (x, y, 0.004), (x, y, 1.0), 0.002))
    d = V((rng.normal(0, 0.7), rng.normal(0, 0.7), 1)).normalized()
    loose.add(limb(p - d * 0.006, 0.0115, p + d * 0.017, 0.0075))
who.add(Piece("LooseTeeth", loose, who.teeth_mat, 150, "Skin", only=["puddle", "lobe1", "lobe4"], thin=True))

pink = flesh("Plate", "#ece0b4", light="#fbf6dc", dark="#8f7638", flush="#e0296c", rough=0.16, dab=60, pores=0.0)
p = V(skin_point(who.clays["body"], (0.04, -0.60, 0.004), (0.04, -0.60, 1.0), 0.004))
who.add(false_teeth(Seat(p, (-6, 4, 14)), pink, "bite1", size=1.15),
        false_teeth(Seat(p + V((0.004, 0.012, 0.040)), (-34, 0, 14)), pink, "bite2", True, 5, 1.15))
who.bones["bite1"] = Bone(p, p + V((0, -0.06, 0)), "puddle", 0.05)
who.bones["bite2"] = Bone(p + V((0, 0.03, 0.03)), p + V((0, -0.03, 0.06)), "bite1", 0.05)
p = who.skin(-47, 0.155, 0.002)
way = outward(who.clays["body"], p)
bare = flesh("Bone", "#e9dfb6", light="#fbf6e0", dark="#8a7a44", rough=0.4, dab=50)
who.add(fishbone(facing(p, (way.x, way.y, way.z * 0.8), (0.35, 0, 1)), bare, only=["body1", "body2", "puddle"]))

# the cap with its ice bag
up = (who.up * 0.86 + who.out * 0.42).normalized()
back = (-who.out + up * who.out.dot(up)).normalized()
crown = Seat(who.on(0.0, 0.43 * k, -0.036), axes=(back.cross(up), back, up))
top = Seat(crown(-0.035, -0.045, 0.145), axes=(V((1, 0, 0)), V((0, 0.94, 0.34)), V((0, -0.34, 0.94))))
cap = shower_cap(crown, 0.180, 0.170)
who.add(cap, ice_bag(top))
spill = Bits(np.array(crown(0, 0, 0.04)) - 0.36, np.array(crown(0, 0, 0.04)) + 0.36, 0.0034)
for deg, far, fat in ((-82, 0.02, 1.0), (-48, -0.06, 1.3), (-14, 0.00, 0.9), (24, -0.09, 1.2), (58, -0.02, 1.4), (100, -0.05, 1.0), (160, -0.06, 1.2)):
    b = math.radians(deg)
    way = lambda q, h: crown(math.sin(b) * q, -math.cos(b) * q, h)
    line = [V(skin_point([cap[0].clay], crown(0, 0, 0.03), way(q, h), 0.002)) for q, h in ((0.05, 0.25), (0.14, 0.24), (0.20, 0.17), (0.25, 0.08))]
    spill.add(run([*line, way(0.262, -0.005), way(0.266, -0.030 + far)], 0.0150 * fat, 0.0225 * fat), 0.012)
spill.add(ball(crown(-0.01, 0.0, 0.158), (0.115, 0.110, 0.030)), 0.02)
who.add(Piece("Spill", spill, who.wax, 600, "Skin", {"wet": lambda p: np.ones(len(p)), "spots": lambda p: np.full(len(p), 0.5)}, bone="cap", thin=True))
ends = np.array([q[:3] for lock in who.locks for q in lock], "f4")
hair = Bits(ends.min(0) - 0.02, ends.max(0) + 0.02, 0.0023)
for lock in who.locks:
    hair.add(rope(lock, 0, 3))
who.add(Piece("Hair", hair, straw, 500, only=["face", "cap"], thin=True))
who.bones["cap"] = Bone(crown(0, 0, 0), crown(0, 0, 0.16), "face", 0.2, (0, -1, 0))
who.bones["icebag"] = Bone(top(0, 0, 0), top(0, 0, 0.12), "cap", 0.12, (0, -1, 0))

# the glasses, sunk in on her left
got, frame = glasses(who.rims)
who.add(got)
bridge = who.rims[".R"][0].lerp(who.rims[".L"][0], 0.5)
who.bones["glasses"] = Bone(bridge, bridge + who.out * 0.1, "face", 0.1)

cord = []
for s in (-1, 1):
    c, r, w = who.rims[".R" if s < 0 else ".L"]
    hinge = c + who.across * s * (r + 0.008) + who.up * r * 0.30 - w * 0.03
    cord.append([hinge, hinge + V((s * 0.022, 0.01, -0.045)), *[who.skin(s * a, z, 0.006) for a, z in ((88, 0.235), (104, 0.20), (122, 0.20), (140, 0.25))]])


def loop(hinge):
    """A string that hangs from the glasses and lies on her, and goes flat with her."""
    def weights(p):
        far = smoothstep(0.05, 0.16, np.linalg.norm(p - np.array(hinge, "f4"), axis=1))
        return {**{n: w * far for n, w in who._body_weights(p).items()}, "face": 1 - far}
    return weights


who.add(*[beads(line, 0.0075, "Chain" + n, weights=loop(line[0])) for line, n in zip(cord, SIDES)])

# the stick that stands by itself, and the bag on it
got, hang, side = walking_stick(who.foot, who.foot + LEAN)
who.add(got, purse(hang, side))
who.bones["stick"] = Bone(who.foot, who.foot + LEAN, "puddle", 0.05, (0, -1, 0))
who.bones["bag"] = Bone(hang, hang - V((0, 0, 0.13)), "stick", 0.05, (0, -1, 0))

# what floats along
def shore(x, y, lift=0.0):
    """The wax at x and y, or the next place towards the middle where there is some."""
    for near_ in np.linspace(1, 0.5, 11):
        p = V(skin_point(who.clays["body"], (x * near_, y * near_, 0.005), (x * near_, y * near_, 1.0), lift))
        if p.z < 0.45:
            return p
    return p


p, q, c = shore(-0.58, -0.08, -0.010), shore(0.50, 0.00, -0.030), shore(*TABLE)
who.add(slipper("R", Seat(p, (-22, 0, -62)), "slipper.R", 1.1), slipper("L", Seat(q, (-30, 0, 64)), "slipper.L", 1.1))
who.bones["slipper.R"] = Bone(p, p + V((-0.05, -0.1, 0)), "lobe4", 0.08)
who.bones["slipper.L"] = Bone(q, q + V((0, -0.1, 0)), "lobe1", 0.08)
who.add(doily(who.clays["body"], c[:2], 0.135, only=["puddle", "lobe1", "lobe2"]), teacup(Seat(c + V((0, 0, 0.007)), (4, 3, 30)), "cup"))
who.bones["cup"] = Bone(c, c + V((0, 0, 0.08)), "lobe1", 0.05, (0, -1, 0))
who.add(sore_eye(".Tea", c + V((0, 0, 0.050)), 0.028, (-0.25, -0.75, 0.65), 24, 10, "cup"))

for side, lines in who.claws.items():                                              # every finger by itself
    arm = next(p for p in who.pieces if p.name == "Arm" + side)
    arm.weights = grip(who.bones, side, lines, *who.strings[side])
    for i, line in enumerate(lines, 1):
        who.bones[f"finger{i}{side}"] = Bone(line[0], line[3], "hand" + side, 0.03, (0, 0, 1))
    for i, (root, end) in enumerate(who.strings[side][1], 1):
        middle = lambda n: (who.bones[n].head.lerp(who.bones[n].tail, 0.5) - root).length
        who.bones[f"string{i}{side}"] = Bone(root, end, min((n + side for n in ("arm1", "arm2", "arm3")), key=middle), 0.02, (0, -1, 0))
who.at.update(tea=c + V((0, 0, 0.055)), teeth=who.bones["bite1"].head, hook=hang, crown=V(crown(0, 0, 0.17)))
who.face = (tuple(who.middle + V((0, 0, 0.02))), 0.72)
who.finish("dribbling_nan", widest=57, more_views={
    "high": ((0.25, -1, 0.75), (0, 0, 0.3), 1.6), "mouth": ((0.15, -1, 0.45), tuple(who.at["mouth"] + V((0.03, -0.05, 0.0))), 0.62),
    "shoes": ((-0.3, -1, 0.7), (-0.47, -0.28, 0.06), 0.62), "tea": ((0.3, -1, 0.9), tuple(c), 0.42),
    "purse": ((-0.2, -1, 0.15), tuple(hang - V((0, 0, 0.1))), 0.42), "cap": ((-0.5, -0.9, 0.9), tuple(crown(0, 0, 0.08)), 0.62),
    "claw": ((0.5, -1, 0.5), (0.68, -0.58, 0.05), 0.5), "meet": ((0.30, -1, 0.55), tuple(who.middle + V((0, 0, 0.02))), 0.85)})
