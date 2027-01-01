"""Gale, a Gustling: a lady on her way to somewhere nice. She has been for years, and nobody has told her.

Legs like a heron in torn stockings, a mouth that the wind has blown open for good, make-up that leaves her sideways, greasy hair with lodgers
in it, a metre of wet scarf, an umbrella that was alive once, and a handbag that still is. The wind blows from her right (-X) to her left, as on
everybody of her kind. The body is her own (class Lady), only arms, ear, lids and colours come from gustlings.py.
Movements: art/creature_toolkit/moves/gustling_gale.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
import gustlings as kin
import layout  # noqa: F401, lays the textures out in fewer, larger pieces
import unseen  # noqa: F401, and what nobody gets to see gets fewer picture points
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
    c = s.mix(c, rgb(stain), (s.noise(5, 4, 0.6) + (broad - 0.5) * 0.25).step(0.45, 0.58) * 0.80)
    c = s.mix(c, rgb("#4a2f22"), (s.noise(8, 4, 0.65) + (fine - 0.5) * 0.3).step(0.55, 0.68) * 0.75)
    wet = s.mask("wet")
    c = s.mix(c, rgb(shift(one, -0.72)), wet * 0.6)
    hollow = s.cavity()
    c = s.mix(c, rgb(shift(one, -0.62)), hollow * 0.62)
    return s.done(c, rough=fine * 0.1 + rough - 0.05 - wet * 0.6, height=broad * 0.5 + s.noise(210, 2) * 0.5, depth=0.0009)


def muddy(name, color, mud):
    """Old leather, cracked all over. The mask "mud" says where she has sunk in."""
    s = Shader(name)
    broad, fine, mottle = s.dabs(22, (0.45, 1, 1), 0.3), s.dabs(56, (0.4, 1, 1), 0.25), s.noise(9, 4, 0.55)
    tone = (broad * 0.32 + fine * 0.2 + mottle * 0.6 - 0.52) * 1.5 + 0.5
    c = s.mix(s.mix(rgb(shift(color, -0.55)), rgb(color), tone.step(0.0, 0.5)), rgb(shift(color, 0.28)), tone.step(0.55, 1.0) * 0.6)
    crack = s.cells(34, feature="DISTANCE_TO_EDGE").step(0.085, 0.0) * s.noise(7, 3, 0.6).step(0.38, 0.52)
    c = s.mix(c, rgb(shift(color, -0.8)), crack * 0.85)
    dirt = (s.mask("mud") + (mottle - 0.5) * 0.9 + (fine - 0.5) * 0.3).step(0.42, 0.58)
    c = s.mix(c, s.mix(rgb(shift(mud, -0.25)), rgb(shift(mud, 0.30)), fine), dirt * 0.92)
    c = s.mix(c, rgb(shift(color, -0.75)), s.cavity() * 0.55)
    return s.done(c, rough=0.42 + dirt * 0.40 + crack * 0.2, height=broad * 0.35 + 0.5 - crack * 0.5 + dirt * 0.35, depth=0.0011)


wool = knitted("Wool", RASPBERRY, WHITE, MUSTARD)
locks = hide("Hair", "#a98a3c", light="#e2cf7c", dark="#3b2418", flush="#7a2f5a", tips="#e6dcae", rough=0.24, dab=30, contrast=1.7, pores=0.0006)
scalp_skin = hide("Scalp", "#d98a8a", light="#f0c0a8", dark="#7a3350", flush="#b8305a", spots="#7a3f6e", spot_size=0.03, rough=0.28, dab=30, contrast=1.3,
                  pores=0.0007)
pale_skin = flesh("Pale", "#d9cdb8", light="#f6f0dc", dark="#7e6a70", flush="#c8506e", rough=0.22, dab=46, contrast=1.3)
fang = flesh("Fangs", "#cdb56a", light="#efe2a6", dark="#5f431c", flush="#e0407f", rough=0.2, dab=60, contrast=1.5, pores=0.0002)
stocking = fabric("Stocking", "#4a2b46", light="#8a5a7c", dark="#1e1020", rough=0.6, dab=30, weave=1600, contrast=1.3)
membrane = hide("Wing", "#8a3550", light="#cf7f86", dark="#35122c", flush="#c0283f", rough=0.18, dab=26, contrast=1.6, pores=0.0003)
runny = flesh("Run", "#22142e", light="#6a4c8a", dark="#0e0814", flush="#22142e", rough=0.10, dab=30, contrast=1.2, pores=0.0001)
patent = fabric("Patent", WINE, light="#d4596a", dark="#3f0f20", rough=0.25, dab=22, weave=0, wear=0.8, contrast=1.5, relief=0.0006)
leather = muddy("Leather", "#7a1f33", "#6b5232")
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
    return [Piece(name.capitalize(), clay, wool, int(600 * length),
                  masks={"stripes": striped(line), "wet": lambda p: smoothstep(0.78, 1.0, s[nearest(line)(p)[0]]) * 0.55},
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
    a = np.linspace(0, math.tau, 44, False)
    for k, (low, r) in enumerate(((-0.62, 0.036), (0.05, 0.043), (0.70, 0.034))):
        wander = 0.012 * np.sin(a * 2 + k * 2.1) + 0.007 * np.sin(a * 5 + k)
        line = [(*(p + (x * 0.010, y * 0.010, height * low + w)), r * (1 + 0.16 * math.sin(3 * b + k * 1.7))) for p, (x, y), b,
                w in zip(path, ringed, a, wander)]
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
        clay.add(rope([(*(c + np.array(q) * size), 0.027 * size) for q in ((-0.030 + 0.030 * k, 0.0, 0.088), (-0.012 + 0.032 * k, -0.046, 0.030),
                                                                           (0.006 + 0.032 * k, -0.046, -0.036), (0.022 + 0.030 * k, 0.0, -0.092))], 0), 0.006)
    clay.folds(26, 0.004, 9, (1.3, 1, 0.5)).uneven(20, 0.005, 2)
    return Piece("Knot", clay, wool, 260, masks={"stripes": lambda p: smoothstep(-0.004, 0.004, c[2] - 0.045 * size - p[:, 2] + 0.25 * (p[:, 0] - c[0]))},
                 bone="chest")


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
    core = curve(scaled([(-0.03, 0.0, 0.11, 0.090), (-0.060, 0.0, 0.22, 0.112), (-0.055, 0.0, 0.345, 0.114), (0.010, 0.0, 0.450, 0.102),
                         (0.120, 0.0, 0.505, 0.086),
                         (0.245, 0.0, 0.500, 0.068), (0.360, 0.0, 0.460, 0.049), (0.455, 0.0, 0.445, 0.030),
                         (0.525, 0.0, 0.490, 0.015), (0.545, 0.0, 0.555, 0.005)]), 7)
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
    _, u1, u2 = frame(rolls[:, :3])
    for k in range(9):                                                           # the strands of the roll
        a = math.tau * k / 9 + np.linspace(0, 2.2, len(rolls))
        lines.append(rolls[:, :3] + (u1 * np.cos(a)[:, None] + u2 * np.sin(a)[:, None]) * rolls[:, 3:4] * 0.99)
    for k, (x, y, z, long, drop) in enumerate(((0.07, -0.110, 0.02, 0.22, 0.01),
                                               (0.10, -0.050, 0.05, 0.22, 0.05))):       # what hung over the forehead wants to go as well
        q = [(x - 0.01, y * 0.7, z + 0.03, 0.020), (x + long * 0.22, y - 0.030, z + drop * 0.25, 0.021), (x + long * 0.55, y - 0.040, z + drop * 0.85, 0.017),
             (x + long * 0.85, y - 0.030, z + drop * 0.85 + 0.010, 0.011), (x + long, y - 0.025, z + drop * 0.6 + 0.030, 0.003)]
        string(clay, curve(scaled(q), 6), 0.006)
    for k in range(6):                                                           # what got loose, and curls
        i = int((0.10 + 0.115 * k) * len(p))
        b = (-0.7, 2.4, 3.5, 2.8, -1.2, 3.2)[k]
        a = p[i] + (e1[i] * math.cos(b) + e2[i] * math.sin(b)) * r[i] * 0.9
        out = rng.uniform(0.20, 0.32) * size
        q = [a, a + np.array((out * 0.30, 0.02 * math.cos(b), 0.035)), a + np.array((out * 0.65, 0.03 * math.cos(b), -0.010)),
             a + np.array((out * 0.95, 0.02 * math.cos(b), 0.010)), a + np.array((out * 0.97, 0, 0.055))]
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
    pieces = [Piece("Hair", clay, locks, 2800, "Skin", {"tips": lambda q: smoothstep(0.45, 1.0, s[find(q)[0]]),
                                                        "line": lambda q: along(lines, 0.0042)(q) * 0.5}, fine=fine, only=[parent, *bones], thin=True)]
    pieces.append(Piece("Scalp", bald, scalp_skin, 360, "Skin",
                        {"spots": lambda q: np.full(len(q), 0.8),
                         "flush": near(*[(c + np.array(q) * size, 0.07) for q in ((-0.21, -0.08, 0.0), (-0.09, -0.14, 0.01), (-0.12, -0.02, 0.06))]),
                         "line": lambda q: along(lonely, 0.009)(q) * 0.5, "wet": lambda q: np.full(len(q), 0.4)}, bone=parent))
    more = lodgers([([p[20] + np.array((0.0, -0.05, 0.02)), p[20] + np.array((-0.03, -0.14, 0.075)), p[20] + np.array((0.0, -0.215, 0.10)),
                      p[20] + np.array((0.035, -0.235, 0.145))], 0.029 * size),
                    ([p[29] + np.array((0.0, -0.03, 0.0)), p[29] + np.array((0.02, -0.11, 0.035)), p[29] + np.array((0.065, -0.165, 0.02)),
                      p[29] + np.array((0.10, -0.175, 0.060))], 0.022 * size),
                    ([p[13] + np.array((0.02, -0.04, 0.0)), p[13] + np.array((0.06, -0.13, -0.005)), p[13] + np.array((0.12, -0.17, -0.030)),
                      p[13] + np.array((0.165, -0.175, 0.000))], 0.025 * size),
                    ([p[37] + np.array((0.0, 0.0, 0.02)), p[37] + np.array((0.01, -0.02, 0.10)), p[37] + np.array((0.05, -0.04, 0.155)),
                      p[37] + np.array((0.10, -0.05, 0.165))], 0.019 * size)])
    pieces += more[0]
    bones.update(more[1])
    pins = clay.blank()
    for i, b, lean in ((9, -2.1, 0.5), (17, -1.3, -0.3), (25, -0.9, 0.3)):       # hairpins that are about to go
        out = V(e1[i] * math.cos(b) + e2[i] * math.sin(b)).normalized()
        side = (V(way[i]) + V((0, lean, 0))).normalized()
        a = V(p[i]) + out * float(r[i]) * 0.9
        pin = [a + side * 0.014, a + side * 0.016 + out * 0.060, a + side * 0.011 + out * 0.090, a - side * 0.004 + out * 0.097,
               a - side * 0.014 + out * 0.086, a - side * 0.015]
        string(pins, curve([(*q, thickest(pins, 0.0046)) for q in pin], 4))
    pieces.append(Piece("Pins", loose(pins), brass, 120, bone="hair2", thin=True))
    return pieces, bones


def small_eye(*args, grain=2.1, **more):
    """eye() with cubes that fit a marble: nobody looks at it from closer than an arm's length. grain: below 1 for one that is larger than all others."""
    whole, sculpt.Clay = sculpt.Clay, lambda low, high, voxel: whole(low, high, voxel * grain)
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
        clay.add(ball(ball_at, r * 1.16), 0.008).cut(both(ball(ball_at, r * 1.3), half_space(ball_at + np.array((0.1, -0.25, 0.0)) * r, (-0.25, 1, -0.25))),
                                                     0.002).cut(ball(ball_at, r * 1.01), 0)
        more = small_eye("Lodger" + str(k + 1), ball_at, r, white="#efe6c0", iris="#c8d84a", look=(0.25 - 0.35 * (k % 2), -1, -0.15 + 0.12 * k), iris_size=34,
                         pupil_size=17, slit=0.5, parent=parent, faces=80)
        pieces += more[0]
        bones.update(more[1])
    clay.uneven(40, 0.0025, 3)
    return [Piece("Lodgers", loose(clay), pale_skin, 420, "Skin", {"flush": near(*[(q[0][-1], 0.035) for q in spots])}, bone=parent, thin=True),
            *pieces], bones


# ------------------------------------------------------------------ umbrella


def umbrella(grip, axis, size=1.0, seed=5, parent="hand.R"):
    """It was alive once: wet skin with veins between eight long finger bones with claws, like the wing of a bat that the wind has turned inside out.
    grip: middle of the fist, axis: where the stick points."""
    rng = np.random.default_rng(seed)
    grip, up = V(grip), V(axis).normalized()
    side = V((0, 1, 0)).cross(up).normalized()
    front = up.cross(side)
    hub = grip + up * 0.44 * size
    at = lambda out, a, h: np.array(hub + (side * math.cos(a) + front * math.sin(a)) * out + up * h, "f4")
    lean = np.array((1, 0, 0.1), "f4")
    bend = [1.0, 0.72, 1.12, 0.95, 0.55, 1.1, 0.9, 1.15]                          # how far each finger is turned over
    ribs = []
    for k in range(8):
        a = math.tau * (k + 0.5) / 8 + rng.normal(0, 0.05)
        t, long = math.radians(66 * bend[k]), rng.uniform(0.94, 1.06) * size
        joint, tip = 0.200 * long, 0.300 * long
        pts = [at(0.006, a, 0.0), at(joint * 0.5, a, -0.012), at(joint * 0.96, a, 0.0), at(joint + 0.10 * math.cos(t) * long, a, 0.10 * math.sin(t) * long),
               at(joint + tip * 0.75 * math.cos(t * 1.03), a + 0.03, tip * 0.75 * math.sin(t * 1.03)), at(joint + tip * math.cos(t * 0.97), a + 0.05,
                                                                                                          tip * math.sin(t * 0.97))]
        pts = [p + lean * 0.06 * size * (max(0.0, float(np.dot(p - np.array(hub), up))) / 0.25) ** 1.3 for p in pts]
        line = curve(pts, 6)
        s = lengths(line) / lengths(line)[-1]
        ribs.append(np.stack([np.interp(np.linspace(0, 1, 30), s, line[:, i]) for i in range(3)], 1))
    wing = room([ribs, [at(0, 0, -0.1)]], 0.05, 0.0040)
    centre = np.array([np.array(hub) + np.array(up) * np.dot(np.mean([r[i] for r in ribs], 0) - np.array(hub), np.array(up)) for i in range(30)], "f4")
    u = np.linspace(0, 1, 17, dtype="f4")
    hump, veins = 4 * u * (1 - u), []
    for k in range(8):
        a, b = ribs[k], ribs[(k + 1) % 8]
        reach = 0.92 - 0.36 * hump                                              # the hem hangs deep between the claws
        if k == 6:
            reach = reach * np.array([0.98, 0.86, 0.78, 0.70, 0.40, 0.52, 0.46, 0.30, 0.34, 0.28, 0.44, 0.38, 0.55, 0.30, 0.36, 0.30, 0.32])
        rows = np.linspace(0.02, 1, 30)[:, None] * reach[None]
        pick = lambda r: np.stack([np.interp(rows, np.linspace(0, 1, 30), r[:, i]) for i in range(3)], 2)
        cloth = pick(a) * (1 - u)[None, :, None] + pick(b) * u[None, :, None]
        inward = pick(centre) - cloth
        inward /= np.maximum(np.linalg.norm(inward, axis=2, keepdims=True), 1e-6)
        cloth = cloth + inward * (hump[None] * rows * 0.034 + 0.010 * hump[None] * rows ** 2 * np.sin(u * 13 + k * 2.0)[None])[..., None] * size
        sheet(wing, cloth, 0.0062, 0.002)
        string(wing, np.concatenate((cloth[-1], np.full((17, 1), 0.0052)), 1), 0.002)
        if k != 6:
            trunk = [cloth[i, 8 + round(2.2 * math.sin(i * 0.7 + k))] for i in range(3, 29, 3)]
            veins += [trunk, [trunk[2], cloth[14, 4], cloth[19, 2]], [trunk[3], cloth[17, 12], cloth[22, 15]], [trunk[5], cloth[22, 5], cloth[26, 4]],
                      [trunk[6], cloth[26, 12]]]
    for k, where in ((2, 0.45), (1, 0.6), (5, 0.35)):                             # rips that start at the hem, and holes
        edge, root = (ribs[k][27] * (1 - where) + ribs[(k + 1) % 8][27] * where), (ribs[k][15] * (1 - where * 0.9) + ribs[(k + 1) % 8][15] * where * 0.9)
        wing.cut(limb(edge, 0.026, edge + (root - edge) * 0.9, 0.003), 0.002)
    veins = [np.array(curve(line, 4)) for line in veins]
    for line in veins:
        string(wing, np.concatenate((line[:, :3], np.full((len(line), 1), 0.0036)), 1), 0.003)
    wing.add(disc(at(0, 0, -0.004), up, 0.030 * size, 0.006), 0.002)
    fingers, t = wing.blank(), np.linspace(0, 1, 30)
    knobs = sum(np.exp(-((t - at_) / 0.030) ** 2) * high for at_, high in ((0.40, 1.0), (0.66, 0.75), (0.86, 0.6)))
    for r in ribs:                                                               # bones with joints, and a claw on each
        fat = thickest(fingers, 0.0070) * (1.15 - 0.30 * t) + 0.0058 * knobs
        string(fingers, np.concatenate((r, fat[:, None]), 1), 0.001)
    claws = fingers.blank()
    for r in ribs:
        way = (r[-1] - r[-5]) / np.linalg.norm(r[-1] - r[-5])
        inward = np.array(hub + up * 0.20 * size, "f4") - r[-1]
        inward /= np.linalg.norm(inward)
        hook = [(r[-1] - way * 0.006, 0.0095), (r[-1] + way * 0.018 - inward * 0.003, 0.0092), (r[-1] + way * 0.038 + inward * 0.006, 0.0060),
                (r[-1] + way * 0.046 + inward * 0.027, 0.0014)]
        claws.add(rope([(*q, max(w, claws.voxel * 0.5)) for q, w in hook], 0, 4), 0.001)
    stick = room([[np.array(grip) - np.array(up) * 0.24 * size], [at(0, 0, 0.08)]], 0.09, 0.0028)
    stick.add(limb(grip - up * 0.02, 0.0095, hub + up * 0.050, 0.0068))
    stick.add(limb(hub - up * 0.010, 0.019, hub + up * 0.016, 0.014), 0.004).add(ball(grip + up * 0.17 * size, 0.0165),
                                                                                 0.008).add(ball(grip + up * 0.31 * size, 0.0150), 0.008)
    crook = [grip + up * 0.065, grip, grip - up * 0.055, grip - up * 0.095 + side * 0.010, grip - up * 0.122 + side * 0.036, grip - up * 0.112 + side * 0.066,
             grip - up * 0.080 + side * 0.074]
    stick.add(rope([(*q, w) for q, w in zip(crook, (0.0125, 0.0135, 0.0135, 0.0135, 0.0140, 0.0140, 0.0150))], 0, 5), 0.003)
    red = lambda p: np.maximum(smoothstep(0.022, 0.0, along(ribs, 0.022)(p) * -0.022 + 0.022) * 0.5, along(veins, 0.006)(p))
    pieces = [Piece("Wing", wing, membrane, 1000, "Skin", {"line": lambda p: along(veins, 0.0080)(p), "flush": red, "wet": lambda p: np.full(len(p), 0.5)},
                    bone="umbrella", thin=True),
              Piece("Fingers", fingers, pale_skin, 480, "Skin", {"flush": near(*[(r[i], 0.016) for r in ribs for i in (12, 19, 25)])}, bone="umbrella",
                    thin=True),
              Piece("Claws", loose(claws), fang, 200, bone="umbrella", thin=True), Piece("Stick", stick, pale_skin, 220, bone="umbrella", thin=True)]
    return pieces, {"umbrella": Bone(grip, hub, parent, 0.05, (0, -1, 0))}


# ------------------------------------------------------------------- handbag


def handbag(arm, parent="forearm.L", far=0.27, tilt=(12, -98, 0), size=1.0):
    """A purse with a brass snap, full of wind, that pulls at its strap. arm: where the strap goes round the arm."""
    turned, arm = turn(tilt), np.array(arm, "f4")
    at = lambda x, y, z: arm + turned @ np.array((x * size, y * size, z * size - far), "f4")
    clay = room([[at(x, y, z) for x in (-0.14, 0.14) for y in (-0.10, 0.10) for z in (-0.20, 0.05)]], 0.02, 0.0034)
    clay.add(ball(at(0, 0, -0.085), (0.118 * size, 0.060 * size, 0.092 * size), tilt))
    clay.add(ball(at(0.055, 0, -0.105), (0.058 * size, 0.055 * size, 0.060 * size), tilt),
             0.05).add(ball(at(-0.055, 0, -0.10), (0.062 * size, 0.055 * size, 0.064 * size), tilt), 0.05)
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
        bar.add(rope([at(-0.096, 0, -0.050), at(-0.090, s * 0.014, -0.012), at(-0.05, s * 0.029, 0.004), at(0, s * 0.033, 0.008), at(0.05, s * 0.029, 0.004),
                      at(0.090, s * 0.014, -0.012), at(0.096, 0, -0.050)],
                     0.0090 * size, 5))
        bar.add(limb(at(s * 0.004, s * 0.033, 0.010), 0.006, at(s * 0.004, s * 0.040, 0.034), 0.0110), 0.003)
        bar.add(ring(at(s * 0.088, 0, -0.004), turned @ np.array((0, 1, 0), "f4"), 0.013, thickest(bar, 0.0036), 14), 0.0)
    rng, biters = np.random.default_rng(11), room([[at(x, y, 0) for x in (-0.11, 0.11) for y in (-0.04, 0.04)]], 0.06, 0.0020)
    for face in (-1, 1):                                                         # crooked teeth on both sides of the clasp
        for x in np.linspace(-0.074, 0.074, 7):
            root = at(x, face * 0.027, 0.0)
            tip = at(x + rng.normal(0, 0.008), face * rng.uniform(0.004, 0.030), rng.uniform(0.022, 0.050))
            biters.add(limb(root, rng.uniform(0.0075, 0.0105), tip, 0.0026))
    lick = [at(-0.010, -0.010, 0.000), at(-0.016, -0.050, 0.040), at(-0.030, -0.100, 0.010), at(-0.040, -0.105, -0.070), at(-0.036, -0.120, -0.135),
            at(-0.050, -0.105, -0.200)]
    lick = curve(lick, 5)
    tongue = room([lick], 0.06, 0.0024)
    sheet(tongue, strip(lick, np.interp(np.linspace(0, 1, len(lick)), (0, 0.6, 1), (0.018, 0.024, 0.008)) * size,
                        np.full(len(lick), math.pi / 2) + 0.5 * np.sin(np.linspace(0, 5, len(lick))), np.full(len(lick), -0.008), 9), 0.010)
    strap = room([[arm], [at(x, 0, 0) for x in (-0.1, 0.1)]], 0.08, 0.0026)
    for s in (-1, 1):
        flat = curve([at(s * 0.088, 0, 0.006), at(s * 0.072, 0, 0.09), at(s * 0.045, s * 0.01, far * 0.72 / size),
                      at(s * 0.030, s * 0.036, (far - 0.004) / size), at(s * 0.006, s * 0.044, (far + 0.034) / size)], 6)
        for w in (-0.007, 0, 0.007):
            string(strap, np.concatenate((flat + turned @ np.array((0, w, 0), "f4") * (1 if s > 0 else 1), np.full((len(flat), 1), 0.0060)), 1), 0.002)
    strap.add(rope([at(-0.006, -0.044, (far + 0.034) / size), at(0, 0, (far + 0.052) / size), at(0.006, 0.044, (far + 0.034) / size)], 0.0085, 6), 0.003)
    watching, more = small_eye("Purse", sight, 0.037 * size, white="#efe3b4", iris="#d9a21c", look=(0.1, -1, 0.15), iris_size=24, pupil_size=13, slit=0.45,
                               parent="bag2", faces=180)
    hood, hood_bone = lid("Purse", sight, 0.037 * size, patent, 0.30, (0.25, -0.2), 0.16, parent="bag2", faces=180)
    pieces = [*watching, *hood, Piece("PurseTeeth", loose(biters), fang, 260, "Skin", {"flush": lambda p: smoothstep(0.35, 0.6, noise(*p.T, 60, 3))},
                                      bone="bag2", thin=True),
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
    clay.add(rope([(*at(0.220, 0, 0.058), 0.045), (*at(0.290, 0.010 * out, 0.066), 0.030), (*at(0.335, 0.020 * out, 0.100), 0.021),
                   (*at(0.335, 0.026 * out, 0.140), 0.014)], 0, 5), 0.03)
    clay.cut(half_space((0, 0, 0.040), (0, 0, 1)), 0.004)
    clay.folds(22, 0.012, seed + 3, (0.35, 0.35, 1.3), where=lambda x, y,
               z: smoothstep(0.09, 0.14, z) * (1 - smoothstep(0.20, 0.25, z))).uneven(14, 0.007, seed)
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
    return [Piece("Boot" + name, clay, leather, 620, masks={"mud": lambda p: 1 - smoothstep(0.035, 0.125, p[:, 2])}, only=["shin" + name, "foot" + name],
                  fine=fine, grain=2, thin=True),
            Piece("Sole" + name, bottom, sole, 240, bone="foot" + name), Piece("Buttons" + name, loose(buttons), pearl, 80,
                                                                               only=["shin" + name, "foot" + name], thin=True)]


def stockings(who):
    """One is full of holes, and the other has given up and lies on the boot."""
    rng, legs = np.random.default_rng(5), who.clays["legs"]
    hip, joint, foot = (V(p) for p in (who.hip[".R"], who.knees[".R"], who.feet[".R"]))
    top = joint.lerp(hip, 0.66)
    clay = room([[foot + V((0, 0, 0.10)), joint, top]], 0.06, 0.0030)
    grid = clay.grid()
    points = np.stack([np.broadcast_to(g, clay.count) for g in grid], -1).reshape(-1, 3)
    around = np.minimum(limb(foot, 0.055, joint, 0.055)[2](*grid), limb(joint, 0.055, top, 0.055)[2](*grid))
    clay.d = np.maximum(legs.distance(points).reshape(clay.count) - 0.0062, around).astype("f4")
    clay.folds(42, 0.0045, 3, (0.4, 0.4, 1.3))
    clay.add(ring(top, hip - joint, 0.0315, 0.0070, 22), 0.006)
    clay.cut(half_space(top + (hip - joint).normalized() * 0.006, joint - hip), 0.003).cut(half_space(foot + V((0, 0, 0.15)), (0, 0, 1)), 0.003)
    clay.cut(ball(joint + V((0.008, -0.030, 0.002)), (0.030, 0.034, 0.036)), 0.003)                         # the knee has come through
    for t, a, r, tall in ((0.50, 0.3, 0.017, 1.5), (0.66, -0.7, 0.014, 1.3), (0.76, 0.5, 0.016, 1.9), (0.90, -0.2, 0.012, 1.2), (1.24, -0.4, 0.020, 1.4),
                          (1.42, 0.5, 0.017, 1.6), (1.56, -0.3, 0.012, 1.1)):
        p = foot.lerp(joint, t) if t < 1 else joint.lerp(hip, t - 1)
        clay.cut(ball(p + V((math.sin(a), -math.cos(a), 0)) * 0.024, (r, 0.026, r * tall)), 0.002)
    for k in range(6):                                                           # a ladder down the outside
        p = foot.lerp(joint, 0.52 + 0.07 * k)
        clay.cut(ball(p + V((0.024, -0.004, 0)), (0.018, 0.0075, 0.0095)), 0.001)
    joint, foot = V(who.knees[".L"]), V(who.feet[".L"])
    shin = lambda t: foot.lerp(joint, t)
    heap = room([[shin(0.40), shin(0.80), shin(0.7) + V((0.16, 0, 0.03))]], 0.07, 0.0034)
    heap.add(limb(shin(0.42), 0.026, shin(0.72), 0.0235))
    for t, r, w in ((0.455, 0.036, 0.017), (0.515, 0.042, 0.018), (0.575, 0.037, 0.016), (0.630, 0.033, 0.014), (0.685, 0.029, 0.011), (0.725, 0.025, 0.008)):
        heap.add(ring(shin(t) + V((rng.normal(0, 0.004), rng.normal(0, 0.004), 0)),
                      (joint - foot).normalized() + V((rng.normal(0, 0.22), rng.normal(0, 0.22), 0)), r, w, 24), 0.004)
    rag = [shin(0.71) + V((0.020, -0.010, 0)), shin(0.71) + V((0.065, -0.014, 0.014)), shin(0.71) + V((0.110, 0.0, -0.006)),
           shin(0.71) + V((0.150, 0.004, 0.016))]
    ribbon(heap, [(*p, w) for p, w in zip(rag, (0.016, 0.018, 0.014, 0.005))], [(0, 0.3, 1), (0, -0.4, 1), (0, 0.5, 1), (0, 0, 1)], 0.0052, 0.003)
    heap.uneven(34, 0.004, 4).folds(70, 0.0018, 6, (0.5, 0.5, 1.5))
    return [Piece("Stocking.R", clay, stocking, 460, under=[(legs, 0.004)], only=["thigh.R", "shin.R"], thin=True),
            Piece("Stocking.L", heap, stocking, 280, only=["shin.L"], thin=True)]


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
    return [Piece("Brooch", setting, brass, 80, bone="chest"), Piece("BroochPearls", loose(dots), pearl, 110, bone="chest"),
            Piece("BroochStone", stone, glass, 60, bone="chest")]


def earring(ear, size=0.050):
    """A hoop that has not hung down once in its life."""
    e = np.array(ear, "f4")
    way = np.array(V((1, -0.05, 0.10)).normalized(), "f4")
    clay = room([[e, e + way * size * 2.6]], size * 1.3, 0.0022)
    clay.add(ring(e + way * 0.006, (0.3, 1, 0), 0.0085, thickest(clay, 0.0030), 12))
    clay.add(ring(e + way * (size + 0.014), (0.15, 1, 0.25), size, 0.0062, 26))
    return [Piece("Earring", clay, brass, 120, bone="earring", thin=True)], {"earring": Bone(e, e + way * size * 2, "ear2.L", 0.04, (0, -1, 0))}


# ------------------------------------------------------------------- make-up


def painted(who, lipstick="#d9326f", shadow="#3f9fb0"):
    """Lipstick that went on across half the face, because nobody can hit anything in this wind, and eye shadow that has run."""
    face = next(p for p in who.pieces if p.name == "Face")
    me, points = face.high.data, face._points
    x, y, z = who.flat(points).T
    mid, half = (np.interp(x, who.MOUTH[0], who.MOUTH[i]) for i in (1, 2))
    ahead = 1 - smoothstep(-0.03, 0.03, y)
    wobble = noise(x, y, z, 42, 5) * 0.007 + noise(x, y, z, 150, 6) * 0.003
    stroke = lambda off, wide: 1 - smoothstep(wide * 0.75, wide, np.abs(off + wobble))
    upper = stroke(z - mid - half - 0.014 - 0.006 * np.sin(x * 26 + 0.5), 0.023) * smoothstep(-0.135, -0.115, x) * (1 - smoothstep(0.285, 0.310, x))
    lower = stroke(z - mid + half + 0.014, 0.022) * smoothstep(-0.110, -0.080, x) * (1 - smoothstep(0.285, 0.310, x))
    run = np.clip((x - 0.26) / 0.20, 0, 1)                                       # off across the cheek, towards the ear
    slip = stroke(z + 0.070 - 0.42 * (x - 0.26),
                  0.040 * (1 - 0.65 * run)) * smoothstep(0.24, 0.27, x) * (1 - smoothstep(0.55, 1.0, run + noise(x * 0.2, y, z, 200, 8) * 0.35))
    chin = stroke(z + 0.262 + 0.5 * (x - 0.02), 0.016) * smoothstep(-0.03, 0.0, x) * (1 - smoothstep(0.08, 0.12, x + noise(x * 0.2, y, z, 200, 9) * 0.03))

    def old(key):
        values = np.empty(len(points), "f4")
        me.attributes[key].data.foreach_get("value", values)
        return values
    red = np.maximum(np.maximum(upper, lower), np.maximum(slip, chin)) * ahead * (1 - smoothstep(0.2, 0.7, old("belly")))
    over = np.zeros(len(points), "f4")
    for side, much in ((".R", 1.55), (".L", 1.28)):
        q = (points - np.array(who.at["eye" + side], "f4")) / who.radii[side]
        far = np.linalg.norm(q - (0.10, 0, 0.25), axis=1)
        over = np.maximum(over, (1 - smoothstep(much - 0.25, much, far + wobble * 8)) * smoothstep(0.0, 0.3, q[:, 2]))
    ran = np.zeros(len(points), "f4")
    rng = np.random.default_rng(4)
    for side, angles in ((".L", (0.25, 0.60, 0.95, 1.25, 1.50)), (".R", (-0.2, 0.5))):   # it ran down first, and then off with the wind
        c, r = who.face_back(who.at["eye" + side]), who.radii[side] / who.f
        for k, a in enumerate(angles):
            x0, z0, long = c.x + math.sin(a) * r * 1.03, c.z - math.cos(a) * r * 1.03, rng.uniform(0.15, 0.24) if side == ".L" else rng.uniform(0.03, 0.05)
            sink = 0.020 + 0.012 * (k % 2) if side == ".L" else 0.05
            path = curve([(x0, 0, z0), (x0 + 0.008, 0, z0 - sink), (x0 + long * 0.35, 0, z0 - sink * 1.6), (x0 + long * 0.75, 0, z0 - sink * 1.5),
                          (x0 + long, 0, z0 - sink * 1.9)], 20)
            s = np.linspace(0, 1, len(path))
            far = np.min([np.hypot(x - q[0], z - q[2]) / (0.0075 - 0.0035 * t + 0.006 * (t > 0.94)) for q, t in zip(path, s)], axis=0)
            ran = np.maximum(ran, 1 - smoothstep(0.6, 1.25, far + wobble * 40))
    ran = ran * ahead
    face._write("line", np.maximum(old("line"), ran * 1.35))
    over = over * ahead * (1 - ran)
    face._write("stripes", red * (1 - ran))
    face._write("tips", over * 0.9)
    face._write("flush", old("flush") * (1 - red) * (1 - over))
    face._write("wet", np.maximum(old("wet"), red * 0.45))
    paint = who.skin("MadeUp", stripes=lipstick, tips=shadow)
    lid_paint = flesh("LidPaint", shadow, light=shift(shadow, 0.4), dark=shift(shadow, -0.4), flush="#e0708a", rough=0.24, dab=40, contrast=1.3)
    for piece in who.pieces:
        new = paint if piece.name == "Face" else lid_paint if piece.name in ("Lid.R", "Lid.L") else None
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


class Lady(Gustling):
    """A Gustling drawn out long: heron legs, a small bag for a body, a thin neck that bends, and a head like a sail that has torn loose."""

    SPINE = ((0.00, -0.155, 0.035, 0.690), (0.06, -0.155, 0.035, 0.720), (0.24, -0.150, 0.038, 0.800), (0.40, -0.135, 0.045, 0.895),
             (0.50, -0.112, 0.050, 0.950), (0.54, -0.035, 0.045, 1.130), (0.84, 0.050, 0.000, 1.615), (1.00, 0.090, -0.020, 1.870))
    HEAD = V((0.030, -0.140, 1.330))                                             # on_face(0, 0, 0)
    f = property(lambda self: 1.08, lambda self, size: None)                     # the head is a third too large for the rest
    MOUTH = ((-0.130, -0.090, -0.040, 0.020, 0.080, 0.140, 0.200, 0.250, 0.285), (-0.108, -0.114, -0.119, -0.122, -0.122, -0.118, -0.108, -0.094, -0.082),
             (0.004, 0.017, 0.036, 0.058, 0.078, 0.093, 0.098, 0.078, 0.030))

    def spot(self, x, y, z):
        return V((x, y, z))

    def up(self, x, y, z):
        table = np.array(self.SPINE)
        wide = float(np.interp(z, (0.50, 0.62), (self.s, 1.30)))
        return V([float(np.interp(z, table[:, 0], table[:, i])) for i in (1, 2, 3)]) + V((x * wide, y * wide, 0))

    def on_face(self, x, y, z):
        return self.HEAD + self.face_tilt @ V((x, y, z)) * self.f

    def face_back(self, p):
        return self.face_tilt.inverted() @ (V(p) - self.HEAD) / self.f

    def mouth(self, x):
        return float(np.interp(x, self.MOUTH[0], self.MOUTH[1])), float(np.interp(x, self.MOUTH[0], self.MOUTH[2]))

    def flat(self, p):
        """Points of the world in the measure of the face, many at once."""
        return (p - np.array(self.HEAD, "f4")) @ np.array(self.face_tilt, "f4") / self.f

    def _face_weights(self, p):
        q = self.flat(p)
        low = 1 - smoothstep(-0.004, 0.004, q[:, 2] - np.interp(q[:, 0], self.MOUTH[0], self.MOUTH[1]))
        jaw = low * (1 - smoothstep(-0.01, 0.07, q[:, 1])) * smoothstep(-0.17, -0.11, q[:, 0]) * (1 - smoothstep(0.24, 0.36, q[:, 0]))
        cheek = smoothstep(0.24, 0.38, q[:, 0]) * (1 - smoothstep(0.05, 0.11, q[:, 2])) * (1 - jaw)
        return {"jaw": jaw, "cheek": cheek, "head": 1 - jaw - cheek}

    def _string_weights(self, p):
        q = self.flat(p)
        jaw = 1 - smoothstep(-0.035, 0.035, q[:, 2] - np.interp(q[:, 0], self.MOUTH[0], self.MOUTH[1]))
        return {"jaw": jaw, "head": 1 - jaw}

    def _face(self, eyes, lids, iris, cheeks):
        """The wind has got into the mouth and blown it open to the lee side. Above it there is one eye too large and one too small, and nothing else."""
        f, F, middle = self.f, self.on_face, self.on_face(0.02, 0.10, 0.0)
        clay = self._block(self._corners((-0.27, -0.27, -0.33), (0.50, 0.20, 0.30)), 0.02 * f, 0.0034 * f)
        clay.add(self._ball((0.0, 0.06, 0.06), (0.225, 0.150, 0.205)))
        clay.add(self._ball((0.045, -0.030, -0.005), (0.195, 0.115, 0.070)), 0.05 * f)                    # the upper jaw
        clay.add(self._ball((0.060, 0.030, -0.120), (0.190, 0.130, 0.140)), 0.05 * f)
        clay.add(self._ball((0.085, -0.035, -0.240), (0.165, 0.105, 0.060)), 0.05 * f)                    # the lower one, hanging to the lee side
        clay.add(self._ball((-0.115, -0.030, -0.080), (0.080, 0.085, 0.110)), 0.05 * f)
        clay.add(self._ball((0.300, -0.010, -0.105), (0.155, 0.100, 0.160)), 0.045 * f)                   # the cheek is a sail
        place = {".R": (V((-0.130, -0.062, 0.088)), eyes[0]), ".L": (V((0.078, -0.100, 0.152)), eyes[1])}
        balls = {side: (F(*c), r * f) for side, (c, r) in place.items()}
        for side, (c, r) in place.items():
            clay.add(self._ball(c + V((0, 0.035, 0)), (r + 0.016,) * 3), 0.03 * f)
        c, r = place[".L"]
        arc = [(c.x + math.cos(a) * (r + 0.008), c.y - 0.022 + 0.030 * abs(math.cos(a)), c.z + math.sin(a) * (r + 0.012), 0.012)
               for a in np.linspace(math.pi + 0.3, math.tau - 0.3, 9)]
        clay.add(self._rope(arc, 3), 0.012 * f)
        bend = np.linspace(1.10, -1.30, 17)                                                                  # its hem flaps
        ribbon(clay, [(*F(0.300 + math.cos(a) * 0.168, 0.010 + 0.018 * math.sin(a * 7), -0.105 + math.sin(a) * 0.172), 0.032 * f) for a in bend],
               [self.face_tilt @ V((math.cos(a), 0.8 * math.sin(a * 7 + 0.8), math.sin(a))) for a in bend], 0.0085 * f, 0.010 * f)
        xs = np.linspace(-0.128, 0.282, 22)
        rims = {way: [(*self.face_back(self._front(clay, x, self.mouth(x)[0] + way * (self.mouth(x)[1] + 0.010))), 0.0125 + 0.0070 * smoothstep(-0.05, 0.2, x))
                      for x in xs] for way in (1, -1)}
        inside = clay.blank()
        for x in np.linspace(-0.122, 0.278, 46):
            z, h = self.mouth(x)
            inside.add(self._ball((x, -0.055, z), (0.013, 0.150, h)), 0.004 * f)
        for way, line in rims.items():                                                                       # lips, flapping at their end
            wavy = [(x, y - 0.006 - 0.055 * max(0, x) * math.sin(x * 48 + way), z + way * 0.010 * smoothstep(0.06, 0.25, x) * math.sin(x * 62 + way), r)
                    for x, y, z, r in line]
            clay.add(self._rope(wavy, 3), 0.010 * f)
        clay.without(inside, 0, 0.005 * f)
        for c, r in balls.values():
            clay.cut(ball(c, r * 1.025), 0.004 * f)
        x, y, z = clay.grid()                                                                                # rings run over the sail
        a, b = (x - self.HEAD.x) / f, (z - self.HEAD.z) / f
        lee = smoothstep(0.23, 0.36, a) * (1 - smoothstep(0.06, 0.14, b))
        clay.d = clay.d + np.sin(np.sqrt((a - 0.20) ** 2 + (b + 0.05) ** 2) * 92 + 1.6 * noise(x, y, z, 14 / f, 3)) * 0.0055 * f * lee
        clay.uneven(13 / f, 0.005 * f, self.seed + 7)
        c, r = place[".R"]                                                                                   # everything runs together where it is squeezed
        lines = [[(c.x + math.cos(a) * (r + 0.014), -0.1, c.z + math.sin(a) * (r + 0.014)),
                  (c.x + math.cos(a) * (r + 0.040), -0.1, c.z + math.sin(a) * (r + 0.036)),
                  (c.x + math.cos(a + 0.15) * (r + 0.068), -0.1, c.z + math.sin(a + 0.15) * (r + 0.055))] for a in (1.5, 2.1, 2.7, 3.3, 3.9)]
        lines += [[(-0.060, -0.15, 0.000), (-0.105, -0.13, -0.045), (-0.150, -0.10, -0.095), (-0.150, -0.08, -0.160)]]
        lines = [onto_near(clay, [F(*p) for p in line], middle, 0.5 * f) for line in lines]
        sail = F(0.290, 0.03, -0.105)
        lines += [onto_near(clay, [F(*p) for p in line], sail, 0.3 * f) for line in
                  ([(0.31, -0.2, -0.02), (0.36, -0.2, 0.01), (0.41, -0.15, 0.03)], [(0.32, -0.2, -0.14), (0.38, -0.2, -0.16), (0.43, -0.15, -0.19)])]
        if self.third:
            place["3"] = (V((-0.150, -0.005, 0.190)), self.third)
            balls["3"] = (F(*place["3"][0]), self.third * f)
            clay.add(self._ball(place["3"][0] + V((0, 0.012, 0)), (self.third + 0.013,) * 3), 0.022 * f)
            clay.cut(ball(balls["3"][0], balls["3"][1] * 1.025), 0.003 * f)
        q = lambda p, c: np.linalg.norm(p - np.array(c, "f4"), axis=1)
        open_ = lambda p: np.min([smoothstep(r * 1.25, r * 1.45, q(p, c)) for c, r in balls.values()], 0) * smoothstep(0.014 * f, 0.022 * f,
                                                                                                                       inside.distance(p))
        self.warts = scatter(clay, 26, self.seed + 21, lambda p: open_(p) * (p[:, 1] < F(0, 0.03, 0).y), 0.034 * f)
        clay.warts(self.warts, (0.0035 * f, 0.0110 * f), 4, 0.5)
        veins = [onto_near(clay, [F(*p) for p in line], sail, 0.3 * f) for line in
                 ([(0.300, -0.2, -0.050), (0.345, -0.2, -0.030), (0.375, -0.2, -0.060), (0.430, -0.1, -0.050)],
                  [(0.350, -0.2, -0.034), (0.385, -0.2, 0.000), (0.420, -0.1, 0.005)],
                  [(0.310, -0.2, -0.190), (0.345, -0.2, -0.175), (0.385, -0.2, -0.195), (0.415, -0.1, -0.170)], [(0.365, -0.2, -0.185), (0.380, -0.2, -0.225),
                                                                                                                 (0.410, -0.1, -0.240)],
                  [(0.375, -0.2, -0.060), (0.400, -0.2, -0.100), (0.440, -0.1, -0.110)])]
        veins += [onto_near(clay, [F(*p) for p in line], middle, 0.5 * f) for line in
                  ([(-0.02, -0.1, -0.245), (0.03, -0.1, -0.270), (0.09, -0.1, -0.262), (0.14, -0.1, -0.280)],
                   [(-0.185, -0.1, 0.02), (-0.175, -0.1, -0.03), (-0.185, -0.1, -0.08)])]
        for line in veins:
            clay.add(rope([(*p, 0.0045 * f) for p in line], 0, 1), 0.006 * f)
        clay.carve(lines, 0.0030 * f, 0.010 * f)
        fine = clay.copy().folds(70 / f, 0.0010 * f, 21, (1.5, 1, 0.7), 0.24)
        in_mouth = lambda p: 1 - smoothstep(0.0, 0.010 * f, inside.distance(p))
        deep = lambda p: in_mouth(p) * smoothstep(0.00 * f, 0.075 * f, (p - np.array(F(0, -0.10, 0)))[:, 1])
        rosy = near(*[(c, r * 1.4) for c, r in balls.values()], *[(p, 0.014 * f) for p in self.warts[::2]], (F(0.36, -0.08, -0.10), 0.13 * f),
                    (F(-0.15, -0.08, -0.06), 0.07 * f),
                    (F(0.08, -0.11, -0.28), 0.06 * f), *[(F(*p[:3]), 0.024 * f) for p in rims[1] + rims[-1]])
        self.clays["face"], self.inside, self.rims = clay, inside, rims
        self.add(Piece("Face", clay, self.furs["skin"], 3000, "Skin",
                       {"flush": lambda p: rosy(p) * 0.80 * (1 - in_mouth(p)), "belly": in_mouth, "deep": deep, "wet": in_mouth,
                        "line": lambda p: np.maximum(along(lines, 0.005 * f)(p) * 0.6, along(veins, 0.007 * f)(p) * 0.45),
                        "spots": lambda p: 0.75 * smoothstep(0.06, 0.20, np.abs(self.flat(p)[:, 0] - 0.06))}, fine=fine, weights=self._face_weights,
                        thin=True))
        self.eyes, self.open = balls, {}
        for side, (c, r) in balls.items():
            way = {".R": (0.10, -1, 0.02), ".L": (0.03, -1, -0.05), "3": (-0.35, -1, 0.10)}[side]
            size, hole = {".R": (self.pupils[0][0], self.pupils[1][0]), ".L": (self.pupils[0][1], self.pupils[1][1]), "3": (26, 12)}[side]
            ball_, bone = small_eye(side, c, r, grain=0.5 if side == ".L" else 1.0, white="#efe2ae", vein="#b3202c", iris="#8fb52e" if side == "3" else iris,
                                    look=way, iris_size=size, pupil_size=hole,
                              slit=2.6 if side == "3" else 1, faces={".R": 110, ".L": 420, "3": 80}[side])
            turned = np.degrees(np.arccos(np.clip((ball_[0]._points - np.array(c, "f4")) @ np.array(V(way).normalized(), "f4") / r, -1, 1)))
            ball_[0]._write("back", smoothstep(22, 72, turned))                                             # bloodshot nearly to the iris
            edge, low_edge = {".R": lids[0], ".L": lids[1], "3": (0.30, -0.50)}[side]
            self.add((ball_, bone), self._lid(side, c, r, edge, (-0.34 if side == ".L" else -0.16, -0.22), 0.16),
                     self._lid(side, c, r, low_edge, (0.30 if side == ".L" else 0.10, -0.10), 0.20 if side == ".L" else 0.16, True))
            self.open[side] = edge + 0.22 if edge > 0.28 else edge
        nose = self._block(self._corners((-0.10, -0.26, -0.04), (0.06, -0.06, 0.12)), 0.01, 0.0024 * f)        # a small one, between the eyes
        nose.add(self._rope([(-0.050, -0.100, 0.085, 0.017), (-0.060, -0.160, 0.068, 0.019), (-0.046, -0.196, 0.040, 0.024), (-0.016, -0.206, 0.022, 0.028)]))
        nose.add(self._ball((-0.006, -0.206, 0.020), (0.032, 0.029, 0.029)), 0.012 * f)
        for z in (-0.009, 0.011):
            nose.cut(self._ball((0.022, -0.212, 0.016 + z), (0.010, 0.008, 0.005), (0, -20, 0)), 0.005 * f)
        nose.uneven(20 / f, 0.005 * f, 3).folds(45 / f, 0.0014 * f, 4, (1.4, 1, 1), 0.3)
        self.add(Piece("Nose", nose, self.furs["teal"], 200, "Skin", {"flush": near((F(0.012, -0.22, 0.02), 0.035 * f))}, bone="head"))
        rng = np.random.default_rng(self.seed + 15)
        for name, way, xs_, bone in (("TeethUp", 1, (-0.094, -0.064, -0.030, 0.006, 0.040, 0.080, 0.116, 0.150, 0.192, 0.228), "head"),
                                     ("TeethLow", -1, (-0.072, -0.036, 0.004, 0.046, 0.082, 0.124, 0.160, 0.204, 0.238), "jaw")):
            skin_at = {x: self.face_back(ahead_in(self, clay, x, way)) for x in xs_}
            row = [F(*(skin_at[x] + V((0, 0.016, -0.030 * way)))) for x in xs_]
            teeth = self._block(row, 0.11 * f, 0.0020 * f)
            for k, (x, p) in enumerate(zip(xs_, row)):                                                       # long, and each goes its own way
                long = min(0.074 if way > 0 else 0.060, 0.024 + self.mouth(x)[1] * 0.80) * rng.uniform(0.70, 1.20) * f
                wide, lean = rng.uniform(0.0105, 0.0150) * f, V((rng.uniform(-0.30, 0.45), rng.uniform(-0.45, 0.0), 0)) * long
                down = V((0, 0, -way * long))
                teeth.add(rope([(*(p - down * 0.18), wide * 0.8), (*(p + lean * 0.3 + down * 0.5), wide),
                                (*(p + lean + down), wide * rng.uniform(0.30, 0.70))], 0, 3), 0.001)
            self.add(Piece(name, teeth, self.furs["teeth"], 360, "Skin", {"flush": near(*[(p, 0.022 * f) for p in row])}, bone=bone, thin=True))
            ends = [self.face_back(ahead_in(self, clay, x, way)) + V((0, 0.020, -0.020 * way)) for x in np.linspace(-0.105, 0.252, 12)]
            gum = self._block([F(*p) for p in ends], 0.05 * f, 0.0024 * f)
            gum.add(rope([(*F(*p), (0.0165 + 0.004 * (k % 2)) * f) for k, p in enumerate(ends)], 0, 4))
            for p in row:
                gum.add(ball(p + V((0, 0.004, 0.002 * way)) * f, 0.0175 * f), 0.006 * f)
            gum.uneven(40 / f, 0.004 * f, 3)
            self.add(Piece(name + "Gum", gum, self.furs["raw"], 300, "Skin", {"wet": lambda p: np.ones(len(p))}, bone=bone))
        lip = F(*(self.face_back(ahead_in(self, clay, 0.215, -1)) + V((0, -0.008, 0.008))))
        saliva = flesh("Drool", "#dfe6b4", light="#fbfde6", dark="#a9b56c", flush="#dfe6b4", rough=0.06, dab=20, contrast=0.6, pores=0.0001)
        spit = self._block([lip + V((-0.08, 0, 0)) * f, lip + V((0.34, 0, -0.16)) * f, lip + V((0, 0, 0.06)) * f], 0.05 * f, 0.0024 * f)
        for k, (far, droop) in enumerate(((0.28, 0.70), (0.16, 1.05))):
            line = streamer(lip + V((-0.05 * k, 0, -0.004)) * f, far * f, 0.0085 * f, droop, 0.014 * f, 11 + k, 10, 0.25)
            spit.add(rope(line, 0, 3), 0.004 * f).add(ball(line[-1][:3], (0.0150 * f, 0.0110 * f, 0.0115 * f)), 0.008 * f)
        self.loose["drool"] = [lip, lip + V((0.12, 0, -0.03)) * f, lip + V((0.28, 0, -0.15)) * f]
        self.add(Piece("Drool", spit, saliva, 180, "Skin", only=["jaw", "drool1", "drool2"], thin=True))
        ends = [[self.face_back(ahead_in(self, clay, x + 0.010 * way, way)) + V((0, 0.006, -0.020 * way)) for way in (1, -1)] for x in (0.022, 0.100, 0.178)]
        slime = self._block([F(*q) for pair in ends for q in pair], 0.04 * f, 0.0022 * f)
        for (a, b), wide in zip(ends, (0.0052, 0.0070, 0.0062)):                                             # slime between the jaws, sagging to the lee side
            mid = a.lerp(b, 0.55) + V((0.022, -0.004, 0))
            slime.add(rope([(*F(*q), w * f) for q, w in ((a, wide * 1.6), (a.lerp(mid, 0.5) + V((0.005, 0, 0)), wide * 0.55), (mid, wide * 0.5),
                                                         (b.lerp(mid, 0.5) + V((0.005, 0, 0)), wide * 0.6), (b, wide * 1.6))], 0, 4), 0.004 * f)
        self.add(Piece("Strings", loose(slime), saliva, 130, "Skin", weights=self._string_weights, thin=True))
        c, r = place[".L"]                                                                                   # make-up that leaves her, sideways
        black = self._block([F(c.x, c.y - 0.08, c.z - r), F(c.x + 0.42, c.y + 0.03, c.z + 0.12)], 0.05 * f, 0.0024 * f)
        for k, (a, far) in enumerate(((0.55, 0.25), (1.00, 0.31), (1.40, 0.22))):
            start = F(c.x + math.sin(a) * (r + 0.004), c.y - 0.045 + 0.012 * k, c.z - math.cos(a) * (r + 0.006))
            line = streamer(start, far * f, 0.0085 * f, 0.42 - 0.10 * k, 0.012 * f, 21 + k, 10, 0.30)
            black.add(rope(line, 0, 3), 0.004 * f).add(ball(line[-1][:3], (0.0150 * f, 0.0105 * f, 0.0110 * f)), 0.008 * f).add(ball(start, 0.0120 * f),
                                                                                                                                0.008 * f)
        self.loose["mascara"] = [F(c.x + r - 0.01 + far, c.y - 0.035, c.z - 0.055) for far in (0, 0.13, 0.27)]
        self.add(Piece("Mascara", loose(black), runny, 200, "Skin", only=["head", "mascara1", "mascara2"], thin=True))
        line = [(0.030, -0.030, -0.150, 0.034), (0.110, -0.085, -0.150, 0.042), (0.190, -0.145, -0.140, 0.044), (0.270, -0.190, -0.135, 0.042),
                (0.345, -0.205, -0.165, 0.044),
                (0.425, -0.195, -0.150, 0.040), (0.505, -0.185, -0.090, 0.018)]
        turns = [(0, -1, 0.15), (0, -1, 0.3), (0, -0.8, 0.6), (0, -0.55, 0.85), (0.1, -0.3, 1), (0, -0.6, 0.8), (0, -0.8, 0.5)]
        tongue = self._block([F(*p[:3]) for p in line], 0.06 * f, 0.0026 * f)
        ribbon(tongue, [(*F(*p[:3]), p[3] * f) for p in line], turns, 0.0115 * f, 0.004 * f)
        tongue.cut(rope([(*(F(*p[:3]) + V(t).normalized() * 0.2 * p[3] * f + V((0, -0.012, 0.004)) * f), 0.002 * f) for p, t in zip(line[1:-1], turns[1:-1])],
                        0, 4), 0.006 * f)
        tongue.warts(scatter(tongue, 40, 5, None, 0.014 * f), (0.0018 * f, 0.0042 * f), 6, 0.5)
        self.add(Piece("Tongue", tongue, self.furs["teal"], 420, "Skin", {"wet": lambda p: np.ones(len(p)) * 0.6, "flush": near((F(*line[-1][:3]), 0.07 * f))},
                       only=["tongue1", "tongue2", "tongue3"], thin=True))
        self.tongue = [F(*p[:3]) for p in line]
        c, r = place[".R"]
        top = [c + V((math.cos(a) * (r + 0.020), -0.014, math.sin(a) * (r + 0.020))) for a in np.linspace(2.5, 0.7, 7)]
        brow = self._block([F(*p) for p in top] + [F(top[-1].x + 0.14, -0.08, top[-1].z + 0.10)], 0.05 * f, 0.0030 * f)
        tone = kin._tone(brow)
        for i, p in enumerate(top):                                                                          # only over the small one, and it presses it shut
            hair = [(*q[:3], 0.0120 * f * float(kin._profile(t))) for t,
                    q in zip(np.linspace(0, 1, 7), streamer(F(*p), rng.uniform(0.07, 0.11) * f, 0.01, -0.25, 0.010 * f, i, 7))]
            kin._lock(brow, tone, hair, 0.0030 * f)
        self.add(Piece("Brow.R", brow, self.furs["brow"], 220, "Skin", {"tips": tip_mask(tone)}, bone="brow.R", thin=True))
        self.at.update({"brow.R": F(*top[3]), "brow.L": F(0.078, -0.120, 0.290), "eye.R": balls[".R"][0], "eye.L": balls[".L"][0],
                        "nose": F(-0.01, -0.21, 0.02),
                        "mouth": F(0.12, -0.14, -0.12), "chin": F(0.085, -0.10, -0.29), "corner": F(0.29, -0.10, -0.08),
                        "jaw.R": F(-0.10, -0.06, -0.20), "jaw.L": F(0.24, -0.05, -0.20)})

    def _fur(self, tufts, tuft, legs, flags):
        """Fur on the head and on the back of the little bag. From the hips down there is not a hair left."""
        s, f, F = self.s, self.f, self.on_face
        self.feet = {".R": V((-0.185, -0.020, 0)), ".L": V((0.205, 0.030, 0))}
        self.hip = {".R": V((-0.205, 0.035, 0.745)), ".L": V((-0.105, 0.035, 0.745))}
        self.knees = {}
        self.middle = F(0.0, 0.10, 0.04)
        bare = Clay((-0.33, -0.20, 0.05), (0.66, 0.34, 1.68), 0.0042)
        bare.add(ball(F(0.0, 0.105, 0.055), (0.222 * f, 0.150 * f, 0.212 * f), (0, -8, 0)))
        bare.add(rope([(-0.120, 0.050, 0.930, 0.062), (-0.104, 0.064, 1.010, 0.046), (-0.064, 0.062, 1.095, 0.044), (-0.010, 0.042, 1.180, 0.062)], 0, 5),
                 0.030)
        bag = (-0.140, 0.040, 0.855)
        bare.add(ball(bag, (0.106, 0.096, 0.112), (0, -12, 0)), 0.045)
        bare.add(ball((-0.122, -0.012, 0.785), (0.122, 0.110, 0.088), (0, -12, 0)), 0.045)                 # a belly that hangs
        bare.add(ball((-0.155, 0.038, 0.738), (0.080, 0.068, 0.046)), 0.04).add(ball((-0.070, 0.115, 0.925), (0.072, 0.066, 0.072)), 0.05)
        for k in range(4):
            for side in (-1, 1):
                rib = onto_near(bare, [V(bag) + V((math.sin(a) * 0.3 * side, -math.cos(a) * 0.3,
                                                   -0.060 + 0.080 * k - 0.10 * (1 - math.sin(a)))) for a in np.linspace(0.35, 2.3, 7)], bag, 0.4)
                bare.add(rope([(*p, 0.0085) for p in rib], 0, 1), 0.010)
        body, shanks = bare.copy(), bare.blank()
        for side, out in ((".R", -1), (".L", 1)):                                    # sticks with a knob in the middle, bent to the wrong side
            hip, ankle = self.hip[side], self.feet[side] + V((0, 0.015, 0.11)) * s
            half = (ankle - hip).length / 2 * 1.075
            joint = self.knees[side] = knee(hip, ankle, half, half, (-0.45 if out < 0 else 0.55, 1, 0))[0]
            leg = shanks.blank()
            leg.add(limb(hip, 0.040, hip.lerp(joint, 0.40), 0.0215)).add(limb(hip.lerp(joint, 0.40), 0.0215, joint, 0.0180), 0.01)
            leg.add(limb(joint, 0.0180, ankle + V((0, 0, -0.03)), 0.0155), 0.006).add(ball(joint, (0.0345, 0.0345, 0.0310)), 0.010)
            leg.add(ball(joint + V((0.016, -0.018, -0.014)), 0.020), 0.006).add(ball(joint + V((-0.018, -0.012, 0.016)), 0.018), 0.006)
            leg.add(ball(joint.lerp(ankle, 0.28) + V((0, 0.010, 0)), (0.0235, 0.0250, 0.050)), 0.02)
            shanks.merge(leg, 0.0)
        shanks.uneven(30, 0.004, 9).warts(scatter(shanks, 34, 4, lambda p: p[:, 2] > 0.20, 0.022), (0.003, 0.0085), 5, 0.5)
        bare.merge(shanks, 0.0)
        tone = kin._tone(bare)
        face, rng = self.clays["face"], np.random.default_rng(self.seed)
        mangy = lambda p: smoothstep(0.02, 0.16, fbm(*p.T, 4.2, 2, self.seed + 40) + 0.55 * (self.mange - 0.45))

        def where(p):
            free = smoothstep(0.0, 0.016, face.distance(p)) * (1 - mangy(p)) * smoothstep(0.80, 0.86, p[:, 2])
            bald = near((F(-0.16, 0.06, 0.20), 0.15), (F(0.0, 0.06, 0.27), 0.15))(p)
            return free * (bald < 0.3) * ((p[:, 1] > -0.02) | (p[:, 2] > 1.0))
        air = kin.join(bare.copy(), face)                                                                    # the wind also goes round the face
        for p in scatter(bare, 12, self.seed + 9, lambda p: where(p) * (p[:, 2] > 1.2) * np.exp(-((face.distance(p) - 0.012) / 0.012) ** 2), 0.055):
            clump(body, tone, air, p, rng.uniform(0.09, 0.15), 0.017, rng, 0.010, 3, lift=0.22, steps=6)
        for p in scatter(bare, 10, self.seed + 5, lambda p: where(p) * (p[:, 0] > 0.10) * (p[:, 2] > 1.20), 0.085):
            clump(body, tone, air, p, rng.uniform(0.22, 0.34), 0.030 * rng.uniform(0.75, 1.15), rng, 0.014, 5, lift=0.12, droop=0.10, steps=8)
        for p in scatter(bare, 42, self.seed, where, 0.050):
            lee = float(smoothstep(-0.25, 0.75, float(np.array(outward(bare, p)) @ np.array(WIND.normalized(), "f4"))))
            clump(body, tone, air, p, (0.07 + 0.11 * lee) * rng.uniform(0.8, 1.25), (0.013 + 0.010 * lee) * rng.uniform(0.75, 1.25), rng, 0.009, 4, lift=0.28,
                  droop=0.1)
        kin.comb(body, self.middle, 0.0042, 66, 5)
        close = lambda p: 1 - smoothstep(0.003, 0.010, bare.distance(p))
        raw = lambda p: close(p) * np.maximum(mangy(p), 1 - smoothstep(0.82, 0.90, p[:, 2]))
        sores = scatter(bare, 40, self.seed + 31, lambda p: np.maximum(mangy(p), p[:, 2] < 0.9) * (p[:, 2] > 0.74), 0.026)
        body.warts(sores, (0.0035, 0.0110), 6, 0.5)
        front = scatter(bare, 15, 77, lambda p: (p[:, 1] < -0.02) * (p[:, 2] > 0.75) * (p[:, 2] < 0.90), 0.034)
        body.warts(front, (0.0060, 0.0130), 8, 0.45)
        blue = [onto_near(bare, line, bag, 0.3) for line in
                ([(-0.23, -0.2, 0.90), (-0.19, -0.2, 0.855), (-0.205, -0.2, 0.81), (-0.16, -0.2, 0.765), (-0.17, -0.2, 0.735)],
                 [(-0.19, -0.2, 0.855), (-0.145, -0.2, 0.835), (-0.125, -0.2, 0.80)],
                 [(-0.03, -0.2, 0.90), (-0.075, -0.2, 0.865), (-0.06, -0.2, 0.825), (-0.095, -0.2, 0.785), (-0.08, -0.2, 0.745)],
                 [(-0.075, -0.2, 0.865), (-0.11, -0.2, 0.875), (-0.13, -0.2, 0.855)])]
        for line in blue:
            body.add(rope([(*p, 0.0042) for p in line], 0, 1), 0.006)
        kin.apart(body, self.inside, 0.010, 0.004)
        kin.apart(body, face, -0.008, 0.004)
        fine = kin.comb(body.copy(), self.middle, 0.0022, 160, 6)
        self.clays.update(bare=bare, body=body, legs=shanks)
        self.tone, self.mangy, self.raw = tone, mangy, raw
        streak = lambda p: smoothstep(0.05, 0.6, kin._strands(*p.T, self.middle, 66, 5) * -1)
        vein = lambda p: kin._veins(p, (0, 0, 1), 26, self.seed + 33) * raw(p)
        self.add(Piece("Body", body, self.furs["fur"], 3900, "Skin",
                       {"tips": lambda p: tip_mask(tone, 0.45, 1.0)(p) * (0.20 + 0.80 * smoothstep(-0.10, 0.18, p[:, 0])), "stripes": streak, "belly": raw,
                        "spots": lambda p: raw(p) * 0.5,
                        "line": lambda p: np.where(raw(p) > 0.5, np.maximum(vein(p) * 0.45, np.maximum(along(blue, 0.0062)(p) * 0.75,
                                                                                                       0.85 * (1 - smoothstep(0.715, 0.775, p[:, 2])))),
                                                   kin.valleys(self.middle, 66, 5)(p) * 0.55),
                        "flush": lambda p: near(*[(q, 0.022) for q in [*sores, *front]])(p) * raw(p), "wet": lambda p: raw(p) * 0.8}, fine=fine, thin=True,
                       only=["hips", "spine", "chest", "neck", "head", "fur1", "fur2", "fur3", "fur4"]))
        pink = hide("LegSkin", RAW, light="#f4b9ac", dark=BRUISE, flush="#b02c4c", spots="#8a4a86", spot_size=0.016, rough=0.20, dab=40, contrast=1.4,
                    pores=0.0004)
        self.add(Piece("Legs", shanks, pink, 760, "Skin", {"flush": near(*[(j, 0.055) for j in self.knees.values()]), "spots": lambda p: np.full(len(p), 0.7),
                                                           "line": lambda p: kin._veins(p, (0, 0, 1), 30, 7) * 0.45, "wet": lambda p: np.full(len(p), 0.5)},
                       only=["hips", "thigh.R", "thigh.L", "shin.R", "shin.L"], under=[(body, 0.010)], thin=True))
        self.at.update({"crown": self.up(0, 0, 0.845), "neck": self.up(0, 0, 0.50), **{"foot" + side: foot for side, foot in self.feet.items()}})

    def _bones(self, legs, arms):
        super()._bones(legs, arms)
        F, up, ahead = self.on_face, self.up, (0, -1, 0)
        self.bones.update({"chest": Bone(up(0, 0, 0.38), up(0, 0, 0.47), "spine", 0.13, ahead, soft=0.05),
                           "neck": Bone(up(0, 0, 0.47), up(0, 0, 0.54), "chest", 0.07, ahead, soft=0.05),
                           "head": Bone(up(0, 0, 0.54), up(0, 0, 0.84), "neck", 0.26, ahead, soft=0.05), "jaw": Bone(F(-0.08, 0.03, -0.11),
                                                                                                                     F(0.09, -0.13, -0.24), "head", 0.09),
                           "cheek": Bone(F(0.23, 0.0, -0.10), F(0.46, 0.0, -0.10), "head", 0.12, ahead)})


LIDS = {"R": (-0.10, -0.30), "L": (0.68, -0.78)}                                # edges of the upper and the lower lids, in radii
who = Lady(height=1.105, girth=0.5, seed=12, eyes=(0.047, 0.118), lids=(LIDS["R"], LIDS["L"]), boots=False, ears=".L",
           hands=((-0.40, -0.27, 1.12), (0.21, -0.27, 0.77)),
           grip=(0.92, 0.45), palms=((0.2, -1, 0.1), (0, -0.2, -1)), iris_size=(24, 14), pupil_size=(12, 5.0), third=0.030, mange=0.50)
at, bare = who.at, who.clays["bare"]
who.face = (who.on_face(0.10, 0, -0.02), 1.02)
who.radii = {side: who.eyes[side][1] for side in (".R", ".L")}
painted(who)
who.add(lashes(who, ".L", LIDS["L"][0], (-0.34, -0.22), 0.16, 6, 0.085), lashes(who, ".R", LIDS["R"][0], (-0.16, -0.22), 0.16, 3, 0.045, (-0.8, 0.9), 2),
        nails(who, ".R"), nails(who, ".L", 0.062, 9, 1))

neck = V((-0.104, 0.060, 0.985))
wrap, masks = scarf_wrap([bare], neck, 0.12, 0.050)
who.add(Piece("Wrap", wrap, wool, 480, masks=masks, only=["chest", "neck"], under=[(bare, 0.010)]))
loop = V(skin_point([wrap], neck, neck + V((0.16, -0.14, 0.0)), 0.006))
who.add(knot(loop, 0.8), *brooch(loop + V((-0.060, -0.050, 0.0)), (-0.25, -1, 0.15), 0.85),
        scarf_end(loop + V((0.01, 0.02, 0.0)), 1.02, count=5, rise=0.10, high=0.085, half=0.066),
        hairdo(at["crown"] + V((0.045, 0.045, -0.010)), 0.92), umbrella(at["hand.R"], (-0.10, -0.08, 1), 0.74))
elbow, wrist = who.arm[".L"][1], who.arm[".L"][2]
who.add(handbag(elbow.lerp(wrist, 0.72), size=1.15, far=0.22, tilt=(12, -58, 6)), earring(who.ears[".L"][2] + V((0, -0.02, -0.05)), 0.050))
for side, out in ((".R", -1), (".L", 1)):
    who.add(*ankle_boot(side, at["foot" + side], (out * 0.35, -1), out, 2 + out, 0.74))
who.add(*stockings(who))
views = {"body": ((0.3, -1, 0.06), (-0.05, 0, 0.75), 1.3), "brolly": ((0.4, -1, 0.2), (-0.45, -0.3, 1.55), 0.8),
         "purse": ((0.2, -1, 0.1), (0.35, -0.25, 0.72), 0.75),
         "feet": ((0.6, -1, 0.25), (0, 0, 0.3), 0.8), "hair": ((-0.3, -1, 0.1), (0.1, 0, 1.85), 0.9)}
who.finish("gustling_gale", widest=48, more_views=views, card_from=(0.35, -1, 0.05))
