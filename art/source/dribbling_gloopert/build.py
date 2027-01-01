"""Gloopert, a Dribbling who sells things. His face has slid out of his collar and halfway down, his jacket even further, and one of his
eyes came off: he holds it out in his left hand to look his customers straight in the face. An ice bucket keeps the rest of him cool."""
import sys
from pathlib import Path

from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from dribblings import *

kit.reset()


# ------------------------------------------------------------------- colours

def blister(name):
    """A sac full of pus: sore where it grows out of the skin, yellow on top (mask "ripe"), wet, and lit from inside."""
    s = Shader(name)
    ripe = s.mask("ripe")
    c = s.mix(s.mix(rgb("#8a2416"), rgb("#ff9420"), ripe.step(0.0, 0.40)), rgb("#ffe250"), ripe.step(0.35, 0.85))
    return s.done(c, rough=0.10, emit=c, strength=0.5)


def checked(name, color, light, dark, stripe, thin, rough=0.9, strong=0.72):
    """Cloth with a check: the masks "warp" and "weft" are its broad stripes, "pin" the thin ones, "soaked" is where slime has run over it."""
    s = Shader(name)
    broad, fine, mottle = s.dabs(26, (0.45, 1, 1), 0.3), s.dabs(70, (0.4, 1, 1), 0.25), s.noise(7, 4, 0.55)
    up = s.node("ShaderNodeSeparateXYZ", [s.node("ShaderNodeNewGeometry", output="Normal")], output=2) * 0.5 + 0.5
    tone = (broad * 0.14 + fine * 0.10 + mottle * 0.7 - 0.47) * 1.0 + 0.5 + (up - 0.5) * 0.3
    c = s.mix(s.mix(rgb(dark), rgb(color), tone.step(0.0, 0.45)), rgb(light), tone.step(0.5, 1.0) * 0.7)
    for key, paint_, much in (("warp", stripe, strong), ("weft", stripe, strong), ("pin", thin, 0.85)):
        c = s.mix(c, s.mix(rgb(shift(paint_, -0.3)), rgb(paint_), tone.step(0.1, 0.7)), s.mask(key) * (fine * 0.3 + 0.7) * much)
    soaked = s.mask("soaked") * (mottle * 1.2 + 0.25)
    c = s.mix(c, rgb("#3f4a10"), soaked * 0.72)
    hollow = s.cavity()
    c = s.mix(c, rgb(shift(light, 0.2)), s.edges() * fine.step(0.05, 0.6) * 0.5)
    c = s.mix(c, rgb(shift(dark, -0.45)), hollow * 0.7)
    c = s.mix(c, rgb("#efe0b8"), s.mask("thread") * 0.9)
    return s.done(c, rough=fine * 0.1 + rough - 0.05 - soaked * 0.5, height=broad * 0.5 + fine * 0.5, depth=0.0008)


tweed = checked("Tweed", "#d08c12", "#e6a825", "#8f5a10", stripe="#5a2210", thin="#fbe2a0", strong=0.9)
silk = checked("Silk", "#5a2fa8", "#7c4fd0", "#27135a", stripe="#ffc21f", thin="#ffc21f", rough=0.42, strong=1.0)
shirt = fabric("Shirt", "#d9cf9c", light="#f1e9c0", dark="#77713a", accent="#76852a", rough=0.6, dab=24, weave=900, amount=0.6, contrast=1.3)
steel = fabric("Steel", "#8f9c98", light="#d5dfd6", dark="#3d4a44", accent="#8a4a1c", rough=0.36, dab=22, weave=0, wear=1.0, metal=0.6,
               amount=0.62, relief=0.0008, thread="#1f6fb0", contrast=0.8)
wire = fabric("Wire", "#6d7b83", light="#c9d4d8", dark="#2e3a40", rough=0.4, dab=40, weave=0, metal=0.8)
wood = fabric("Wood", "#a8642c", light="#d99b58", dark="#5c3315", rough=0.6, dab=36, weave=0, contrast=1.0)
leather = fabric("Leather", "#5f2c1a", light="#8f4f2c", dark="#2e150d", rough=0.5, dab=30, weave=0, wear=0.9, contrast=0.9)
brass = fabric("Brass", "#dca233", light="#ffe7a0", dark="#7a5218", rough=0.28, dab=50, weave=0, wear=1.0, metal=0.7, relief=0.0004, contrast=0.8)
rubber = fabric("Rubber", "#e0452f", light="#ff8a5c", dark="#7a1c16", rough=0.5, dab=40, weave=0, contrast=1.2)
paper = fabric("Paper", "#d9cf9a", light="#f3ecc8", dark="#8d8344", accent="#6f7a20", amount=0.6, rough=0.4, dab=30, weave=0, thread="#d8326a", contrast=0.8)
gold_ = fabric("Gold", "#ffc22e", light="#fff0b4", dark="#c07a14", rough=0.2, dab=40, weave=0, metal=0.25, contrast=0.7)
satin = fabric("Satin", "#5e2513", light="#93452a", dark="#2c0f08", rough=0.6, dab=30, weave=900, contrast=0.8)
enamel = flesh("Enamel", "#dcc468", light="#f6eab0", dark="#86602a", flush="#5a3012", rough=0.16, dab=50, pores=0.0001, contrast=1.2)
organ = flesh("Organ", "#e2336f", light="#ff8fae", dark="#6a0f38", flush="#ff5a3c", rough=0.14, dab=34, contrast=1.3)
slime = flesh("Slime", "#dff06a", light="#fbffc8", dark="#8fbf3a", rough=0.10, dab=30, contrast=0.8)
pus = blister("Pus")
nerve = flesh("Nerve", "#e0487a", light="#ffa9b4", dark="#6b1a4a", flush="#7a3a96", rough=0.16, dab=40, contrast=1.2)
ice = flesh("Ice", "#a9dcd8", light="#effffa", dark="#4f979c", flush="#e9fff4", rough=0.10, dab=34, contrast=1.3, pores=0.0003)

# --------------------------------------------------------------------- cloth


class Cloth:
    """Clay made of sheets. It remembers where on its sheet each point is, so that a pattern follows the cloth round every fold."""

    def __init__(self, low, high, voxel, thick):
        self.clay = Clay(low, high, voxel)
        self.thick = max(thick, self.clay.voxel * 1.8)
        self.spots, self.places, self.tree, self.last = [], [], None, (None, None)

    def sheet(self, fn, nu, nv, size, closed=False, turned=0.0, melt=0.002, thick=None):
        """fn(u, v) gives a point for u and v from 0 to 1. size: how many metres of cloth that is. turned: degrees of the pattern on it."""
        ob = kit.sheet("Sheet", fn, nu, nv, steel, thick=thick or self.thick, closed=closed)
        self.clay.add_mesh(ob, melt)
        bpy.data.objects.remove(ob)
        grid = np.array([[fn(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], "f4")
        a, b = np.meshgrid(np.linspace(0, nu, nu * 4 + 1), np.linspace(0, nv, nv * 4 + 1))
        i, j = np.minimum(a.astype(int), nu - 1), np.minimum(b.astype(int), nv - 1)
        f, g = (a - i)[..., None], (b - j)[..., None]
        points = (grid[j, i] * (1 - f) + grid[j, i + 1] * f) * (1 - g) + (grid[j + 1, i] * (1 - f) + grid[j + 1, i + 1] * f) * g
        x, y, c, s = a / nu * size[0], b / nv * size[1], math.cos(math.radians(turned)), math.sin(math.radians(turned))
        self.spots.append(points.reshape(-1, 3))
        self.places.append(np.stack((x * c - y * s, x * s + y * c), -1).reshape(-1, 2))
        return self

    def place(self, p):
        """Metres across and along the cloth for points."""
        if self.last[0] is not p:
            if not self.tree:
                spots, self.places = np.concatenate(self.spots), np.concatenate(self.places)
                self.tree = KDTree(len(spots))
                for k, q in enumerate(spots):
                    self.tree.insert(q, k)
                self.tree.balance()
            self.last = p, self.places[[self.tree.find(q)[1] for q in p]].T
        return self.last[1]


def bands(x, every, wide, soft=0.0022):
    return 1 - smoothstep(wide / 2 - soft, wide / 2 + soft, np.abs((x / every) % 1 - 0.5) * every)


def check(cloth, every=0.104):
    """The masks of a loud check."""
    across, along_ = (lambda p: cloth.place(p)[0]), (lambda p: cloth.place(p)[1])
    return {"warp": lambda p: bands(across(p), every, every * 0.34), "weft": lambda p: bands(along_(p), every, every * 0.34),
            "pin": lambda p: np.maximum(bands(across(p) + every / 2, every, 0.0075), bands(along_(p) + every / 2, every, 0.0075))}


class Form:
    """The body as cloth feels it: without its drips, as a radius for each angle and height."""

    def __init__(self, who, low=0.06, high=1.16, rows=24, columns=40):
        self.low, self.high, self.rows, self.columns = low, high, rows, columns
        self.holds = who._body_weights                                           # clothes move like the skin below them
        points = np.array([[who.skin(360 * k / columns, z) for k in range(columns)] for z in np.linspace(low, high, rows)], "f4")
        self.middle = points.mean(1)
        r = np.linalg.norm((points - self.middle[:, None])[..., :2], axis=2)
        r = np.max([np.roll(r, k, 1) for k in (-1, 0, 1)], 0)
        for _ in range(2):
            r = (np.roll(r, 1, 1) + r * 2 + np.roll(r, -1, 1)) / 4
            r[1:-1] = (r[:-2] + r[1:-1] * 2 + r[2:]) / 4
        self.r = r

    def at(self, angle, z, lift=0.0):
        row = min(max((z - self.low) / (self.high - self.low), 0), 1) * (self.rows - 1)
        col = angle / 360 * self.columns
        i, j = min(int(row), self.rows - 2), math.floor(col)
        f, g = row - i, col - j
        r = [self.r[i + k][j % self.columns] * (1 - g) + self.r[i + k][(j + 1) % self.columns] * g for k in (0, 1)]
        m = self.middle[i] * (1 - f) + self.middle[i + 1] * f
        far = r[0] * (1 - f) + r[1] * f + lift
        return V((m[0] + math.sin(math.radians(angle)) * far, m[1] - math.cos(math.radians(angle)) * far, z))

    def inside(self, p):
        """A point in the middle of the body at the height of p."""
        row = min(max((p[2] - self.low) / (self.high - self.low), 0), 1) * (self.rows - 1)
        i = min(int(row), self.rows - 2)
        m = self.middle[i] * (1 - row + i) + self.middle[i + 1] * (row - i)
        return (m[0], m[1], p[2])


def pulled(base, *spots):
    """Weights like base, but round each spot (bone, point, radius, how strongly) that bone pulls at them."""
    def weights(p):
        out = {n: np.array(w, "f4") for n, w in base(p).items()}
        for bone, at, radius, most in spots:
            s = most * (1 - smoothstep(0.3, 1.0, np.linalg.norm(p - np.array(at, "f4"), axis=1) / radius))
            out = {n: w * (1 - s) for n, w in out.items()}
            out[bone] = out.get(bone, 0) + s
        return out
    return weights


def hanging(who, names, start, reach):
    """Weights of what hangs on him: at its start it moves like the skin there, further on like its own bones."""
    def weights(p):
        own, order = share(p, who.bones, names)
        s = smoothstep(0.0, reach, np.linalg.norm(p - np.array(start, "f4"), axis=1))
        return {**{n: w * (1 - s) for n, w in who._body_weights(p).items()}, **{n: own[:, i] * s for i, n in enumerate(order)}}
    return weights


def wobble(a, seed, scale=1.0):
    """Noise from about -1 to 1 for an angle round the body."""
    x, y = math.cos(math.radians(a)) * scale + 7, math.sin(math.radians(a)) * scale + 3
    return float(noise(np.float32(x), np.float32(y), np.float32(0.5), 1.7, seed))


# --------------------------------------------------------- bucket and its ice


def bucket(place, lean, spin):
    """An ice bucket upside down. Returns its pieces, the two ends of the handle and the handle's lowest point."""
    frame = Matrix.Translation(place) @ Matrix.Rotation(math.radians(lean[1]), 4, "Y") @ Matrix.Rotation(math.radians(lean[0]), 4, "X") \
        @ Matrix.Rotation(math.radians(spin), 4, "Z")
    at, up = (lambda x, y, z: frame @ V((x, y, z))), frame.to_3x3() @ V((0, 0, 1))
    wide, narrow, tall = 0.205, 0.150, 0.310
    radius = lambda z: wide + (narrow - wide) * z / tall
    tin = Clay(V(place) - V((0.30, 0.30, 0.12)), V(place) + V((0.30, 0.30, 0.42)), 0.0028)
    tin.add(limb(at(0, 0, -0.06), radius(-0.06), at(0, 0, tall + 0.06), radius(tall + 0.06)))
    tin.cut(half_space(at(0, 0, tall), -up), 0.010).cut(half_space(at(0, 0, 0), up), 0.002)
    tin.add(ring(at(0, 0, tall - 0.006), up, narrow + 0.001, 0.0075, 40), 0.004).cut(disc(at(0, 0, tall + 0.006), up, narrow - 0.012, 0.016, 0.006), 0.004)
    for z, thick in ((0.052, 0.0060), (0.072, 0.0060), (0.262, 0.0060)):
        tin.add(ring(at(0, 0, z), up, radius(z) + 0.001, thick, 40), 0.005)
    on = lambda a, z, out=0.0: at((radius(z) + out) * math.sin(a), -(radius(z) + out) * math.cos(a), z)
    flake = []
    for k in range(6):                                                           # the sign on it: a snowflake
        way = V((math.sin(k * math.pi / 3 + 0.1), math.cos(k * math.pi / 3 + 0.1)))
        side = V((-way.y, way.x))
        spot = lambda q: on(q.x / 0.170 - 0.10, 0.170 + q.y, 0.001)
        flake.append([spot(way * s) for s in (0.004, 0.036, 0.068)])
        flake += [[spot(way * 0.036), spot(way * 0.056 + side * s * 0.022)] for s in (-1, 1)]
    for line in flake:
        tin.add(rope(line, 0.0062, 2), 0.003)
    for a, z, deep, r in ((1.15, 0.20, 0.028, 0.12), (-1.25, 0.15, 0.024, 0.10), (2.6, 0.17, 0.026, 0.12), (-2.3, 0.24, 0.02, 0.08)):
        tin.cut(ball(on(a, z, r - deep), r), 0.014)                                # dents
    hollow = both(limb(at(0, 0, -0.05), wide - 0.012, at(0, 0, 0.05), wide - 0.020), half_space(at(0, 0, 0.026), up))
    tin.add(ring(at(0, 0, 0.005), up, wide + 0.004, 0.0105, 44), 0.004).cut(hollow, 0.003).uneven(7, 0.007, 4, 1)
    ears = [at(s * (wide + 0.012), 0, 0.024) for s in (-1, 1)]
    for s, p in zip((-1, 1), ears):
        tin.add(block(at(s * (wide + 0.003), 0, 0.034), (0.03, 0.046, 0.052), 0.012), 0.004).add(ball(p, 0.012), 0.004)
    goo = Clay(V(place) - V((0.30, 0.30, 0.06)), V(place) + V((0.30, 0.30, 0.44)), 0.0030)
    goo.add(ball(at(0.02, -0.01, tall - 0.004), (narrow * 0.98, narrow * 0.95, 0.030), (lean[0], lean[1], 0)), 0.01)
    for a, long, fat in ((-0.95, 0.20, 0.0125), (-0.55, 0.09, 0.0100), (0.25, 0.055, 0.0085), (0.62, 0.17, 0.0130), (1.15, 0.26, 0.0105), (2.1, 0.15, 0.0120),
                         (2.9, 0.22, 0.0125), (-2.2, 0.12, 0.0110)):
        line = [at(narrow * 0.7 * math.sin(a), -narrow * 0.7 * math.cos(a), tall + 0.010), on(a, tall - 0.004, 0.004)]
        line += [on(a + 0.05 * math.sin(q * 5 + a), tall - long * q, 0.003) for q in (0.35, 0.7, 1.0)]
        goo.add(run(line, fat, fat * 1.9), 0.016)
    goo.uneven(16, 0.005, 8)
    pieces = [Piece("Bucket", tin, steel, 950, masks={"thread": along(flake, 0.0095)}, bone="bucket", thin=True, under=[(goo, 0.005)]),
              Piece("BucketSlime", goo, slime, 420, "Skin", bone="bucket", under=[(tin, 0.004)])]
    fall = math.radians(15)                                                       # the handle is rusted stiff
    arc = [at(0.220 * math.cos(a), -0.240 * math.sin(a) * math.cos(fall), 0.024 + 0.240 * math.sin(a) * math.sin(fall)) for a in np.linspace(math.pi, 0, 25)]
    lows, highs = np.min(arc, 0) - 0.03, np.max(arc, 0) + 0.03
    rod, axle = Clay(lows, highs, 0.0022), frame.to_3x3() @ V((1, 0, 0))
    rod.add(rope([ears[0], *arc[1:-1], ears[1]], 0.0060, 2)).add(ring(ears[0], axle, 0.012, 0.005, 12)).add(ring(ears[1], axle, 0.012, 0.005, 12))
    grip = Clay(lows, highs, 0.0022)
    grip.add(rope([(*arc[10], 0.0125), (*arc[11], 0.0170), (*arc[12], 0.0165), (*arc[13], 0.0170), (*arc[14], 0.0125)], 0, 3))
    for k in (11, 12, 13):
        grip.cut(ring(arc[k], arc[k + 1] - arc[k - 1], 0.0175, 0.0018, 16), 0.003)
    pieces += [Piece("Handle", rod, wire, 200, bone="handle", thin=True), Piece("Grip", grip, wood, 130, bone="handle", thin=True)]
    return pieces, ears, arc[12]


def cube(name, place, size, rot, seed=0, inside=0, **held):
    """An ice cube that has started to melt. inside: what got frozen into it. 1 is the end of a tentacle that still looks out, 2 a row of teeth."""
    p, rng, m = V(place), np.random.default_rng(seed), turn(rot)
    x, y, z = (V(m[:, i]) * size for i in range(3))                              # its own axes, as long as the cube is wide
    lump = Clay(p - V((size,) * 3), p + V((size,) * 3), 0.0022)
    lump.add(block(p, (size, size * rng.uniform(0.80, 0.96), size * rng.uniform(0.72, 0.92)), size * 0.20, rot))
    for side in (x, y, z):
        for s in (-1, 1):
            lump.cut(ball(p + side * s * 1.88, size * 1.44), size * 0.14)        # hollow sides
    if p.z < 0.10:
        lump.add(ball((p.x, p.y, p.z - size * 0.42), (size * 0.78, size * 0.70, size * 0.16)), size * 0.22)      # its own little puddle
    crack = [p + x * q + z * 0.1 * math.sin(q * 9 + seed) - y * 0.5 for q in np.linspace(-0.4, 0.4, 7)]
    lump.uneven(15, 0.011, seed).carve([crack], 0.0016, 0.004)
    shade = near((p - y * 0.4, size * 0.42), (p + z * 0.4, size * 0.36))
    masks = {"flush": near((p, size * 0.62)), "deep": lambda q: shade(q) * (0.55 if inside else 0.0)}
    pieces = [Piece(name, lump, ice, 80, "Skin", masks, thin=True, **held)]
    if inside:
        bit = Clay(p - V((size * 1.5,) * 3), p + V((size * 1.5,) * 3), 0.0022)
    if inside == 1:
        line = ((0.0, 0.0, 0.15), (0.05, 0.45, 0.14), (0.20, 0.85, 0.11), (0.48, 1.08, 0.085), (0.72, 0.92, 0.065), (0.62, 0.72, 0.05))
        bit.add(rope([(*(p + x * a + z * h), size * r) for a, h, r in line], 0, 4))
    if inside == 2:
        bit.add(rope([p + x * a - y * 0.2 + z * 0.36 for a in (-0.3, 0.0, 0.3)], size * 0.10, 3))
        for a in np.linspace(-0.32, 0.32, 5):
            bit.add(limb(p + x * a - y * 0.2 + z * 0.36, size * 0.085, p + x * a * 1.1 - y * 0.25 + z * rng.uniform(0.62, 0.80), size * 0.035), 0.001)
    return pieces + ([Piece(name + "Inside", bit, nerve if inside == 1 else enamel, 110, "Skin", thin=True, **held)] if inside else [])


# -------------------------------------------------------------- collar and tie


def collar(form, z, lean):
    """The collar of a shirt that is long gone, where his neck used to be."""
    cloth = Cloth((-0.32, -0.36, z - 0.15), (0.38, 0.30, z + 0.13), 0.003, 0.007)
    level = lambda a: z + lean * math.sin(math.radians(a)) + 0.006 * wobble(a, 3, 2)

    def stand(u, v):
        a = 7 + 346 * u
        return form.at(a, level(a) + 0.030 * (1 - 2 * v), 0.006 + 0.010 * (1 - v))

    def wing(u, v):
        a = 7 + 346 * u
        front = max(smoothstep(52, 12, a), smoothstep(308, 348, a))                  # two points at the front
        drop = (0.050 + 0.062 * float(front)) * v
        return form.at(a - 0.0 * v, level(a) + 0.034 - drop, 0.020 + 0.016 * math.sin(v * 2.4) + 0.010 * v * float(front) + 0.003 * wobble(a, 5, 4))
    cloth.sheet(stand, 90, 6, (1, 0.06)).sheet(wing, 90, 10, (1, 0.07))
    return [Piece("Collar", cloth.clay, shirt, 420, weights=form.holds, thin=True)], cloth.clay


def tie(form, knot, top, end):
    """A loud tie. The face has slid down over its middle, so that only the knot and the end look out of the wax.
    top, end: lines of points from above to below."""
    def strip(line, wide, lift):
        path = curve(line, 6)

        def fn(u, v):
            s = v * (len(path) - 1)
            i = min(int(s), len(path) - 2)
            p, q = path[i], path[i + 1]
            here, way = V(p + (q - p) * (s - i)), V(q - p).normalized()
            out = (here - V(form.inside(here))).normalized()
            side = way.cross(out).normalized()
            w = wide(v)
            return here + side * (u - 0.5) * w + out * (lift + 0.010 * math.cos((u - 0.5) * math.pi) + 0.004 * math.sin(v * 9 + u * 2))
        return fn
    pieces = []
    for name, line, wide, lift in (("TieTop", top, lambda v: 0.055 + 0.040 * v, 0.006),
                                   ("TieEnd", end, lambda v: (0.095 + 0.045 * v) * min(1, (1.0 - v) * 6 + 0.10), 0.010)):
        pts = np.array([p[:3] for p in line], "f4")
        cloth = Cloth(pts.min(0) - 0.10, pts.max(0) + 0.10, 0.0028, 0.008)
        long_ = float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
        cloth.sheet(strip(line, wide, lift), 14, 40, (0.09, long_), turned=40)
        if name == "TieTop":
            p = V(knot)
            cloth.clay.add(ball(p, (0.052, 0.034, 0.044)), 0.012).cut(half_space(p + V((0, 0, 0.036)), (0, 0, -1)), 0.012)
            cloth.clay.folds(40, 0.004, 2, (1, 1, 0.4), where=lambda x, y, z: np.exp(-((z - p.z) / 0.04) ** 2))
        pieces.append(Piece(name, cloth.clay, silk, 240, masks={"warp": lambda p, c=cloth: bands(c.place(p)[0], 0.044, 0.015)}, thin=True,
                            **({"weights": form.holds} if name == "TieTop" else {"only": ["body2", "tie1", "tie2"]})))
    return pieces


# --------------------------------------------------------- jacket, belt, rubber

BELT = 0.262


def jacket(form):
    """It has slid down to his hips. The sleeves are empty."""
    cloth = Cloth((-0.58, -0.58, 0.01), (0.58, 0.58, 0.62), 0.0042, 0.010)
    top = lambda a: 0.440 - 0.050 * math.cos(math.radians(a)) + 0.016 * math.sin(math.radians(a * 2 + 40)) + 0.016 * wobble(a, 11, 3)

    def shell(u, v, out=0.0):
        a = 20 + 10 * v + (316 - 22 * v) * u
        z = top(a) + (0.095 + 0.018 * wobble(a, 12, 2) - top(a)) * v
        pinch = math.exp(-((z - BELT - 0.01 * math.sin(math.radians(a))) / 0.034) ** 2)
        drape = (0.006 + 0.030 * max(v, 0.0) ** 1.5) * math.sin(math.radians(a * 9) + 2.2 * math.sin(math.radians(a * 2))) * (1 - pinch)
        crumple = 0.016 * float(noise(np.float32(a * 0.05), np.float32(z * 1.6), np.float32(0), 6.0, 15)) * (1 - pinch)
        return form.at(a, z, 0.020 + 0.034 * (1 - pinch) + drape + crumple + out)

    def turned_collar(u, v):
        p = shell(0.22 + 0.78 * u, 0)
        a = math.degrees(math.atan2(p.x - form.middle[8][0], -(p.y - form.middle[8][1])))
        return form.at(a, p.z + 0.010 - (0.060 + 0.012 * wobble(a, 17, 3)) * v, 0.060 + 0.026 * math.sin(v * 2.7) + 0.010 * wobble(a, 16, 5))

    cloth.sheet(shell, 180, 30, (2.05, 0.38)).sheet(turned_collar, 120, 8, (1.6, 0.07), turned=12)
    lining = Cloth((-0.58, -0.58, 0.01), (0.58, 0.58, 0.62), 0.006, 0.016)       # hides the faces on the inside
    lining.sheet(lambda u, v: shell(0.05 + 0.90 * u, 0.10 + 0.82 * v, -0.0105), 120, 18, (1, 1))
    pocket = lambda u, v: shell(0.885 + 0.062 * u, 0.60 + 0.15 * v - 0.02 * u, 0.012 + 0.012 * math.sin(v * 2.6))
    cloth.sheet(pocket, 16, 10, (0.13, 0.055), turned=8)
    seam = [shell(0.012, v, 0.008) for v in np.linspace(0.5, 0.97, 12)] + [shell(u, 0.965, 0.008) for u in np.linspace(0.012, 0.988, 70)]
    masks = {**check(cloth), "thread": along([seam], 0.0022)}
    pieces = [Piece("Jacket", cloth.clay, tweed, 2400, masks=masks, weights=form.holds, thin=True, under=[(lining.clay, 0.0005)])]
    for name, side in (("L", 1), ("R", -1)):
        def lapel(u, v, out=0.0):
            wide = (0.085 + 0.24 * v if v < 0.28 else 0.152 * (1 - (v - 0.28) / 0.72) ** 0.8 + 0.006) * (1.0 if side > 0 else 0.9)
            far = math.degrees(wide * u / 0.32) / 302
            return shell(far if side > 0 else 1 - far, 0.46 * v + 0.06 * u * (1 - v) - 0.03 * (1 - v), 0.011 + 0.034 * math.sin(u * 2.3) * (1 - 0.6 * v) + out)
        grid = np.array([tuple(lapel(u, v)) for u in (0, 0.5, 1) for v in np.linspace(0, 1, 8)], "f4").reshape(-1, 3)
        flap = Cloth(grid.min(0) - 0.04, grid.max(0) + 0.04, 0.0028, 0.009)
        flap.sheet(lapel, 16, 34, (0.15, 0.2))
        stitches = [lapel(0.88, v, 0.005) for v in np.linspace(0.06, 0.92, 30)]
        pieces.append(Piece("Lapel" + name, flap.clay, satin, 240, masks={"thread": along([stitches], 0.0022)}, weights=form.holds, thin=True))
    return pieces, cloth.clay


def sleeve(who, name, path, seed):
    """An empty sleeve along a path of (x, y, z, radius), open at its end."""
    line = curve(path, 8)
    cloth = Cloth(line[:, :3].min(0) - 0.11, line[:, :3].max(0) + 0.11, 0.0032, 0.009)

    def fn(u, v, out=0.0):
        s = v * (len(line) - 1)
        i = min(int(s), len(line) - 2)
        p = line[i] + (line[i + 1] - line[i]) * (s - i)
        way = V(line[min(i + 2, len(line) - 1), :3] - line[max(i - 1, 0), :3]).normalized()
        side = way.cross(V((0, 0, 1)) if abs(way.z) < 0.85 else V((0, -1, 0))).normalized()
        up = side.cross(way)
        a = math.tau * u
        creases = 0.085 * math.sin(v * 31 + 2.6 * math.sin(a + seed) + 1.5 * math.sin(v * 9)) * (1 - v * 0.7)
        r = p[3] * (1 + creases + 0.13 * wobble(u * 360 + v * 90, seed, 2)) + out
        return V(p[:3]) + side * math.cos(a) * r * 1.15 + up * math.sin(a) * r * 0.80
    long_ = float(np.linalg.norm(np.diff(line[:, :3], axis=0), axis=1).sum())
    cloth.sheet(fn, 36, 44, (0.37, long_), closed=True)
    lining = Cloth(line[:, :3].min(0) - 0.11, line[:, :3].max(0) + 0.11, 0.0050, 0.015)
    lining.sheet(lambda u, v: fn(u, v * 0.84, -0.0105), 36, 36, (1, 1), closed=True)
    cloth.clay.cut(half_space((0, 0, 0.006), (0, 0, 1)), 0.003)
    hem = [fn(u, 0.93) for u in np.linspace(0, 1, 30)]
    bones = chain("sleeve" + name, [p[:3] for p in path[::2]], "body2", 0.07)
    who.bones.update(bones)
    who.add(Piece("Sleeve" + name, cloth.clay, tweed, 560, masks={**check(cloth), "thread": along([hem], 0.0035)},
                  weights=hanging(who, list(bones), path[0][:3], 0.16), thin=True, under=[(lining.clay, 0.0005)]))


def belt(form, buckle_at=-9):
    """What keeps the jacket, and him, together."""
    level = lambda a: BELT + 0.012 * math.sin(math.radians(a))
    cloth = Cloth((-0.50, -0.50, BELT - 0.19), (0.50, 0.50, BELT + 0.09), 0.0036, 0.011)

    def over(a):
        a = (a + 180) % 360 - 180
        return 0.017 + 0.020 * float(smoothstep(14, 26, abs(a + (4 if a < 0 else -4))))

    def strap(u, v):
        a = 360 * u
        return form.at(a, level(a) + 0.025 * (1 - 2 * v), over(a) + 0.004 * wobble(a, 21, 5))

    def rest(u, v):                                                              # the end that is left over, since he got thinner
        a = buckle_at + 30 * u
        return form.at(a, level(a) - 0.15 * u ** 1.6 + 0.023 * (1 - 2 * v) * (1 - max(0, u - 0.9) * 6), over(a) + 0.014 + 0.020 * math.sin(u * 3.0))
    cloth.sheet(strap, 120, 6, (2.0, 0.05), closed=True).sheet(rest, 30, 6, (0.2, 0.05))
    holes = [rest(u, 0.5) for u in (0.35, 0.5, 0.65, 0.8)]
    for p in holes:
        cloth.clay.cut(ball(p, 0.0065), 0.002)
    lines = [[strap(u, v) + (strap(u, v) - V(form.inside(strap(u, v)))).normalized() * 0.006 for u in np.linspace(0, 1, 90)] for v in (0.10, 0.90)]
    pieces = [Piece("Belt", cloth.clay, leather, 420, masks={"thread": along(lines, 0.0026)}, weights=form.holds, thin=True)]
    p = form.at(buckle_at, level(buckle_at), over(buckle_at) + 0.014)
    frame = Clay(p - V((0.08, 0.08, 0.08)), p + V((0.08, 0.08, 0.08)), 0.0022)
    frame.add(block(p, (0.092, 0.016, 0.082), 0.007, (-4, 7, buckle_at))).cut(block(p, (0.056, 0.05, 0.048), 0.006, (-4, 7, buckle_at)), 0.003)
    way = V((math.cos(math.radians(buckle_at)), math.sin(math.radians(buckle_at)), 0))
    frame.add(limb(p - way * 0.036 + V((0, -0.010, 0)), 0.0065, p + way * 0.036 + V((0, -0.013, 0.004)), 0.0055), 0.002)
    pieces.append(Piece("Buckle", frame, brass, 150, weights=form.holds, thin=True))
    return pieces


def wax_over(clays, form, runs, low, high, rolls=(), tie_at=0.58):
    """Wax that has run down over his clothes. runs: (angle, from height, to height, radius, how far it wanders sideways)."""
    wax_ = Clay(low, high, 0.0036)
    wax_.add(rope([form.at(a, tie_at, -0.03) for a in range(0, 360, 15)], 0.016, 1, True))      # holds the runs together, inside the body
    ends = []
    for k, (angle, start, stop, r, drift) in enumerate(runs):
        steps = max(4, int((start - stop) / 0.05))
        line = [form.at(angle + drift * t + 2.5 * math.sin(t * 5 + k), start + (stop - start) * t, 0.05) for t in np.linspace(0, 1, steps)]
        path = [form.at(angle, tie_at, -0.03), *onto(clays, line, form.inside, 0.0, 3)]
        wax_.add(run(path, r * 1.15, r * 1.75), 0.022)
        ends.append((path[-1], r * 2.2))
    for angle, z, wide, r in rolls:
        line = [form.at(angle + d, z + 0.012 * math.sin(d * 0.15), 0.05) for d in np.linspace(-wide, wide, 9)]
        path = onto(clays, line, form.inside, -0.004, 2)
        wax_.add(rope([(*p, r * (0.55 + 0.45 * math.sin(math.pi * t))) for p, t in zip(path, np.linspace(0, 1, len(path)))], 0, 1), 0.03)
        for d in (-wide * 0.5, wide * 0.4):
            wax_.add(rope([form.at(angle + d, tie_at, -0.03), (*form.at(angle + d, z + 0.03, 0.03),)], r * 0.9, 2), 0.03)
    return wax_.uneven(14, 0.006, 31), ends


# ------------------------------------------------------------------- the eye


def string(line):
    """The nerve of the eye: three wet strands that wind round each other. line: (x, y, z, radius) from the socket to the eye."""
    path = curve(line, 10)
    goo = Clay(path[:, :3].min(0) - 0.13, path[:, :3].max(0) + 0.06, 0.0028)
    strands = [[], [], []]
    for i, (x, y, z, r) in enumerate(path):
        way = V(path[min(i + 1, len(path) - 1)][:3] - path[max(i - 1, 0)][:3]).normalized()
        side = way.cross(V((0, 0, 1))).normalized()
        up = side.cross(way)
        for j, strand in enumerate(strands):
            a = i * 0.50 + j * math.tau / 3
            strand.append((*(V((x, y, z)) + (side * math.cos(a) + up * math.sin(a)) * r * 0.62), r * (0.62 + 0.10 * math.sin(i * 1.3 + j * 2))))
    for strand in strands:
        goo.add(rope(strand, 0, 1), 0.0015)
    for i, j, far in ((9, 0, 0.050), (16, 1, 0.065), (23, 2, 0.045), (31, 0, 0.060), (38, 1, 0.040)):       # torn side branches
        p = V(strands[j][i][:3])
        goo.add(run([p, p + V((0.008 * (-1) ** i, -0.014, -far * 0.45)), p + V((0.014 * (-1) ** i, -0.012, -far))], 0.0045, 0.0085), 0.005)
    along_ = path[:, :3]

    def weights(p):
        t = np.array([np.argmin(np.sum((along_ - q) ** 2, axis=1)) for q in p]) / (len(along_) - 1)
        t = np.interp(t, (0.04, 0.92), (0, 1))
        return {"face": (1 - t) ** 2, "nerve": 2 * t * (1 - t), "held": t * t}
    return goo, weights, {"flush": along([strands[1]], 0.0105)}


# ------------------------------------------------------------------ the grin


def grin(who, counts=(12, 10), gold=4):
    """Too many teeth, none of them straight, and one of them is gold."""
    rng, k, pieces = np.random.default_rng(12), who.size, []
    edge = np.array([tuple(who.lip(t, up)) for t in np.linspace(-1, 1, 9) for up in (1, -1)], "f4")
    for up, count, share_, bone in ((1, counts[0], 0.66, "face"), (-1, counts[1], 0.56, "jaw")):
        low, high = edge.min(0) - 0.07, edge.max(0) + 0.07
        row, gum = Clay(low, high, 0.0021), Clay(low, high, 0.0024)
        places, roots = np.linspace(-0.95, 0.95, count + 1) + rng.uniform(-0.025, 0.025, count + 1), []
        for i in range(count):
            a, b = who.lip(places[i], up, -0.014 * k), who.lip(places[i + 1], up, -0.014 * k)
            middle = (places[i] + places[i + 1]) / 2
            gap = (who.lip(middle, 1) - who.lip(middle, -1)).length
            way = b - a
            long = gap * share_ * rng.choice((0.55, 0.85, 1.0, 1.25)) * rng.uniform(0.9, 1.1)
            lean = who.across * rng.uniform(-0.30, 0.30) * (2.6 if i % 5 == 3 else 1) + who.out * rng.uniform(-0.05, 0.30)
            if i == (7 if up > 0 else 2):                                        # fallen out
                continue
            root, fat = (a + b) / 2 + who.up * up * 0.016 * k, way.length * rng.uniform(0.40, 0.56)
            tip = (a + b) / 2 - who.up * up * long + lean * long
            roots.append((root + (tip - root) * 0.42, 0.030 * k))
            tooth = limb(root, fat, tip, fat * rng.choice((0.30, 0.62, 0.80)))
            if up > 0 and i == gold:
                one = Clay(root - V((0.07, 0.07, 0.15)), root + V((0.07, 0.07, 0.06)), 0.0019)
                pieces.append(Piece("GoldTooth", one.add(tooth).swell(0.0008), gold_, 60, bone=bone, thin=True))
            else:
                row.add(tooth, 0.001)
                gum.add(ball(root + who.out * 0.002, (fat * 1.15, fat * 1.1, 0.015 * k)), 0.008)
        for clay, r in ((row, 0.006), (gum, 0.011)):
            clay.add(rope([who.lip(t, up, -0.022 * k) + who.up * up * 0.010 for t in np.linspace(-0.92, 0.92, 9)], r * k, 2), 0.004)
        for t in np.linspace(-0.80, 0.82, 15 if up > 0 else 11):                    # needles in the second row
            root = who.lip(t + rng.uniform(-0.03, 0.03), up, -0.032 * k)
            tip = root - who.up * up * rng.uniform(0.018, 0.040) + who.across * rng.uniform(-0.01, 0.01)
            row.add(limb(root + who.up * up * 0.012, 0.0058, tip, 0.0016), 0.001)
        row.add(rope([who.lip(t, up, -0.032 * k) + who.up * up * 0.012 for t in np.linspace(-0.88, 0.88, 9)], 0.006, 2), 0.002)
        row.uneven(34, 0.0026, 5)
        name = "Top" if up > 0 else "Low"
        pieces += [Piece("Teeth" + name, row, enamel, 620, "Skin", {"flush": near(*roots)}, bone=bone, thin=True),
                   Piece("Gums" + name, gum.uneven(40, 0.003, 6), organ, 180, "Skin", bone=bone, thin=True)]
    return pieces


# ------------------------------------------------------- what is wrong with him


def stain(who, key, fn, names=("Face", "Body", "Arm.R", "Arm.L")):
    """Paints more into a mask of Pieces that are there already."""
    for p in who.pieces:
        if p.name in names:
            me = p.high.data
            layer = me.attributes.get(key) or me.attributes.new(key, "FLOAT", "POINT")
            old = np.zeros(len(p._points), "f4")
            layer.data.foreach_get("value", old)
            layer.data.foreach_set("value", np.maximum(old, np.clip(fn(p._points), 0, 1)).astype("f4"))


def lost_eye(who, name, p, look, r, parent):
    """An eye that swims in the wax where no eye should be."""
    n = (p - V((*who.axis(p.z), p.z))).normalized() if p.z > 0.09 else V((0, 0, 1))
    c, look = p - n * r * 0.20, V(look).normalized()
    for clay in (who.clays["body"], who.clays["face"]):
        clay.add(ball(c - n * r * 0.10, r * 1.30), r * 0.9).cut(limb(c, r * 1.02, c + look * r * 2.2, r * 1.15), r * 0.22)
    who.add(eye(name, c, r, look=look, iris_size=23, pupil_size=11, parent=parent, faces=round(r * 3600)))


def stalk(who, name, path, r, look, parent):
    """An eye on a stalk. path: points from the body to the eye, with radii."""
    line, look = curve(path, 7), V(look).normalized()
    tip = V(line[-1][:3])
    clay = Clay(line[:, :3].min(0) - 0.07, line[:, :3].max(0) + 0.07, 0.0026)
    clay.add(rope(line, 0, 1)).add(ball(tip - look * r * 0.18, r * 1.10), 0.020)
    for i in range(6, len(line) - 6, 4):                                           # wrinkles round it
        clay.cut(ring(line[i][:3], line[i + 1][:3] - line[i - 1][:3], float(line[i][3]) + 0.002, 0.0022, 14), 0.005)
    clay.uneven(28, 0.005, 3).cut(limb(tip, r * 1.01, tip + look * r * 2, r * 1.25), 0.004)
    bones = chain("stalk" + name, [q[:3] for q in path], parent, 0.03)
    who.bones.update(bones)
    who.add(eye("Stalk" + name, tip, r, look=look, iris_size=23, pupil_size=11, parent=f"stalk{name}{len(path) - 1}", faces=round(r * 3600)))
    who.add(who.drip("Stalk" + name, clay, 270, flush=near((tip, r * 2.2)), only=list(bones), thin=True))


def boils(who, name, spots, weights, throb=(), parent="face"):
    """Blisters about to burst: the skin is torn open on top, and something in there glows. spots: (point on the skin, radius).
    throb: which of them swell together, each group with a bone of its own."""
    points = np.array([tuple(p) for p, r in spots], "f4")
    sacs, tops = Loose(points.min(0) - 0.07, points.max(0) + 0.07, 0.0026), []
    for p, r in spots:
        n = (p - V((*who.axis(p.z), p.z))).normalized()
        for clay in (who.clays["body"], who.clays["face"]):
            clay.add(ball(p - n * r * 0.20, r * 1.30), r * 0.8).cut(limb(p, r * 0.52, p + n * r * 1.6, r * 1.0), r * 0.12)
        SORE.append((V(p), r * 2.6))
        sacs.add(ball(p + n * r * 0.24, (r * 0.94, r * 0.94, r)), 0.002)
        tops.append((np.array(p, "f4"), np.array(n, "f4"), r))
    pulls = []
    for group in throb:
        middle = sum((V(spots[i][0]) for i in group), V((0, 0, 0))) / len(group)
        bone = f"boil{sum(n.startswith('boil') for n in who.bones) + 1}"
        who.bones[bone] = Bone(middle, middle + V((0, 0, 0.04)), parent if middle.z > who.at["chin"].z + 0.06 else "jaw", 0.05, (0, -1, 0))
        pulls += [(bone, spots[i][0], spots[i][1] * 4, 1.0) for i in group]
    ripe = lambda q: np.max([smoothstep(0.1, 1.2, (q - p) @ n / r) * (np.linalg.norm(q - p, axis=1) < r * 2) for p, n, r in tops], 0)
    who.add(Piece(name, sacs, pus, len(spots) * 40, "Glow", {"ripe": ripe}, weights=pulled(weights, *pulls), thin=True))


# ------------------------------------------------- what grows where it should not

NECK, RIM = 1.085, 1.165                                                         # heights of the collar and of the rim of the bucket
WARTS, VEINS, WET, SORE = [], [], [], []                                         # where they are, for the colours


def grow(who):
    """Eyes, blisters, veins and a brain that looks out: nothing stays where it belongs when one melts."""
    face, body, rng = who.clays["face"], who.clays["body"], np.random.default_rng(77)
    u0, v0 = 0.140, 0.185
    hole, n = who.on(u0, v0), who.way(u0, v0)                                    # the wax above the empty socket has run away
    for clay, more in ((face, 0.0), (body, 0.012)):
        clay.cut(ball(hole - n * 0.010, (0.080 + more, 0.080 + more, 0.094 + more), (0, 12, 25)), 0.018)
    brain = Clay(hole - n * 0.05 - V((0.11, 0.11, 0.12)), hole - n * 0.05 + V((0.11, 0.11, 0.12)), 0.0026)
    for x, z, r in ((-0.028, 0.030, 0.046), (0.030, 0.026, 0.044), (-0.022, -0.036, 0.044), (0.030, -0.030, 0.042), (0.0, 0.0, 0.050)):
        brain.add(ball(hole - n * 0.050 + who.across * x + who.up * z, r), 0.006)
    brain.folds(44, 0.0100, 5, (1, 1, 1), 0.24)
    who.add(Piece("Brain", brain, organ, 420, "Skin", bone="brain", under=[(brain.blank().add(half_space(hole - n * 0.062, n)), 0.0)]))
    who.bones["brain"] = Bone(hole - n * 0.05, hole - n * 0.05 + who.up * 0.08, "face", 0.1, n)
    for x in (-0.052, -0.020, 0.014, 0.046):                                     # threads of wax in front of it
        a, b = who.on(u0 - 0.005 + x, v0 + 0.088, 0.004), who.on(u0 - 0.005 + x + rng.uniform(-0.03, 0.03), v0 - 0.092, 0.004)
        m = (a + b) / 2 + n * 0.006 + who.across * rng.uniform(-0.012, 0.012)
        face.add(rope([(*a, 0.0120), (*(a * 0.7 + m * 0.3), 0.0058), (*m, 0.0040), (*(b * 0.7 + m * 0.3), 0.0060), (*b, 0.0130)], 0, 5), 0.012)

    lost_eye(who, "A", who.on(-0.185, -0.075), (-0.55, -1, -0.15), 0.030, "corner.R")
    lost_eye(who, "B", who.on(0.165, -0.345), (0.50, -1, -0.10), 0.036, "jaw")
    lost_eye(who, "C", who.on(0.095, -0.385), (0.10, -1, -0.45), 0.021, "jaw")
    lost_eye(who, "D", who.skin(118, 0.70), (1, 0.45, 0.25), 0.040, "body3")
    lost_eye(who, "E", V((0.40, -0.36, 0.052)), (0.10, -0.75, 1.0), 0.044, "lobe1")
    top = V((*who.axis(1.17), 1.17))
    up_ = ((0.10, -0.06, -0.03, 0.030), (0.235, -0.10, 0.030, 0.021), (0.285, -0.12, 0.150, 0.017), (0.235, -0.16, 0.265, 0.018))
    down = ((-0.12, -0.05, -0.04, 0.028), (-0.245, -0.09, 0.010, 0.019), (-0.305, -0.13, -0.075, 0.015), (-0.300, -0.17, -0.175, 0.017))
    for name, r, look, path in (("A", 0.046, (0.15, -1, 0.10), up_), ("B", 0.038, (-0.45, -1, -0.30), down)):
        stalk(who, name, [(*(top + V(q[:3])), q[3]) for q in path], r, look, "body5")

    spots = ((-0.190, 0.065, 0.019), (-0.212, 0.030, 0.012), (-0.170, 0.025, 0.010), (0.205, -0.15, 0.021), (0.222, -0.195, 0.013), (-0.02, -0.375, 0.017),
             (-0.055, -0.36, 0.010), (0.015, 0.045, 0.011))
    boils(who, "BoilsFace", [(who.on(u, v), r) for u, v, r in spots], who._face_weights, ((0, 1, 2), (3, 4), (5, 6), (7,)))
    spots = ((-62, 0.93, 0.024), (-74, 0.885, 0.016), (-55, 0.865, 0.012), (88, 0.90, 0.026), (98, 0.84, 0.017), (78, 0.845, 0.012), (150, 0.80, 0.030),
             (163, 0.735, 0.020), (200, 0.98, 0.024), (-120, 0.70, 0.026), (-132, 0.645, 0.016))
    boils(who, "BoilsBody", [(who.skin(a, z), r) for a, z, r in spots], who._body_weights, ((0, 1, 2), (3, 4, 5)), "body4")

    starts = [(who.eyes[".R"], q, 1.55) for q in (2.7, 3.5, 4.4, 5.3, 0.1)] + [(who.eyes[".L"], q, 1.35) for q in (0.5, 5.6, 4.3, 3.4)]
    for (c, r, _), q, far in starts:                                             # veins that run away from the eyes
        u, v, path = (c - who.inner).dot(who.across) + math.cos(q) * r * far, (c - who.inner).dot(who.up) + math.sin(q) * r * far, []
        for i in range(9):
            path.append((*who.on(u, v, 0.0005), 0.0046 * (1 - i / 11)))
            u, v, q = u + math.cos(q) * 0.017, v + math.sin(q) * 0.017, q + rng.normal(0, 0.45)
            if i == 4:
                side = q + rng.choice((-0.8, 0.8))
                twig = [(*who.on(u + math.cos(side) * 0.014 * j, v + math.sin(side) * 0.014 * j, 0.0005), 0.0034 * (1 - j / 7)) for j in range(5)]
                face.add(rope(twig, 0, 2), 0.004)
                VEINS.append(twig)
        face.add(rope(path, 0, 2), 0.004)
        VEINS.append(path)


def bad_skin(who):
    """Folds and warts all over him, but fewer round the eyes and the mouth."""
    face, body = who.clays["face"], who.clays["body"]
    calm = near(*[(who.lip(t, up), 0.10) for t in np.linspace(-1, 1, 7) for up in (1, -1)], *[(who.eyes[e][0], who.eyes[e][1] * 1.5) for e in SIDES])
    above = lambda x, y, z: smoothstep(0.02, 0.16, z)
    face.folds(17, 0.0085, 41, (0.5, 0.5, 1.5), 0.22).folds(38, 0.0030, 42, (0.5, 0.5, 1.6), 0.25)
    body.folds(12, 0.0120, 43, (0.45, 0.45, 1.4), 0.22, above).folds(30, 0.0040, 44, (0.5, 0.5, 1.5), 0.25, above)
    for clay, count, seed in ((face, 46, 7), (body, 90, 8)):
        spots = scatter(clay, count, seed, lambda p: (1 - calm(p)) * (p[:, 2] > 0.12), 0.030)
        clay.warts(spots, (0.0045, 0.0115), seed)
        WARTS.extend(spots)


def drool(who):
    """Strings from lip to lip, and some that hang down a long way."""
    k, tops = who.size, []
    edge = np.array([tuple(who.lip(t, up)) for t in np.linspace(-1, 1, 9) for up in (1, -1)], "f4")
    goo = Clay(edge.min(0) - (0.06, 0.10, 0.36), edge.max(0) + 0.06, 0.0026)
    goo.add(rope([who.lip(t, -1, -0.010 * k) for t in np.linspace(-0.9, 0.95, 9)], 0.0070, 2))
    for t, drift in ((-0.80, 0.02), (-0.34, -0.03), (0.16, 0.03), (0.66, 0.02), (0.84, -0.02)):
        a, b = who.lip(t, 1, 0.002), who.lip(t + drift, -1, 0.002)
        goo.add(rope([(*a, 0.0085), (*(a * 0.65 + b * 0.35), 0.0036), (*(a * 0.35 + b * 0.65), 0.0034), (*b, 0.0095)], 0, 4), 0.006)
    for t, long, fat in ((0.90, 0.30, 0.0075), (0.50, 0.15, 0.0055), (-0.20, 0.22, 0.0060), (-0.72, 0.11, 0.0050)):
        a = who.lip(t, -1, 0.022 * k)
        goo.add(rope([who.lip(t, -1, -0.006), a - who.up * 0.004, a + V((0, -0.008, -0.03))], fat * 1.3, 4), 0.006)
        goo.add(run([a + V((0, -0.006, -0.02)), a + V((0.002, -0.014, -long * 0.5)), a + V((0.006, -0.016, -long))], fat, fat * 2.1), 0.006)
        tops.append(tuple(a))
        who.bones[f"drool{len(tops)}"] = Bone(a, a + V((0.006, -0.016, -long)), "jaw", 0.05, (0, -1, 0))

    def weights(p):
        u, v = who._where(*p.T)
        t = np.clip((u - 0.005 * k) / (who._mouth_line(1)[0] - who._mouth_line(0)[0]), -1, 1)
        line, half = np.array([who._mouth_line(q)[1] for q in t]), np.array([who._opening(q) for q in t])
        above = np.clip((v - line) / (2 * half) + 0.5, 0, 1)                     # from the lower lip to the upper one it stretches
        near_, low = np.argmin(np.abs(p[:, :1] - np.array(tops)[:, 0]), 1), smoothstep(0.02, 0.07, line - half - v)
        return {"face": above, "jaw": (1 - above) * (1 - low), **{f"drool{i + 1}": low * (near_ == i) for i in range(len(tops))}}
    return Piece("Drool", goo, slime, 460, "Skin", weights=weights, thin=True)


# ---------------------------------------------------------- all of it together

# his arms, with two elbows each
RIGHT = [(-0.27, -0.05, 0.82, 0.056), (-0.42, 0.04, 0.94, 0.028), (-0.50, 0.05, 0.94, 0.038), (-0.55, -0.03, 0.77, 0.023), (-0.57, -0.11, 0.62, 0.036),
         (-0.555, -0.22, 0.60, 0.023), (-0.535, -0.31, 0.64, 0.024)]
LEFT = [(0.09, -0.05, 0.86, 0.056), (0.30, 0.03, 1.01, 0.029), (0.40, 0.04, 1.04, 0.039), (0.46, -0.03, 0.86, 0.024),
        (0.50, -0.11, 0.70, 0.037), (0.56, -0.19, 0.83, 0.024), (0.565, -0.26, 0.97, 0.025)]
HANDS = {".R": ((-0.40, -0.85, 0.20), (0.15, -0.30, 1), 0.08), ".L": ((0.80, -0.16, 0.20), (-0.10, 0.02, 1), 0.60)}
SLEEVES = {"R": [(-0.28, 0.12, 0.40, 0.060), (-0.39, 0.15, 0.40, 0.066), (-0.48, 0.13, 0.30, 0.062), (-0.53, 0.08, 0.18, 0.060),
                 (-0.58, -0.02, 0.108, 0.062), (-0.64, -0.14, 0.088, 0.066)],
           "L": [(0.235, 0.04, 0.41, 0.060), (0.355, 0.06, 0.42, 0.066), (0.435, 0.04, 0.33, 0.062), (0.465, -0.01, 0.22, 0.060), (0.50, -0.08, 0.112, 0.064)]}


def badge(form, p, rot):
    """The label with his name on it. Nobody can read it."""
    m = turn(rot)
    clay = Clay(p - 0.075, p + 0.075, 0.0019).add(block(p, (0.104, 0.010, 0.068), 0.006, rot))
    clay.carve([[p + m @ np.array((x, -0.0062, -0.014 + 0.008 * math.sin(x * 260)), "f4") for x in np.linspace(-0.036, 0.036, 30)]], 0.0021, 0.002)
    return Piece("Badge", clay, paper, 70, masks={"thread": lambda q: smoothstep(0.006, 0.009, ((q - p) @ m)[:, 2])}, weights=form.holds, thin=True)


def frozen(who, form):
    """The ice that fell out of the bucket. It sinks into him."""
    for a, z, size in ((-66, NECK - 0.050, 0.088), (-74, 0.84, 0.080), (150, 0.95, 0.084), (-205, 0.66, 0.080)):
        p = who.skin(a, z)
        n = (p - V(form.inside(p))).normalized()
        for clay in (who.clays["body"], who.clays["face"]):
            clay.add(ball(p - n * size * 0.52, size * 0.72), 0.030)              # wax closes round it
        who.add(cube(f"Ice{round(a)}", p + n * size * 0.26, size, (20 + a, 25, a), round(z * 50), weights=who._face_weights if z == 0.84 else form.holds))
    u, v = 0.205, 0.255                                                          # this one keeps his brain cool
    who.add(cube("IceBrain", who.on(u, v) + who.way(u, v) * 0.022, 0.084, (14, 28, 40), 51, bone="face"))
    for p, size, inside in (((-0.36, -0.42, 0.062), 0.082, 1), ((0.33, -0.44, 0.055), 0.072, 2), ((-0.24, -0.50, 0.045), 0.060, 0)):
        who.add(cube(f"Ice{round(p[0] * 100)}", p, size, (8, 12, p[0] * 300), round(size * 900), inside, bone="lobe1" if p[0] > 0 else "lobe4"))


def band(who):
    """A rubber band round his right arm."""
    a, b, arm = V(RIGHT[2][:3]), V(RIGHT[3][:3]), who.clays["arm.R"]
    at, way = a + (b - a) * 0.62, (b - a).normalized()
    for off in (-0.026, 0.026):
        arm.add(ring(at + way * off, way, 0.018, 0.022, 16), 0.014)
    arm.cut(ring(at, way, 0.040, 0.014, 18), 0.008)
    clay = Clay(at - V((0.08, 0.08, 0.08)), at + V((0.08, 0.08, 0.08)), 0.0022)
    for off, lean, r in ((-0.009, 0.05, 0.0315), (-0.003, 0.02, 0.0310), (0.003, -0.03, 0.0310), (0.009, -0.06, 0.0320)):
        clay.add(ring(at + way * off, way + V((lean, 0, lean)), r, 0.0058, 24), 0.003)
    who.add(Piece("Band", clay, rubber, 140, bone="arm1.R", thin=True))


def clothes(who, form):
    """Bucket, collar, tie, jacket and belt, and the wax that has run over them."""
    body, face = who.clays["body"], who.clays["face"]
    top = V((*who.axis(RIM), RIM))
    tin, ears, low = bucket(top + V((-0.012, 0.0, 0.0)), (13, -16), 20)
    who.add(tin)
    who.bones["bucket"] = Bone(top, top + V((-0.06, 0, 0.30)), "body5", 0.2, (0, -1, 0))
    who.bones["handle"] = Bone((ears[0] + ears[1]) / 2, low, "bucket", 0.1, (0, -1, 0))
    who.add(collar(form, NECK, 0.022)[0])
    coat, coat_clay = jacket(form)
    who.add(coat)
    chin = who.at["chin"].z
    who.bones.update(chain("tie", [form.at(8, chin, 0.05), form.at(5, BELT, 0.07), form.at(4, 0.10, 0.09)], "body2", 0.06))
    above = [form.at(1, NECK - 0.02, 0.014), form.at(2, NECK - 0.075, 0.016), form.at(4, NECK - 0.125, 0.006), form.at(5, NECK - 0.170, -0.05)]
    below = [form.at(6, chin + 0.045, -0.02), form.at(6, chin + 0.005, 0.040), form.at(5, BELT, 0.070), form.at(3, 0.185, 0.070), form.at(6, 0.095, 0.10)]
    who.add(tie(form, form.at(1, NECK - 0.012, 0.030), above, below))
    face.add(ball(form.at(5, NECK - 0.155) + V((0.004, -0.004, -0.034)), (0.060, 0.026, 0.030)), 0.040)      # it goes into the wax here
    for name, path in SLEEVES.items():
        sleeve(who, name, path, 3 if name == "R" else 8)
    who.add(belt(form), badge(form, onto([coat_clay], [form.at(57, 0.322, 0.05)], form.inside, 0.004)[0], (-8, -11, 57)))
    runs = [(-58, 0.56, 0.20, 0.016, 6), (-34, 0.52, 0.15, 0.020, 3), (47, 0.54, 0.09, 0.023, -3), (-82, 0.56, 0.31, 0.012, -4), (72, 0.56, 0.135, 0.017, 6),
            (84, 0.56, 0.32, 0.012, 3), (112, 0.56, 0.13, 0.018, -6), (150, 0.56, 0.24, 0.015, 5), (185, 0.56, 0.16, 0.017, -5), (222, 0.56, 0.29, 0.014, 4),
            (250, 0.56, 0.18, 0.016, 6)]
    over, ends = wax_over([body, face, coat_clay], form, runs, (-0.56, -0.60, 0.05), (0.52, 0.52, 0.66),
                          [(125, 0.475, 32, 0.034), (-70, 0.44, 15, 0.026), (205, 0.485, 20, 0.030)])
    who.add(who.drip("WaxOver", over, 950, weights=form.holds, under=[(body, 0.010)]))
    WET.extend([(V(q), 0.10) for q, _ in ends] + [(form.at(a, 0.44, 0.05), 0.10) for a in range(0, 360, 24)])
    WET.extend([(V(path[-1][:3]), 0.12) for path in SLEEVES.values()])
    WET.extend([(form.at(5, 0.12, 0.09), 0.10), (form.at(4, NECK - 0.13, 0.01), 0.07)])


def empty_socket(who):
    """Where the left eye was: as red inside as the mouth, with a limp lid that has nothing to close over."""
    face, (c, r, out), up = who.clays["face"], who.eyes[".L"], who.up
    face.cut(ball(c + out * r * 0.35 - up * r * 0.30, (r * 0.72, r * 0.72, r * 0.90)), r * 0.35)
    for p, size in ((c + out * r * 0.35, r * 0.84), (c - out * r * 0.25, r * 0.70), (c + out * r * 0.35 - up * r * 0.30, (r * 0.78, r * 0.78, r * 0.96))):
        who.clays["body"].cut(ball(p, size), 0.01)
    who.clays["mouth"].add(ball(c - out * r * 0.45 - up * r * 0.06, r * 0.66))
    edge = [c + who.across * math.cos(q) * r * 0.95 + up * (math.sin(q) * r * 0.62 + r * (0.02 - 0.26 * math.cos(q))) + out * r * (0.42 + 0.10 * math.sin(q))
            for q in np.linspace(2.9, 0.1, 9)]
    for lift, fat in ((0.16, 0.30), (-0.10, 0.24), (-0.30, 0.15)):
        face.add(rope([(*(q + up * r * lift), r * fat * (0.6 + 0.4 * math.sin(math.pi * i / 8))) for i, q in enumerate(edge)], 0, 3), 0.014)
    q = edge[5]
    face.add(run([q - up * r * 0.25, q - up * r * 0.6 + out * 0.006, q - up * r * 0.95 + out * 0.008], 0.0085, 0.017), 0.010)


def held_eye(who, r=0.122):
    """The eye in his left hand, with long fingers round it, and the nerve that it still hangs on."""
    heart, along_, palm, _ = who.hands[".L"]
    c, look = heart + palm * (r + 0.014) + along_ * 0.020, V((-0.07, -1, 0.05)).normalized()
    who.bones["held"] = Bone(c, c + look * r, "hand.L", r)
    who.add(eye(".L", c, r, look=look, iris_size=20, pupil_size=10, parent="held"))
    who.add(who.lid(".L", c, r, 0.60, (-0.20, -0.22), look, parent="held"))
    (root, size, out), end = who.eyes[".L"], c + V((-0.86, 0.42, -0.28)).normalized() * r * 0.94
    low = root * 0.42 + end * 0.58 + V((0.0, -0.05, -0.165))
    who.bones["nerve"] = Bone(low, low + V((0.06, 0, 0.06)), "face", 0.1, (0, -1, 0))
    goo, hold_, violet = string([(*(root - out * size * 0.72), 0.026), (*(root + out * size * 0.55 + V((0.030, 0, -0.030))), 0.019),
                                 (*(root + out * size * 0.95 + V((0.10, 0, -0.085))), 0.0135), (*low, 0.0115),
                                 (*(end + V((-0.045, 0.012, -0.10))), 0.0135), (*end, 0.030)])
    who.add(Piece("Nerve", goo, nerve, 520, "Skin", violet, weights=hold_, thin=True))
    a, b = V(LEFT[-2][:3]), V(LEFT[-1][:3])                                      # a slim wrist: two thick rolls there looked like one more elbow
    who.clays["arm.L"].cut(ball(a.lerp(b, 0.48), 0.062), 0.006)
    who.clays["arm.L"].add(rope([(*a, 0.0240), (*a.lerp(b, 0.5), 0.0215), (*b, 0.0215), (*b.lerp(heart, 0.6), 0.0260)], 0, 4), 0.012)
    who.bones["cup.L"] = Bone(heart, heart + palm * 0.10, "hand.L", 0.1, along_)   # wider across: the fingers open round the eye
    for angle, far, fat in ((95, 2.1, 0.0135), (150, 1.9, 0.0125), (205, 1.6, 0.0115), (-88, 1.05, 0.0120)):
        way = Matrix.Rotation(math.radians(angle), 3, palm) @ along_
        path = [c + (way * math.sin(q) - palm * math.cos(q)) * (r + fat * 0.7) for q in np.linspace(0.15, far, 6)]
        who.clays["arm.L"].add(rope([(*q, fat * f) for q, f in zip(path, (1.3, 1.0, 1.15, 0.85, 0.95, 1.25))], 0, 4), 0.010)


def joints(who):
    """More bones than the others of his kind: corners of the mouth, the limp lid of the empty socket, and every finger of his right hand."""
    (c, r, out), up = who.eyes[".L"], who.up
    pulls = [("socket", c + up * r * 0.62 + out * r * 0.4, r * 1.5, 0.9)]
    who.bones["socket"] = Bone(c + up * r * 0.9, c + up * r * 0.2 + out * r * 0.4, "face", r, (0, -1, 0))
    for side, t in zip(SIDES, (-1, 1)):
        p = who.lip(t, 1)
        who.bones["corner" + side] = Bone(p, p + who.across * t * 0.05, "face", 0.05, (0, -1, 0))
        pulls.append(("corner" + side, p, 0.105, 0.85))
    who._face_weights = pulled(who._face_weights, *pulls)
    heart, way, palm, wide = who.hands[".R"]
    big, bent = who.hand_size * (0.7 + 0.3 * who.girth), HANDS[".R"][2]
    for i, (across, long) in enumerate(((0.040, 0.86), (0.015, 1.22), (-0.010, 0.98), (-0.034, 0.66)), 1):      # the same way as the shared body bends them
        a = heart + wide * across * big + way * 0.015 * big
        b = a + (way + wide * across * 2.5 + palm * (0.35 * bent - 0.12)).normalized() * 0.0825 * big * long
        c = b + (way * (1 - 0.5 * bent) + wide * across * 2.0 + palm * (1.5 * bent + 0.10)).normalized() * 0.0858 * big * long
        who.bones[f"finger{i}.R"] = Bone(a, b, "hand.R", 0.020, palm, soft=0.014)
        who.bones[f"tip{i}.R"] = Bone(b, c, f"finger{i}.R", 0.020, palm, soft=0.014)
    b = heart + wide * 0.078 * big + way * 0.030 * big + palm * (0.02 + 0.03 * bent) * big
    who.bones["thumb.R"] = Bone(heart + wide * 0.045 * big, b + (way + palm * (0.5 + bent * 0.6)).normalized() * 0.06 * big, "hand.R", 0.022, palm, soft=0.014)


def hidden(who, tin):
    """Blocks inside of which nobody ever sees skin: under the bucket, under the jacket and behind the face."""
    fill, m = Clay((-0.52, -0.52, 0.10), (0.52, 0.52, 0.42), 0.009), V((*who.axis(0.25), 0))
    fill.d = np.broadcast_to(who.trunk(*fill.grid()), fill.count).astype("f4") - 0.030
    fill.cut(half_space((0, 0, 0.135), (0, 0, 1))).cut(half_space((0, 0, 0.355), (0, 0, -1)))
    fill.cut(both(half_space(m, (1, 1, 0)), half_space(m, (-1, 1, 0))))          # in front the jacket is open
    back = who.clays["face"].copy()
    back.cut(half_space(who.inner + who.up * 0.09, -who.up)).cut(half_space(who.inner - who.up * 0.22, who.up))
    floor = Clay((-0.80, -0.80, -0.03), (0.80, 0.80, 0.03), 0.012).add(half_space((0, 0, 0.003), (0, 0, 1)))      # the underside eats a fifth of the texture
    who.covers += [(tin, 0.010), (fill, 0.004), (back, 0.008), (floor, 0.0)]


def dress(who):
    """Lays everything onto the clay of the body, before that becomes a mesh."""
    joints(who)
    bad_skin(who)
    form = Form(who)
    grow(who)
    frozen(who, form)
    band(who)
    clothes(who, form)
    empty_socket(who)
    held_eye(who)
    who.add(grin(who), drool(who))
    hidden(who, next(p for p in who.pieces if p.name == "Bucket").clay)


def whole_hands(who):
    """The weights of both arms, with the bones that only he has."""
    arms = {p.name[-2:]: p for p in who.pieces if p.name.startswith("Arm")}
    arms[".R"].only += [n for n in who.bones if n.endswith(".R") and n.startswith(("finger", "tip", "thumb"))]
    heart, _, palm, _ = who.hands[".L"]
    names, c = arms[".L"].only, who.bones["held"].head

    def weights(p):
        own, order = share(p, who.bones, names)
        open_ = smoothstep(0.000, 0.055, (p - np.array(heart, "f4")) @ np.array(palm, "f4")) * (np.linalg.norm(p - np.array(c, "f4"), axis=1) < 0.19)
        return {**{n: own[:, i] * (1 - open_) for i, n in enumerate(order)}, "cup.L": open_}
    arms[".L"].weights = weights


who = Dribbling(height=1.28, puddle=0.70, lean=(-0.10, -0.12), face=0.79, slide=0.20, tilt=17, drips=34, melted=0.4, seed=4,
                eyes=(0.090, None), lids=(0.64, 0.5), lid_lean=(0.30, -0.25), look=(6, 0), mouth=0.38, gape=0.052, smile=0.8, teeth=0,
                arm_paths={".R": RIGHT, ".L": LEFT}, hand_pose=HANDS, more=dress, faces={"arm": 2400})
whole_hands(who)
raw, sores = near(*SORE), near(*[(q, 0.020) for q in WARTS[::3]])
stain(who, "flush", lambda p: np.max([along(VEINS, 0.0065)(p) * 0.85, sores(p) * 0.6, raw(p)], 0))
stain(who, "soaked", near(*WET), ("Jacket", "LapelL", "LapelR", "SleeveR", "SleeveL", "TieEnd", "TieTop"))
who.finish("dribbling_gloopert", more_views={"hat": ((0.35, -1, 0.25), who.at["crown"], 0.70), "hand": ((0.1, -1, 0.1), (0.45, -0.25, 0.95), 0.75),
                                            "coat": ((0.30, -1, 0.28), (0, 0, 0.30), 1.30), "coatback": ((-0.9, 0.9, 0.35), (0, 0, 0.32), 1.25)}, widest=57)
