"""Big Mo and his lodger Lionel: a collapsed sack of a toad who has given up, and the seedy tenant who lives in his mouth.
Lionel has a rotten armchair in there, a soggy rug, a torn lamp, something alive in his tea and the evening paper.
Mo has the house number on his lip and a rusty aerial on his head. Nobody has cleaned here for years, and things grow."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
import layout  # noqa: F401, lays the textures out in fewer, larger pieces
import rescue
from gobs import *

kit.reset()
EVEN = Piece


class Piece(EVEN):
    """Thinned out instead of laid out in even faces: those lost the feet of the table, the rods of the aerial and a piece of the newspaper."""

    def __init__(self, *args, **more):
        super().__init__(*args, **{"thin": True, **more})
        slim(self.clay)


def slim(clay):
    """Finished clay is only looked at, so half the digits will do, and it takes half the memory. All of it together are gigabytes."""
    clay.d = clay.d.astype("f2")



# ------------------------------------------------------------------- colours

velvet = hide("Velvet", "#98301f", light="#d0693c", dark="#2c0a10", flush="#3d2a14", belly="#a98352", stripes="#7f9157", rough=0.62, dab=24, contrast=1.7,
              pores=0.0012)
crochet = hide("Crochet", "#b5a272", light="#ded0a0", dark="#4a3b22", flush="#54401e", belly="#3d6f5c", stripes="#b07a1c", tips="#6a3357", rough=0.80, dab=60,
               contrast=1.5, pores=0.0016)
braids = hide("Rug", "#9f8c5c", light="#cdbb86", dark="#3c2f1c", flush="#34361a", belly="#2e5f5a", stripes="#96641f", tips="#5c1f2e", rough=0.60, dab=44,
              contrast=1.7, pores=0.0016)
wood = fabric("Wood", "#5f4026", light="#a5784a", dark="#1f130a", accent="#74823c", rough=0.42, dab=30, weave=0, wear=0.8, amount=0.42, contrast=1.9,
              relief=0.0009)
brass = fabric("Brass", "#b0852c", light="#f2d488", dark="#3a2a0e", accent="#4f977c", rough=0.32, dab=40, weave=0, wear=1.0, amount=0.40, metal=0.6,
               relief=0.0006, contrast=1.6)
iron = fabric("Iron", "#5f3a26", light="#b0713e", dark="#1e100d", accent="#934a1c", rough=0.60, dab=40, weave=0, wear=0.8, amount=0.5, metal=0.35,
              relief=0.0009, contrast=1.7)
china = hide("China", "#cbc09a", light="#efe8cc", dark="#6f6440", flush="#4e3d1c", belly="#7c9440", rough=0.20, dab=30, contrast=1.3, pores=0.0002)
painting = hide("Painting", "#5f5030", light="#8f7a48", dark="#2a2114", flush="#3a2f1a", belly="#86a9b4", stripes="#a49f8c", rough=0.4, dab=40, contrast=1.5)
newsprint = hide("Paper", "#d6c893", light="#eee3bd", dark="#84703c", flush="#8a6424", belly="#1f1a17", stripes="#7d7150", rough=0.75, dab=14, contrast=1.1,
                 pores=0.0005)
robe = hide("Robe", "#2f6462", light="#6f9f8e", dark="#0f2427", flush="#3b2c14", belly="#b7a678", stripes="#a07a2a", rough=0.80, dab=34, contrast=1.7,
            pores=0.0014)
hair = flesh("Hair", "#c8c2ac", light="#f0ecdc", dark="#57503f", flush="#57503f", rough=0.45, dab=70, contrast=1.5)
felt = hide("Slippers", "#84502a", light="#bd8448", dark="#2a170c", flush="#3a2410", belly="#b3a578", rough=0.80, dab=50, contrast=1.6, pores=0.0014)
slime = flesh("Ooze", "#a3ab3e", light="#e9eda2", dark="#4c5a1a", flush="#6f7a20", rough=0.07, dab=24, contrast=1.0, pores=0.0001)
fungus = hide("Fungus", "#cdb98c", light="#efe3bd", dark="#5d4a30", flush="#6a3b4f", belly="#8b3f63", tips="#e9d9a0", rough=0.24, dab=60, contrast=1.3,
              pores=0.0003)
critter = hide("Critter", "#7d3f78", light="#c98ab0", dark="#2f1238", flush="#c04a6a", belly="#d9b0a0", rough=0.14, dab=60, contrast=1.3, pores=0.0002)


def lit(name, color, dark, strength):
    """Cloth with a light behind it. All lights of a model share the strength 1, so a weaker one gets a darker colour."""
    s = Shader(name)
    c = s.mix(rgb(shift(color, -0.3)), rgb(shift(color, 0.35)), s.dabs(30, (0.45, 1, 1), 0.3) * 0.5 + s.noise(16, 3) * 0.5)
    c = s.mix(c, rgb(dark), s.mask("line") * 0.9)
    return s.done(c, rough=0.85, emit=s.tint(c, strength), strength=1.0)


shade_cloth = lit("Shade", "#c98330", "#3d1c12", 0.75)
tassels = lit("Fringe", "#a88246", "#3d1c12", 0.25)
stink = lit("Stink", "#b4bd6a", "#6f7a30", 0.28)

# ------------------------------------------------------------------- helpers


class Spot:
    """The own axes of a thing that stands somewhere: x to its left, -y ahead, z up. turn: degrees round Z, lean: degrees round X and Y.
    size: everything given in these axes is so much larger, thickness too."""

    def __init__(self, at, turn=0, lean=(0, 0), size=1.0):
        self.at, self.turn, self.size = V(at), turn, size
        self.m = Matrix.Rotation(math.radians(turn), 3, "Z") @ Matrix.Rotation(math.radians(lean[1]), 3, "Y") @ Matrix.Rotation(math.radians(lean[0]), 3, "X")

    def __call__(self, x, y, z=0.0, *more):
        return (*(self.at + self.m @ V((x, y, z)) * self.size), *(r * self.size for r in more))

    def way(self, x, y, z):
        return self.m @ V((x, y, z))

    def rot(self, x=0, y=0, z=0):
        own = Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(x), 3, "X")
        return tuple(math.degrees(a) for a in (self.m @ own).to_euler("XYZ"))

    def own(self, x, y, z):
        """Places in the world as places on these axes."""
        x, y, z = (x - self.at.x) / self.size, (y - self.at.y) / self.size, (z - self.at.z) / self.size
        return tuple(self.m[0][i] * x + self.m[1][i] * y + self.m[2][i] * z for i in range(3))

    def clay(self, low, high, voxel):
        """A block of clay that holds the box from low to high."""
        corners = np.array([self(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])])
        return Clay(corners.min(0), corners.max(0), voxel)


def rim(a, b, r):
    """Where two distances meet, rounded over by r."""
    a, b = a + r, b + r
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r


def turned(spot, wall, thick, wave_=None):
    """A wall from the lathe: points (radius, height) round the upright axis of a spot. wave_: makes the radius uneven, by angle and height."""
    pts = np.array(wall, "f4")
    r, lo, hi = pts[:, 0].max() * 1.2 + thick, pts[:, 1].min() - thick, pts[:, 1].max() + thick
    corners = np.array([spot(x, y, z) for x in (-r, r) for y in (-r, r) for z in (lo, hi)], "f4")

    def distance(x, y, z):
        x, y, z = spot.own(x, y, z)
        out = np.sqrt(x * x + y * y)
        if wave_:
            out = out / wave_(np.arctan2(x, -y), z)
        best = None
        for (ra, za), (rb, zb) in zip(pts, pts[1:]):
            er, ez = rb - ra, zb - za
            t = np.clip(((out - ra) * er + (z - za) * ez) / max(float(er * er + ez * ez), 1e-12), 0, 1)
            d = (out - ra - er * t) ** 2 + (z - za - ez * t) ** 2
            best = d if best is None else np.minimum(best, d)
        return np.sqrt(best) - thick / 2
    return corners.min(0), corners.max(0), distance


def top_of(clay, low, high, step=0.012):
    """The height of a clay seen from above, as a function of x and y."""
    xs, ys, zs = (np.linspace(a, b, max(3, int((b - a) / s) + 1)) for a, b, s in zip(low, high, (step, step, 0.002)))
    d = clay.distance(np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), -1).reshape(-1, 3)).reshape(len(xs), len(ys), len(zs))
    h = zs[len(zs) - 1 - np.argmax(d[:, :, ::-1] < 0, axis=2)].astype("f4")
    for axis in (0, 1, 0, 1):
        h = (np.roll(h, 1, axis) + h * 2 + np.roll(h, -1, axis)) / 4

    def height(x, y):
        fx = np.clip((x - xs[0]) / (xs[1] - xs[0]), 1, len(xs) - 2.01)
        fy = np.clip((y - ys[0]) / (ys[1] - ys[0]), 1, len(ys) - 2.01)
        i, j = np.floor(fx).astype(int), np.floor(fy).astype(int)
        fx, fy = fx - i, fy - j
        return h[i, j] * (1 - fx) * (1 - fy) + h[i + 1, j] * fx * (1 - fy) + h[i, j + 1] * (1 - fx) * fy + h[i + 1, j + 1] * fx * fy
    return height


def strokes(lines, width):
    """Mask for flat drawings: lines of two points (x, z) each. Takes x and z."""
    def fn(x, z):
        best = np.full(len(x), 1e9, "f4")
        for (ax, az), (bx, bz) in lines:
            ex, ez = bx - ax, bz - az
            t = np.clip(((x - ax) * ex + (z - az) * ez) / max(ex * ex + ez * ez, 1e-12), 0, 1)
            best = np.minimum(best, np.hypot(x - ax - ex * t, z - az - ez * t))
        return 1 - smoothstep(width * 0.40, width * 0.60, best)
    return fn


def blots(scale, seed, low=0.0, high=0.35, much=1.0):
    """Mask for stains and mould: patches with ragged edges, about 1/scale metres wide."""
    return lambda p: smoothstep(low, high, fbm(p[:, 0], p[:, 1], p[:, 2], scale, 3, seed)) * much


def ooze(name, line, seed, long_=(0.02, 0.07), every=0.024, thick=0.0062, bone="chair"):
    """Slime that has crept along an edge and hangs down from it."""
    rng, pts = np.random.default_rng(seed), curve([tuple(q) for q in line], 6)
    c = Clay(pts.min(0) - (0.03, 0.03, long_[1] * 1.3 + 0.03), pts.max(0) + 0.03, 0.0021)
    c.add(rope([(*q, thick * rng.uniform(0.6, 1.5)) for q in pts], 0, 1))
    way, goal = 0.0, every * 0.5
    for a, b in zip(pts, pts[1:]):
        way += float(np.linalg.norm(b - a))
        if way > goal:
            way, goal, deep = 0.0, every * rng.uniform(0.5, 1.6), rng.uniform(*long_)
            hang = lambda t, r: (a[0], a[1] - 0.002, a[2] - deep * t, thick * r)
            c.add(rope([hang(0, 1.5), hang(0.3, 0.75), hang(0.75, 0.5), hang(1.0, 1.05)], 0, 4), thick * 0.9)
    who.add(Piece(name, c, slime, 160, "Skin", {"flush": blots(30, seed, 0.0, 0.4, 0.6), "wet": lambda p: np.ones(len(p))}, bone=bone, thin=True))


def mushrooms(name, root, way, count, size, seed, bone):
    """A clump of something that likes it damp."""
    rng, root, way = np.random.default_rng(seed), V(root), V(way).normalized()
    c = Clay(root - V((0.085,) * 3) * size, root + V((0.085,) * 3) * size, 0.0021 * max(size, 0.8))
    heads = []
    for _ in range(count):
        side = V(rng.normal(0, 1, 3).tolist())
        side = (side - way * side.dot(way)).normalized() * rng.uniform(0.25, 0.95)
        long_, r = rng.uniform(0.026, 0.058) * size, rng.uniform(0.010, 0.021) * size
        tip = root + (way + side).normalized() * long_ + V((0, 0, long_ * 0.35))
        c.add(ball(tip, (r, r, r * 0.66), (rng.uniform(-24, 24), rng.uniform(-24, 24), 0)))
        c.cut(ball(tip - V((0, 0, r * 0.62)), (r * 0.86, r * 0.86, r * 0.5)), 0.002)
        heads.append((root + side * 0.008 * size, root.lerp(tip, 0.5) + side * 0.006 * size, tip, r))
    for foot, mid, tip, r in heads:
        c.add(rope([(*foot, r * 0.50), (*mid, r * 0.34), (*tip, r * 0.36)], 0, 4), 0.003)
    c.add(ball(root, 0.017 * size), 0.012 * size).uneven(50, 0.0020, seed)
    caps = lambda p: np.max([(np.linalg.norm(p - np.array(t, "f4"), axis=1) < r * 1.12) * (p[:, 2] > t.z - r * 0.16) for _, _, t, r in heads], axis=0) * 1.0
    who.add(Piece(name, c, fungus, 28 * count, "Skin", {"belly": caps, "tips": lambda p: caps(p) * (noise(*p.T, 210 / size, seed) > 0.45),
                                                        "flush": lambda p: 1 - smoothstep(0.0, 0.03 * size, np.linalg.norm(p - np.array(root, "f4"), axis=1)),
                                                      "wet": lambda p: np.full(len(p), 0.6, "f4")}, bone=bone, thin=True))


# ----------------------------------------------------------------------- Mo

who = Gob(width=1.62, height=1.22, gape=0.60, eyes=(0.085, 0.150), lids=(-0.15, 0.15), look=(0.0, -0.22), sag=1.0, warts=64, seed=1, tone="#777a2c",
          gaps=(6, 7), clear=(0.05, 0.36), drool=0.8, feelers=5, firm=True)
BARE = len(who.pieces)
for clay in {id(c): c for c in [*(piece.clay for piece in who.pieces), *who.clays.values()]}.values():
    slim(clay)
for piece in who.pieces:                                                                     # the hips reach far, and held on to the tips of the outer toes
    if piece.name.startswith("Backleg") and "hips" in piece.only:
        piece.only.remove("hips")
TONGUE, BODY = who.clays["tongue"], who.clays["body"]

# ---------------------------------------------------------------- the room


def rug(middle, size, turn, rings=8, thick=0.013):
    """A braided rug that lies on the tongue, with a wrinkle that somebody will trip over one day."""
    mx, my = middle
    spot, reach = Spot((mx, my, 0), turn), max(size) + 0.05
    ground = top_of(TONGUE, (mx - reach, my - reach, 0.42), (mx + reach, my + reach, 0.58))

    def polar(x, y):
        u, v, _ = spot.own(x, y, 0 * x)
        a = np.arctan2(v / size[1], u / size[0])
        return np.hypot(u / size[0], v / size[1]) * (1 + 0.025 * np.sin(a * 3 + 1) + 0.015 * np.sin(a * 7)), a, u, v
    clay = Clay((mx - reach, my - reach, 0.43), (mx + reach, my + reach, 0.58), 0.0027)
    x, y, z = clay.grid()
    out, a, u, v = polar(x, y)
    k = np.floor(out * rings)
    cord = np.sqrt(np.maximum(np.sin(math.pi * (out * rings - k)), 0))
    twist = np.sin(a * np.round((k + 0.6) * 9) + 2.5 * (out * rings - k))
    fold = 0.022 * np.exp(-((u * 0.55 + v * 0.83 + 0.150) / 0.020) ** 2) * smoothstep(0.05, -0.16, u)
    top = ground(x, y) + 0.003 + thick * (0.5 + 0.5 * cord) + 0.0016 * twist + fold
    frayed = 0.10 * noise(x, y, 0 * z, 26, 8) + 0.05 * noise(x, y, 0 * z, 70, 9)
    holes = 0.55 - noise(x, y, 0 * z, 13, 15)                                                             # the moths were here
    clay.d = rim(np.maximum(z - top, ground(x, y) - 0.005 + fold * 0.7 - z), np.maximum((out - 1 + frayed) * min(size), -holes * 0.05), 0.005).astype("f4")
    colour = lambda *which: lambda p: np.isin(np.floor(polar(p[:, 0], p[:, 1])[0] * rings), which).astype("f4")
    who.add(Piece("Rug", clay, braids, 500, masks={"belly": colour(1, 4, 7), "stripes": colour(2, 6), "tips": colour(0, 5), "flush": blots(9, 4, 0.02, 0.28),
                                                     "wet": blots(7, 6, -0.1, 0.2)}, bone="tongue"))


def armchair(spot):
    """Fat, red, and older than Lionel. Returns its clay."""
    c = spot.clay((-0.27, -0.25, -0.02), (0.27, 0.24, 0.53), 0.0027)
    c.add(block(spot(0, -0.015, 0.072), (0.32, 0.25, 0.10), 0.034, spot.rot()))
    c.add(block(spot(0, 0.090, 0.235), (0.30, 0.100, 0.33), 0.048, spot.rot(-10)), 0.03)
    c.add(rope([spot(-0.130, 0.118, 0.388, 0.046), spot(-0.01, 0.130, 0.430, 0.056), spot(0.128, 0.120, 0.388, 0.047)], 0, 5), 0.02)
    for s, drop in ((-1, 0.0), (1, 0.014)):
        c.add(block(spot(s * 0.168, -0.030, 0.100), (0.080, 0.25, 0.17), 0.032, spot.rot(0, s * 4, 0)), 0.02)
        c.add(rope([spot(s * 0.184, -0.158, 0.186 - drop, 0.054), spot(s * 0.178, -0.05, 0.176 - drop, 0.045), spot(s * 0.166, 0.07, 0.196, 0.045)], 0, 5),
              0.018)
        c.add(ball(spot(s * 0.158, 0.045, 0.310), (0.034, 0.066, 0.095), spot.rot(-10, 0, s * -14)), 0.03)        # the ears of the chair
    seat = c.blank()
    seat.add(block(spot(0.004, -0.050, 0.136), (0.245, 0.215, 0.092), 0.042, spot.rot(3, 1, 0)))
    c.merge(seat, 0.003)
    c.cut(ball(spot(0, -0.055, 0.240), (0.080, 0.090, 0.072), spot.rot()), 0.035)                                   # many years of Lionel
    c.uneven(6, 0.022, 3).folds(14, 0.0075, 5, sharp=0.22)
    tears = [(spot(-0.085, 0.03, 0.395), spot(-0.030, 0.05, 0.425), 0.017), (spot(0.150, -0.205, 0.115), spot(0.165, -0.20, 0.060), 0.016),
             (spot(-0.10, -0.155, 0.125), spot(-0.03, -0.165, 0.135), 0.013)]
    for a, b, r in tears:
        c.cut(limb(a, r, b, r * 0.6), 0.006)
    fine = c.copy()
    lines = []
    for s, drop in ((-1, 0.0), (1, 0.014)):                                                                          # the arms end in a snail
        way = [(s * 0.184 + s * math.cos(a) * r, 0.186 - drop + math.sin(a) * r) for a, r in zip(np.linspace(0, 9.5, 30), np.linspace(0.043, 0.006, 30))]
        lines.append([skin_point(c, spot(x, -0.12, z), spot(x, -0.24, z)) for x, z in way])
    fine.carve(lines, 0.0026)
    for bx, bz in ((-0.085, 0.365), (0.0, 0.375), (0.085, 0.365), (-0.045, 0.31), (0.045, 0.31)):
        fine.cut(ball(skin_point(c, spot(bx, 0.10, bz), spot(bx, -0.2, bz + 0.02)), 0.006), 0.020)
    seam = [skin_point(c, spot(x, -0.02, 0.060), spot(x, -0.3, 0.058 + 0.004 * math.sin(x * 50))) for x in np.linspace(-0.19, 0.19, 24)]
    fine.add(rope(seam, 0.0042, 1), 0.003)

    def square(p):                                                                                                   # a patch on his right arm
        x, y, z = spot.own(*p.T)
        return np.maximum(np.abs(y + 0.095 - (x + 0.18) * 0.2), np.abs(x + 0.172 + (z - 0.22) * 0.4) * 0.9) / 0.034 + (z < 0.19)
    mould = lambda p: blots(11, 21, -0.02, 0.22)(p) * (1 - smoothstep(0.08, 0.26, spot.own(*p.T)[2] + 0.5 * fbm(*p.T, 7, 2, 5)))
    worn = near((spot(-0.18, -0.19, 0.22), 0.07), (spot(0.18, -0.19, 0.21), 0.08), (spot(0, -0.16, 0.18), 0.09), (spot(0.06, 0.06, 0.47), 0.10),
                (spot(-0.1, -0.13, 0.04), 0.08))
    who.add(Piece("Chair", c, velvet, 1200, masks={"belly": lambda p: np.maximum(worn(p) * 0.62, 1 - smoothstep(0.96, 1.0, square(p))), "stripes": mould,
                                                  "flush": blots(8, 12, 0.0, 0.3),
                                              "line": along(lines, 0.006), "wet": blots(6, 13, 0.0, 0.25)}, fine=fine, bone="chair", grain=1))
    wool = c.blank()                                                                                                 # what comes out of the tears
    rng = np.random.default_rng(6)
    for a, b, r in tears:
        puff = c.blank()
        for t in np.linspace(0, 1, 6):
            at = V(a).lerp(V(b), t) + V(rng.normal(0, 0.005, 3).tolist())
            puff.add(ball(at, r * rng.uniform(0.75, 1.15)), 0.006)
        wool.merge(puff)
    wool.uneven(60, 0.006, 5)
    wool.mesh = lambda name, smooth=0: Clay.mesh(wool, name, smooth, False)
    who.add(Piece("Stuffing", wool, crochet, 110, masks={"flush": blots(20, 3, 0.0, 0.4)}, bone="chair"))
    coil = spot.clay((-0.14, -0.25, 0.05), (-0.02, -0.10, 0.22), 0.0018)                                              # and a spring
    turns = np.linspace(0, math.tau * 4.5, 46)
    coil.add(rope([spot(-0.086 + math.cos(a) * 0.0135 + 0.0010 * a, -0.160 - 0.0028 * a + math.sin(a) * 0.004,
                        0.128 + math.sin(a) * 0.0135 + 0.0011 * a) for a in turns], 0.0036, 1))
    who.add(Piece("Spring", coil, iron, 120, bone="spring", thin=True))
    who.bones["spring"] = Bone(spot(-0.086, -0.150, 0.110), spot(-0.060, -0.240, 0.160), "chair", 0.04)
    feet = spot.clay((-0.18, -0.17, -0.03), (0.18, 0.14, 0.06), 0.0022)
    places = [(-0.138, -0.116), (0.138, -0.116), (0.138, 0.085), (-0.138, 0.085)]
    for fx, fy in (places[0], places[2], places[3]):                                                                 # one foot is gone
        feet.add(rope([spot(fx, fy, -0.012, 0.014), spot(fx, fy, 0.008, 0.022), spot(fx, fy, 0.035, 0.028)], 0, 3))
    feet.add(rope([spot(fx, fy, 0.042, 0.010) for fx, fy in places], 0, 1, True))
    who.add(Piece("ChairFeet", feet, wood, 90, bone="chair"))
    who.bones["chair"] = Bone(spot(0, 0, 0), spot(0, 0, 0.25), "tongue", 0.25, (0, -1, 0))
    return c


def blanket(spot, chair):
    """A crocheted blanket of old squares, over a corner of the back of the chair and down over one arm."""
    size, axis = 0.048, (0.178, 0.176)
    on_arm = lambda x, y, z: (x > 0.120) & (z < 0.275) & (y < 0.075)

    def area(x, y, z):
        ahead = y < 0.115 + (z - 0.28) * 0.18
        hem = np.where(ahead, 0.28 - 0.06 * smoothstep(0.06, 0.14, x), 0.15) + 0.006 * np.sin(x * 65)
        back = np.maximum(np.maximum(hem - z, np.abs(x - 0.135) - 0.046 - 0.005 * np.sin(z * 70)), 0.02 - y)         # not behind his head
        arm = np.maximum(np.maximum(np.abs(y + 0.052) - 0.110 - 0.004 * np.sin(z * 65), 0.060 + 0.006 * np.sin(y * 65) - z), 0.126 - x)
        return np.minimum(back, arm)

    def cells(x, y, z):
        roll = np.where(z > axis[1], axis[1] + np.arctan2(z - axis[1], x - axis[0]) * 0.050, z)
        u, v = np.where(on_arm(x, y, z), (y + 0.052) / size, (x + 0.005) / size), np.where(on_arm(x, y, z), roll, z + 0.018) / size
        return np.floor(u), np.floor(v), np.maximum(np.abs(u - np.floor(u) - 0.5), np.abs(v - np.floor(v) - 0.5)) * 2
    squares = chair.blank()
    x, y, z = spot.own(*chair.grid())
    knit = 0.0024 * np.cos(cells(x, y, z)[2] * 9.5) + 0.0010 * np.sin(x * 420) * np.sin(z * 420) * np.sin(y * 420 + 1)
    holes = 0.58 - noise(x, y, z, 24, 17)
    ragged = 0.020 * noise(x, y, z, 30, 3)
    squares.d = rim(np.abs(chair.d - 0.0085) - 0.0055 - knit, np.maximum(area(x, y, z) + ragged, -holes * 0.03), 0.004).astype("f4")

    def paint(kind):
        def fn(p):
            u, v, r = cells(*spot.own(*p.T))
            number = (u * 2 + v * 3) % 3
            return (((r < 0.34) & (kind == (number + 1) % 3)) | ((r >= 0.34) & (r < 0.74) & (kind == number))).astype("f4")
        return fn
    who.add(Piece("Blanket", squares, crochet, 480, masks={"belly": paint(0), "stripes": paint(1), "tips": paint(2), "flush": blots(9, 31, -0.02, 0.25),
                                                           "wet": blots(8, 32, 0.0, 0.2, 0.7)},
                  bone="chair", thin=True, grain=1))


def side_table(spot, tall=0.190, r=0.092):
    """A little round table, and the tea."""
    c = spot.clay((-0.13, -0.13, -0.03), (0.13, 0.13, tall + 0.03), 0.0022)
    c.add(turned(spot, [(0, tall), (r, tall)], 0.013)).add(ring(spot(0, 0, tall + 0.001), spot.way(0, 0, 1), r, 0.0080, 30), 0.003)
    c.add(rope([spot(0, 0, tall, 0.022), spot(0.008, 0, tall - 0.03, 0.010), spot(0.012, 0, 0.115, 0.017), spot(-0.006, 0, 0.085, 0.010),
                spot(0, 0, 0.060, 0.020), spot(0, 0, 0.040, 0.012)], 0, 5), 0.004)
    c.uneven(14, 0.0060, 4)
    for a in (0.5, 0.5 + math.tau / 3, 0.5 + 2 * math.tau / 3):
        q = lambda d, z, w: spot(math.sin(a) * d, -math.cos(a) * d, z, w)
        c.add(rope([q(0.008, 0.060, 0.011), q(0.045, 0.062, 0.010), q(0.074, 0.026, 0.0085), q(0.098, 0.004, 0.0115)], 0, 5), 0.006)
    who.add(Piece("Table", c, wood, 300, bone="table", grain=0))
    who.bones["table"] = Bone(spot(0, 0, 0), spot(0, 0, tall), "tongue", 0.1, (0, -1, 0))
    top = Spot(spot(-0.008, -0.020, tall + 0.006), spot.turn - 35)
    cup = top.clay((-0.07, -0.07, -0.005), (0.07, 0.07, 0.085), 0.0016)
    cup.add(turned(top, [(0, 0.005), (0.030, 0.006), (0.056, 0.017)], 0.007))
    cup.add(turned(top, [(0, 0.016), (0.017, 0.016), (0.031, 0.030), (0.037, 0.068)], 0.0068), 0.002)
    cup.add(rope([top(0.033, 0, 0.058), top(0.055, 0, 0.060), top(0.058, 0, 0.040), top(0.030, 0, 0.030)], 0.0048, 5), 0.003)
    cup.add(turned(top, [(0, 0.056), (0.033, 0.056)], 0.006)).add(limb(top(0, 0, 0.006), 0.016, top(0, 0, 0.020), 0.014), 0.002)
    cup.cut(ball(top(-0.026, -0.030, 0.072), 0.015), 0.001)                                                            # a chip
    cup.uneven(40, 0.0016, 3)
    own = lambda p: np.stack(top.own(*p.T), 1)
    tea = lambda p: (np.hypot(*own(p)[:, :2].T) < 0.0315) * (own(p)[:, 2] > 0.05) * (own(p)[:, 2] < 0.0605) * 1.0
    who.add(Piece("Cup", cup, china, 260, masks={"belly": lambda p: np.maximum(tea(p), np.exp(-((own(p)[:, 2] - 0.050) / 0.005) ** 4) * 0.8),
                                                 "flush": blots(28, 8, 0.0, 0.3), "line": blots(70, 9, 0.25, 0.4, 0.6),
                                                 "wet": lambda p: np.ones(len(p))}, bone="cup", thin=True))
    who.bones["cup"] = Bone(top(0, 0, 0), top(0, 0, 0.06), "table", 0.05, (0, -1, 0))
    arms = top.clay((-0.10, -0.09, 0.03), (0.08, 0.07, 0.19), 0.0017)                                                  # somebody lives in it
    for k, path in enumerate(([(0.004, 0.004, 0.050, 0.013), (0.010, 0.002, 0.090, 0.0115), (-0.006, -0.008, 0.125, 0.0092), (-0.036, -0.018, 0.128, 0.0072),
                               (-0.050, -0.020, 0.102, 0.0054), (-0.034, -0.024, 0.090, 0.0036)],
                              [(-0.006, -0.008, 0.050, 0.012), (-0.022, -0.026, 0.074, 0.0095), (-0.040, -0.040, 0.060, 0.0075),
                               (-0.052, -0.046, 0.028, 0.0055), (-0.040, -0.056, 0.008, 0.0038)],
                              [(0.010, 0.006, 0.050, 0.010), (0.026, 0.010, 0.082, 0.0080), (0.046, 0.006, 0.100, 0.0060), (0.056, 0.000, 0.126, 0.0040)])):
        arms.add(rope([top(*q) for q in path], 0, 6), 0.004)
        line = curve(path, 6)
        for q in line[6:-3:2]:
            arms.add(ball(top(q[0], q[1] - q[3] * 0.85, q[2] - q[3] * 0.35), q[3] * 0.42), 0.001)                        # suckers
    who.add(Piece("TeaGuest", arms, critter, 300, "Skin", {"belly": lambda p: smoothstep(0.1, 0.5, noise(*p.T, 120, 4)) * 0.6,
                                                           "flush": blots(40, 2, 0.0, 0.3), "wet": lambda p: np.ones(len(p))},
                  only=["guest1", "guest2", "guest3"], thin=True))
    who.bones.update(chain("guest", [top(0.004, 0.004, 0.050), top(0.008, 0, 0.092), top(-0.020, -0.012, 0.128), top(-0.050, -0.022, 0.098)], "cup", 0.03))
    who.add(eye(".cup", top(0.013, -0.022, 0.066), 0.0150, iris="#c9c22f", vein="#b8242c", look=(top.way(0.2, -1, 0.35)), iris_size=30, pupil_size=12,
                slit=0.3, parent="cup", faces=70))
    path = [top(0.018, 0.016, 0.085, 0.0060), top(0.036, 0.018, 0.125, 0.0080), top(0.008, 0.016, 0.165, 0.0078), top(0.030, 0.018, 0.205, 0.0060),
            top(0.014, 0.014, 0.245, 0.0026)]
    steam = top.clay((-0.05, -0.03, 0.06), (0.08, 0.06, 0.27), 0.0021)
    steam.add(rope(path, 0, 6))
    who.add(Piece("SteamWisp", steam, stink, 70, "Glow", only=["steam1", "steam2"]))
    who.bones.update(chain("steam", [path[0], path[2], path[4]], "cup", 0.03))
    edge = [spot(math.sin(a) * (r + 0.004), -math.cos(a) * (r + 0.004), tall - 0.001) for a in np.linspace(-1.5, 1.2, 9)]
    ooze("TableSlime", edge, 5, (0.015, 0.060), 0.026, 0.0058, "table")


def lampshade(c):
    """What is left of a shade, over the thing that glows at the back of the throat."""
    spot = Spot(c, 10, (9, -15))
    wavy = lambda a, z: 1 + 0.050 * np.abs(np.sin(a * 4)) * smoothstep(0.10, -0.02, z) + 0.035 * np.sin(a * 2 + 1)
    wall = [(0.034, 0.104), (0.046, 0.098), (0.056, 0.066), (0.078, 0.030), (0.112, 0.004), (0.122, -0.016)]
    shade = spot.clay((-0.17, -0.17, -0.05), (0.17, 0.17, 0.125), 0.0026)
    shade.add(turned(spot, wall, 0.0085, wavy))
    shade.add(ring(spot(0, 0, 0.104), spot.way(0, 0, 1), 0.035, 0.007, 20), 0.003)
    torn = shade.blank().add(ball(spot(0.058, -0.118, -0.024), (0.042, 0.060, 0.044), spot.rot())).add(ball(spot(-0.085, -0.090, 0.046),
                                                                                                            (0.018, 0.03, 0.022))).uneven(28, 0.016, 3)
    shade.without(torn, 0, 0.002)
    ribs = [[spot(*(math.sin(a) * (r + 0.004), -math.cos(a) * (r + 0.004)), z) for r, z in wall] for a in np.linspace(0, math.tau, 8, False)]
    who.add(Piece("Shade", shade, shade_cloth, 300, "Glow", {"line": lambda p: np.max([along(ribs, 0.007)(p), blots(20, 5, 0.05, 0.35, 0.8)(p),
                                                                                       1 - smoothstep(0.0, 0.007, torn.distance(p))], axis=0)},
                  bone="uvula", thin=True))
    fringe = spot.clay((-0.17, -0.17, -0.095), (0.17, 0.17, 0.02), 0.0026)
    hem = [spot(math.sin(a) * 0.123 * wavy(a, -0.014), -math.cos(a) * 0.123 * wavy(a, -0.014),
                -0.018 - 0.006 * abs(math.cos(a * 4))) for a in np.linspace(0.95, math.tau - 0.40, 42)]
    fringe.add(rope(hem, 0.0062, 1))
    rng = np.random.default_rng(4)
    for q in hem:
        if rng.random() < 0.72:                                                                                      # the rest fell out
            fringe.add(limb(q, 0.0034, V(q) + V((rng.normal(0, 0.005), rng.normal(0, 0.005), -rng.uniform(0.018, 0.050))), 0.0048), 0.002)
    who.add(Piece("Fringe", fringe, tassels, 200, "Glow", {"line": blots(24, 6, -0.05, 0.3)}, bone="uvula", thin=True))


CHAIR = Spot(who.floor(0.180, -0.240, -0.032), -12, (-2, 5))                                                 # sunk into the wet tongue
TABLE = Spot(who.floor(-0.225, -0.225, 0.012), 20, (-3, -4))
rug((0.01, -0.185), (0.43, 0.230), 4)
chair = armchair(CHAIR)
blanket(CHAIR, chair)
side_table(TABLE)
lampshade(V(who.at["uvula"]))
on_chair = lambda *ways: [skin_point(chair, CHAIR(*a), CHAIR(*b), 0.002) for a, b in ways]
ooze("ChairSlimeBack", on_chair(*[((x, 0.10, 0.32), (x * 1.05, 0.00, 0.60)) for x in np.linspace(-0.15, 0.15, 7)]), 3, (0.03, 0.12), 0.030, 0.0068)
ooze("ChairSlimeArm", on_chair(*[((-0.184, -0.12, 0.186), (-0.184 + 0.06 * math.sin(a), -0.20, 0.186 + 0.06 * math.cos(a))) for a in np.linspace(-1.5, 1.4,
    7)]), 9, (0.025, 0.085), 0.022, 0.0064)
ooze("ChairSlimeSeat", on_chair(*[((x, -0.05, 0.10), (x, -0.22, 0.165)) for x in np.linspace(-0.11, 0.11, 6)]), 14, (0.02, 0.07), 0.030, 0.0060)
mushrooms("FungusArm", CHAIR(0.222, -0.155, 0.110), CHAIR.way(0.8, -0.7, 0.25), 6, 1.0, 3, "chair")
mushrooms("FungusBack", CHAIR(-0.150, 0.085, 0.400), CHAIR.way(-0.5, -0.5, 0.8), 5, 0.9, 5, "chair")
mushrooms("FungusFloor", who.floor(-0.110, -0.330, -0.002), (0.1, -0.35, 1), 6, 0.95, 8, "tongue")


def portrait(toward):
    """His mother, on the wall. She never liked the place."""
    eye_ = V((-0.05, -0.25, 0.80))
    wall = V(skin_point(who.clays["mouth"], eye_, toward))
    out = (eye_ - wall).normalized()
    spot = Spot(wall + out * 0.012, math.degrees(math.atan2(out.x, -out.y)), (0, 9))
    frame = spot.clay((-0.12, -0.04, -0.13), (0.12, 0.05, 0.13), 0.0024)
    oval = [(math.cos(a) * 0.072, math.sin(a) * 0.090) for a in np.linspace(0, math.tau, 26, False)]
    frame.add(rope([spot(x, -0.004, z, 0.0125 + 0.0025 * math.cos(i * 2.9)) for i, (x, z) in enumerate(oval)], 0, 2, True))
    frame.add(ball(spot(0, -0.006, 0.100), (0.030, 0.012, 0.016), spot.rot()), 0.006).add(ball(spot(0, -0.006, -0.098), (0.022, 0.010, 0.012), spot.rot()),
                                                                                          0.006)
    who.add(Piece("Frame", frame, brass, 130, bone="portrait"))
    canvas = spot.clay((-0.09, -0.02, -0.11), (0.09, 0.03, 0.11), 0.0024)
    canvas.add(ball(spot(0, 0.012, 0), (0.078, 0.014, 0.096), spot.rot()))
    oval_ = lambda x, z, cx, cz, rx, rz: 1 - smoothstep(0.9, 1.05, np.hypot((x - cx) / rx, (z - cz) / rz))

    def blue(p):
        x, y, z = spot.own(*p.T)
        return np.max([oval_(x, z, 0, 0.008, 0.033, 0.036), oval_(x, z, 0, -0.07, 0.055, 0.042), oval_(x, z, -0.043, 0.000, 0.011, 0.036),
                       oval_(x, z, 0.043, -0.003, 0.011, 0.036)], axis=0)

    def grey(p):
        x, y, z = spot.own(*p.T)
        return np.maximum(oval_(x, z, 0, 0.056, 0.020, 0.018), oval_(x, z, 0, 0.036, 0.034, 0.014))

    def dark(p):
        x, y, z = spot.own(*p.T)
        return np.max([oval_(x, z, -0.013, 0.014, 0.006, 0.006), oval_(x, z, 0.013, 0.014, 0.006, 0.006), oval_(x, z, 0, -0.016, 0.014, 0.0032)], axis=0)
    who.add(Piece("Mother", canvas, painting, 40, masks={"belly": blue, "stripes": grey, "line": dark}, bone="portrait"))
    who.bones["portrait"] = Bone(spot(0, 0, 0.100), spot(0, 0, -0.090), "head", 0.10, (0, -1, 0))                        # it hangs on one nail


portrait(V((-0.46, 0.14, 0.87)))


def wireless(spot):
    """An old radio, for the aerial on the roof. It has one station."""
    c = spot.clay((-0.09, -0.07, -0.02), (0.09, 0.07, 0.18), 0.0024)
    c.add(block(spot(0, 0, 0.055), (0.135, 0.085, 0.125), 0.014, spot.rot())).add(both(disc(spot(0, 0, 0.100), spot.way(0, 1, 0), 0.0675, 0.0425, 0.010),
                                                                                       half_space(spot(0, 0, 0.09), spot.way(0, 0, -1))), 0.006)
    c.add(block(spot(0, 0, 0.004), (0.150, 0.098, 0.020), 0.006, spot.rot()), 0.002)
    for x in (-0.030, -0.015, 0.0, 0.015, 0.030):
        c.cut(block(spot(x, -0.046, 0.108), (0.0065, 0.018, 0.075 - 22 * x * x), 0.003, spot.rot()), 0.002)
    who.add(Piece("Wireless", c, wood, 140, bone="wireless"))
    dial = spot.clay((-0.04, -0.065, 0.01), (0.04, -0.02, 0.07), 0.0019)
    dial.add(both(disc(spot(0, -0.040, 0.030), spot.way(0, 1, 0), 0.027, 0.0060, 0.003), half_space(spot(0, 0, 0.029), spot.way(0, 0, -1))))
    who.add(Piece("Dial", dial, lit("DialLight", "#ffcf6a", "#4a2a14", 1.0), 24, "Glow",
                  {"line": along([[spot(0, -0.046, 0.030), spot(0.014, -0.046, 0.052)]], 0.004)}, bone="wireless"))
    knobs = spot.clay((-0.07, -0.07, 0.0), (0.07, -0.02, 0.06), 0.0019)
    knobs.add(disc(spot(-0.045, -0.046, 0.032), spot.way(0, 1, 0), 0.011, 0.008, 0.003)).add(disc(spot(0.045, -0.046, 0.032), spot.way(0, 1, 0), 0.011, 0.008,
                                                                                                  0.003))
    knobs.add(limb(spot(-0.045, -0.040, 0.032), 0.004, spot(0.045, -0.040, 0.032), 0.004))
    who.add(Piece("Knobs", knobs, brass, 40, bone="wireless"))
    who.bones["wireless"] = Bone(spot(0, 0, 0), spot(0, 0, 0.15), "tongue", 0.1, (0, -1, 0))


wireless(Spot(who.floor(-0.400, -0.130, 0.010), 24, (0, -3)))

# --------------------------------------------------------- what hangs on Mo


def house_number():
    """1 and 2, screwed to the lower lip. The 2 has lost a screw."""
    def on_lip(x, s):
        t = x / who.half / 2 + 0.5
        flat = who.lip(t, lift=0.004) + V((0, 0, s))
        return flat.lerp(who.lip(t, lift=0.004, angle=math.degrees(s / 0.066)), 0.62)

    def digit(name, x, lines, tilt, holes, bone):
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        pin = V(holes[0])
        spin = lambda u, v: (x + pin.x + (u - pin.x) * c - (v - pin.y) * s, pin.y + (u - pin.x) * s + (v - pin.y) * c)
        flat = [[on_lip(*spin(u, v)) for u, v in curve(line, 5)] for line in lines]
        pts = np.array([p for line in flat for p in line])
        clay = Clay(pts.min(0) - 0.03, pts.max(0) + 0.03, 0.0022)
        for line in flat:
            clay.add(rope(line, 0.0128, 1), 0.004)
        for h in holes:
            p = V(on_lip(*spin(*h)))
            clay.add(ball(p + V((0, -0.011, 0)), (0.0085, 0.006, 0.0085)), 0.001)
            clay.cut(block(p + V((0, -0.018, 0)), (0.016, 0.006, 0.0032), 0.0008, (0, 35 + 50 * h[0] * 100, 0)), 0)
        who.add(Piece(name, clay, brass, 120, bone=bone))
        return V(on_lip(*spin(*holes[0])))
    digit("One", -0.225, [[(-0.028, 0.024), (-0.009, 0.040), (0.005, 0.063)], [(0.005, 0.063), (0.005, -0.057)], [(-0.022, -0.059), (0.032, -0.059)]], 4,
          [(0.005, 0.044), (0.005, -0.044)], "jaw")
    top = digit("Two", -0.105, [[(-0.032, 0.029), (-0.023, 0.056), (0.006, 0.065), (0.032, 0.045), (0.025, 0.013), (-0.007, -0.021), (-0.034, -0.058)],
                                [(-0.034, -0.059), (0.036, -0.058)]],
                -17, [(0.005, 0.064)], "number2")
    who.bones["number2"] = Bone(top, top + V((0, 0, -0.11)), "jaw", 0.05, (0, -1, 0))


def door_bell(t):
    """A brass bell on an iron arm, with a cord to pull."""
    foot = who.lip(t, angle=12)
    out = V((foot.x * 0.6, -0.5, 0)).normalized()
    tip = foot + out * 0.105 + V((0, 0, 0.040))
    arm = Clay(np.minimum(foot, tip) - 0.06, np.maximum(foot, tip) + 0.06, 0.0023)
    arm.add(disc(foot + out * 0.002, out + V((0, 0, 0.15)), 0.030, 0.006, 0.003))
    arm.add(rope([(*foot, 0.008), (*(foot + out * 0.045 + V((0, 0, 0.034))), 0.0075), (*(tip + V((0, 0, 0.006))), 0.0070),
                  (*(tip + out * 0.022 + V((0, 0, -0.006))), 0.0065),
                  (*(tip + out * 0.012 + V((0, 0, -0.022))), 0.0055)], 0, 6), 0.003)
    who.add(Piece("BellArm", arm, iron, 100, bone="jaw"))
    hang = Spot(tip + V((0, 0, -0.004)), 0, (3, 4))
    bell = hang.clay((-0.06, -0.06, -0.10), (0.06, 0.06, 0.012), 0.0020)
    bell.add(turned(hang, [(0, -0.022), (0.014, -0.023), (0.025, -0.036), (0.030, -0.060), (0.044, -0.082)], 0.0070))
    bell.add(ring(hang(0, 0, -0.012), (1, 0, 0), 0.0095, 0.0038, 14), 0.002)
    bell.add(limb(hang(0, 0, -0.03), 0.004, hang(0.002, 0, -0.086), 0.0045)).add(ball(hang(0.002, 0, -0.088), 0.011))
    who.add(Piece("DoorBell", bell, brass, 160, bone="bell", thin=True))
    cord = hang.clay((-0.03, -0.03, -0.21), (0.03, 0.03, -0.08), 0.0022)
    cord.add(rope([hang(0.002, 0, -0.095), hang(0.004, 0.001, -0.13), hang(0.001, 0, -0.165)], 0.0038, 5)).add(ball(hang(0.001, 0, -0.166), 0.0105), 0.003)
    for a in np.linspace(0, math.tau, 7, False):
        cord.add(limb(hang(0.001, 0, -0.170), 0.0045, hang(0.001 + 0.011 * math.cos(a), 0.011 * math.sin(a), -0.200), 0.0048), 0.002)
    who.add(Piece("BellCord", cord, velvet, 70, bone="cord"))
    who.bones["bell"] = Bone(hang(0, 0, 0), hang(0, 0, -0.09), "jaw", 0.05, (0, -1, 0))
    who.bones["cord"] = Bone(hang(0, 0, -0.09), hang(0, 0, -0.20), "bell", 0.04, (0, -1, 0))


def aerial(x, y):
    """For the wireless. It was straight once."""
    foot = V(skin_point(BODY, (x, y, 0.8), (x, y, 2.0)))
    mast = [(*(foot + V((0, 0, -0.02))), 0.0125), (*(foot + V((0.014, 0, 0.10))), 0.0110), (*(foot + V((0.000, 0.01, 0.18))), 0.0105),
            (*(foot + V((-0.045, 0.02, 0.29))), 0.0100)]
    c = Clay(foot + V((-0.26, -0.14, -0.04)), foot + V((0.20, 0.16, 0.40)), 0.0030)
    c.add(rope(mast, 0, 6)).add(disc(foot + V((0, 0, 0.006)), (0.1, 0, 1), 0.036, 0.008, 0.004), 0.006)
    a, b = V(mast[3][:3]) + V((0.135, -0.02, 0.025)), V(mast[3][:3]) + V((-0.165, 0.02, -0.060))
    c.add(limb(a, 0.0088, b, 0.0088), 0.002)
    for k, (t, size, tilt) in enumerate(((0.02, 0.055, 4), (0.27, 0.065, -3), (0.52, 0.075, 5), (0.76, 0.088, -34), (0.98, 0.10, 2))):
        m = a.lerp(b, t)
        way = Matrix.Rotation(math.radians(tilt), 3, "X") @ V((0.05, 0.35, 1)).normalized()
        c.add(limb(m - way * size, 0.0080, m + way * size, 0.0080), 0.002)
    who.add(Piece("Aerial", c, iron, 240, only=["aerial1", "aerial2"]))
    who.bones["aerial1"] = Bone(foot, mast[2][:3], "head", 0.06, (0, -1, 0), soft=0.03)
    who.bones["aerial2"] = Bone(mast[2][:3], mast[3][:3], "aerial1", 0.3, (0, -1, 0), soft=0.03)


house_number()
door_bell(0.80)
aerial(0.02, 0.16)
for k, (x, y, count, size) in enumerate(((0.075, 0.10, 6, 1.7), (0.30, 0.34, 7, 2.3), (-0.20, 0.45, 5, 1.8))):
    mushrooms(f"FungusMo{k}", skin_point(BODY, (x, y, 0.7), (x, y, 2.0), -0.004), (0.25 * (1 if x > 0 else -1), -0.35, 1), count, size, 20 + k,
              "head" if k == 0 else "hips")

# -------------------------------------------------------------------- Lionel

LETTERS = {"R": "0001 0111 1115 1505 3510", "E": "0001 0111 0575 0010", "N": "0001 0110 1011", "T": "0111 5150", "U": "0100 0010 1011",
           "P": "0001 0111 1115 1505", "!": "3135 3030"}


def written(text, x, z, wide, tall, gap):
    """Lines for strokes(): letters next to each other, from the lower left corner. Each digit of LETTERS is a tenth, 1 is the whole."""
    full, lines = {"0": 0.0, "1": 1.0}, []
    for letter in text:
        for four in LETTERS.get(letter, "").split():
            a, b, c, d = (full.get(n, int(n) / 10) for n in four)
            lines.append(((x + a * wide, z + b * tall), (x + c * wide, z + d * tall)))
        x += wide + gap
    return lines


def newspaper(spot, half=0.101, tall=0.122):
    """Limp and yellow. It is from last year, and says what it says every year: RENT UP!"""
    def bulge(x, z):
        a = np.abs(x) / half
        flop = 0.034 * smoothstep(0.66, 1.05, a) * smoothstep(0.72, 1.0, z / tall) * (x > 0)                    # one corner has given up
        return 0.046 * a ** 0.8 - 0.016 * np.sin(math.pi * np.clip(a, 0, 1)) - flop + 0.0035 * np.sin(z * 60 + x * 30)
    clay = spot.clay((-half - 0.02, -0.05, -0.02), (half + 0.02, 0.07, tall + 0.03), 0.0015)
    x, y, z = spot.own(*clay.grid())
    torn = 0.0065 * noise(x, 0 * y, z, 95, 3) + 0.004 * noise(x, 0 * y, z, 210, 4)
    edges = []
    for back, dx, dz in ((0.0, 0.0, 0.0), (0.0085, 0.007, 0.006)):
        top = tall - 0.010 * np.exp(-(x / 0.03) ** 2) + 0.004 * np.sin(x * 40 + back * 300)
        edges.append(np.maximum(np.maximum(np.abs(x - dx) - half, np.maximum(-z + dz * 0.4, z - dz - top)) + torn, 0.009 - np.hypot(x - 0.080, z - 0.012)))
        clay.d = np.minimum(clay.d, rim((np.abs(y - back - bulge(x, z)) - 0.0034) * 0.85, edges[-1], 0.0015) * spot.size).astype("f4")
    between = rim((np.abs(y - 0.00425 - bulge(x, z)) - 0.0034) * 0.85, np.maximum(*edges), 0.0015)  # one solid thing, or the gap becomes a sponge
    clay.d = np.minimum(clay.d, between * spot.size).astype("f4")
    # his foot is to the right of it
    ink = strokes(written("RENT", -0.073, tall - 0.058, 0.0245, 0.041, 0.0130) + written("UP!", -0.074, tall - 0.113, 0.0235, 0.041, 0.0130), 0.0082)

    def grey(p):
        x, y, z = spot.own(*p.T)
        return ((x > 0.018) & (x < half - 0.012) & (z > 0.010) & (z < tall - 0.070) & (np.abs((z / 0.0105) % 1 - 0.5) < 0.27)) * 0.9
    own_ink = lambda p: ink(spot.own(*p.T)[0], spot.own(*p.T)[2])

    def halves(p):                                                                                                   # it folds in the middle
        left = smoothstep(-0.012, 0.012, spot.own(*p.T)[0])
        return {"paper.R": 1 - left, "paper.L": left}
    who.add(Piece("News", clay, newsprint, 360, masks={"belly": lambda p: own_ink(p) * (0.55 + 0.45 * smoothstep(-0.5, -0.1, noise(*p.T, 160, 2))),
                                                       "stripes": grey,
                                                       "flush": lambda p: blots(17, 11, 0.02, 0.30, 0.9)(p) * (1 - own_ink(p)),
                                                       "wet": blots(14, 12, 0.0, 0.3)}, weights=halves, thin=True, grain=1))
    page = clay.blank()                                                                                              # one page in between, which he can turn
    page.d = (rim((np.abs(y - 0.017 - bulge(x, z)) - 0.0028) * 0.85,
                  np.maximum(np.maximum(0.001 - x, x - half + 0.008), np.maximum(0.006 - z, z - tall + 0.006)) + torn, 0.0015) * spot.size).astype("f4")
    who.add(Piece("Page", page, newsprint, 90, masks={"stripes": lambda p: (np.abs((spot.own(*p.T)[2] / 0.0105) % 1 - 0.5) < 0.25) * 0.8,
                                                      "flush": blots(17, 13, 0.02, 0.30, 0.9)}, bone="page", thin=True))
    who.bones["paper"] = Bone(spot(0, 0.03, 0.02), spot(0, 0.03, tall), "chair", 0.1, (0, -1, 0))
    for side, far in ((".R", -half), (".L", half)):
        who.bones["paper" + side] = Bone(spot(0, 0, 0.5 * tall), spot(far, 0.046, 0.5 * tall), "paper", 0.06, spot.way(0, 0, 1))
    who.bones["page"] = Bone(spot(0, 0.017, 0.5 * tall), spot(half - 0.008, 0.063, 0.5 * tall), "paper", 0.06, spot.way(0, 0, 1))


def grip(l, side):
    """Long thin fingers round the edge of the paper, one more than anybody needs."""
    s, h, k = (-1 if side == ".R" else 1), l.at["hand" + side], l.scale
    at = lambda x, y, z: h + l.spin @ V((s * x, y, z)) * k
    c, tips = Clay(h - V((0.07,) * 3) * k, h + V((0.07,) * 3) * k, 0.0014), []
    c.add(ball(h, (0.0115 * k, 0.0125 * k, 0.0165 * k)))
    for dz, long_ in ((0.0235, 0.72), (0.0125, 0.95), (0.0010, 1.0), (-0.0105, 0.86), (-0.0215, 0.62)):
        tip = at(0.004 - 0.031 * long_, -0.0300, dz * 1.25 - 0.004)
        c.add(rope([(*at(0.008, -0.002, dz * 0.6), 0.0056 * k), (*at(0.0150, -0.015, dz * 1.05), 0.0052 * k), (*at(0.0060, -0.0275, dz * 1.2), 0.0056 * k),
                    (*at(0.004 - 0.017 * long_, -0.0315, dz * 1.25), 0.0042 * k), (*tip, 0.0050 * k)], 0, 5), 0.002)
        tips.append(tip)
    who.add(Piece("Grip" + side, c, l.skin, 200, "Skin", {
        "flush": lambda p: near(*[(t, 0.012 * k) for t in tips], (h, 0.010 * k))(p) * 0.6, "line": near(*[(t, 0.0075 * k) for t in tips]),
        "spots": lambda p: np.full(len(p), 0.55, "f4"), "wet": lambda p: np.full(len(p), 0.3, "f4")}, bone="lodger_arm2" + side, thin=True))


def gown(l):
    """A tartan dressing gown that has never been washed. It does not close any more."""
    c, rot, k = l.clays["body"].blank(), (0, 0, l.turn), l.scale
    ends = lambda name: (l.bones[name].head, l.bones[name].tail)
    (seat, waist), (_, neck) = ends("lodger_hips"), ends("lodger_chest")
    ahead, side_, up = l.spin @ V((0, -k, 0)), l.spin @ V((k, 0, 0)), V((0, 0, k))
    c.add(ball(seat.lerp(waist, 0.45), (0.080 * k, 0.072 * k, 0.062 * k), rot)).add(ball(waist.lerp(neck, 0.35), (0.069 * k, 0.060 * k, 0.052 * k), rot),
                                                                                    0.04 * k)
    c.add(limb(ends("lodger_arm1.R")[0], 0.028 * k, ends("lodger_arm1.L")[0], 0.028 * k), 0.03 * k)
    kr, kl = ends("lodger_leg1.R")[1], ends("lodger_leg1.L")[1]
    knees = (kr + kl) / 2
    for knee in (kr - up * 0.008, kl):
        c.add(ball(knee - ahead * 0.006, (0.046 * k, 0.046 * k, 0.034 * k), rot), 0.03 * k)
    # the skirt falls over the edge
    c.add(block(knees + ahead * 0.026 - side_ * 0.030 - up * 0.042, (0.118 * k, 0.026 * k, 0.100 * k), 0.012 * k, (6, 0, l.turn)), 0.030 * k)
    c.cut(limb(neck + ahead * 0.038 - up * 0.010, 0.038 * k, seat.lerp(waist, 0.6) + ahead * 0.070, 0.026 * k), 0.008)  # open: ribs and belly
    x, y, z = c.grid()
    way, corner = l.spin @ V((-0.42, 0, 1)), knees - up * 0.062
    under = ((x - corner.x) * way.x + (y - corner.y) * way.y + (z - corner.z) * way.z) / way.length - 0.010 * noise(x, y, z, 42, 6) - 0.006 * noise(x, y, z,
                                                                                                                                                    110, 7)
    front = (x - seat.x) * ahead.x + (y - seat.y) * ahead.y > 0.045 * k * k
    c.d = np.maximum(c.d, np.where(front, -under, -1.0)).astype("f4")  # a ragged hem
    cuffs = []
    for side in (".R", ".L"):
        (shoulder, elbow), (_, hand) = ends("lodger_arm1" + side), ends("lodger_arm2" + side)
        end = elbow.lerp(hand, 0.50)
        c.add(limb(shoulder, 0.026 * k, elbow, 0.027 * k), 0.014).add(limb(elbow, 0.027 * k, end, 0.029 * k), 0.010)
        c.add(disc(end, hand - elbow, 0.0325 * k, 0.0105 * k, 0.006), 0.002)
        c.cut(limb(elbow.lerp(hand, 0.60), 0.0190 * k, elbow.lerp(hand, 1.2), 0.026 * k), 0.003)
        cuffs.append((end, (hand - elbow).normalized()))
        knee, foot = ends("lodger_leg2" + side)
        c.cut(limb(knee.lerp(foot, 0.42), 0.0185 * k, foot, 0.026 * k), 0.003)
    c.folds(26 / k, 0.0060, 3, (1, 1, 0.35), 0.3).uneven(30 / k, 0.0045, 8)
    belt = seat.lerp(waist, 0.5) + ahead * 0.072
    collar = [belt - side_ * 0.026, waist + ahead * 0.060 - side_ * 0.044, neck + ahead * 0.016 - side_ * 0.060,
              neck - ahead * 0.046 - side_ * 0.040 + up * 0.022, neck - ahead * 0.062 + up * 0.030,
              neck - ahead * 0.046 + side_ * 0.040 + up * 0.022, neck + ahead * 0.016 + side_ * 0.060, waist + ahead * 0.060 + side_ * 0.044,
              belt + side_ * 0.022]
    c.add(rope([(*q, r * k) for q, r in zip(collar, (0.011, 0.015, 0.015, 0.014, 0.015, 0.013, 0.016, 0.013, 0.010))], 0, 4), 0.004)
    holes = 0.60 - noise(x, y, z, 30 / k, 19)
    c.d = np.maximum(c.d, -holes * 0.03).astype("f4")
    pale = along([curve(collar, 4)], 0.024 * k)

    def light(p):
        out = pale(p)
        for end, way_ in cuffs:
            q = p - np.array(end, "f4")
            out = np.maximum(out, (np.abs(q @ np.array(way_, "f4")) < 0.0125 * k) * (np.linalg.norm(q, axis=1) < 0.042 * k))
        return out

    def tartan(p):
        q = (p - np.array(l.origin, "f4")) @ np.array(l.spin, "f4") / k
        near_ = lambda v, gap, w: 1 - smoothstep(w * 0.6, w, np.abs((v / gap + 0.5) % 1 - 0.5) * gap)
        return np.maximum(near_(q[:, 0] + 0.006, 0.030, 0.0034), near_(q[:, 2] + q[:, 1] * 0.5, 0.030, 0.0034)) * (light(p) < 0.5)
    who.add(Piece("Gown", c, robe, 900, masks={"belly": light, "stripes": tartan, "flush": blots(19, 41, -0.02, 0.22), "wet": blots(15, 42, 0.0, 0.25)},
                  thin=True, grain=1,
                  only=["lodger_hips", "lodger_chest"] + [f"lodger_{n}{s}" for n in ("arm1", "arm2", "leg1") for s in (".R", ".L")]))


def slipper(l, side, drop):
    """Felt, with a fur rim and a bobble, and the toes come out in front. drop: degrees that the heel hangs down."""
    s, k = (-1 if side == ".R" else 1), l.scale
    toes = Spot(l.at["foot" + side] + l.spin @ V((s * 0.003, -0.030, 0.0)) * k, l.turn + s * 10, (-drop, 0), k)
    size = lambda *r: tuple(v * k for v in r)
    c = toes.clay((-0.040, -0.045, -0.040), (0.040, 0.070, 0.045), 0.0017)
    c.add(ball(toes(0, 0.010, 0.001), size(0.0245, 0.040, 0.0190), toes.rot()))
    c.cut(block(toes(0, 0.040, 0.026), size(0.10, 0.070, 0.052), 0.004, toes.rot()), 0.005)
    c.add(ball(toes(0, 0.012, -0.0130), size(0.0255, 0.043, 0.0070), toes.rot()), 0.004)
    fur = [toes(-0.0235, 0.006, -0.002), toes(-0.019, 0.005, 0.013), toes(0, 0.003, 0.0205), toes(0.019, 0.005, 0.013), toes(0.0235, 0.006, -0.002)]
    c.add(rope(fur, 0.0075 * k, 4), 0.002).add(ball(toes(0, -0.014, 0.0230), 0.0110 * k), 0.002)
    c.uneven(50, 0.0042, 5)
    pale = near(*[(p, 0.017 * k) for p in curve(fur, 4)], (toes(0, -0.014, 0.025), 0.022 * k))
    bone, nails = "slipper" + side, []
    toe = toes.clay((-0.035, -0.085, -0.030), (0.035, 0.010, 0.035), 0.0014)
    for x, long_, lift in ((-0.0135, 0.022, 0.004), (-0.0045, 0.031, 0.007), (0.0050, 0.027, 0.002), (0.0140, 0.017, 0.006)):
        toe.add(rope([toes(x * 0.8, -0.006, -0.002, 0.0062), toes(x * 1.15, -0.028, 0.004 + lift, 0.0056),
                      toes(x * 1.45, -0.030 - long_, 0.001 + lift, 0.0060)], 0, 4), 0.002)
        nails.append((V(toes(x * 1.45, -0.034 - long_, 0.004 + lift)), 0.0062 * k))
    who.add(Piece("Toes" + side, toe, l.skin, 110, "Skin", {"line": near(*nails), "flush": lambda p: near(*[(n, 0.016 * k) for n, _ in nails])(p) * 0.7,
                                                            "spots": lambda p: np.full(len(p), 0.5, "f4")}, bone=bone, thin=True))
    who.add(Piece("Slipper" + side, c, felt, 130, masks={"belly": lambda p: smoothstep(0.35, 0.5, pale(p)), "flush": blots(40, 6, 0.0, 0.3),
                                                         "wet": blots(30, 7, 0.0, 0.3)}, bone=bone, thin=True))
    who.bones[bone] = Bone(toes(0, -0.01, 0), toes(0, 0.04, 0), "lodger_leg2" + side, 0.03)


def white_hair(l, radii):
    """What is left of it: greasy strands behind the ears, eyebrows like old brushes, and a beard of three days."""
    rng, k = np.random.default_rng(7), l.scale
    for side, up, r in ((".R", 0.0, radii[0] * k), (".L", 0.35, radii[1] * k)):
        s, c = (-1 if side == ".R" else 1), l.at["eye" + side]
        place = lambda x, y, z: c + l.spin @ V((x * s, y, z)) * r
        brow = Clay(c - V((0.075,) * 3) * k, c + V((0.075,) * 3) * k, 0.0014)
        arc = [V(p).normalized() * (1.17 + 0.0045 * k / r) for p in ((-0.98, -0.72, 0.72), (-0.36, -0.82, 1.0 + up), (0.42, -0.70, 1.12 + up),
                                                                     (1.18, -0.28, 0.88))]  # on the lid
        brow.add(rope([(*place(*p), w * k) for p, w in zip(arc, (0.0050, 0.0074, 0.0072, 0.0042))], 0, 5))
        for p in curve(arc, 3)[1:]:
            for _ in range(2):
                way = V((rng.uniform(-0.35, 1.0), -0.45 + rng.normal(0, 0.30), rng.uniform(-0.25, 0.95)))
                brow.add(limb(place(*p), 0.0040 * k, place(*(V(p) + way * rng.uniform(0.7, 1.25))), 0.0013 * k), 0.001)
        bone = "lodger_brow" + side
        who.add(Piece("Brow" + side, brow, hair, 90, bone=bone, thin=True))
        who.bones[bone] = Bone(place(0, -0.6, 1.2), place(0, -1.4, 1.2), "lodger_head", r)
        tuft = Clay(l.at["ear" + side] - V((0.08,) * 3) * k, l.at["ear" + side] + V((0.08,) * 3) * k, 0.0016)
        for n in range(9):
            a, out = n / 8, rng.uniform(0.8, 1.15)
            root = l.point(s * (0.050 - 0.012 * a), 0.012 + 0.034 * a, 0.200 + 0.026 * math.sin(a * 3))
            tip = l.point(s * (0.074 + 0.012 * math.sin(n * 2.4)) * out, 0.030 + 0.040 * a, 0.128 + 0.040 * math.sin(n * 1.7 + 1))
            tuft.add(rope([(*root, 0.010 * k), (*(root.lerp(tip, 0.55) + V((0, 0, 0.007))), 0.0085 * k), (*tip, 0.0026 * k)], 0, 4), 0.004)
        who.add(Piece("Tuft" + side, tuft, hair, 90, bone="lodger_head", thin=True))


EYES = (0.0220, 0.0350)
lionel = Lodger(CHAIR(0, -0.080, 0.146), CHAIR.turn, sit=True, legs="crossed", hands=((-0.100, -0.092, 0.084), (0.100, -0.091, 0.088)),
                feet=((0, 0, 0), (-0.006, -0.116, -0.070)),
                eyes=EYES, lids=(0.10, 0.48), mood=-0.9, ears=0.13, nose=1.2, look=(0.14, 0.05), seed=4, tone="#c3cfb4", scale=1.15)
tinted(lionel.skin, "stubble", "#3f444c", 0.8)
tinted(lionel.skin, "stain", "#6b6a3a", 0.5)
for q in lionel.pieces:
    if q.name == "Lodger":
        chin = near((lionel.at["mouth"] + V((0, 0, -0.012)), 0.062 * lionel.scale))(q._points)
        q._write("stubble", chin * (noise(*q._points.T, 330, 3) > 0.36))
        q._write("stain", blots(24, 15, 0.0, 0.3)(q._points))
who.add(lionel.pieces)
who.bones.update(lionel.bones)
who.bones["lodger_hips"].parent = "chair"
who.light(lionel.at["head"] + V((-0.05, -0.18, 0.10)), "#ffd9a0", 1.0, 0.04)
newspaper(Spot(lionel.point(0.0, -0.166, 0.002), CHAIR.turn, (-10, 4), lionel.scale))
grip(lionel, ".R")
grip(lionel, ".L")
gown(lionel)
slipper(lionel, ".R", 34)
slipper(lionel, ".L", 0)
white_hair(lionel, EYES)

# ------------------------------------------------------------- painted light

# the others: 0.07
SHINE = {"Lodger": 0.50, "Eye": 0.45, "Lid": 0.50, "Brow": 0.45, "Tuft": 0.30, "News": 0.50, "Grip": 0.45, "Toes": 0.36, "Gown": 0.20, "Slipper": 0.22}


def lamplight(things, source, reach):
    """Painted light: what faces the source shines a little by itself, in warm light. So nobody sits in the dark, whatever the sun does."""
    done = set()
    for thing in things:
        way = np.array(source, "f4") - thing._points
        far = np.linalg.norm(way, axis=1)
        facing = smoothstep(-0.25, 0.95, (thing._normals * way).sum(1) / far)
        thing._write("lamp", facing * (1 - smoothstep(reach * 0.45, reach, far)) * (1 - 0.75 * thing._hollow))
        mat = thing.high.data.materials[0]
        s = Shader.__new__(Shader)
        s.mat, s.nt, s.bsdf = mat, mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
        if mat.name in done or s.bsdf.inputs["Emission Strength"].default_value > 0:
            continue
        done.add(mat.name)
        color = kit.Value(s, s.bsdf.inputs["Base Color"].links[0].from_socket)
        much = next((v for key, v in SHINE.items() if thing.name.startswith(key)), 0.07)
        warm = color if thing.name == "News" else s.mix(color, rgb("#ffb562"), 0.25)                                 # the ink stays black
        s.plug(s.tint(warm, s.mask("lamp") * much), s.bsdf.inputs["Emission Color"])
        s.bsdf.inputs["Emission Strength"].default_value = 1.0
        mat.cycles.emission_sampling = "NONE"


# --------------------------------------------------------- the texture layout

# how many times as many picture points for its size a part gets, by the beginning of its name. The rest gets 1.
SHARP = {"News": 3.5, "EyeLodger": 3.2, "Lodger": 2.6, "LidLodger": 2.6, "Brow": 2.0, "Tuft": 1.8, "Grip": 2.2, "Page": 1.8, "Gown": 1.7, "Toes": 1.8,
         "Slipper": 1.6, "One": 1.6, "Two": 1.6, "DoorBell": 1.5, "Cup": 1.8, "TeaGuest": 1.8, "Eye": 2.2, "Lid": 1.5, "Mother": 2.2, "Frame": 1.6,
         "Wireless": 1.7, "Dial": 1.8, "Knobs": 1.5, "Chair": 1.5, "Blanket": 1.5, "Table": 1.5, "Shade": 1.5, "Fungus": 1.4, "Teeth": 1.3,
         "Backleg": 0.75, "Frontleg": 0.9, "Drool": 0.8, "Feelers": 0.8}


def lay_flat(ob, size, angle):
    """As in creature.py, but everything gets as many picture points as people look at it: the newspaper more than the back of a toad."""
    charts, me = kit._mark_charts(ob.data, angle), ob.data
    for o in bpy.context.view_layer.objects:
        o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    own = [q.name for q in who.pieces if not hasattr(q, "mirror_of")]
    sharp = np.array([SHARP.get(max((key for key in SHARP if name.startswith(key)), key=len, default=""), 1.0) for name in own], "f4")
    owner, corners, uv = np.empty(len(me.polygons), "i4"), np.empty(len(me.polygons), "i4"), np.empty(len(me.loops) * 2, "f4")
    me.attributes["piece"].data.foreach_get("value", owner)
    me.polygons.foreach_get("loop_total", corners)
    me.uv_layers.active.data.foreach_get("uv", uv)
    me.uv_layers.active.data.foreach_set("uv", uv * np.repeat(sharp[owner], corners * 2))
    log(f"  {rescue.mend(me)} faces had no picture points, they are laid flat once more")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=4 / size, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    return charts


def unwrap(ob, size, widest):
    """The first layout in which next to nothing overlaps, or the best of three."""
    for q in who.pieces:                                                                     # the clay has done its work, and the bake needs the room
        q.clay = None
    who.clays.clear()
    lionel.clays.clear()
    tried = {}
    for angle in (widest, widest - 8, widest - 16):
        charts = lay_flat(ob, size, angle)
        tried[angle] = kit._uv_coverage(ob.data)[1]
        log(f"  {tried[angle]:.2%} overlap with charts of {angle} degrees")
        if tried[angle] < 0.0019:
            return charts
    best = min(tried, key=tried.get)
    return charts if best == angle else lay_flat(ob, size, best)


character._unwrap = unwrap

# ------------------------------------------------------------------- pictures

ROOM = V((0.04, -0.30, 0.74))
OUTSIDE = ("One", "Two", "BellArm", "DoorBell", "BellCord", "Aerial")
lamplight([q for q in who.pieces[BARE:] if q.name not in OUTSIDE], (-0.12, -0.62, 1.00), 0.95)
views = {"room": ((0.10, -1, 0.10), ROOM, 1.10), "down": ((-0.35, -1, 0.62), ROOM, 1.15), "small": ((-0.05, -1, 0.16), V(CHAIR(0, -0.1, 0.28)), 0.52),
         "three": ((0.38, -1, 0.22), V((0, -0.1, 0.78)), 1.75), "tea": ((-0.3, -1, 0.35), V(TABLE(0, 0, 0.15)), 0.45),
         "number": ((-0.2, -1, 0.05), who.lip(0.37), 0.42), "bell": ((0.4, -1, 0.05), who.lip(0.80), 0.42)}
who.finish("gob_mo", more_views=views, card_from=(0.30, -1, 0.16), widest=57)
