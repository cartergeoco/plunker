"""Gale, a Gustling: a lady on her way to somewhere nice. She has been for years, and nobody has told her.

Legs like a heron in torn stockings, make-up that ran off with the wind, greasy hair with lodgers in it, two metres of wet scarf,
an umbrella that gave up long ago, and a handbag that bites. The wind blows from her right (-X) to her left, as on everybody of her kind."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from gustlings import *

kit.reset()

RASPBERRY, WHITE, MUSTARD, WINE = "#c7376c", "#d8cfae", "#a8862a", "#8c2340"

# ------------------------------------------------------------------- colours


def knitted(name, one, two, stain, rough=0.92):
    """Wool in two colours that has seen much. The mask "stripes" says where the second one is, and "wet" where it drips."""
    s = Shader(name)
    broad, fine, mottle = s.dabs(24, (0.45, 1, 1), 0.3), s.dabs(62, (0.4, 1, 1), 0.25), s.noise(7, 4, 0.55)
    tone = (broad * 0.32 + fine * 0.2 + mottle * 0.6 - 0.52) * 1.4 + 0.5
    shades = lambda c: s.mix(s.mix(rgb(shift(c, -0.42)), rgb(c), tone.step(0.0, 0.5)), rgb(shift(c, 0.35)), tone.step(0.5, 1.0) * 0.7)
    c = s.mix(shades(one), shades(two), s.mask("stripes"))
    c = s.mix(c, rgb(stain), (s.noise(5, 4, 0.6) + (broad - 0.5) * 0.25).step(0.50, 0.64) * 0.65)
    wet = s.mask("wet")
    c = s.mix(c, rgb(shift(one, -0.72)), wet * 0.6)
    hollow = s.cavity()
    c = s.mix(c, rgb(shift(one, -0.62)), hollow * 0.62)
    return s.done(c, rough=fine * 0.1 + rough - 0.05 - wet * 0.6, height=broad * 0.5 + s.noise(210, 2) * 0.5, depth=0.0009)


wool = knitted("Wool", RASPBERRY, WHITE, MUSTARD)
locks = hide("Hair", "#a98a3c", light="#e2cf7c", dark="#3b2418", flush="#7a2f5a", tips="#e6dcae", rough=0.24, dab=30, contrast=1.7, pores=0.0006)
scalp_skin = hide("Scalp", "#d98a8a", light="#f0c0a8", dark="#7a3350", flush="#b8305a", spots="#7a3f6e", spot_size=0.03, rough=0.28, dab=30, contrast=1.3, pores=0.0007)
pale_skin = flesh("Pale", "#d9cdb8", light="#f6f0dc", dark="#7e6a70", flush="#c8506e", rough=0.22, dab=46, contrast=1.3)
gum_skin = flesh("Gums", "#b72d5e", light="#ee7ba0", dark="#4d0f2e", flush="#e0407f", rough=0.15, dab=46, contrast=1.4)
fang = flesh("Fangs", "#cdb56a", light="#efe2a6", dark="#5f431c", flush="#e0407f", rough=0.2, dab=60, contrast=1.5, pores=0.0002)
stocking = fabric("Stocking", "#4a2b46", light="#8a5a7c", dark="#1e1020", rough=0.6, dab=30, weave=1600, contrast=1.3)
silk = fabric("Silk", "#3d6a5e", accent="#8a7a2c", amount=0.45, light="#5fb0a6", dark="#123a46", rough=0.5, dab=14, weave=1400, contrast=1.0, wear=0.6)
silk_pale = fabric("SilkPale", "#cfc08e", accent="#6d5a2c", amount=0.45, light="#fff4d8", dark="#a58a60", rough=0.55, dab=14, weave=1400, contrast=1.0, wear=0.5)
steel = fabric("Steel", "#a9a6a0", light="#eeeae0", dark="#4a4a52", rough=0.3, dab=50, weave=0, wear=1.0, metal=0.85, relief=0.0003)
cherry = fabric("Cherry", "#8a3f24", light="#c9784a", dark="#3c170f", rough=0.32, dab=34, weave=0, contrast=1.7)
patent = fabric("Patent", WINE, light="#d4596a", dark="#3f0f20", rough=0.25, dab=22, weave=0, wear=0.8, contrast=1.5, relief=0.0006)
sole = fabric("Sole", "#3a2a2c", light="#77605a", dark="#191214", accent="#7b6a48", rough=0.7, dab=30, weave=0, contrast=1.4)
brass = fabric("Brass", "#c79640", light="#f8dfa0", dark="#5a3d18", rough=0.3, dab=50, weave=0, wear=1.0, metal=0.9, relief=0.0004)
polish = fabric("Polish", "#d0265f", light="#ff8fb4", dark="#5c0e30", accent="#d9c98a", amount=0.2, rough=0.12, dab=40, weave=0, contrast=1.3, relief=0.0002)
glass = fabric("Glass", "#1e9c94", light="#7fe0d0", dark="#0c4a54", rough=0.12, dab=40, weave=0, contrast=1.3, relief=0.0001)
ink = fabric("Ink", "#2a1a3a", light="#5c4478", dark="#150d20", rough=0.35, dab=40, weave=0)
pearl = fabric("Pearl", "#f3e9da", light="#ffffff", dark="#b9a6a0", rough=0.18, dab=50, weave=0, contrast=0.8, relief=0.0001)

# -------------------------------------------------------------------- tools


def room(points, pad, voxel):
    """Empty clay with room for all these points."""
    p = np.concatenate([np.asarray(q, "f4")[..., :3].reshape(-1, 3) for q in points])
    return Clay(p.min(0) - pad, p.max(0) + pad, voxel)


def sheet(clay, points, thick, melt=0.002):
    """Cloth: a grid of points (rows, columns, 3) as a thin closed shell. thick: metres, or a number for each point."""
    p = np.asarray(points, "f4")
    flat = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
    flat /= np.maximum(np.linalg.norm(flat, axis=2, keepdims=True), 1e-9)
    half = np.maximum(np.broadcast_to(thick, p.shape[:2]), clay.voxel * 1.9)[..., None] / 2
    ends = np.concatenate(((p + flat * half).reshape(-1, 3), (p - flat * half).reshape(-1, 3)))
    rows, cols = p.shape[:2]
    k, far = np.arange(rows * cols).reshape(rows, cols), rows * cols
    top = np.stack((k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]), -1).reshape(-1, 4)
    rim = np.concatenate((k[:, 0], k[-1, 1:], k[-2::-1, -1], k[0, -2:0:-1]))
    after = np.roll(rim, -1)
    quads = np.concatenate((top, top[:, ::-1] + far, np.stack((after, rim, rim + far, after + far), 1)))
    tris = np.concatenate((quads[:, :3], quads[:, (0, 2, 3)])).astype("u4")
    shell = openvdb.FloatGrid.createLevelSetFromPolygons(((ends - clay.low) / clay.voxel).astype("f4"), triangles=tris,
                                                         transform=openvdb.createLinearTransform(1.0), halfWidth=6)
    part = clay.blank()
    shell.copyToArray(part.d)
    part.d *= clay.voxel
    return clay.merge(part, melt)


def string(clay, line, melt=0.0, chunk=6):
    """A rope along a finished line of (x, y, z, radius), in short pieces: much faster than one long rope."""
    for i in range(0, len(line) - 1, chunk):
        clay.add(rope(line[i:i + chunk + 1], 0, steps=1), melt)
    return clay


def string_cut(clay, line, width, melt, chunk=5):
    for i in range(0, len(line) - 1, chunk):
        clay.cut(rope(line[i:i + chunk + 1], width, steps=1), melt)


def resized(clay, middle, size):
    """The same thing larger or smaller, as seen from a point."""
    m = np.array(middle, "f4")
    clay.low, clay.voxel, clay.d = m + (clay.low - m) * size, clay.voxel * size, clay.d * size
    return clay


def nearest(line, chunk=40000):
    """Function of points: the number of the nearest point of a line, and how far it is."""
    line = np.asarray(line, "f4")[:, :3]

    def fn(p):
        out = [((q[:, None] - line[None]) ** 2).sum(2) for q in np.array_split(p, max(1, len(p) // chunk + 1))]
        return np.concatenate([d.argmin(1) for d in out]), np.sqrt(np.concatenate([d.min(1) for d in out]))
    return fn


def lengths(line):
    line = np.asarray(line, "f4")[:, :3]
    return np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))))


def loose(clay):
    """Keeps all its parts, also those that do not touch each other, such as a row of buttons."""
    clay.mesh = lambda name, smooth=0, biggest=False: Clay.mesh(clay, name, smooth, False)
    return clay


def thickest(clay, radius):
    """Wire must not get lost between the cubes of a quick look."""
    return max(radius, clay.voxel * 0.72)


# --------------------------------------------------------------------- scarf

STRIPE = 0.125


def striped(line, start=0.0):
    find, far = nearest(line), lengths(line)
    return lambda p: smoothstep(-0.12, 0.12, np.sin(math.pi * (far[find(p)[0]] + start) / STRIPE))


def strip(line, width, twist, curl, cols=15):
    """Points of a long strip of cloth along a line. width, twist (radians away from upright) and curl for each point of the line."""
    p = np.asarray(line, "f4")
    way = np.gradient(p, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    up = np.array((0, 0, 1), "f4") - way * way[:, 2:3]
    up /= np.linalg.norm(up, axis=1, keepdims=True)
    out = np.cross(way, up)
    across = up * np.cos(twist)[:, None] + out * np.sin(twist)[:, None]
    flat = np.cross(way, across)
    w = np.linspace(-1, 1, cols, dtype="f4")
    return p[:, None] + across[:, None] * (w[None, :, None] * width[:, None, None]) + flat[:, None] * (curl[:, None, None] * (w ** 2 - 0.4)[None, :, None])


def scarf_end(start, length, name="scarf", count=7, high=0.15, seed=2, half=0.085, rise=0.16):
    """One end of the scarf, straight out into the wind. Returns (pieces, bones)."""
    rng = np.random.default_rng(seed)
    s = np.linspace(0, 1, max(24, int(length * 90)))
    loose = smoothstep(0.0, 0.25, s)
    turns = length / 0.95
    line = np.stack((length * 0.70 * s, -0.03 * loose + 0.15 * loose * np.sin(math.tau * (turns * 1.05 * s + 0.40)) * (0.4 + 0.8 * s),
                     rise * length * s ** 1.2 + high * loose * np.sin(math.tau * (turns * s + 0.02)) * (0.45 + 0.75 * s)), 1) + np.asarray(start, "f4")
    width = half * (0.5 + 0.5 * smoothstep(0, 0.16, s) + 0.18 * s)
    twist = 0.30 + 0.55 * np.sin(math.tau * (turns * 0.8 * s + 0.1)) * loose
    curl = 0.030 * np.sin(math.tau * (turns * 1.3 * s + 0.6)) * loose
    cloth = strip(line, width, twist, curl)
    clay = room([cloth], 0.21, 0.0044)
    ribs = 0.0125 + 0.0026 * np.cos(np.linspace(-1, 1, cloth.shape[1]) * 9 * math.pi)
    sheet(clay, cloth, ribs[None])
    for k in range(int(8 * length)):                                             # moths
        i, j = int(rng.uniform(0.08, 0.97) * len(cloth)), int(rng.uniform(1, cloth.shape[1] - 1))
        r = rng.uniform(0.008, 0.026)
        clay.cut(ball(cloth[i, j], (r, 0.05, r * rng.uniform(0.7, 1.4)), (0, rng.uniform(0, 90), 0)), 0.003)
    way = (line[-1] - line[-5]) / np.linalg.norm(line[-1] - line[-5])
    for p in cloth[-1, ::2]:                                                     # fringes
        a = p - way * 0.012
        b = p + way * 0.06 + rng.normal(0, 0.010, 3)
        c = b + way * 0.04 + np.array((0.045, 0, 0.0)) + rng.normal(0, 0.014, 3)
        d = c + np.array((0.055, 0, 0.012)) + rng.normal(0, 0.012, 3)
        string(clay, curve([(*a, 0.0090), (*b, 0.0100), (*c, 0.0085), (*d, 0.0045)], 4), 0.004)
    joints = [line[round(k)] for k in np.linspace(0, len(line) - 1, count + 1)]
    bones = chain(name, joints, "chest", 0.10)
    return [Piece(name.capitalize(), clay, wool, int(600 * length), masks={"stripes": striped(line), "wet": lambda p: smoothstep(0.72, 0.95, s[nearest(line)(p)[0]])},
                  only=list(bones), thin=True)], bones


def scarf_wrap(clays, middle, radius, height=0.075, tilt=(0.10, 0.0)):
    """Once round the neck, thick and soft, lying on the clays."""
    m = np.array(middle, "f4")
    ringed = [(math.sin(a), -math.cos(a)) for a in np.linspace(0, math.tau, 44, False)]
    path = []
    for x, y in ringed:
        z = m[2] + tilt[0] * x + tilt[1] * y
        path.append(skin_point(clays, (m[0], m[1], z), (m[0] + x, m[1] + y, z), 0, 1.0) if clays else (m[0] + x * radius, m[1] + y * radius, z))
    path = np.array(path, "f4")
    clay = room([path], 0.14, 0.0050)
    rng = np.random.default_rng(8)
    a = np.linspace(0, math.tau, 44, False)
    for k, (low, r) in enumerate(((-0.62, 0.036), (0.05, 0.043), (0.70, 0.034))):
        wander = 0.012 * np.sin(a * 2 + k * 2.1) + 0.007 * np.sin(a * 5 + k)
        line = [(*(p + (x * 0.010, y * 0.010, height * low + w)), r * (1 + 0.16 * math.sin(3 * b + k * 1.7))) for p, (x, y), b, w in zip(path, ringed, a, wander)]
        string(clay, np.array(line + line[:1]), 0.016)
    clay.folds(16, 0.007, 4, (0.45, 0.45, 2.2)).uneven(14, 0.006, 5)
    find = lambda p: np.arctan2(p[:, 0] - m[0], -(p[:, 1] - m[1])) * radius
    return clay, {"stripes": lambda p: smoothstep(-0.12, 0.12, np.sin(math.pi * (find(p) + 0.25 * (p[:, 2] - m[2])) / (STRIPE * 0.94)))}


def knot(centre, size=1.0):
    """Where the end comes out from under the rest."""
    c = np.array(centre, "f4")
    clay = Clay(c - 0.15 * size, c + 0.15 * size, 0.0036)
    clay.add(ball(c, (0.060 * size, 0.046 * size, 0.088 * size), (0, 24, 0)))
    for k in (-1, 0, 1):
        clay.add(rope([(*(c + np.array(q) * size), 0.027 * size) for q in ((-0.030 + 0.030 * k, 0.0, 0.088), (-0.012 + 0.032 * k, -0.046, 0.030), (0.006 + 0.032 * k, -0.046, -0.036), (0.022 + 0.030 * k, 0.0, -0.092))], 0), 0.006)
    clay.folds(26, 0.004, 9, (1.3, 1, 0.5)).uneven(20, 0.005, 2)
    return Piece("Knot", clay, wool, 260, masks={"stripes": lambda p: smoothstep(-0.004, 0.004, c[2] - 0.045 * size - p[:, 2] + 0.25 * (p[:, 0] - c[0]))}, bone="chest")


# ---------------------------------------------------------------------- hair


def hairdo(crown, size=1.0, seed=3, parent="head"):
    """Rolled up like soft ice this morning, and blown over into a horn since."""
    rng = np.random.default_rng(seed)
    c = np.array(crown, "f4")
    scaled = lambda pts: [(x * size + c[0], y * size + c[1], z * size + c[2], r * size) for x, y, z, r in pts]
    rolls = []                                                                   # one fat roll that goes round and up
    for t in np.linspace(0, 1, 46):
        a, out = math.radians(-90 - 2.35 * 360 * (1 - t)), 0.080 * (1 - 0.25 * t)
        rolls.append((out * math.cos(a) - 0.030 * t, out * math.sin(a), -0.045 + 0.235 * t, 0.060 * (1 - 0.05 * t) * min(1, 0.55 + 3 * t)))
    rolls = np.array(scaled(rolls), "f4")
    core = curve(scaled([(-0.03, 0.0, 0.11, 0.090), (-0.045, 0.0, 0.20, 0.112), (-0.020, 0.0, 0.30, 0.112), (0.060, 0.0, 0.375, 0.100), (0.180, 0.0, 0.405, 0.084), (0.310, 0.0, 0.385, 0.066),
                         (0.430, 0.0, 0.350, 0.047), (0.535, 0.0, 0.350, 0.029), (0.610, 0.0, 0.400, 0.014), (0.630, 0.0, 0.465, 0.005)]), 7)
    p, r = core[:, :3], core[:, 3]
    far = lengths(p)
    s = far / far[-1]

    def frame(q):
        way = np.gradient(q, axis=0)
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        e1 = np.cross(way, np.cross(np.array((0, 1, 0), "f4"), way))
        e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
        return way, e1, np.cross(way, e1)
    way, e1, e2 = frame(p)
    clay = room([p, rolls], 0.20 * size, 0.0042)
    string(clay, np.concatenate((p, (r * 0.62)[:, None]), 1), 0.0)
    clay.add(ball(c + np.array((-0.01, 0, 0.0)) * size, (0.090 * size, 0.090 * size, 0.10 * size)))
    string(clay, rolls, 0.004)
    count, lines = 5, []
    wind_up = 0.95 * (1 - (1 - s) ** 1.5)
    steep = np.cos(np.arctan(0.70 * r * np.abs(np.gradient(wind_up, far)) * math.tau))
    half = math.pi * 0.70 * r / count * steep                                    # half the way from one lock to the next
    on = lambda a, out: p + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * (out if np.ndim(out) else r * out)[:, None]
    for k in range(count):                                                       # fat locks that wind round the horn
        a = -math.tau * (k / count + wind_up) + 0.12 * np.sin(s * 8 + k * 2)
        big = rng.uniform(0.95, 1.18)
        thick = half * 1.06 * big + 0.001
        string(clay, np.concatenate((on(a, 0.70), thick[:, None]), 1), 0.003)
        lines += [on(a + off * half / (0.70 * r) / np.maximum(steep, 0.3), 0.70 * r + thick * 0.97) for off in (-0.45, 0.0, 0.45)]
    w, u1, u2 = frame(rolls[:, :3])
    for k in range(9):                                                           # the strands of the roll
        a = math.tau * k / 9 + np.linspace(0, 2.2, len(rolls))
        lines.append(rolls[:, :3] + (u1 * np.cos(a)[:, None] + u2 * np.sin(a)[:, None]) * rolls[:, 3:4] * 0.99)
    for k, (x, y, z, long, drop) in enumerate(((-0.10, -0.095, 0.0, 0.15, -0.10), (-0.055, -0.125, 0.0, 0.20, -0.075), (-0.01, -0.140, 0.005, 0.24, -0.05), (0.045, -0.130, 0.01, 0.25, -0.02),
                                               (0.09, -0.100, 0.02, 0.24, 0.02), (0.11, -0.045, 0.05, 0.22, 0.05))):       # a fringe that wants to go as well
        q = [(x - 0.01, y * 0.7, z + 0.03, 0.020), (x + long * 0.22, y - 0.030, z + drop * 0.25, 0.021), (x + long * 0.55, y - 0.040, z + drop * 0.85, 0.017),
             (x + long * 0.85, y - 0.030, z + drop * 0.85 + 0.010, 0.011), (x + long, y - 0.025, z + drop * 0.6 + 0.030, 0.003)]
        string(clay, curve(scaled(q), 6), 0.006)
    for k in range(6):                                                           # what got loose, and curls
        i = int((0.10 + 0.115 * k) * len(p))
        b = (-0.7, 2.4, 3.5, 2.8, -1.2, 3.2)[k]
        a = p[i] + (e1[i] * math.cos(b) + e2[i] * math.sin(b)) * r[i] * 0.9
        out = rng.uniform(0.20, 0.32) * size
        q = [a, a + np.array((out * 0.30, 0.02 * math.cos(b), 0.035)), a + np.array((out * 0.65, 0.03 * math.cos(b), -0.010)), a + np.array((out * 0.95, 0.02 * math.cos(b), 0.010)), a + np.array((out * 0.97, 0, 0.055))]
        string(clay, curve([(*v, w_) for v, w_ in zip(q, (0.016, 0.014, 0.010, 0.006, 0.003))], 6), 0.010)
    for g in lines:
        string_cut(clay, g, 0.0018, 0.008)
    fine = clay.copy()
    for g in lines:
        string_cut(fine, g, 0.0016, 0.004)
    bald = Clay(c - np.array((0.31, 0.22, 0.20)) * size, c + np.array((0.10, 0.22, 0.14)) * size, 0.0044)   # the windy side of the head
    bald.add(ball(c + np.array((-0.115, -0.004, -0.060)) * size, (0.150 * size, 0.150 * size, 0.120 * size), (0, -18, 0)))
    bald.uneven(11, 0.010, 4).folds(24, 0.005, 6, (0.6, 1, 1.3))
    bald.warts(scatter(bald, 26, 5, lambda q: smoothstep(c[2] - 0.05, c[2] + 0.01, q[:, 2]), 0.022), (0.005, 0.014), 2)
    lonely = []
    for k, y in enumerate((-0.085, -0.030, 0.035)):                              # three strands, combed over and stuck down
        over = [(-0.245 + 0.01 * k, y * 1.1, -0.06), (-0.20, y - 0.010, 0.03), (-0.12, y + 0.012 * (k - 1), 0.07), (-0.03, y * 0.8, 0.10)]
        over = [skin_point(bald, c + np.array((-0.115, y * 0.5, -0.09)) * size, c + np.array(q) * size, 0.002, 0.5) for q in over]
        lonely.append(curve([(*q, w_ * size) for q, w_ in zip(over, (0.0035, 0.0065, 0.0075, 0.009))], 6))
        string(clay, lonely[-1], 0.002)
    joints = [c + np.array((-0.01, 0, -0.05), "f4"), p[8], p[24], p[44], p[-1]]
    bones = chain("hair", joints, parent, [0.17, 0.15, 0.12, 0.08])
    find = nearest(p)
    pieces = [Piece("Hair", clay, locks, 1900, "Skin", {"tips": lambda q: smoothstep(0.45, 1.0, s[find(q)[0]]), "line": lambda q: along(lines, 0.0042)(q) * 0.5}, fine=fine, only=[parent, *bones])]
    pieces.append(Piece("Scalp", bald, scalp_skin, 360, "Skin", {"spots": lambda q: np.full(len(q), 0.8), "flush": near(*[(c + np.array(q) * size, 0.07) for q in ((-0.21, -0.08, 0.0), (-0.09, -0.14, 0.01), (-0.12, -0.02, 0.06))]),
                                                                 "line": lambda q: along(lonely, 0.009)(q) * 0.5, "wet": lambda q: np.full(len(q), 0.4)}, bone=parent))
    more = lodgers([([p[20] + np.array((0.0, -0.05, 0.02)), p[20] + np.array((-0.03, -0.14, 0.075)), p[20] + np.array((0.0, -0.215, 0.10)), p[20] + np.array((0.035, -0.235, 0.145))], 0.029 * size),
                    ([p[29] + np.array((0.0, -0.03, 0.0)), p[29] + np.array((0.02, -0.11, 0.035)), p[29] + np.array((0.065, -0.165, 0.02)), p[29] + np.array((0.10, -0.175, 0.060))], 0.022 * size),
                    ([p[13] + np.array((0.02, -0.04, 0.0)), p[13] + np.array((0.06, -0.13, -0.005)), p[13] + np.array((0.12, -0.17, -0.030)), p[13] + np.array((0.165, -0.175, 0.000))], 0.025 * size),
                    ([p[37] + np.array((0.0, 0.0, 0.02)), p[37] + np.array((0.01, -0.02, 0.10)), p[37] + np.array((0.05, -0.04, 0.155)), p[37] + np.array((0.10, -0.05, 0.165))], 0.019 * size)])
    pieces += more[0]
    bones.update(more[1])
    pins = clay.blank()
    for i, b, lean in ((9, -2.1, 0.5), (17, -1.3, -0.3), (25, -0.9, 0.3)):       # hairpins that are about to go
        out = V(e1[i] * math.cos(b) + e2[i] * math.sin(b)).normalized()
        side = (V(way[i]) + V((0, lean, 0))).normalized()
        a = V(p[i]) + out * float(r[i]) * 0.9
        pin = [a + side * 0.014, a + side * 0.016 + out * 0.060, a + side * 0.011 + out * 0.090, a - side * 0.004 + out * 0.097, a - side * 0.014 + out * 0.086, a - side * 0.015]
        string(pins, curve([(*q, thickest(pins, 0.0046)) for q in pin], 4))
    pieces.append(Piece("Pins", loose(pins), brass, 120, bone="hair2", thin=True))
    return pieces, bones


def small_eye(*args, **more):
    """eye() with cubes that fit a marble: nobody looks at it from closer than an arm's length."""
    whole, sculpt.Clay = sculpt.Clay, lambda low, high, voxel: whole(low, high, voxel * 2.1)
    try:
        return eye(*args, **more)
    finally:
        sculpt.Clay = whole


def lodgers(spots, parent="hair2"):
    """Somebody has moved in: pale feelers with little eyes that look out of the hair."""
    pieces, bones = [], {}
    clay = room([[q for spot in spots for q in spot[0]]], 0.07, 0.0026)
    for k, (line, r) in enumerate(spots):
        line = [np.array(q, "f4") for q in line]
        string(clay, curve([(*q, w) for q, w in zip(line, np.linspace(0.0135, 0.0085, len(line)))], 5), 0.003)
        end, way = line[-1], (line[-1] - line[-2]) / np.linalg.norm(line[-1] - line[-2])
        ball_at = end + way * r * 0.8
        clay.add(ball(ball_at, r * 1.16), 0.008).cut(both(ball(ball_at, r * 1.3), half_space(ball_at + np.array((0.1, -0.25, 0.0)) * r, (-0.25, 1, -0.25))), 0.002).cut(ball(ball_at, r * 1.01), 0)
        more = small_eye("Lodger" + str(k + 1), ball_at, r, white="#efe6c0", iris="#c8d84a", look=(0.25 - 0.35 * (k % 2), -1, -0.15 + 0.12 * k), iris_size=34, pupil_size=17, slit=0.5, parent=parent, faces=80)
        pieces += more[0]
        bones.update(more[1])
    clay.uneven(40, 0.0025, 3)
    return [Piece("Lodgers", loose(clay), pale_skin, 420, "Skin", {"flush": near(*[(q[0][-1], 0.035) for q in spots])}, bone=parent, thin=True), *pieces], bones


# ------------------------------------------------------------------ umbrella


def umbrella(grip, axis, size=1.0, seed=5, parent="hand.R"):
    """Turned inside out long ago. grip: middle of the fist, axis: where the stick points."""
    rng = np.random.default_rng(seed)
    grip, up = V(grip), V(axis).normalized()
    side = V((0, 1, 0)).cross(up).normalized()
    front = up.cross(side)
    tall = 0.48 * size
    hub = grip + up * tall
    at = lambda out, a, h: np.array(hub + (side * math.cos(a) + front * math.sin(a)) * out + up * h, "f4")
    lean = np.array((1, 0, 0.1), "f4")
    bend = [1.0, 0.72, 1.12, 0.95, 0.55, 1.1, 0.9, 1.15]                          # how far each rib is turned over
    ribs = []
    for k in range(8):
        a = math.tau * (k + 0.5) / 8 + rng.normal(0, 0.05)
        t, long = math.radians(66 * bend[k]), rng.uniform(0.94, 1.06) * size
        knee, tip = 0.200 * long, 0.300 * long
        pts = [at(0.006, a, 0.0), at(knee * 0.5, a, -0.012), at(knee * 0.96, a, 0.0), at(knee + 0.10 * math.cos(t) * long, a, 0.10 * math.sin(t) * long),
               at(knee + tip * 0.75 * math.cos(t * 1.03), a + 0.03, tip * 0.75 * math.sin(t * 1.03)), at(knee + tip * math.cos(t * 0.97), a + 0.05, tip * math.sin(t * 0.97))]
        pts = [p + lean * 0.06 * size * (max(0.0, float(np.dot(p - np.array(hub), up))) / 0.25) ** 1.3 for p in pts]
        line = curve(pts, 6)
        s = lengths(line) / lengths(line)[-1]
        ribs.append(np.stack([np.interp(np.linspace(0, 1, 30), s, line[:, i]) for i in range(3)], 1))
    pale, dark = [room([ribs, [at(0, 0, -0.2)]], 0.04, 0.0042) for _ in range(2)]
    centre = np.array([np.array(hub) + np.array(up) * np.dot(np.mean([r[i] for r in ribs], 0) - np.array(hub), np.array(up)) for i in range(30)], "f4")
    u = np.linspace(0, 1, 17, dtype="f4")
    hump = 4 * u * (1 - u)
    for k in range(8):
        a, b = ribs[k], ribs[(k + 1) % 8]
        torn = k == 6
        reach = 0.93 - 0.17 * hump                                              # the hem hangs between the tips
        if torn:
            reach = reach * np.array([0.98, 0.86, 0.78, 0.70, 0.40, 0.52, 0.46, 0.30, 0.34, 0.28, 0.44, 0.38, 0.55, 0.30, 0.36, 0.30, 0.32])
        rows = np.linspace(0.02, 1, 30)[:, None] * reach[None]
        pick = lambda r: np.stack([np.interp(rows, np.linspace(0, 1, 30), r[:, i]) for i in range(3)], 2)
        cloth = pick(a) * (1 - u)[None, :, None] + pick(b) * u[None, :, None]
        inward = pick(centre) - cloth
        inward /= np.maximum(np.linalg.norm(inward, axis=2, keepdims=True), 1e-6)
        cloth = cloth + inward * (hump[None] * rows * 0.030 + 0.009 * hump[None] * rows ** 2 * np.sin(u * 13 + k * 2.0)[None])[..., None] * size
        clay = pale if k % 2 else dark
        sheet(clay, cloth, 0.0068, 0.0)
        string(clay, np.concatenate((cloth[-1], np.full((17, 1), 0.0048)), 1), 0.002)
    for clay, k, where in ((dark, 2, 0.45), (pale, 1, 0.6), (pale, 5, 0.35)):     # rips that start at the hem
        edge, root = (ribs[k][29] * (1 - where) + ribs[(k + 1) % 8][29] * where), (ribs[k][14] * (1 - where * 0.9) + ribs[(k + 1) % 8][14] * where * 0.9)
        clay.cut(limb(edge, 0.030, edge + (root - edge) * 0.9, 0.003), 0.002)
    for clay in (dark, pale):
        clay.add(disc(at(0, 0, -0.004), up, 0.030 * size, 0.006), 0.002)
    wires = dark.blank()
    thin = thickest(wires, 0.0042)
    slide = at(0, 0, -0.15 * size)
    for k, r in enumerate(ribs):
        string(wires, np.concatenate((r, np.full((30, 1), thin)), 1), 0.0)
        wires.add(ball(r[-1], 0.0085))
        wires.add(limb(slide, thin, r[11], thin))
    bent = ribs[6]                                                               # one sticks out of the rags, bent
    wires.add(rope([bent[29], bent[29] + (0.05, -0.01, 0.005), bent[29] + (0.085, -0.02, -0.05)], thin, 3))
    stick = room([[np.array(grip) - np.array(up) * 0.24 * size], [at(0, 0, 0.08)]], 0.09, 0.0026)
    stick.add(limb(grip - up * 0.02, 0.0085, hub + up * 0.075, 0.0068))
    stick.add(limb(hub - up * 0.004, 0.017, hub + up * 0.016, 0.014), 0.004)
    stick.add(limb(slide - np.array(up) * 0.03, 0.0135, slide + np.array(up) * 0.012, 0.0135), 0.003)
    crook = [grip + up * 0.065, grip, grip - up * 0.075, grip - up * 0.125 + side * 0.012, grip - up * 0.158 + side * 0.045, grip - up * 0.145 + side * 0.082, grip - up * 0.105 + side * 0.092]
    stick.add(rope([(*q, w) for q, w in zip(crook, (0.0135, 0.0145, 0.0145, 0.015, 0.0155, 0.0155, 0.016))], 0, 5), 0.003)
    pieces = [Piece("CanopyDark", dark, silk, 560, bone="umbrella", thin=True), Piece("CanopyPale", pale, silk_pale, 560, bone="umbrella", thin=True),
              Piece("Wires", wires, steel, 560, bone="umbrella", thin=True), Piece("Stick", stick, cherry, 260, bone="umbrella", thin=True)]
    return pieces, {"umbrella": Bone(grip, hub, parent, 0.05, (0, -1, 0))}


# ------------------------------------------------------------------- handbag


def handbag(arm, parent="forearm.L", far=0.27, tilt=(12, -98, 0), size=1.0):
    """A purse with a brass snap, full of wind, that pulls at its strap. arm: where the strap goes round the arm."""
    turned, arm = turn(tilt), np.array(arm, "f4")
    at = lambda x, y, z: arm + turned @ np.array((x * size, y * size, z * size - far), "f4")
    clay = room([[at(x, y, z) for x in (-0.14, 0.14) for y in (-0.10, 0.10) for z in (-0.20, 0.05)]], 0.02, 0.0034)
    clay.add(ball(at(0, 0, -0.085), (0.118 * size, 0.060 * size, 0.092 * size), tilt))
    clay.add(ball(at(0.055, 0, -0.105), (0.058 * size, 0.055 * size, 0.060 * size), tilt), 0.05).add(ball(at(-0.055, 0, -0.10), (0.062 * size, 0.055 * size, 0.064 * size), tilt), 0.05)
    clay.uneven(22, 0.006, 3)
    pleats = []
    for face in (-1, 1):
        for x in np.linspace(-0.066, 0.066, 7):
            pleats.append([skin_point(clay, at(x * k, 0, z), at(x * k, face, z), 0.001, 0.2) for k, z in ((0.95, -0.022), (1.15, -0.050), (1.3, -0.082))])
    clay.carve(pleats, 0.0022, 0.012)
    clay.warts(scatter(clay, 16, 3, None, 0.03), (0.004, 0.009), 4)
    clay.cut(ball(at(0, 0, 0.002), (0.082 * size, 0.030 * size, 0.046 * size), tilt), 0.006)
    sight = at(0.030, -0.052, -0.078)
    clay.add(ball(at(0.030, -0.040, -0.078), 0.048 * size), 0.012).cut(ball(sight, 0.0385 * size), 0.003)
    bar = clay.blank()
    for s in (-1, 1):
        bar.add(rope([at(-0.096, 0, -0.050), at(-0.090, s * 0.014, -0.012), at(-0.05, s * 0.029, 0.004), at(0, s * 0.033, 0.008), at(0.05, s * 0.029, 0.004), at(0.090, s * 0.014, -0.012), at(0.096, 0, -0.050)],
                     0.0090 * size, 5))
        bar.add(limb(at(s * 0.004, s * 0.033, 0.010), 0.006, at(s * 0.004, s * 0.040, 0.034), 0.0110), 0.003)
        bar.add(ring(at(s * 0.088, 0, -0.004), turned @ np.array((0, 1, 0), "f4"), 0.013, thickest(bar, 0.0036), 14), 0.0)
    rng, biters = np.random.default_rng(11), room([[at(x, y, 0) for x in (-0.11, 0.11) for y in (-0.04, 0.04)]], 0.06, 0.0020)
    for face in (-1, 1):                                                         # crooked teeth on both sides of the clasp
        for x in np.linspace(-0.074, 0.074, 7):
            root = at(x, face * 0.027, 0.0)
            tip = at(x + rng.normal(0, 0.008), face * rng.uniform(0.004, 0.030), rng.uniform(0.022, 0.050))
            biters.add(limb(root, rng.uniform(0.0075, 0.0105), tip, 0.0026))
    lick = [at(-0.010, -0.010, 0.000), at(-0.016, -0.050, 0.040), at(-0.030, -0.100, 0.010), at(-0.040, -0.105, -0.070), at(-0.036, -0.120, -0.135), at(-0.050, -0.105, -0.200)]
    lick = curve(lick, 5)
    tongue = room([lick], 0.06, 0.0024)
    sheet(tongue, strip(lick, np.interp(np.linspace(0, 1, len(lick)), (0, 0.6, 1), (0.018, 0.024, 0.008)) * size, np.full(len(lick), math.pi / 2) + 0.5 * np.sin(np.linspace(0, 5, len(lick))), np.full(len(lick), -0.008), 9), 0.010)
    strap = room([[arm], [at(x, 0, 0) for x in (-0.1, 0.1)]], 0.08, 0.0026)
    for s in (-1, 1):
        flat = curve([at(s * 0.088, 0, 0.006), at(s * 0.072, 0, 0.09), at(s * 0.045, s * 0.01, far * 0.72 / size), at(s * 0.030, s * 0.036, (far - 0.004) / size), at(s * 0.006, s * 0.044, (far + 0.034) / size)], 6)
        for w in (-0.007, 0, 0.007):
            string(strap, np.concatenate((flat + turned @ np.array((0, w, 0), "f4") * (1 if s > 0 else 1), np.full((len(flat), 1), 0.0060)), 1), 0.002)
    strap.add(rope([at(-0.006, -0.044, (far + 0.034) / size), at(0, 0, (far + 0.052) / size), at(0.006, 0.044, (far + 0.034) / size)], 0.0085, 6), 0.003)
    watching, more = small_eye("Purse", sight, 0.037 * size, white="#efe3b4", iris="#d9a21c", look=(0.1, -1, 0.15), iris_size=24, pupil_size=13, slit=0.45, parent="bag2", faces=180)
    hood, hood_bone = lid("Purse", sight, 0.037 * size, patent, 0.30, (0.25, -0.2), 0.16, parent="bag2", faces=180)
    pieces = [*watching, *hood, Piece("PurseTeeth", loose(biters), fang, 260, "Skin", {"flush": lambda p: smoothstep(0.35, 0.6, noise(*p.T, 60, 3))}, bone="bag2", thin=True),
              Piece("PurseTongue", tongue, who.furs["teal"], 160, "Skin", {"wet": lambda p: np.ones(len(p))}, bone="bag2", thin=True),
              Piece("Purse", clay, patent, 460, bone="bag2", grain=0), Piece("Snap", bar, brass, 200, bone="bag2", thin=True),
              Piece("Strap", strap, patent, 160, only=["bag1", "bag2"], thin=True)]
    return pieces, {**chain("bag", [arm, at(0, 0, 0), at(0, 0, -0.17)], parent, [0.05, 0.09]), **more, **hood_bone}


# --------------------------------------------------------------------- boots


def ankle_boot(name, ankle, toes, out, seed=1, size=0.85):
    """Buttoned, pointed, with a heel that gave in. ankle: point on the ground below it, out: -1 on the right foot and 1 on the left."""
    a, way = V((ankle[0], ankle[1], 0)), V((toes[0], toes[1], 0)).normalized()
    spin = (0, 0, math.degrees(math.atan2(way.x, -way.y)))
    side = V((-way.y, way.x, 0)) * out * (1 if V((-way.y, way.x, 0)).x > 0 else -1)
    at = lambda ahead, across, z: a + way * ahead + side * across + V((0, 0, z))
    clay = Clay(np.array(a) - (0.26, 0.42, 0.006), np.array(a) + (0.26, 0.17, 0.37), 0.0040)
    clay.add(limb(at(-0.008, 0, 0.140), 0.066, at(-0.016, 0.004, 0.300), 0.094))
    clay.add(ball(at(-0.030, 0, 0.115), (0.064, 0.070, 0.062), spin), 0.04)
    clay.add(ball(at(0.075, 0.002, 0.088), (0.066, 0.110, 0.056), spin), 0.05)
    clay.add(ball(at(0.170, -0.004, 0.066), (0.070, 0.090, 0.048), spin), 0.045)
    clay.add(ball(at(0.140, 0.052, 0.072), 0.034), 0.03)                          # a bunion
    clay.add(rope([(*at(0.220, 0, 0.058), 0.045), (*at(0.290, 0.010 * out, 0.066), 0.030), (*at(0.335, 0.020 * out, 0.100), 0.021), (*at(0.335, 0.026 * out, 0.140), 0.014)], 0, 5), 0.03)
    clay.cut(half_space((0, 0, 0.040), (0, 0, 1)), 0.004)
    clay.folds(22, 0.012, seed + 3, (0.35, 0.35, 1.3), where=lambda x, y, z: smoothstep(0.09, 0.14, z) * (1 - smoothstep(0.20, 0.25, z))).uneven(14, 0.007, seed)
    top, lean = at(-0.014, 0.004, 0.272), (way.x * 0.18 + side.x * 0.10, way.y * 0.18 + side.y * 0.10, 1)
    clay.cut(half_space(top, (-lean[0], -lean[1], -1)), 0.003)
    clay.add(ring(top, lean, 0.087, 0.0105, 28), 0.004)
    clay.cut(limb(at(-0.012, 0.002, 0.18), 0.060, at(-0.018, 0.004, 0.34), 0.084), 0.004)
    line = [at(0.045, 0.055, 0.262), at(0.055, 0.056, 0.215), at(0.070, 0.054, 0.165), at(0.110, 0.052, 0.118), at(0.160, 0.050, 0.080)]
    inner = lambda p: at(0.0 if p[2] > 0.15 else 0.06, 0, min(float(p[2]), 0.25))
    flap = onto(clay, line, inner, 0.0)
    fine = clay.copy().carve([flap], 0.0026)
    bottom = clay.blank()
    bottom.add(ball(at(0.120, 0, 0.03), (0.080, 0.165, 0.10), spin)).cut(half_space((0, 0, 0.044), (0, 0, -1)), 0.004)
    bottom.cut(block(at(-0.015, 0, 0.0), (0.3, 0.13, 0.064), 0.01, spin), 0.006)
    bottom.add(limb(at(-0.046, 0, 0.060), 0.056, at(-0.040, 0.020 * out, 0.0), 0.027), 0.006)
    bottom.cut(half_space((0, 0, 0), (0, 0, 1)), 0.003)
    buttons = clay.blank()
    for q in (flap[1], flap[5], flap[13], flap[17]):                              # one is gone
        way_out = (V(q) + side * 0.024 - inner(q)).normalized()
        p = skin_point(clay, inner(q), V(q) + side * 0.024, 0.002)
        buttons.add(disc(p, way_out, 0.0140, 0.0065, 0.004)).cut(ball(V(p) + way_out * 0.0165, 0.011), 0.002)
    clay, fine, bottom, buttons = (resized(one, a, size) for one in (clay, fine, bottom, buttons))
    return [Piece("Boot" + name, clay, patent, 620, only=["shin" + name, "foot" + name], fine=fine, grain=2, thin=True),
            Piece("Sole" + name, bottom, sole, 240, bone="foot" + name), Piece("Buttons" + name, loose(buttons), pearl, 80, only=["shin" + name, "foot" + name], thin=True)]


def stocking_on(who, side, seed=1, top=0.55):
    """Torn, and on its way down. It follows the bare leg, whatever that looks like."""
    rng = np.random.default_rng(seed)
    hip, joint, foot = V(who.hip[side]), V(who.knees[side]), V(who.feet[side])
    upper = joint.lerp(hip, top)
    clay = room([[foot, joint, upper]], 0.17, 0.0048)
    grid = clay.grid()
    points = np.stack([np.broadcast_to(g, clay.count) for g in grid], -1).reshape(-1, 3)
    middle = (joint + foot) / 2
    leg = np.minimum(limb(foot, 0.16, joint, 0.17)[2](*grid), limb(joint, 0.17, upper, 0.16)[2](*grid))
    clay.d = np.maximum(bare.distance(points).reshape(clay.count) - 0.007, leg).astype("f4")
    clay.folds(24, 0.009, seed, (0.4, 0.4, 1.3))
    clay.cut(half_space(upper, upper - V(who.hip[side])), 0.003).cut(half_space(foot + V((0, 0, 0.20)), (0, 0, 1)), 0.003)
    way = (V(who.hip[side]) - joint).normalized()
    for k in range(9):                                                           # holes, and one long ladder
        t = rng.uniform(0.12, 0.95)
        p, r = (foot.lerp(joint, t * 1.3) if t < 0.77 else joint.lerp(upper, (t - 0.77) * 4)), rng.uniform(0.014, 0.042)
        a = rng.uniform(-1.3, 1.3)
        clay.cut(ball(p + V((math.sin(a), -math.cos(a), 0)) * 0.065, (r, r * 1.3, r * rng.uniform(0.9, 2.2))), 0.004)
    return Piece("Stocking" + side, clay, stocking, 260, under=[(bare, 0.004)], only=["thigh" + side, "shin" + side], thin=True)


# ------------------------------------------------------------ small belongings


def brooch(place, out, size=1.0):
    """Her best one: a sea-green stone in brass, with pearls round it."""
    p, n = V(place), V(out).normalized()
    setting = Clay(p - V((1, 1, 1)) * 0.06 * size, p + V((1, 1, 1)) * 0.06 * size, 0.0019)
    setting.add(disc(p, n, 0.034 * size, 0.006 * size, 0.003))
    u = n.cross(V((0, 0, 1))).normalized()
    v = u.cross(n)
    dots = setting.blank()
    for a in np.linspace(0, math.tau, 9, False):
        dots.add(ball(p + (u * math.cos(a) + v * math.sin(a)) * 0.034 * size + n * 0.005 * size, 0.0088 * size))
    stone = setting.blank().add(ball(p + n * 0.006 * size, 0.0215 * size)).cut(half_space(p, n), 0)
    return [Piece("Brooch", setting, brass, 80, bone="chest"), Piece("BroochPearls", loose(dots), pearl, 110, bone="chest"), Piece("BroochStone", stone, glass, 60, bone="chest")]


def earring(ear, size=0.050):
    """A hoop that has not hung down once in its life."""
    e = np.array(ear, "f4")
    way = np.array(V((1, -0.05, 0.10)).normalized(), "f4")
    clay = room([[e, e + way * size * 2.6]], size * 1.3, 0.0022)
    clay.add(ring(e + way * 0.006, (0.3, 1, 0), 0.0085, thickest(clay, 0.0030), 12))
    clay.add(ring(e + way * (size + 0.014), (0.15, 1, 0.25), size, 0.0062, 26))
    return [Piece("Earring", clay, brass, 120, bone="earring", thin=True)], {"earring": Bone(e, e + way * size * 2, "ear2.L", 0.04, (0, -1, 0))}


# ------------------------------------------------------------------- make-up


def painted(who, lipstick="#e0407f", shadow="#3f9fb0"):
    """Lipstick that did not hit, because nobody can hit anything in this wind, and eye shadow."""
    face = next(p for p in who.pieces if p.name == "Face")
    me, points = face.high.data, face._points
    x, y, z = ((points - np.array(who.on_face(0, 0, 0), "f4")) @ np.array(who.face_tilt, "f4") / who.f).T
    spots = np.linspace(-0.1, 0.232, 40)
    mid, half = (np.interp(x, spots, [who.mouth(v)[i] for v in spots]) for i in (0, 1))
    ahead = 1 - smoothstep(-0.06, -0.01, y)
    wobble = noise(x, y, z, 42, 5) * 0.007 + noise(x, y, z, 150, 6) * 0.003
    stroke = lambda off, wide: 1 - smoothstep(wide * 0.75, wide, np.abs(off + wobble))
    upper = stroke(z - mid - half - 0.016 - 0.008 * np.sin(x * 26 + 0.5), 0.021) * smoothstep(-0.060, -0.040, x) * (1 - smoothstep(0.215, 0.240, x))
    lower = stroke(z - mid + half + 0.014, 0.019) * smoothstep(-0.02, 0.005, x) * (1 - smoothstep(0.19, 0.21, x))
    run = np.clip((x - 0.20) / 0.17, 0, 1)                                       # off across the cheek, towards the ear
    slip = stroke(z + 0.038 - 0.36 * (x - 0.20), 0.024 * (1 - 0.6 * run)) * smoothstep(0.185, 0.21, x) * (1 - smoothstep(0.45, 1.0, run + noise(x * 0.2, y, z, 260, 8) * 0.35))
    inside = np.empty(len(points), "f4")
    me.attributes["belly"].data.foreach_get("value", inside)
    red = np.maximum(np.maximum(upper, lower), slip) * ahead * (1 - smoothstep(0.2, 0.7, inside))
    flush, wet = np.empty(len(points), "f4"), np.empty(len(points), "f4")
    me.attributes["flush"].data.foreach_get("value", flush)
    me.attributes["wet"].data.foreach_get("value", wet)
    eyes = [(np.array(who.at["eye" + side], "f4"), who.radii[side]) for side in (".R", ".L")]
    over = np.zeros(len(points), "f4")
    for c, r in eyes:
        q = (points - c) / r
        far = np.linalg.norm(q - (0.15, 0, 0.35), axis=1)
        over = np.maximum(over, (1 - smoothstep(1.15, 1.55, far + wobble * 12)) * smoothstep(-0.1, 0.25, q[:, 2]))
    ink_lines = np.zeros(len(points), "f4")
    rng = np.random.default_rng(4)
    for side, count in ((".L", 6), (".R", 4)):                                    # it ran, down and then off with the wind
        c, r = who.face_back(who.at["eye" + side]), who.radii[side] / who.f
        for a in np.linspace(-0.85, 1.05, count):
            x0, z0, long = c.x + math.sin(a) * r * 1.02, c.z - math.cos(a) * r * 1.04, rng.uniform(0.07, 0.16)
            path = curve([(x0, 0, z0), (x0 + 0.010, 0, z0 - long * 0.35), (x0 + long * 0.45, 0, z0 - long * 0.62), (x0 + long * 1.05, 0, z0 - long * 0.60)], 18)
            far = np.min([np.hypot(x - q[0], z - q[2]) for q in path], axis=0)
            ink_lines = np.maximum(ink_lines, 1 - smoothstep(0.003, 0.0085, far + wobble * 0.5))
            over = np.maximum(over, 0.8 * (1 - smoothstep(0.008, 0.020, far + wobble)))
    ink_lines = ink_lines * ahead
    before = np.empty(len(points), "f4")
    me.attributes["line"].data.foreach_get("value", before)
    face._write("line", np.maximum(before, ink_lines * 1.2))
    over = over * ahead
    face._write("stripes", red)
    face._write("tips", over * 0.9)
    face._write("flush", flush * (1 - red) * (1 - over))
    face._write("wet", np.maximum(wet, red * 0.45))
    paint = who.skin("MadeUp", stripes=lipstick, tips=shadow)
    lid_paint = flesh("LidPaint", shadow, light=shift(shadow, 0.4), dark=shift(shadow, -0.4), flush="#e0708a", rough=0.34, dab=40, contrast=1.2)
    for piece in who.pieces:
        new = paint if piece.name == "Face" else lid_paint if piece.name in ("Lid.R", "Lid.L") else gum_skin if piece.name.endswith("Gum") else None
        if piece.name.startswith("Teeth") and not new:                            # it got onto her teeth as well
            new = fang
            piece._write("flush", smoothstep(0.05, 0.4, noise(*piece._points.T, 40, 9)))
        if new:
            piece.high.data.materials.clear()
            piece.high.data.materials.append(new)


def lashes(who, side, open_, tilt, thick, count, length, spread=(-1.0, 1.05), seed=1):
    """Glued on with care, and blown over on the spot. They sit on the edge of a lid made by lid()."""
    rng = np.random.default_rng(seed)
    c, r = np.array(who.at["eye" + side], "f4"), who.radii[side]
    out = r + max(r * thick, 0.004) * 0.9
    down = np.array((tilt[0], tilt[1], -1), "f4")
    clay = room([c[None]], r * 1.5 + length * 1.5, 0.0024)
    for a in np.linspace(*spread, count):
        high = np.linspace(-1.2, 1.4, 200)
        ball_ = np.stack((math.sin(a) * np.cos(high), -math.cos(a) * np.cos(high), np.sin(high)), 1) * out
        p = ball_[int(np.argmin(np.abs((ball_ - (0, 0, r * open_)) @ down)))]
        n = p / np.linalg.norm(p)
        long = length * rng.uniform(0.8, 1.15)
        way = V(n) * 0.9 + V((0.25, -0.2, 0.35))
        p1 = V(c + p * 0.985)
        p2 = p1 + way.normalized() * long * 0.5
        p3 = p2 + (way.normalized() + WIND * 1.1 + V((0, 0, 0.5))).normalized() * long * 0.6
        string(clay, curve([(*p1, 0.0062), (*p2, 0.0052), (*p3, thickest(clay, 0.0016))], 5), 0.001)
    return Piece("Lashes" + side, loose(clay), ink, 25 * count, bone="lid" + side, thin=True)


def stray_lashes(who, middle, count=6, length=0.055, seed=3):
    """The other pair. They came down on the cheek."""
    rng = np.random.default_rng(seed)
    clays = [who.clays["face"]]
    root = [skin_point(clays, who.on_face(middle[0] + t * 0.055, 0.03, middle[1]), who.on_face(middle[0] + t * 0.055, -1, middle[1] + 0.018 * (1 - t * t) + 0.012 * t), -0.001, 0.6) for t in np.linspace(-1, 1, count)]
    clay = room([root], 0.09, 0.0024)
    clay.add(rope([(*q, 0.0042) for q in root], 0, 4))
    for k, q in enumerate(root):
        t = k / (count - 1) * 2 - 1
        way = (V((0.35 + 0.5 * t, -0.9, -0.75)) + V((rng.normal(0, 0.15), 0, rng.normal(0, 0.15)))).normalized()
        p2 = V(q) + way * length * 0.5
        p3 = p2 + (way + WIND * 1.2).normalized() * length * 0.55
        string(clay, curve([(*q, 0.0055), (*p2, 0.0048), (*p3, thickest(clay, 0.0016))], 5), 0.001)
    return Piece("LashesLost", clay, ink, 130, bone="cheek", thin=True)


def nails(who, side, length=0.055, seed=6, broken=None):
    """Long, raspberry, and she is proud of every one of them."""
    rng = np.random.default_rng(seed)
    clay = room([[np.array(tip) for tip, _ in who.tips[side]]], length * 1.9, 0.0022)
    for k, (tip, way) in enumerate(who.tips[side]):
        tip, way, long = V(tip), V(way).normalized(), length * (0.22 if k == broken else rng.uniform(0.8, 1.35))
        sag = V((rng.normal(0, 0.12), rng.normal(0, 0.12), -0.35)) + who.arm[side][4] * 0.35
        end = tip + (way + sag * 0.9).normalized() * long
        clay.add(rope([(*(tip - way * 0.006), 0.0105), (*(tip + way * long * 0.5), 0.0095), (*end, thickest(clay, 0.0022))], 0, 5), 0.001)
    return Piece("Nails" + side, loose(clay), polish, 150, bone="hand" + side, thin=True)


# ---------------------------------------------------------------------- Gale


EYES, LIDS, LEGS = (0.060, 0.104), (0.12, 0.90), 0.55
LOW = LEGS + 0.07


def worn(p):
    """No fur under the stockings. The left one has slid down."""
    return 1 - smoothstep(0.46, 0.54, p[:, 2] + 0.10 * smoothstep(-0.05, 0.05, p[:, 0]))


who = Gustling(height=1.4, girth=0.68, tufts=250, tuft=(0.07, 0.24), seed=12, eyes=EYES, lids=LIDS, legs=LEGS, boots=False, hands=((-0.52, -0.22, LOW + 0.86), (0.48, -0.27, LOW + 0.10)),
               grip=(0.92, 0.45), palms=((0.2, -1, 0.1), (0, -0.2, -1)), ear_back=0.13, iris_size=(21, 13), pupil_size=(11, 4.5), bald=worn, mange=0.50)
at, bare = who.at, who.clays["bare"]
who.radii = {side: who.eyes[side][1] for side in (".R", ".L")}
painted(who)
who.add(lashes(who, ".L", LIDS[1] - 0.22, (-0.34, -0.22), 0.16, 6, 0.085), lashes(who, ".R", LIDS[0], (-0.16, -0.22), 0.16, 3, 0.05, (-0.8, 0.9), 2), stray_lashes(who, (0.20, 0.005)))

who.add(nails(who, ".R"), nails(who, ".L", 0.062, 9, 1))

neck = who.up(0, 0, 0.29)
wrap, masks = scarf_wrap([bare], neck, 0.25)
who.add(Piece("Wrap", wrap, wool, 700, masks=masks, bone="chest", under=[(bare, 0.012)]))
loop = V(skin_point([wrap], neck, neck + V((0.155, -0.20, 0.005)), 0.006))
who.add(knot(loop), *brooch(loop + V((-0.085, -0.045, 0.01)), (-0.25, -1, 0.15)), scarf_end(loop + V((0.01, 0.0, 0.0)), 1.95, rise=0.22, high=0.16),
        hairdo(at["crown"] + V((0.085, 0.045, -0.015))), umbrella(at["hand.R"], (-0.22, -0.10, 1)))
elbow, wrist = who.arm[".L"][1], who.arm[".L"][2]
who.add(handbag(elbow.lerp(wrist, 0.72), size=1.4, far=0.36, tilt=(12, -70, 6)), earring(who.ears[".L"][2] + V((0, -0.02, -0.06)), 0.06))
for side, out in ((".R", -1), (".L", 1)):
    who.add(*ankle_boot(side, at["foot" + side], (out * 0.25, -1), out, 2 + out), stocking_on(who, side, 4 + out, 0.55 if side == ".R" else 0.15))
views = {"body": ((0.1, -1, 0.06), (0.05, 0, 1.0), 2.15), "brolly": ((0.4, -1, 0.2), (-0.85, -0.25, 1.7), 1.0), "purse": ((0.2, -1, 0.1), (0.55, -0.25, 0.75), 0.75),
         "feet": ((0.6, -1, 0.25), (0, 0, 0.3), 0.9), "hair": ((-0.3, -1, 0.1), (-0.05, 0, 1.68), 1.0)}
who.finish("gustling_gale", more_views=views)
