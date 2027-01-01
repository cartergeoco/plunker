"""Captain Leeward, an old sailor from Blusteria, 1.45 m tall. Seventy years in the storm have made a flag of his beard. The cap is tied on,
and he still does not trust the string. One button of the oilskin coat went overboard. Faces -Y, and the wind comes from his right."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from gustlings import *

kit.reset()

# ------------------------------------------------------------------- colours

oilskin = fabric("Oilskin", "#eda31a", light="#fac842", dark="#96520e", accent="#6f6a26", rough=0.27, dab=15, weave=0, wear=0.6, amount=0.20,
                 relief=0.0010, contrast=1.25, thread="#6e4212")
navy = fabric("Navy", "#26437a", light="#4f74ad", dark="#0f1b3a", rough=0.88, dab=26, weave=900, contrast=1.5, wear=0.7)
piping = fabric("Piping", "#e9dfc4", light="#fff8e2", dark="#8f8160", rough=0.8, dab=50, weave=0)
patent = fabric("Visor", "#17191f", light="#2e333d", dark="#08080c", rough=0.16, dab=16, weave=0, wear=0.9, contrast=0.9)
brass = fabric("Brass", "#cf9a38", light="#fbe39c", dark="#5f3f18", rough=0.30, dab=50, weave=0, wear=1.0, metal=0.9, relief=0.0004)
iron = fabric("Iron", "#565e66", light="#a7b0b7", dark="#20252a", accent="#a5501c", rough=0.38, dab=16, weave=0, wear=1.0, amount=0.30,
              relief=0.0014, metal=0.75, contrast=1.4)
old_hair = hide("OldHair", "#dcc998", light="#f6eac6", dark="#6f5a40", flush="#a8741f", rough=0.42, dab=30, contrast=1.3, pores=0.0003)
raw = hide("Raw", "#d8707a", light="#f4aea6", dark="#7a2f58", flush="#b02a4a", belly="#e8b98e", stripes="#7a4b9a", spots="#a84a68", spot_size=0.050, rough=0.18, dab=34, contrast=1.3)
pallid = hide("Paunch", "#d8cb98", light="#f4eecb", dark="#8c6a58", flush="#cf5a6e", stripes="#6d4296", spots="#b9795c", spot_size=0.045, rough=0.17, dab=30, contrast=1.3)
shell = fabric("Barnacle", "#b9a48e", light="#efe4cf", dark="#4e3b4c", accent="#7d8a4a", rough=0.7, dab=60, weave=0, contrast=1.6, amount=0.3)
scales = hide("Fish", "#8fa39a", light="#dfe8d8", dark="#3d4a5e", flush="#c0566a", rough=0.18, dab=60, contrast=1.3)
slime = hide("Slime", "#b4c552", light="#e9f2a0", dark="#66782a", flush="#d9d27a", rough=0.06, dab=50, contrast=1.0, pores=0.0001)
lime = fabric("Dropping", "#e9ead9", light="#fdfdf2", dark="#8b9076", accent="#5d6b3a", rough=0.35, dab=40, weave=0, amount=0.35)
briar = fabric("Briar", "#7c3a1f", light="#b86a38", dark="#341509", rough=0.28, dab=26, weave=0, contrast=1.3, wear=0.9)
ebonite = fabric("Ebonite", "#2a211f", light="#6a5a52", dark="#0e0a0a", rough=0.28, dab=40, weave=0)
twine = fabric("Twine", "#d9c594", light="#f4e8c4", dark="#7a6438", rough=0.9, dab=70, weave=0, contrast=1.5)
smoke = fabric("Smoke", "#d3d7dc", light="#f4f6f8", dark="#9aa1ac", rough=0.95, dab=16, weave=0, wear=0.0, contrast=0.9)
ember = kit.glow("Ember", "#ff7a2a", 4.0)

LEE = WIND.normalized()


class Place:
    """A spot with directions and a size of its own, for stiff things that sit at an angle. rot in degrees as in turn()."""

    def __init__(self, at, rot=(0, 0, 0), size=1.0):
        self.at, self.rot, self.size, self.m = np.array(at, "f4"), rot, size, turn(rot)

    def __call__(self, x, y, z):
        return V(self.at + self.m @ np.array((x, y, z), "f4") * self.size)

    def way(self, x, y, z):
        return V(self.m @ np.array((x, y, z), "f4"))

    def ball(self, at, radius):
        return ball(self(*at), tuple(r * self.size for r in radius), self.rot)


def room(points, more, voxel):
    """Clay that is large enough for points."""
    p = np.array([tuple(q)[:3] for q in points], "f4")
    return Clay(p.min(0) - more, p.max(0) + more, voxel)


def squeezed(shape, k):
    """A shape pressed flat from front and back."""
    low, high, distance = shape
    return low * (1, k, 1), high * (1, k, 1), lambda x, y, z: distance(x, y / k, z) * k


def cloth(clay, line, ripple, thick=0.0068, lanes=27, cut=0.12, seed=0, melt=0.004):
    """A tail of cloth that flies in the wind: points (x, y, z, half its height) along its middle. It waves more and more towards its end, which has
    a notch of cut times its length."""
    way = curve(line, 6)
    far = np.linspace(0, 1, len(way))
    shift_ = np.random.default_rng(seed).uniform(0, math.tau, 2)
    for w in np.linspace(-1, 1, lanes):
        stop = 1 - cut * (1 - abs(w)) ** 1.3
        points = []
        for s in np.linspace(0, stop, len(way)):
            x, y, z, half = (float(np.interp(s, far, way[:, i])) for i in range(4))
            grow = smoothstep(0.0, 0.8, s)
            y += ripple * grow * (math.sin(w * 3.4 + s * 3.0 + shift_[0]) + 0.7 * math.sin(s * 11.0 - w * 1.2 + shift_[1]))
            z += half * w + ripple * 0.45 * grow * math.sin(s * 9.0 + w * 1.5 + shift_[0])
            points.append((x, y, z, thick * (1.35 if abs(w) > 0.99 or s > stop - 1e-6 else 1.0)))
        clay.add(rope(points, 0, 1), melt)
    return lambda s: V([float(np.interp(s, far, way[:, i])) for i in range(3)])


def flesh_at(clay, p):
    """How thick a limb is round a point on its axis."""
    return float(np.clip(-clay.distance(np.array([tuple(p)], "f4"))[0], 0.015, 0.2))


def patch(clay, shape, lift, soft=0.003):
    """The skin of a clay, lifted a little, within a shape: pockets, strips and mends that follow what they sit on."""
    return clay.copy().swell(lift).keep(shape, soft)


# -------------------------------------------------------------- beard and brows

def hair(clay, paths, strand, seed, melt=0.006, wide=0.9):
    """Each path (points with a radius) is a thick lock with thinner strands round it, which part at the tip."""
    rng = np.random.default_rng(seed)
    def lay(points, soft):                                                          # in short bits, which is much faster
        line = curve(points, 4)
        for i in range(0, len(line) - 1, 6):
            clay.add(rope(line[i:i + 7], 0, 1), soft)

    for path in paths:
        lay(path, melt * 3)
    for path in paths:
        line = np.array(path, "f4")
        for k in range(strand):
            a = math.tau * (k + rng.uniform(-0.25, 0.25)) / strand
            far = rng.uniform(0.86, 1.10)
            spun = rng.uniform(-0.5, 0.9)
            out = []
            for i, (x, y, z, r) in enumerate(line):
                s = i / (len(line) - 1)
                spread = r * wide + 0.010 * s * s
                b = a + spun * s
                back = (line[i] - line[0])[:3] * (far if i == len(line) - 1 else 1.0)
                out.append((line[0][0] + back[0], line[0][1] + back[1] + math.cos(b) * spread, line[0][2] + back[2] + math.sin(b) * spread,
                            max(r * rng.uniform(0.36, 0.52), 0.0025)))
            lay(out, melt)


def beard(who):
    """Wrapped tight round the chin, and then straight out to the lee like a flag that the storm has torn into five tongues."""
    face, F, f = who.clays["face"], who.on_face, who.f
    off = F(0.270, -0.065, -0.205)                                                # where the face ends and the flag begins

    def on_chin(x, z, lift):
        q = V(outermost([face], F(0.05, 0.02, max(z + 0.02, -0.19)), F(x, -0.14, z), 0.30, lift))
        return q if (q - F(x, -0.13, z)).length < 0.09 else F(x, -0.10, z)

    #           root (x, z)        at the edge of the face   its tip: how far, how high   thick   wave   in front
    tongues = [((-0.172, -0.110), 0.060, 0.50, 0.085, 0.027, 0.15, -0.012), ((-0.120, -0.172), 0.028, 0.74, 0.060, 0.033, 0.55, -0.032), ((-0.045, -0.178), -0.004, 0.88, -0.060, 0.036, 0.0, -0.036),
               ((0.040, -0.190), -0.040, 0.64, -0.105, 0.034, 0.35, -0.026), ((-0.060, -0.222), -0.078, 0.44, -0.185, 0.030, 0.75, 0.0), ((0.150, -0.172), 0.045, 0.62, 0.030, 0.028, 0.30, 0.026),
               ((0.060, -0.228), -0.060, 0.76, -0.020, 0.028, 0.80, 0.022)]
    paths = []
    for (x0, z0), high, far, end, r, turn_, w in tongues:
        far *= 0.8                                                                 # longer, and it hides the coat and leaves the picture
        path = [(*on_chin(x0, z0, -0.007), r * 0.22)]
        for q in (0.35, 0.7):
            x, z = x0 + (0.250 - x0) * q, z0 + (-0.205 + high * 0.9 - z0) * q
            path.append((*on_chin(x, min(z, -0.170 + 0.10 * max(0, x)), r * 0.45 - w * 0.2), r * (0.45 + 0.75 * q)))
        for s, fat in ((0.10, 1.12), (0.32, 1.15), (0.55, 1.0), (0.78, 0.68), (1.0, 0.12)):
            q = s * far
            p = off + LEE * q + V((0, w * (1 - 0.5 * s) - 0.050 * math.sin(math.tau * (0.8 * q + 0.1 * turn_)), high * (1 - s) + end * s ** 1.3 + 0.030 * math.sin(math.tau * (1.25 * q + turn_)) * s))
            if s == 1.0:
                p += V((0, 0, 0.030 if turn_ < 0.5 else -0.022))                      # every tip curls its own way
            path.append((*p, r * fat))
        paths.append(path)
    clay = room([p for path in paths for p in path], 0.07, 0.0039)
    clay.add(rope([(*F(-0.09, -0.070, -0.180), 0.008), (*F(0.02, -0.090, -0.205), 0.032), (*F(0.14, -0.085, -0.208), 0.048), (*(off + LEE * 0.03), 0.062), (*(off + LEE * 0.17), 0.050)], 0, 4))
    hair(clay, paths, 7, 11)
    comb(clay, who.middle, 0.0038, 64, 3)
    fine = comb(clay.copy(), who.middle, 0.0020, 150, 4)
    bones = chain("beard", [off + LEE * q + V((0, -0.05 * math.sin(math.tau * 0.8 * q), 0)) for q in (-0.06, 0.08, 0.21, 0.34, 0.48, 0.64)], "jaw", 0.13, soft=0.055)
    yellow = near((F(0.06, -0.17, -0.17), 0.16 * f))
    return [Piece("Beard", clay, old_hair, 2000, "Skin", {"flush": lambda p: yellow(p) * 0.85}, fine=fine, only=["jaw", *bones], thin=True)], bones


def brow(who, side, length, thick, count, seed):
    """Tufts above one eye that stream away."""
    F, f = who.on_face, who.f
    c, r = ((-0.128, -0.070, 0.070), 0.055) if side == ".R" else ((0.062, -0.100, 0.100), 0.090)
    rng = np.random.default_rng(seed)
    paths = []
    for k in range(count):
        u = k / (count - 1)
        a = F(c[0] + r * (-1.10 + 1.85 * u), c[1] - r * (0.10 + 0.45 * math.sin(math.pi * u)), c[2] + r * (1.12 + 0.22 * math.sin(math.pi * u)))
        far = length * f * (1.0 - 0.30 * u) * rng.uniform(0.9, 1.12)
        lift = length * (0.24 - 0.42 * u) * rng.uniform(0.8, 1.3)
        paths.append([(*a, thick * 0.8), (*(a + V((far * 0.22, -0.016, 0.016))), thick * 1.1), (*(a + LEE * far * 0.55 + V((0, -0.018, lift * 0.8))), thick * 0.9),
                      (*(a + LEE * far * 0.82 + V((0, 0.0, lift * 0.75))), thick * 0.55), (*(a + LEE * far + V((0, 0.008, lift * rng.uniform(0.4, 1.3)))), 0.003)])
    clay = room([p for path in paths for p in path], 0.035, 0.0026)
    hair(clay, paths, 4, seed, 0.004, 1.05)
    comb(clay, who.middle, 0.0022, 110, 3)
    return Piece("Brow" + side, clay, old_hair, 260, "Skin", bone="brow" + side)


# ------------------------------------------------ what a life in the storm does

def veins(start, way, out, length, seed, r=0.004, kids=2):
    """Points of a vein that wanders off, and of the smaller ones that leave it."""
    rng = np.random.default_rng(seed)
    side, p, line, more = V(way).cross(V(out)).normalized(), V(start), [], []
    for k in range(6):
        line.append((*p, r * (1 - 0.13 * k)))
        p = p + (V(way).normalized() + side * rng.uniform(-0.9, 0.9)).normalized() * length / 5
        if kids and k in (1, 3):
            more += veins(p, V(way) + side * rng.choice((-1.2, 1.2)), out, length * 0.45, seed + 10 * k + 1, r * 0.7, 0)
    return [line] + more


def loose_eye(who, sit):
    """The storm has blown his left eye out of its socket. It flies on its stalk, and he has tied it to the cap so that it does not get lost."""
    F, f = who.on_face, who.f
    c, r = who.eyes[".L"] if hasattr(who, "eyes") else (F(0.062, -0.100, 0.100), 0.090 * f)
    c = V(c)
    there, size = F(0.345, -0.235, 0.182), 0.090 * f
    way = (there - c).normalized()
    line = [(*c, r * 0.66), (*(c + way * 0.060 + V((0, -0.026, -0.010))), 0.050), (*(c + way * 0.115 + V((0, -0.030, -0.034))), 0.031), (*(c + way * 0.180 + V((0, -0.016, -0.026))), 0.025),
            (*(there - V((0.085, -0.040, 0.022)) * f), 0.029), (*(there - V((0.045, -0.030, 0.008)) * f), 0.048)]
    stalk = room([p[:3] for p in line] + [there], 0.125, 0.0037)
    stalk.add(ball(c, r * 0.90)).add(rope(line, 0, 6), 0.03)
    cup = stalk.blank()
    cup.add(ball(there, size * 1.13)).cut(half_space(there + V((0.16, -0.08, 0.02)) * size, (-0.72, 0.68, -0.05)), 0.010)
    stalk.merge(cup, 0.014)
    mid = curve(line, 6)
    for k in range(5, len(mid) - 6, 2):                                              # rings, as on a worm
        stalk.cut(ring(mid[k][:3], mid[k + 1][:3] - mid[k][:3], float(mid[k][3]) + 0.001, 0.0022, 16), 0.006)
    u = way.cross(V((0, 0, 1))).normalized()
    v = way.cross(u)
    for k in range(11):
        d = u * math.cos(math.tau * k / 11) + v * math.sin(math.tau * k / 11)
        stalk.cut(rope([c + (way * (1 - q) + d * q).normalized() * r * 0.905 for q in (0.42, 0.55, 0.70, 0.85)], 0.0032, 3), 0.012)
    stalk.uneven(30, 0.004, 3)
    red = []
    for k, turn_ in enumerate((0.4, 1.9, 3.3, 4.6)):                                  # veins that wind along it
        wound = []
        for i, q in enumerate(mid[2:-2]):
            n = (V(mid[i + 3][:3]) - V(mid[i + 2][:3])).normalized()
            u = n.cross(V((0, 0, 1))).normalized()
            b = turn_ + i * 0.10 + 0.25 * math.sin(i * 0.9 + k)
            wound.append((*(V(q[:3]) + (u * math.cos(b) + n.cross(u) * math.sin(b)) * (float(q[3]) + 0.0005)), 0.0042))
        red.append(wound)
        stalk.add(rope(wound, 0, 1), 0.004)
    stalk.cut(ball(there, size * 1.015), 0.003)
    bones = {"stalk1": Bone(c, mid[14][:3], "head", 0.05, soft=0.03), "stalk2": Bone(mid[14][:3], there, "stalk1", 0.05, soft=0.03)}
    eyes, more = eye(".L", there, size, white="#f3e7c4", iris="#e8812a", vein="#b3262e", look=(0.10, -1, -0.10), iris_size=17, pupil_size=5.5, parent="stalk2")
    away = np.array((there - c).normalized(), "f4")
    points = eyes[0]._points - np.array(there, "f4")
    angle = np.degrees(np.arccos(np.clip(points @ np.array(V((0.10, -1, -0.10)).normalized(), "f4") / np.linalg.norm(points, axis=1), -1, 1)))
    eyes[0]._write("back", smoothstep(20, 74, angle))                                 # bloodshot nearly to the iris
    bones.update(more)
    tie = V(mid[17][:3])
    n = (V(mid[18][:3]) - tie).normalized()
    leash = room([tie, sit(0.20, -0.03, 0.02)], 0.09, 0.0024)
    for k in (-1, 0, 1):
        leash.add(ring(tie + n * 0.010 * k, n + V((0.05 * k, 0, 0.06)), float(mid[17][3]) + 0.004, 0.0052, 18), 0.001)
    leash.add(rope([tie + V((0, -0.030, 0.010)), tie + V((0.045, -0.045, 0.035)), tie + V((0.055, -0.020, 0.085)), sit(0.172, -0.045, 0.012)], 0.0052, 6), 0.001)
    leash.add(rope([tie + V((0, -0.032, 0.006)), tie + V((0.040, -0.055, -0.012)), tie + V((0.085, -0.050, -0.004))], 0.0046, 5), 0.001)
    return [Piece("Stalk", stalk, raw, 500, "Skin", {"flush": near((c, r * 1.3), (tie, 0.05)), "stripes": lambda p: along(red, 0.0062)(p) * 0.9, "wet": lambda p: np.ones(len(p))},
                  only=["head", "stalk1", "stalk2"]), Piece("Leash", leash, twine, 180, bone="stalk1"), *eyes], bones


def bead(name, centre, radius, look, iris, white, iris_size, pupil_size, slit, parent):
    """eye() of the toolkit for eyes as small as a pea, with far fewer points."""
    c, way = V(centre), V(look).normalized()
    side = way.cross(V((0, 0, 1))).normalized()
    up_ = side.cross(way)
    clay = sculpt.Clay(c - V((radius,) * 3) * 1.2, c + V((radius,) * 3) * 1.2, radius / 15)
    clay.add(ball(c, radius))

    def angle(p, squeeze=1.0):
        q = (p - np.array(c, "f4")) / radius
        far = np.degrees(np.sqrt((q @ np.array(side, "f4")) ** 2 / squeeze + (q @ np.array(up_, "f4")) ** 2 * squeeze))
        return np.where(q @ np.array(way, "f4") > 0, far, 180.0)
    masks = {"iris": lambda p: 1 - smoothstep(iris_size - 3, iris_size + 3, angle(p)), "pupil": lambda p: 1 - smoothstep(pupil_size - 3, pupil_size + 3, angle(p, slit)),
             "back": lambda p: smoothstep(38, 95, angle(p))}
    return [Piece("Eye" + name, clay, eyeball("EyeMat" + name, white, iris, "#a02a30"), 40, "Eye", masks, bone="eye" + name)], {"eye" + name: Bone(c, c + way * radius, parent, radius)}


def colony(name, clays, middle, spots, bone, seed=5):
    """Barnacles on a surface: spots (place, radius, does it look back?). Old sailors grow them."""
    pieces, bones, rng, middle = [], {}, np.random.default_rng(seed), V(middle)
    crust, holes, lines, last = room([s[0] for s in spots], 0.09, 0.0022), [], [], None
    for k, (p, r, looks) in enumerate(spots):
        p = V(outermost(clays, middle, p, 0.5, -0.004))
        out = ((p - middle).normalized() + V((-0.15, -0.55, rng.uniform(-0.2, 0.3)))).normalized()
        high = r * rng.uniform(1.05, 1.45)
        crust.add(limb(p, r * 1.05, p + out * high, r * 0.66), 0.006)
        if last:
            crust.add(limb(last, 0.011, p, 0.011), 0.006)                            # one crust, or the small ones get lost
        last = p
        u = out.cross(V((0, 0, 1))).normalized()
        v = out.cross(u)
        for j in range(8):
            a = math.tau * j / 8 + k
            d = u * math.cos(a) + v * math.sin(a)
            lines.append([p + d * r * 1.10, p + d * r * 0.95 + out * high * 0.5, p + d * r * 0.74 + out * high * 1.0, p + d * r * 0.45 + out * (high + r * 0.5)])
        holes.append((p + out * (high + r * 0.52), r * 0.58))
        if looks:
            e, b = bead(f"{name}{k}", p + out * (high + r * 0.14), r * 0.60, (0.25 - 0.12 * k, -1, 0.1 * k - 0.1), "#c23a2a", "#efe29a", 36, 17, (0.35, 2.6, 1, 0.5)[k % 4], bone)
            pieces += e
            bones.update(b)
    for line in lines:
        crust.cut(rope(line, 0.0022, 3), 0.005)
    for at_, r in holes:
        crust.cut(ball(at_, r), 0.003)
    crust.uneven(60, 0.003, 4)
    return [Piece(name + "Crust", crust, shell, 50 * len(spots), bone=bone), *pieces], bones


def barnacles(who):
    F = who.on_face
    return colony("Mite", [who.clays["face"], who.clays["bare"]], F(0.0, 0.09, 0.0),
                  [(F(*p), r, looks) for p, r, looks in (((-0.215, -0.07, 0.010), 0.039, True), ((-0.190, -0.09, -0.045), 0.031, True), ((-0.232, -0.05, -0.042), 0.025, False),
                                                         ((-0.222, -0.05, 0.062), 0.029, True), ((-0.165, -0.10, -0.088), 0.022, False), ((-0.170, -0.10, 0.015), 0.017, False))], "head")


def paunch(who, more=0.0):
    """The shapes of his belly, so that the coat can be stretched over it. Returns its middle too."""
    m = measure(who, 0.115)
    c, r = who.up(m[0] + 0.075, min(m[1] - m[3], -0.16) + 0.015, 0.110), lambda *v: tuple(q * who.s + more for q in v)
    return c, [ball(c, r(0.160, 0.130, 0.155), (-8, 0, 0)), ball(c + V((0.035, -0.045, -0.085)), r(0.138, 0.108, 0.104)), ball(c + V((0.100, -0.045, -0.120)), r(0.080, 0.075, 0.070))]


def belly(who):
    """Bald, sore and full of veins. It is why the button went."""
    up, (c, shapes), m = who.up, paunch(who), measure(who, 0.30)
    clay = Clay(np.array(c) - (0.26, 0.24, 0.29), np.array(c) + (0.28, 0.32, 0.46), 0.0044)
    for shape in shapes:
        clay.add(shape, 0.05)
    clay.add(limb(c, 0.13, up(m[0] + 0.02, m[1] - m[3] * 0.45, 0.33), 0.11), 0.08)                # it runs up under the coat
    clay.add(limb(c + V((-0.11, -0.040, 0.085)), 0.050, c + V((0.12, -0.045, 0.100)), 0.046), 0.03)      # a roll above, pressed out by the coat
    creases = [[skin_point([clay], c, c + V((x, -0.3, h - 0.020 * math.cos(x * 9) + 0.05 * x))) for x in np.linspace(-0.24, 0.26, 9)] for h in (0.055, 0.150)]
    clay.carve(creases, 0.0060, 0.030)
    navel = V(skin_point([clay], c, c + V((0.045, -0.30, -0.060))))
    clay.add(ball(navel + V((0.004, 0.006, 0)), (0.036, 0.020, 0.028)), 0.02).cut(ball(navel + V((0.006, -0.008, 0)), (0.026, 0.020, 0.0085), (0, -14, 0)), 0.008)
    clay.add(ball(navel + V((0.014, 0.004, 0.001)), (0.014, 0.012, 0.009)), 0.006)
    clay.folds(20, 0.0045, 8, (0.5, 1, 1.3), 0.3, lambda x, y, z: smoothstep(c.z + 0.02, c.z - 0.10, z) * 0.9 + 0.25)
    blue = []
    for k, (x, z, wx, wz) in enumerate(((-0.09, 0.05, 0.8, -0.6), (0.10, 0.06, -0.5, -0.9), (-0.08, -0.08, 0.9, 0.15), (0.11, -0.05, -0.9, -0.4), (0.0, 0.10, 0.3, -1))):
        for line in veins(c + V((x, -0.2, z)), (wx, 0, wz), (0, -1, 0), 0.15, 40 + k, 0.0050):
            laid = [(*skin_point([clay], c, q[:3], -0.0008), q[3]) for q in line]
            blue.append(laid)
            clay.add(rope(laid, 0, 3), 0.005)
    spots = scatter(clay, 15, 9, lambda p: (p[:, 1] < c.y - 0.05) * 1.0, 0.035)
    clay.warts(spots, (0.0045, 0.0110), 3, 0.5)
    sore = near(*[(q, 0.022) for q in spots], (navel, 0.055), (c + V((0.03, -0.12, -0.12)), 0.12))
    low = lambda p: smoothstep(c.z - 0.02, c.z - 0.16, p[:, 2]) * 0.75                                # where the blood gathers
    return [Piece("Belly", clay, pallid, 700, "Skin", {"flush": lambda p: np.maximum(sore(p) * 0.9, low(p)), "stripes": lambda p: along([[q[:3] for q in line] for line in blue], 0.0080)(p) * 0.9,
                                                   "line": lambda p: along(creases, 0.018)(p) * 0.7,
                                                   "spots": lambda p: smoothstep(0.05, 0.35, noise(*p.T, 9.0, 6)) * 0.9, "wet": lambda p: np.ones(len(p)) * 0.7}, only=["hips", "spine"])], {}


def fish(at_, way, size=1.0):
    """Caught by the beard some time ago."""
    w = V(way).normalized()
    spin = math.degrees(math.atan2(-w.z, w.x))
    fix = Place(at_, (0, spin, 0), size)
    clay = room([fix(0.09, 0, 0), fix(-0.13, 0, 0)], 0.07, 0.0021)
    clay.add(fix.ball((0.020, 0, 0), (0.066, 0.021, 0.034))).add(limb(fix(-0.02, 0, 0.002), 0.018 * size, fix(-0.088, 0.004, 0.008), 0.0085 * size), 0.02)
    for z in (-1, 1):
        clay.add(limb(fix(-0.085, 0.004, 0.008), 0.006, fix(-0.132, 0.010, 0.008 + 0.040 * z), 0.0042), 0.016)
        clay.add(limb(fix(-0.085, 0.004, 0.008), 0.006, fix(-0.118, 0.008, 0.008 + 0.020 * z), 0.0042), 0.016)
    clay.add(limb(fix(0.01, 0, 0.030), 0.006, fix(-0.035, 0.004, 0.052), 0.0040), 0.016)
    mouth = fix(0.084, -0.002, -0.006)
    clay.add(ring(mouth, fix.way(1, 0, 0), 0.0125 * size, 0.0050 * size, 16), 0.008).cut(ball(mouth, 0.0105 * size), 0.003)
    clay.carve([[fix(0.040, -0.030, 0.020), fix(0.030, -0.030, 0.0), fix(0.038, -0.030, -0.022)]], 0.002, 0.006).uneven(40, 0.003, 2)
    e, b = bead("Fish", fix(0.056, -0.0150, 0.012), 0.0125 * size, (0.1, -1, 0.35), "#9aa39a", "#e9dfb0", 48, 22, 1, "beard2")
    return [Piece("Fish", clay, scales, 200, "Skin", {"flush": near((mouth, 0.03), (fix(-0.12, 0, 0), 0.04)), "wet": lambda p: np.ones(len(p))}, bone="beard2"), *e], b


# ------------------------------------------------------------------------ cap

def cap(who):
    """A captain's cap that was held on to for seventy years: the top is squashed on the windy side and blown up on the other."""
    peak = V(outermost([who.clays["bare"]], who.up(0, 0, 0.60), who.up(0, 0, 1.0), 0.6))
    sit = Place(peak + who.up(0.005, -0.035, 0.800) - who.up(0, 0, 0.845), (1, -who.lean - 3, -5), 1.22 * float(np.clip(measure(who, 0.72)[2] / 0.245, 0.95, 1.25)))
    up = sit.way(0, 0, 1)
    top = Clay(np.array(sit.at) - (0.36, 0.34, 0.18), np.array(sit.at) + (0.38, 0.34, 0.32), 0.0045)
    top.add(disc(sit(0, 0, 0.022), up, 0.168 * sit.size, 0.036 * sit.size, 0.008))
    top.add(sit.ball((0.022, 0.006, 0.082), (0.232, 0.222, 0.050)), 0.022)
    top.add(sit.ball((0.095, 0.0, 0.108), (0.125, 0.165, 0.058)), 0.05)           # the wind is in there
    top.add(sit.ball((0.02, -0.120, 0.102), (0.125, 0.075, 0.045)), 0.04)          # the stiff front
    top.cut(sit.ball((-0.145, 0.0, 0.165), (0.120, 0.135, 0.062)), 0.05)           # where his hand always lies
    for k, a in enumerate((-2.5, -1.3, -0.45, 0.5, 1.5, 2.5)):                       # creases that run from the button to the rim
        line = [sit(0.03 + math.cos(a + 0.25 * s) * 0.21 * s, math.sin(a + 0.25 * s) * 0.20 * s, 0.30) for s in (0.18, 0.45, 0.72, 0.98)]
        top.carve([[skin_point([top], sit(p_x, p_y, 0.07), p, 0.002) for p, (p_x, p_y) in
                    zip(line, [(0.03 + math.cos(a + 0.25 * s) * 0.21 * s, math.sin(a + 0.25 * s) * 0.20 * s) for s in (0.18, 0.45, 0.72, 0.98)])]], 0.005, 0.022)
    top.uneven(11, 0.008, 4).folds(15, 0.0055, 9, (0.7, 0.7, 1.3))
    rim = [sit(0.022 + 0.236 * math.cos(a), 0.006 + 0.226 * math.sin(a), 0.078) for a in np.linspace(0, math.tau, 48, False)]
    edge = [skin_point([top], sit(0.02, 0.0, 0.075), p, 0.001) for p in rim]
    seam = room(edge, 0.02, 0.0036)
    seam.add(rope(edge, 0.0092, 2, True))
    visor = Clay(np.array(sit.at) - (0.32, 0.38, 0.18), np.array(sit.at) + (0.34, 0.08, 0.20), 0.0034)
    outer = []
    for a in np.linspace(math.radians(-66), math.radians(66), 130):
        bent = smoothstep(0.05, 0.95, math.sin(a))                                  # the lee half has given up
        reach = 0.100 * math.cos(a * 1.05) ** 0.7
        p = [sit(math.sin(a) * (0.158 + reach * q), -math.cos(a) * (0.156 + reach * q), 0.004 - 0.040 * q ** 1.4 * (1 - bent * 0.6) + 0.085 * bent * q * q) for q in (0, 0.5, 1)]
        visor.add(limb(p[0], 0.0066, p[1], 0.0060), 0.001).add(limb(p[1], 0.0060, p[2], 0.0056), 0.001)
        outer.append(p[2])
    visor.add(rope(outer[::6], 0.0090, 3), 0.002)
    cord = room([sit(0.17 * math.sin(a), -0.17 * math.cos(a), 0.016) for a in (-1.2, 0, 1.2)], 0.04, 0.0021)
    twist = [[], []]
    for i, a in enumerate(np.linspace(-1.15, 1.15, 70)):
        for h in (0, 1):
            b = i * 0.75 + h * math.pi
            twist[h].append(sit(math.sin(a) * (0.1735 + 0.0042 * math.cos(b)), -math.cos(a) * (0.1735 + 0.0042 * math.cos(b)), 0.017 + 0.0042 * math.sin(b)))
    for line in twist:
        cord.add(rope(line, 0.0064, 1))
    for a in (-1.18, 1.18):
        out = sit.way(math.sin(a), -math.cos(a), 0)
        cord.add(disc(sit(math.sin(a) * 0.176, -math.cos(a) * 0.176, 0.017), out, 0.0190, 0.009, 0.003)).add(ball(sit(math.sin(a) * 0.182, -math.cos(a) * 0.182, 0.017), 0.010), 0.004)
    sign = Place(sit(0.012, -0.196, 0.056), (sit.rot[0] - 14, sit.rot[1] + 9, sit.rot[2]), 1.45)  # the anchor, a bit crooked
    anchor = room([sign.at], 0.085, 0.0019)
    anchor.add(sign.ball((0, 0.007, 0.0), (0.036, 0.015, 0.042)))
    front = lambda x, z, r: (*sign(x, -0.011, z), r * sign.size)
    anchor.add(rope([front(0, 0.028, 0.0046), front(0, -0.030, 0.0050)], 0, 1), 0.001)
    anchor.add(rope([front(-0.015, 0.017, 0.0042), front(0.015, 0.017, 0.0042)], 0, 1), 0.001)
    anchor.add(rope([front(-0.026, -0.008, 0.0030), front(-0.019, -0.024, 0.0050), front(0, -0.032, 0.0055), front(0.019, -0.024, 0.0050), front(0.026, -0.008, 0.0030)], 0, 3), 0.001)
    anchor.add(ring(sign(0, -0.011, 0.034), sign.way(0, 1, 0), 0.0105, 0.0040, 14), 0.001)
    drop = Clay(np.array(sit(0.10, -0.14, 0.11)) - 0.11, np.array(sit(0.10, -0.14, 0.11)) + 0.13, 0.0026)   # the gulls are not tied on
    splash = [(0.075, -0.150, 0.030), (0.110, -0.128, 0.024), (0.045, -0.170, 0.018), (0.100, -0.176, 0.018), (0.150, -0.150, 0.014), (0.185, -0.140, 0.010), (0.100, -0.215, 0.011)]
    laid = [(V(skin_point([top], sit(x * 0.4, y * 0.4, 0.06), sit(x, y, 0.135))), r) for x, y, r in splash]
    for q, r in laid:
        drop.add(ball(q, (r, r, r * 0.5)), 0.012)
    for (q, r), (o, _) in zip(laid[1:], [laid[0]] * 6):
        drop.add(limb(o, 0.008, q, 0.007), 0.010)
    more, bones = colony("CapMite", [top], sit(0, 0, 0.05), [(sit(-0.150, -0.150, 0.088), 0.021, True), (sit(-0.185, -0.110, 0.082), 0.017, False), (sit(-0.115, -0.170, 0.080), 0.014, False)], "cap", 7)
    bones["cap"] = Bone(sit(0, 0, 0), sit(0, 0, 0.13), "head", 0.2)
    return [Piece("Cap", top, navy, 650, bone="cap"), Piece("CapPiping", seam, piping, 220, bone="cap"), Piece("Visor", visor, patent, 240, bone="cap", thin=True),
            Piece("CapCord", cord, brass, 220, bone="cap"), Piece("Anchor", anchor, brass, 220, bone="cap", thin=True),
            Piece("Dropping", drop, lime, 90, bone="cap"), *more], bones, sit


def cap_string(who, sit):
    """Holds the cap down and cuts into the cheeks. It is tied in a bow on the windy side, and the ends fly over the beard."""
    F, clays = who.on_face, [who.clays["face"], who.clays["bare"]]
    right = [sit(-0.160, -0.075, 0.0), F(-0.245, -0.02, 0.10), F(-0.215, -0.07, -0.02), F(-0.170, -0.09, -0.125), F(-0.08, -0.07, -0.215), F(0.05, -0.04, -0.240)]
    left = [sit(0.172, 0.030, 0.0), F(0.250, 0.10, 0.12), F(0.260, 0.09, 0.0), F(0.210, 0.07, -0.14), F(0.05, -0.04, -0.240)]
    clay = room(right + left, 0.10, 0.0026)
    for line in (right, left):
        laid = [outermost(clays, F(0.02, 0.08, 0.0), p, 0.6, 0.0035) for p in curve(line[1:], 4)]
        clay.add(rope([line[0], *laid], 0.0072, 2))
    knot = V(outermost(clays, F(0.02, 0.08, 0.0), F(-0.170, -0.09, -0.125), 0.6, 0.009))
    clay.add(ball(knot, 0.0150), 0.002)
    for loop in ([(0, 0, 0), (0.030, -0.014, 0.028), (0.062, -0.010, 0.024), (0.040, -0.006, 0.004), (0, 0, 0)],
                 [(0, 0, 0), (0.014, -0.018, -0.030), (0.052, -0.016, -0.040), (0.048, -0.010, -0.012), (0, 0, 0)],
                 [(0, 0, 0), (0.050, -0.030, 0.006), (0.110, -0.050, -0.006), (0.165, -0.066, 0.016)], [(0, 0, 0), (0.040, -0.030, -0.022), (0.090, -0.056, -0.018), (0.135, -0.070, -0.040)]):
        clay.add(rope([knot + V(p) * 1.25 for p in loop], 0.0062, 4), 0.001)
    return [Piece("CapString", clay, twine, 220, only=["head", "jaw", "cap"])], {}


# ----------------------------------------------------------------------- pipe

def pipe(who):
    """In the lee corner of the mouth, and it points where everything points. The bowl has given in to the wind as well."""
    F = who.on_face
    stem = [(*F(0.150, -0.085, -0.112), 0.0090), (*F(0.222, -0.155, -0.110), 0.0095), (*F(0.305, -0.196, -0.108), 0.0102), (*F(0.380, -0.212, -0.096), 0.0110), (*F(0.432, -0.214, -0.082), 0.0125)]
    foot, rim = F(0.488, -0.216, -0.052), F(0.545, -0.220, 0.056)
    lift, way = (rim - foot).normalized(), (V(stem[-1][:3]) - V(stem[-2][:3])).normalized()
    mouthpiece = room(stem, 0.03, 0.0019)
    mouthpiece.add(rope(stem, 0, 5))
    bowl = room([foot, rim, stem[-1][:3]], 0.06, 0.0021)
    bowl.add(rope([(*V(stem[-1][:3]), 0.0155), (*foot, 0.023)], 0, 1))
    bowl.add(ball(foot + lift * 0.018, (0.036, 0.036, 0.038)), 0.016).add(limb(foot + lift * 0.022, 0.035, rim, 0.042), 0.014)
    bowl.cut(half_space(rim + lift * 0.004, -lift), 0.004)
    bowl.add(ring(rim - lift * 0.002, lift, 0.0375, 0.0068, 24), 0.003)
    bowl.cut(limb(rim - lift * 0.030, 0.022, rim + lift * 0.05, 0.030), 0.003)
    bowl.uneven(30, 0.002, 3)
    ferrule = room([stem[-1][:3]], 0.03, 0.0016)
    ferrule.add(disc(V(stem[-1][:3]), way, 0.0178, 0.009, 0.003))
    coal = room([rim], 0.045, 0.0022)
    coal.add(ball(rim - lift * 0.016, (0.0268, 0.0268, 0.012))).uneven(60, 0.006, 8)
    wisp = [(*(rim + LEE * q + V((0, 0.010 * math.sin(q * 30), 0.006 + 0.10 * q + 0.014 * math.sin(q * 34 + 0.5)))), r)
            for q, r in ((-0.012, 0.010), (0.03, 0.017), (0.075, 0.023), (0.12, 0.018), (0.165, 0.025), (0.215, 0.017), (0.26, 0.012), (0.31, 0.003))]
    cloud = room(wisp, 0.05, 0.0028)
    cloud.add(rope(wisp, 0, 4))
    for k, (x, y, z, r) in enumerate(wisp[1:-2]):                                    # little rolls on both sides
        cloud.add(ball((x + 0.008, y - 0.006, z + r * (0.75 if k % 2 else -0.75)), (r * 1.1, r * 0.8, r * 0.75)), 0.006)
    bones = {"pipe": Bone(stem[0][:3], foot, "jaw", 0.04), "smoke": Bone(rim, V(wisp[-1][:3]), "pipe", 0.05)}
    return [Piece("PipeStem", mouthpiece, ebonite, 70, bone="pipe"), Piece("PipeBowl", bowl, briar, 200, bone="pipe"), Piece("PipeRing", ferrule, brass, 40, bone="pipe"),
            Piece("Ember", coal, ember, 30, "Glow", bone="pipe"), Piece("Smoke", cloud, smoke, 160, bone="smoke")], bones


# ----------------------------------------------------------------------- coat

def measure(who, z):
    """Middle and half width and depth of the bare body at a height, all in the measure of who.up()."""
    line = np.linspace(-0.6, 0.6, 121)
    x, y = np.meshgrid(line, line, indexing="ij")
    start, dx, dy = (np.array(who.up(*q), "f4") for q in ((0, 0, z), (1, 0, z), (0, 1, z)))
    points = start + x.reshape(-1, 1) * (dx - start) + y.reshape(-1, 1) * (dy - start)
    full = (who.clays["bare"].distance(points) < 0).reshape(x.shape)
    if not full.any():
        return 0.0, 0.0, 0.10, 0.10
    (x0, x1), (y0, y1) = ((line[full.any(1 - k)].min(), line[full.any(1 - k)].max()) for k in (0, 1))
    return (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2


def neckline(who, x, y):
    """Height of the upper edge of the coat, in the measure of who.up(): low under the chin, high behind the neck and on the shoulders."""
    if not hasattr(who, "yoke"):
        ends = [(who.tilt.inverted() @ (who.arm[side][0] - who.up(0, 0, 0))) / who.s for side in (".R", ".L")]
        who.yoke = (ends[0].z + ends[1].z) / 2 - 0.10, min(abs(e.x) for e in ends) - 0.105
    return np.minimum(who.yoke[0] + 0.50 * y + 2.2 * np.maximum(0, np.abs(x) - who.yoke[1]), who.yoke[0] + 0.20 + 0.25 * y)


def coat(who):
    """A short oilskin coat. The storm presses it flat on his right, blows it up on his left and has torn a button off."""
    up, s, g = who.up, who.s, who.girth * who.s
    n, x0 = up(0, 0, 0.36).z, up(0, 0, 0.36).x
    coat_ = Clay((-0.74, -0.50, n - 0.58), (0.84, 0.48, n + 0.52), 0.0058)
    sizes = [(z, *measure(who, z)) for z in (0.56, 0.45, 0.34, 0.22, 0.10)]
    deep = float(np.clip(np.mean([(m[4] + 0.026) / (m[3] + 0.032) for m in sizes]), 0.80, 1.05))
    core = [(m[1] + 0.019, m[2] / deep, m[0], max(m[3] + 0.032, 0.17)) for m in sizes]              # pressed flat against the ribs on his right, loose on his left
    core += [(0.050, core[-1][1], -0.03, 0.262), (0.090, core[-1][1], -0.16, 0.300)]                  # and out to the lee below
    coat_.add(squeezed(rope([(*up(*p[:3]), p[3] * s) for p in core], 0, 4), deep))
    trunk = coat_.copy()
    for shape in paunch(who, 0.019)[1]:
        coat_.add(shape, 0.05)
    for side in (".R", ".L"):
        leg = flesh_at(who.clays["bare"], who.hip[side].lerp(who.knees[side], 0.5)) + 0.024
        coat_.add(limb(who.hip[side], leg + 0.012, who.knees[side], leg), 0.06)                   # pressed against the legs
        a, b = who.arm[side][:2]
        arm = flesh_at(who.clays["arm" + side], a.lerp(b, 0.3)) + 0.026
        coat_.add(limb(a.lerp(up(0, 0, 0.48), 0.30), arm, a.lerp(b, 0.30), arm), 0.06)
    x, y, z = coat_.grid()
    round_ = np.arctan2(y, x - x0 - 0.1)
    low = 1 - smoothstep(n - 0.36, n - 0.12, z)
    coat_.d = coat_.d - np.sin(round_ * 8 + z * 9 + 0.6 * np.sin(round_ * 3)) * 0.016 * low * smoothstep(x0 - 0.15, x0 + 0.25, x)
    coat_.folds(8, 0.014, 21, (0.5, 0.7, 1.25)).folds(17, 0.006, 23, (0.4, 0.7, 1.3)).uneven(5, 0.010, 2)
    inner, skin = coat_.copy().swell(-0.0155), coat_.copy()

    front_x = lambda z: x0 + 0.020 + 0.14 * (n - z)                                # the line where it is buttoned
    strip = plate([(front_x(1.0) - 0.030, 1.0), (front_x(1.0) + 0.022, 1.0), (front_x(0.2) + 0.022, 0.2), (front_x(0.2) - 0.030, 0.2)], -0.35, 0.55, 0.004)
    coat_.merge(patch(skin, strip, 0.0065), 0.002)
    pocket = Place(skin_point([skin], up(0, 0, 0.16), up(0, 0, 0.16) + V((-0.24, -0.30, -0.02))), (0, 8, 36))
    coat_.merge(patch(skin, block(pocket.at, (0.145, 0.24, 0.120), 0.02, pocket.rot), 0.0085, 0.006), 0.002)
    coat_.merge(patch(skin, block(pocket(0, 0, 0.060), (0.168, 0.24, 0.048), 0.01, pocket.rot), 0.0165, 0.006), 0.002)
    coat_.without(inner, 0, 0.002)

    back = np.array(who.tilt.inverted(), "f4") / s

    def above(x, y, z):
        """Everything over the neckline."""
        x, y, z = x - who.base.x, y - who.base.y, z - who.base.z
        q = [back[i, 0] * x + back[i, 1] * y + back[i, 2] * z for i in range(3)]
        return (neckline(who, q[0], q[1]) - (q[2] - who.low)) * s * 0.7
    coat_.cut((np.full(3, -1e3), np.full(3, 1e3), above), 0.004)
    coat_.cut(half_space((x0 + 0.12, 0, n - 0.415), (-0.24, 0, 0.97)), 0.004)        # the hem
    split = n - 0.222                                                                # below this button it has blown open
    coat_.cut(plate([(front_x(split) + 0.018, split), (front_x(0.3) + 0.018, 0.18), (x0 + 0.36, 0.18), (x0 + 0.335, split - 0.16), (x0 + 0.24, split - 0.045)], -0.35, 0.50, 0.002), 0.003)
    coat_.cut(plate([(front_x(1.0) + 0.021, 1.0), (front_x(1.0) + 0.028, 1.0), (front_x(split) + 0.028, split), (front_x(split) + 0.021, split)], -0.35, 0.50, 0.001), 0.002)

    def wall(x, z, way):
        """Where the cloth is, in front (-1) or behind (1)."""
        return float(skin_point([skin], V((x, 0, z)), V((x, way, z)))[1]) - 0.006 * way

    y = wall(x0 + 0.14, n - 0.245, 1)
    behind = cloth(coat_, [(x0 + 0.14, y, n - 0.245, 0.140), (x0 + 0.32, y + 0.004, n - 0.230, 0.135), (x0 + 0.54, y - 0.010, n - 0.155, 0.110), (x0 + 0.74, y - 0.030, n - 0.145, 0.090),
                           (x0 + 0.93, y - 0.045, n - 0.060, 0.070), (x0 + 1.04, y - 0.055, n - 0.050, 0.055)], 0.030, seed=3)
    y = wall(x0 + 0.325, n - 0.300, -1)
    before = cloth(coat_, [(x0 + 0.310, y, n - 0.300, 0.080), (x0 + 0.40, y - 0.006, n - 0.318, 0.096), (x0 + 0.52, y - 0.026, n - 0.322, 0.094), (x0 + 0.66, y - 0.022, n - 0.350, 0.082),
                           (x0 + 0.82, y - 0.006, n - 0.312, 0.064), (x0 + 0.94, y + 0.004, n - 0.318, 0.050)], 0.030, seed=8)
    collar = []
    for a in np.linspace(math.radians(-154), math.radians(154), 230):                # 0 is behind
        out, r = V((math.sin(a), math.cos(a), 0)), 0.3
        for _ in range(3):
            h = float(neckline(who, out.x * r, out.y * r))
            base = V(outermost([trunk], up(0, 0, h), up(out.x * r, out.y * r, h), 0.62, -0.004))
            r = (base - up(0, 0, h)).length / s
        lee = smoothstep(-0.2, 1.0, out.x)
        stand, away = (up(0, 0, 1) - up(0, 0, 0)).normalized(), (base - up(0, 0, h)).normalized()
        tip = base + stand * (0.080 + 0.055 * lee) + away * (0.016 + 0.012 * lee) + LEE * 0.050 * lee + V((0, 0, 0.012 * lee * math.sin(a * 11)))
        half = base.lerp(tip, 0.5) + away * 0.016 * lee
        coat_.add(limb(base - stand * 0.030, 0.0095, half, 0.0088), 0.003).add(limb(half, 0.0088, tip, 0.0086), 0.003)
        collar.append(tip)
    coat_.add(rope(collar[::8], 0.0125, 3), 0.003)

    marks = onto([skin], [(front_x(h), -0.5, h) for h in np.linspace(n - 0.06, n - 0.40, 12)], lambda p: V((p[0], 0, p[2])), 0.006)
    stitches = [[p + V((dx, 0, 0)) for p in marks] for dx in (-0.024, 0.016)]
    fine = coat_.copy()
    fine.carve(stitches, 0.0014, 0.005)
    bones = chain("tailA", [behind(q) for q in (0.20, 0.45, 0.72, 1.0)], "hips", 0.13, soft=0.08)
    bones.update(chain("tailB", [before(q) for q in (0.18, 0.45, 0.72, 1.0)], "hips", 0.11, soft=0.07))
    thread = lambda p: along(stitches, 0.0035)(p) * (np.sin(p[:, 2] * 420) > -0.2)
    pieces = [Piece("Coat", coat_, oilskin, 2200, masks={"thread": thread}, fine=fine, only=["hips", "spine", "chest", *bones], thin=True)]

    for k, h in enumerate((-0.130, -0.190, -0.250)):                                 # the third one went overboard
        p = V(skin_point([coat_], V((front_x(n + h) - 0.004, 0, n + h)), V((front_x(n + h) - 0.004, -1, n + h))))
        out = outward(skin, p, 0.02)
        if k == 2:
            ends = room([p], 0.06, 0.0014)
            ends.add(rope([p + V((-0.004, 0, 0)), p + out * 0.016 + V((0.004, 0, 0.004)), p + out * 0.018 + V((0.022, 0, 0.0)), p + out * 0.010 + V((0.040, 0, 0.006))], 0.0022, 4))
            ends.add(rope([p + V((0.004, 0, 0.004)), p + out * 0.010 + V((0.010, 0, -0.006)), p + out * 0.016 + V((0.030, 0, -0.012))], 0.0020, 4), 0.001)
            pieces.append(Piece("Thread", ends, twine, 60, bone="spine"))
            continue
        b = room([p], 0.055, 0.0018)
        b.add(disc(p + out * 0.005, out, 0.0310, 0.0085, 0.005)).cut(disc(p + out * 0.0160, out, 0.0215, 0.0050, 0.002), 0.002)
        b.add(ball(p + out * 0.0100, 0.0095), 0.003).add(ring(p + out * 0.0130, out, 0.0255, 0.0038, 20), 0.001)
        pieces.append(Piece(f"Button{k}", b, brass, 80, bone="spine"))
    glass = Place(pocket(0.010, -0.004, 0.072), (pocket.rot[0] + 4, -22, pocket.rot[2]))
    spy = room([glass(0, 0, -0.06), glass(0, 0, 0.17)], 0.05, 0.0020)
    for low_, high_, r in ((-0.06, 0.075, 0.0265), (0.07, 0.125, 0.0215), (0.12, 0.160, 0.0175)):
        spy.add(limb(glass(0, 0, low_), r, glass(0, 0, high_), r * 0.97), 0)
        spy.add(ring(glass(0, 0, high_), glass.way(0, 0, 1), r * 0.98, 0.0050, 22), 0.001)
    spy.cut(half_space(glass(0, 0, 0.166), glass.way(0, 0, -1)), 0.002)
    spy.cut(disc(glass(0, 0, 0.168), glass.way(0, 0, 1), 0.012, 0.010, 0.002), 0.002)
    pieces.append(Piece("Spyglass", spy, brass, 150, bone="spine"))
    return pieces, bones


def sleeve(who, side, reach, seed):
    """From the shoulder to a wide cuff. reach: how much of the forearm it hides."""
    a, b, wrist, way = who.arm[side][:4]
    c, arm = b.lerp(wrist, reach), who.clays["arm" + side]
    up_, fore = flesh_at(arm, a.lerp(b, 0.5)), flesh_at(arm, b.lerp(wrist, 0.5))
    wide = max(fore + 0.030, 0.056)
    clay = room([a, b, c], 0.14, 0.0052)
    clay.add(rope([(*a, up_ + 0.034), (*a.lerp(b, 0.55), up_ + 0.024), (*b, max(up_, fore) + 0.026), (*c, wide), (*(c + way * 0.03), wide + 0.002)], 0, 4))
    clay.folds(15, 0.011, seed, (0.9, 0.9, 1.2)).folds(28, 0.005, seed + 1)
    clay.cut(half_space(c, -way), 0.003)
    clay.add(ring(c - way * 0.022, way, wide, 0.0120, 26), 0.004).add(ring(c - way * 0.004, way, wide + 0.0005, 0.0100, 26), 0.004)
    clay.cut(limb(c - way * 0.045, wide - 0.018, c + way * 0.06, wide - 0.004), 0.004)
    return [Piece("Sleeve" + side, clay, oilskin, 500, only=["chest", "upperarm" + side, "forearm" + side])], {}


# ---------------------------------------------------------------------- boots

def boot(who, side, seed, k=1.17):
    """Iron, because leather took off. Bolts as big as plums."""
    s = -1 if side == ".R" else 1
    foot = V(who.at["foot" + side])
    at = lambda x, y, z: foot + V((s * x, y, z)) * k                                # x: outwards
    clay = Clay(at(-s * 0.15, -0.28, -0.004), at(s * 0.17, 0.16, 0.27), 0.0047)
    clay.add(limb(at(0, 0.012, 0.09), 0.092 * k, at(-0.004, 0.006, 0.25), 0.098 * k))
    clay.add(ball(at(0, 0.020, 0.075), (0.102 * k, 0.114 * k, 0.088 * k)), 0.04)
    clay.add(ball(at(0.022, -0.125, 0.066), (0.114 * k, 0.126 * k, 0.088 * k), (0, 0, s * 10)), 0.05)
    clay.uneven(13, 0.008, seed)
    bare = clay.copy()
    clay.merge(patch(bare, half_space(at(0, -0.150, 0), (0, 1, 0.25)), 0.0085, 0.004), 0.001)                          # toe cap
    clay.merge(patch(bare, block(at(0, 0, 0.140), (0.5, 0.6, 0.050 * k), 0.006, (5, 0, 0)), 0.0100, 0.004), 0.001)     # the strap
    clay.merge(patch(bare, block(at(0, 0.17, 0.12), (0.070, 0.28, 0.6), 0.006), 0.0080, 0.004), 0.001)                 # and up the heel
    clay.cut(half_space(at(0, 0, 0.218), (-s * 0.10, 0, -1)), 0.003)
    clay.add(ring(at(-0.004, 0.007, 0.214), (s * 0.10, 0, 1), 0.0975 * k, 0.0135, 30), 0.003)
    clay.cut(limb(at(0, 0.007, 0.195), 0.078 * k, at(0, 0.006, 0.30), 0.090 * k), 0.004)
    sole = bare.copy().swell(0.017)
    sole.cut(half_space(at(0, 0, 0.040), (0, 0, -1)), 0.003)
    clay.merge(sole, 0.002)
    clay.cut(half_space((0, 0, 0.0), (0, 0, 1)), 0.003)
    for q in (-0.185, -0.115, -0.045, 0.025):                                       # notches that grip the deck
        clay.cut(block(at(0, q, 0.0), (0.40, 0.018, 0.026), 0.004), 0.004)
    for a in np.linspace(-1.35, 1.35, 7):                                            # rivets round the toe cap
        clay.add(ball(skin_point([clay], at(0.018, -0.135, 0.03), at(0.018 + math.sin(a), -0.162, 0.03 + math.cos(a))), 0.0105), 0.001)
    clay.uneven(40, 0.0016, seed + 1)
    pieces = [Piece("IronBoot" + side, clay, iron, 450, only=["shin" + side, "foot" + side])]
    spin = float(np.random.default_rng(seed).uniform(0, 60))
    for w in (-0.85, 0.05, 0.95):
        p = V(skin_point([clay], at(0, 0.004, 0.150), at(w, -0.62, 0.150), 0.003))
        out = (p - at(0, 0.004, 0.150)).normalized()
        head = disc(p + out * 0.010, out, 0.036, 0.018, 0.005)
        for j in range(3):
            u = Matrix.Rotation(math.radians(spin + 60 * j), 3, out) @ V((0, 0, 1))
            head = both(head, both(half_space(p + u * 0.029, u), half_space(p - u * 0.029, -u)))
        bolt = room([p], 0.062, 0.0032)
        bolt.add(head).add(disc(p, out, 0.042, 0.0060, 0.002), 0.001).add(ball(p + out * 0.025, 0.015), 0.006)
        pieces.append(Piece(f"Bolt{len(pieces)}{side}", bolt, iron, 50, bone="shin" + side))
    if side == ".L":
        return pieces, {}
    more, bones = colony("BootMite", [clay], at(0.02, -0.10, 0.02), [(at(0.06, -0.20, 0.13), 0.022, True), (at(0.095, -0.17, 0.11), 0.017, False), (at(0.03, -0.215, 0.14), 0.014, False)], "foot.R", 9)
    return pieces + more, bones


# ------------------------------------------------------------------------ him

LEGS = 0.48


class Captain(Gustling):
    def _fur(self, *args):
        """No fur where the coat and the cap are, or it pokes through."""
        def covered(p):
            z = (p - np.array(self.up(0, 0, 0), "f4")) @ np.array(self.tilt, "f4")[:, 2] / self.s
            return np.maximum(smoothstep(0.64, 0.58, z) * smoothstep(-0.10, -0.06, z), smoothstep(0.765, 0.785, z))
        self.bald = covered
        super()._fur(*args)


who = Captain(height=1.42, girth=0.98, lean=16, legs=LEGS, seed=7, boots=False, hands=((-0.305, -0.085, 0.905 + LEGS), (0.235, -0.365, 0.300 + LEGS)), grip=(0.35, 0.5),
              palms=((1, 0.1, -0.5), (-0.3, 1, -0.1)), lids=(0.05, 0.95), third=0, ears=".L")
who.swap("Eye.L").swap("Tear").swap("Brow.R", brow(who, ".R", 0.17, 0.0125, 6, 31)).swap("Brow.L", brow(who, ".L", 0.27, 0.0150, 7, 32))
cap_pieces, cap_bones, cap_place = cap(who)
who.add(beard(who), (cap_pieces, cap_bones), cap_string(who, cap_place), loose_eye(who, cap_place), barnacles(who), pipe(who), coat(who), belly(who),
        sleeve(who, ".R", 0.45, 41), sleeve(who, ".L", 0.55, 45), boot(who, ".R", 51), boot(who, ".L", 52))
b = who.bones["beard2"]
who.add(fish(b.head.lerp(b.tail, 0.6) + V((0, -0.072, -0.004)), (-0.55, 0, -0.55), 1.15))
spot = who.spot
who.finish("gustling_leeward", more_views={"boots": ((0.35, -1, 0.35), spot(0.0, 0, 0.12), 0.80), "cap": ((-0.15, -1, 0.30), spot(0.02, 0, 0.92 + LEGS), 0.75), "coat": ((-0.25, -1, 0.05), spot(0.08, 0, 0.26 + LEGS), 0.95)})
