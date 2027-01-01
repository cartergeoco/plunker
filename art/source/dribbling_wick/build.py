"""Wick, the youngest of the Dribblings: thin, gone soft in the middle, and very cool about it, which is hard work on a world with three suns.
A mohawk of drips that froze upwards, a clothes peg that keeps the nose on, a battery fan on a headband, an ice pack taped round the arm, and a
cut-off jacket that will never come off again, because Wick has melted into it. Swallows ice cubes, which one sees: the belly has melted open.
Faces -Y, 1.4 m tall without the mohawk."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from dribblings import *

kit.reset()
INK, CREAM = "#26232f", "#efe6d0"

# ------------------------------------------------------------------- colours

leather = fabric("Jacket", "#2b2a38", light="#4a4860", dark="#14131c", rough=0.28, dab=45, weave=0, wear=0.10, relief=0.0008, contrast=0.6, thread="#a39d92")
terry = fabric("Terry", CREAM, light="#fffaf0", dark="#a9997a", rough=0.95, dab=60, weave=500, contrast=1.1, thread=RASPBERRY)
plastic = fabric("Plastic", "#f1eadb", light="#ffffff", dark="#a79e8d", rough=0.35, dab=20, weave=0, wear=0.4, relief=0.0002, contrast=0.7, thread=RASPBERRY)
blades = fabric("Blades", RASPBERRY, light="#f2567f", dark="#7c1b3f", rough=0.35, dab=20, weave=0, wear=0.1, relief=0.0002, contrast=0.9)
rubber = fabric("CableRubber", INK, rough=0.5, weave=0)
steel = fabric("Steel", "#a9b0b8", light="#eef2f5", dark="#4b5058", rough=0.28, dab=50, weave=0, wear=1.0, metal=0.9, relief=0.0003)
pale_wood = fabric("Peg", "#d8a663", light="#f3d49c", dark="#8a5a2c", rough=0.7, dab=36, weave=0, contrast=1.8)
gel = fabric("IcePack", "#7fbbe8", light="#d3eeff", dark="#3a78b0", rough=0.30, dab=20, weave=0, contrast=1.2)
tape = fabric("Tape", "#c3c5c8", light="#eef0f1", dark="#74777d", rough=0.42, dab=30, weave=900, contrast=1.0)
ice = flesh("Ice", "#bfe6f5", light="#f6ffff", dark="#78b7d8", flush="#ffffff", rough=0.12, dab=30, pores=0.0001)
slime = flesh("Slime", "#cfe56a", light="#f8ffc8", dark="#86a53a", flush="#e9f5a0", rough=0.10, dab=30, pores=0.0001)
sore = wax("Sore", "#cf3c66", light="#ff9db2", dark="#6b1a45", stripes=None, belly=None, flush="#7a1d55", rough=0.24)
raw = wax("Mohawk", stripes="#c92a5c", tips="#f2e7b4", belly=None, rough=0.18, dab=18, dark="#3b6b3a")
bruise = wax("Bruise", "#8d3385", light="#d884c6", dark="#43154f", stripes=None, belly=None, flush="#5a1a66", rough=0.16)
lick = wax("Lick", "#c02f5f", light="#f79ab0", dark="#4d0f33", stripes="#8b2f86", belly=None, tips=BUTTER, flush="#5a1230", rough=0.16, dab=24)


def enamel(name):
    """Painted tin for the badges. Each mask is one colour."""
    s = Shader(name)
    c = rgb(BUTTER)
    for key, color in (("white", "#f6f1e2"), ("blue", "#5fb4e6"), ("yellow", "#f2a92c"), ("red", RASPBERRY), ("ink", INK)):
        c = s.mix(c, rgb(color), s.mask(key))
    c = s.mix(c, rgb("#3a3230"), s.cavity() * 0.5)
    return s.done(c, rough=s.noise(20, 3) * 0.2 + 0.2)


def blister(name):
    """A sac full of pus: sore where it grows out of the skin, yellow on top (mask "ripe"), wet, and lit from inside."""
    s = Shader(name)
    ripe = s.mask("ripe")
    c = s.mix(s.mix(rgb("#8a2416"), rgb("#ff9420"), ripe.step(0.0, 0.40)), rgb("#ffe250"), ripe.step(0.35, 0.85))
    return s.done(c, rough=0.10, emit=c, strength=0.5)


def organ(name):
    """Something alive that shines from inside, with veins all over it."""
    s = Shader(name)
    veins = s.noise(26, 4, 0.6, distort=2.0)
    line = 1 - (veins - 0.5).step(0.0, 0.05) - (0.5 - veins).step(0.0, 0.05)
    c = s.mix(rgb("#ff9a3c"), rgb("#9c1740"), line * 0.85 + s.cavity() * 0.5)
    return s.done(c, rough=0.15, emit=c, strength=0.9)


pus = blister("Pus")


# ------------------------------------------------------------------- helpers

class Place:
    """A spot with directions: x across, y out of it, z up. place(x, y, z) is the point in the world, place.rot the turn for block() and ball()."""

    def __init__(self, where, out, up=(0, 0, 1), roll=0.0):
        y = V(out).normalized()
        x = y.cross(V(up)).normalized()
        self.at, self.m = V(where), Matrix.Rotation(math.radians(roll), 3, y) @ Matrix((x, y, x.cross(y))).transposed()
        self.rot = self.turned(0, 0, 0)

    def __call__(self, x, y, z):
        return self.at + self.m @ V((x, y, z))

    def turned(self, x, y, z):
        """The turn of something that is turned inside this place first."""
        return tuple(math.degrees(a) for a in (self.m @ Matrix(turn((x, y, z)).tolist())).to_euler("XYZ"))

    def local(self, p):
        """Points of the world, seen from here."""
        return (p - np.array(self.at, "f4")) @ np.array(self.m, "f4")


METRE = 0.150 * math.pi / 180                                                    # so long is one degree round the chest


def ahead(angle):
    a = math.radians(angle)
    return V((math.sin(a), -math.cos(a), 0))


def unroll(who, x, y, z):
    """Degrees round the middle of the body: 0 in front, 90 on its left."""
    ax, ay = who.axis(z)
    return np.degrees(np.arctan2(x - ax, ay - y))


def border(outline, degrees, z, middle=0.0):
    """How far inside (below 0) or outside of an outline of (degrees, height) points something is, in metres."""
    u, best, inside = ((degrees - middle + 180) % 360 - 180) * METRE, 1e9, False
    pts = [(a * METRE, h) for a, h in outline]
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):
        ex, ez = bx - ax, bz - az
        t = np.clip(((u - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez), 0, 1)
        best = np.minimum(best, (u - ax - ex * t) ** 2 + (z - az - ez * t) ** 2)
        inside = inside ^ (((az <= z) != (bz <= z)) & (u < ax + (z - az) * ex / (ez if abs(ez) > 1e-9 else 1e-9)))
    return np.sqrt(best) * np.where(inside, -1, 1)


def even(d, times=2):
    """Evens a block of distances out between neighbours."""
    for axis in (0, 1, 2) * times:
        d = sum(np.roll(d, i, axis) for i in range(-3, 4)) / 7
    return d


class Wrap(Clay):
    """Clay for what lies round the body: for each cube it knows how high above the wax it is (up), at which angle and at which height."""

    def __init__(self, who, low, high, voxel):
        super().__init__(low, high, voxel)
        x, y, z = np.broadcast_arrays(*self.grid())
        bare = who.trunk(x, y, z)
        drips = np.clip(bare - who.clays["body"].distance(np.stack((x, y, z), -1).reshape(-1, 3)).reshape(self.count), 0, 0.04)
        self.up, self.degrees, self.z = bare - even(drips) * 1.5, unroll(who, x, y, z), z          # the drips below only show as soft ridges

    def crease(self, scale, amount, seed, stretch=(1, 1, 1), sharp=0.3):
        """Folds that push the whole cloth out, so that it stays as thick as it is."""
        x, y, z = self.grid()
        self.up = self.up - (np.exp(-(noise(x * stretch[0], y * stretch[1], z * stretch[2], scale, seed) / sharp) ** 2) - 0.3) * amount
        return self

    def sheet(self, outline, low, high, edge=0.004, melt=0.0, middle=0.0, hem=(0.0, 0.0)):
        """A flap with an outline of (degrees, height) points, from low to high above the wax. hem: how wide, and how much thicker."""
        flat = border(outline, self.degrees, self.z, middle)
        thick = (high - low) / 2 + (hem[1] * (1 - smoothstep(hem[0] * 0.6, hem[0], -flat)) if hem[0] else 0.0)
        deep = np.abs(self.up - (low + high) / 2) - thick + edge
        flat = flat + edge
        part = self.blank()
        part.d = (np.sqrt(np.maximum(flat, 0) ** 2 + np.maximum(deep, 0) ** 2) + np.minimum(np.maximum(flat, deep), 0) - edge).astype("f4")
        return self.merge(part, melt)


def stitches(outline, middle=0.0, deep=0.014, wide=0.0015, long=0.012):
    """Mask of a dashed line that runs along an outline, inside of it."""
    def fn(p):
        degrees = unroll(who, *p.T)
        gap = np.abs(border(outline, degrees, p[:, 2], middle) + deep)
        return (1 - smoothstep(wide * 0.6, wide, gap)) * (np.sin((degrees * METRE + p[:, 2]) * math.tau / long) > -0.35)
    return fn


def cracked(clay):
    """Old leather: fine wrinkles, and cracks that run together."""
    new = clay.copy().folds(70, 0.0011, 35, (1, 1, 1.5))
    x, y, z = new.grid()
    new.d = new.d + np.exp(-(noise(x, y, z * 0.7, 34, 36) / 0.07) ** 2) * 0.0022
    return new


def loose(clay):
    """All of its parts stay, also where they do not touch each other."""
    clay.mesh = lambda name, smooth=0: sculpt.Clay.mesh(clay, name, smooth, False)
    return clay


def most(*masks):
    return lambda p: np.max([m(p) for m in masks], 0)


def strokes(lines, wide):
    """Brush strokes through flat points: a function of two measures."""
    def fn(x, z):
        best = 9.0
        for line in lines:
            for (ax, az), (bx, bz) in zip(line, line[1:]):
                t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
                best = np.minimum(best, np.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t))
        return 1 - smoothstep(wide * 0.8, wide * 1.2, best)
    return fn


def flake(size=1.0, lean=0.1):
    """The strokes of a snow crystal, painted in a hurry."""
    out = []
    for i in range(6):
        a, long = lean + i * math.tau / 6, size * (0.94 + 0.12 * (i % 3) / 2)
        at = lambda r, turn_=0.0: (r * math.cos(a + turn_), r * math.sin(a + turn_))
        out += [[(0, 0), at(long)], [at(long * 0.52), at(long * 0.86, 0.34)], [at(long * 0.52), at(long * 0.86, -0.34)]]
    return out


# ------------------------------------------------- what is part of the wax

TOP, HEM = 0.86, 0.37
SHAPE = [(-146, TOP - 0.06), (-158, 0.62), (-163, HEM + 0.03), (-152, HEM - 0.045), (-141, HEM - 0.02), (-137, HEM + 0.10), (-131, HEM - 0.01),
         (-100, HEM - 0.05), (-88, HEM - 0.03),
         (-84, HEM + 0.07), (-79, HEM + 0.005), (-40, HEM - 0.06), (-22, HEM - 0.03), (-17, HEM + 0.12), (-11, HEM - 0.01), (30, HEM - 0.035),
         (52, HEM - 0.08), (57, HEM + 0.05), (64, HEM - 0.02),
         (104, HEM - 0.05), (110, HEM + 0.13), (117, HEM - 0.005), (140, HEM - 0.075), (154, HEM - 0.03), (165, HEM + 0.01), (160, 0.62), (148, TOP - 0.075),
         (90, TOP - 0.01), (30, TOP + 0.012),
         (-30, TOP + 0.012), (-90, TOP)]
COLLAR = [(-146, TOP - 0.060), (-118, TOP + 0.100), (-86, TOP + 0.060), (-30, TOP + 0.095), (30, TOP + 0.095), (86, TOP + 0.055), (120, TOP + 0.100),
          (148, TOP - 0.075),
          (120, TOP - 0.05), (90, TOP - 0.02), (0, TOP - 0.005), (-90, TOP - 0.015), (-120, TOP - 0.04)]
LAPELS = [[(31, TOP - 0.060), (74, TOP - 0.035), (70, TOP - 0.10), (49, TOP - 0.118), (55, TOP - 0.14), (22, TOP - 0.30), (19, TOP - 0.25)],
          [(-32, TOP - 0.072), (-76, TOP - 0.045), (-70, TOP - 0.11), (-48, TOP - 0.128), (-55, TOP - 0.152), (-19, TOP - 0.33), (-17, TOP - 0.27)]]
POCKET = [(38, 0.505), (84, 0.512), (83, 0.474), (61, 0.460), (39, 0.468)]
NOSE = ((-0.014, 0.044, -0.010, 0.036), (-0.022, 0.022, 0.026, 0.0240), (-0.028, 0.008, 0.060, 0.0155), (-0.036, -0.022, 0.100, 0.0370),
        (-0.042, -0.072, 0.100, 0.0500))
BOILS = {"face": ((-0.172, -0.030, 0.019), (-0.145, -0.062, 0.012), (-0.190, -0.068, 0.010), (0.215, -0.120, 0.016), (-0.045, -0.335, 0.016),
                  (-0.085, -0.320, 0.010)),
         "body": ((-112, 1.02, 0.022), (-128, 0.975, 0.014), (-106, 0.965, 0.010), (108, 0.99, 0.019), (122, 0.945, 0.012), (-34, 0.245, 0.025),
                  (-20, 0.205, 0.014), (-46, 0.195, 0.012),
                  (62, 0.28, 0.016), (74, 0.24, 0.010))}
# eyes that swim in the wrong places
EYELETS = {".Brow": ("face", (0.028, 0.160), 0.037), ".Hip": ("body", (11, 0.262), 0.046), ".Arm": ("arm.L", None, 0.027)}
own = {"boils": {"face": [], "body": []}, "eyes": {}, "sore": [], "veins": []}


class Wilted(Dribbling):
    """A candle that has gone soft: the hips sag to one side and the head hangs forward."""

    def axis(self, z):
        x, y = super().axis(z)
        s = np.clip(z / self.height, 0, 1)
        return x + 0.080 * np.sin(s * math.pi * 1.25), y + 0.060 * np.sin(s * math.pi) - 0.03 * s ** 3

    def _arms(self, shoulders, hands, paths, poses):
        root, hip = self.skin(-84, self.height * 0.50, -0.035), self.skin(-52, 0.44, 0.05)
        paths = {".R": [(*root, 0.050), (*(root + V((-0.14, 0.03, -0.09))), 0.030), (*(root + V((-0.215, 0.0, -0.235))), 0.040),
                        (*(hip + V((-0.105, 0.015, 0.03))), 0.022), (*hip, 0.026)]}
        root = self.skin(80, self.height * 0.43, -0.035)                          # and the other one dangles, with a limp wrist
        paths[".L"] = [(*root, 0.050), (*(root + V((0.125, 0.030, -0.075))), 0.029), (*(root + V((0.205, 0.045, -0.235))), 0.038),
                       (*(root + V((0.215, -0.045, -0.335))), 0.021), (*(root + V((0.225, -0.150, -0.345))), 0.026)]
        poses = {".R": ((0.72, -0.05, -0.55), (0.45, 0.85, 0.0), 0.35), ".L": ((0.10, -0.42, -0.90), (-0.35, 0.85, -0.38), 0.25)}
        made = super()._arms(shoulders, hands, paths, poses)
        big = self.hand_size * (0.7 + 0.3 * self.girth)
        for side, (tips, _) in made:                                              # two bones in each finger, the numbers are those of _arm()
            heart, way, palm, thumb = self.hands[side]
            for i, (off, long) in enumerate(((0.040, 0.86), (0.015, 1.22), (-0.010, 0.98), (-0.034, 0.66))):
                a = heart + (thumb * off + way * 0.015) * big
                b = a + (way + thumb * off * 2.5 + palm * (0.35 * poses[side][2] - 0.12)).normalized() * 0.0825 * big * long
                self.finger(i + 1, side, a, b, tips[i][0], palm)
            self.bones["thumb" + side] = Bone(heart + thumb * 0.05 * big, tips[4][0], "hand" + side, 0.022, -palm, soft=0.014)
        return made

    def finger(self, i, side, a, b, c, palm):
        self.bones[f"finger{i}{side}"] = Bone(a, b, "hand" + side, 0.020, -palm, soft=0.014)
        self.bones[f"tip{i}{side}"] = Bone(b, c, f"finger{i}{side}", 0.020, -palm, soft=0.012)

    def _face_weights(self, p):
        """The upper lip has a bone of its own on the left, to sneer with."""
        held = super()._face_weights(p)
        up = near((self.lip(0.50, 1, 0.0), 0.095))(p) * held["face"]
        return {"jaw": held["jaw"], "face": held["face"] - up, "sneer": up}


def more(who):
    """Everything that melts into the wax, and the jacket: it has to be there early, because the wax below it is never seen."""
    face, body, arm, k = who.clays["face"], who.clays["body"], who.clays["arm.L"], who.size
    x, y, z = body.grid()                                                         # the back of the neck is wrung out like a wet cloth
    round_ = unroll(who, x, y, z)
    wrung = np.exp(-((z - 1.04) / 0.17) ** 2) * smoothstep(50, 95, np.abs(round_))
    body.d = (body.d + wrung * (0.030 * (1 - np.abs(np.sin(np.radians(round_) * 3.0 + z * 24))) ** 1.6 - 0.006)).astype("f4")
    own["nose"] = nose = [(*who.on(u, v, lift), r) for u, v, lift, r in NOSE]
    spots = [("face", who.on(u * k, v * k), who.way(u * k, v * k), r) for u, v, r in BOILS["face"]] + [("body", who.skin(a, z), ahead(a), r) for a, z,
                                                                                                       r in BOILS["body"]]
    for key, (where, spot, r) in EYELETS.items():
        if where == "face":
            p, way = who.on(spot[0] * k, spot[1] * k), who.way(spot[0] * k, spot[1] * k)
        elif where == "body":
            p, way = who.skin(*spot), ahead(spot[0])
        else:
            way = V((0.45, -0.85, 0.25)).normalized()
            start = who.bones["arm2.L"].head
            p = V(skin_point([arm], start, start + way, 0, 0.3))
        own["eyes"][key] = (where, p + way * r * 0.30, way, r)
    belly = Place(who.skin(2, 0.555, 0.0), ahead(2) + V((0, 0, 0.1)), roll=-9)     # the belly has melted open
    hole = ball(belly(0, -0.012, 0), (0.056, 0.074, 0.086), belly.rot)
    rim = []
    for i, a in enumerate(np.linspace(0, math.tau, 14, False)):
        q = belly(0.064 * math.cos(a), 0, 0.094 * math.sin(a))
        rim.append((*who.skin(float(unroll(who, *q)), q.z, -0.004), 0.016 + 0.007 * math.sin(a * 3 + 1) + 0.006 * (math.sin(a) < 0)))
    own["belly"], own["hole"], own["rim"] = belly, hole, rim
    face.add(rope(nose[:3], 0, 6), 0.016)
    for path, r in ([(0.155, 0.16), (0.175, 0.10), (0.165, 0.045), (0.190, -0.01)], 0.0052), ([(0.175, 0.10), (0.200, 0.075), (0.205, 0.03)], 0.0040), \
                   ([(-0.03, 0.265), (0.0, 0.240), (-0.008, 0.212), (0.016, 0.186)], 0.0050), ([(-0.155, -0.06), (-0.165, -0.12), (-0.14, -0.17)], 0.0045):
        line = [who.on(u * k, v * k, 0.0008) for u, v in curve(path, 5)]
        face.add(rope(line, r, 1), 0.007)
        own["veins"].append(line)
    for path, r in ([(-88, 1.20), (-100, 1.13), (-94, 1.06), (-108, 0.99), (-98, 0.93)], 0.0060), ([(-100, 1.13), (-114, 1.09), (-118, 1.04)], 0.0045), \
                   ([(95, 1.16), (104, 1.08), (96, 1.02), (106, 0.93)], 0.0055), ([(-12, 0.42), (-22, 0.36), (-14, 0.30), (-24, 0.22)],
                                                                                  0.0060), ([(12, 0.40), (4, 0.33), (14, 0.25), (8, 0.18)], 0.0050):
        line = [who.skin(a, z, 0.0008) for a, z in curve(path, 5)]
        body.add(rope(line, r, 1), 0.008)
        own["veins"].append(line)
    for side in SIDES:                                                            # and down the arms
        joints = [who.bones[b + side].head for b in ("arm1", "arm2", "arm3", "hand")]
        line = []
        for i, p in enumerate(curve([tuple(j) for j in joints], 7)[2:-1]):
            way = V(((1 if side == ".L" else -1) * 0.75, -0.55 + 0.5 * math.sin(i * 1.1), 0.35))
            line.append(skin_point([who.clays["arm" + side]], p, V(p) + way, 0.0006, 0.066))
        who.clays["arm" + side].add(rope(line, 0.0046, 1), 0.006).warts(scatter(who.clays["arm" + side], 26, 5, None, 0.03), (0.0035, 0.0080), 6)
        own["veins"].append(line)
    for where, p, way, r in spots:
        clay = who.clays[where]
        clay.add(ball(p - way * r * 0.25, r * 1.5), r * 1.0)
        clay.cut(ball(p + way * r * 0.62, r * 1.02), 0.003)
        own["boils"][where].append((p + way * r * 0.55, way, r))
        own["sore"].append((p, r * 3.4))
    for where, c, way, r in own["eyes"].values():
        clay = who.clays[where]
        clay.add(ball(c - way * r * 0.2, r * 1.30), r * 0.7)
        clay.add(rope([c + way * r * 0.55 + V((r * 1.0 * math.cos(a), 0, r * (1.05 + 0.35 * g) * math.sin(a))) for g in (0,)
                       for a in np.linspace(math.pi + 0.3, math.tau - 0.3, 6)], r * 0.24, 3), r * 0.25)
        clay.cut(ball(c, r * 1.03), 0.002)
        own["sore"].append((c, r * 2.0))
    body.add(rope(rim, 0, 3, True), 0.014)
    for i, (x, long) in enumerate(((-0.036, 0.10), (0.004, 0.15), (0.040, 0.075))):  # its lower edge runs down
        q = belly(x, 0, -0.098)
        body.add(run([who.skin(float(unroll(who, *q)) + 2 * math.sin(5 * t), q.z - long * t, 0.006) for t in np.linspace(0, 1, 6)], 0.011, 0.021), 0.012)
    body.cut(hole, 0.008)
    face.cut(ball(belly(0, 0.035, -0.008), (0.060, 0.065, 0.082), belly.rot), 0.010)            # the chin does not hang in front of it
    face.warts(scatter(face, 46, 11, lambda p: (p[:, 1] < who.inner.y - 0.02) * 1.0, 0.022), (0.0035, 0.0095), 12)
    body.warts(scatter(body, 70, 13, lambda p: (p[:, 2] > 0.05) * 1.0, 0.03), (0.0045, 0.0120), 14)
    own["bars"] = []
    for (u, v), (du, dv), long in (((0.130, 0.146), (0.35, 0.94), 0.058), ((0.172, 0.112), (0.60, 0.80), 0.048), ((-0.085, -0.258), (0.25, 1.0), 0.050)):
        p, along_ = who.on(u * k, v * k, 0.010), (who.across * du + who.up * dv).normalized()
        for s in (-1, 1):
            face.add(limb(p - who.out * 0.03, 0.020, p + along_ * s * 0.019, 0.0115), 0.016)
            own["sore"].append((p + along_ * s * 0.019, 0.030))
        own["bars"].append((p, along_, long))
    for side in SIDES:                                                            # one finger too many
        heart, along_, palm, thumb = who.hands[side]
        a = heart - thumb * 0.050
        b = a + (along_ - thumb * 0.45 + palm * 0.25).normalized() * 0.085
        c = b + (along_ - thumb * 0.25 + palm * 0.95).normalized() * 0.085
        who.clays["arm" + side].add(rope([(*a, 0.0165), (*((a + b) / 2), 0.0105), (*b, 0.0125), (*((b + c) / 2), 0.0085), (*c, 0.0120)], 0, 4), 0.012)
        who.finger(5, side, a, b, c, palm)
    veins, thin, sores = along(own["veins"], 0.015), along(own["veins"], 0.0062), near(*own["sore"])
    gape = lambda p: hole[2](*p.T)
    who.masks["line"] = lambda p: thin(p) * 0.75
    who.masks["flush"] = lambda p: np.max([veins(p) * 0.5, sores(p), 1 - smoothstep(0.010, 0.050, gape(p))], 0)
    who.masks["deep"] = lambda p: (1 - smoothstep(0.001, 0.010, gape(p))) * 0.55

    jacket = Wrap(who, (-0.32, -0.38, HEM - 0.11), (0.32, 0.30, TOP + 0.16), 0.0042)
    jacket.crease(10, 0.011, 31, (0.7, 0.7, 1.6)).crease(24, 0.003, 33, (0.8, 0.8, 1.3))
    flare = 0.020 * (1 - smoothstep(HEM - 0.02, HEM + 0.16, jacket.z))
    solid = jacket.blank()
    jacket.sheet(SHAPE, 0.008 + flare, 0.021 + flare, middle=180, hem=(0.014, 0.0026))
    rise = jacket.z - TOP + 0.012
    jacket.sheet(COLLAR, 0.012 + rise * 0.42, 0.0245 + rise * 0.42, middle=180, hem=(0.012, 0.0022), melt=0.004)
    for outline in LAPELS:
        jacket.sheet(outline, 0.0205, 0.0315, hem=(0.010, 0.0020), melt=0.002)
    jacket.sheet(POCKET, 0.0195, 0.0280, hem=(0.008, 0.0016), melt=0.001)
    for side, angle in ((".R", -84), (".L", 80)):
        a, b = who.bones["arm1" + side].head, who.bones["arm1" + side].tail
        out = (ahead(angle) + (b - a).normalized() * 0.45).normalized()
        jacket.cut(limb(a - out * 0.05, 0.060, a + out * 0.14, 0.074), 0.005)
    solid.d = np.maximum(border(SHAPE, jacket.degrees, jacket.z, 180), jacket.up - 0.014).astype("f4")
    who.covers.append((solid, 0.012))
    own["jacket"] = jacket


who = Wilted(height=1.50, puddle=0.47, girth=0.64, lean=(-0.08, -0.14), face=1.10, slide=0.15, tilt=20, eyes=(0.080, 0.112),
             shoulders=((-84, 0.50), (80, 0.43)), lids=(0.34, 0.27), drips=18, melted=0.1, seed=7,
             mouth=0.33, gape=0.038, smile=0.45, teeth=0, lid_lean=(0.20, -0.15), look=(7, -7), face_size=1.12, hand_size=1.45,
             faces={"face": 4800, "body": 3600, "arm": 1800, "lid": 300, "eye": 250}, more=more)
body, at, bones, jacket, k = who.clays["body"], who.at, who.bones, own["jacket"], who.size
trunk = ["body1", "body2", "body3", "body4", "body5"]
part = {p.name: p for p in who.pieces}


def also(name, key, mask):
    """Adds to a mask of a piece that is there already."""
    p = part[name]
    old = np.zeros(len(p._points), "f4")
    if key in p.high.data.attributes:
        p.high.data.attributes[key].data.foreach_get("value", old)
    p._write(key, np.maximum(old, np.clip(mask(p._points), 0, 1)))


def middle(z):
    return V((*who.axis(z), z))


def worn(angle, z, lift=0.0, on=None):
    """A point on the jacket, at an angle and a height, and the way out of it."""
    return V(skin_point(on or [jacket, body], middle(z), middle(z) + ahead(angle), lift, 0.5)), ahead(angle)


sores, veins, thin = near(*own["sore"]), along(own["veins"], 0.015), along(own["veins"], 0.0062)
for name in ("Face", "Arm.R", "Arm.L"):
    also(name, "flush", lambda p: np.maximum(sores(p), veins(p) * 0.5))
    also(name, "line", lambda p: thin(p) * 0.75)

for side in SIDES:
    part["Arm" + side].only += [f"{n}{i}{side}" for n in ("finger", "tip") for i in range(1, 6)] + ["thumb" + side]
lip = who.lip(0.50, 1, 0.0)
bones["sneer"] = Bone(lip, lip + who.up * 0.05, "face", 0.05)
part["Arm.L"]._write("belly", np.zeros(len(part["Arm.L"]._points)))               # green down to the fingers, against the yellow puddle

# ------------------------------------------------- eyes, teeth, slime, boils

for side, small in ((".R", 6.0), (".L", 11.0)):                                    # bloodshot, and no two pupils alike
    bone, p = bones["eye" + side], part["Eye" + side]
    q = p._points - np.array(bone.head, "f4")
    angle = np.degrees(np.arccos(np.clip(q @ np.array((bone.tail - bone.head).normalized(), "f4") / np.linalg.norm(q, axis=1), -1, 1)))
    p._write("pupil", 1 - smoothstep(small, small + 1.5, angle))
    p._write("back", smoothstep(20, 74, angle))
for key, (where, c, way, r) in own["eyes"].items():
    parent = {"face": "face", "body": "body1", "arm.L": "arm2.L"}[where]
    look = (way + V((0.3 if key == ".Brow" else -0.2, 0, 0.10 if key == ".Brow" else 0.30))).normalized()
    who.add(eye(key, c, r, white="#f0e0a0", vein=RASPBERRY, iris="#e8782a", look=look, iris_size=27, pupil_size=12, parent=parent, faces=90),
            lid(key, c, r, who.wax, 0.55, (0.35, -0.25), 0.17, parent=parent, faces=110, look=way))
rng = np.random.default_rng(23)
for name, up, count, bone in (("TeethUp", 1, 11, "face"), ("TeethDown", -1, 9, "jaw")):
    spots = [who.lip(t, up, 0) for t in (-0.95, 0.95)]
    gum = Clay(np.min(spots, 0) - 0.12, np.max(spots, 0) + 0.12, 0.0022)
    for i in range(count):                                                        # too many, and no two in line
        t = -0.90 + 1.80 * (i + rng.uniform(0.1, 0.8)) / count
        p = who.lip(t, up, rng.uniform(-0.030, -0.008) * k)
        long, wide = rng.uniform(0.016, 0.060) * k * (1 - 0.45 * abs(t)), rng.uniform(0.0070, 0.0150) * k
        tip = p - who.up * up * long + who.across * long * rng.normal(0, 0.35) + who.out * long * rng.uniform(-0.1, 0.35)
        gum.add(limb(p + who.up * up * 0.016, wide * 1.15, tip, wide * rng.uniform(0.35, 0.8)), 0.002)
    who.add(Piece(name, loose(gum), who.teeth_mat, 380, "Skin", {"flush": lambda p: np.zeros(len(p))}, bone=bone, thin=True))
lost = Clay(who.on(0, -0.36 * k) - V((0.2, 0.15, 0.16)), who.on(0, -0.36 * k) + V((0.2, 0.15, 0.32)), 0.0022)
# some have slid down to the chin
for u, v, long in ((0.03, -0.315, 0.020), (0.075, -0.350, 0.026), (0.115, -0.320, 0.016), (0.085, -0.285, 0.014), (0.15, -0.27, 0.020)):
    p = who.on(u * k, v * k)
    lost.add(limb(p - who.out * 0.010, 0.0100, p + who.out * long * 0.8 - who.up * long * 0.7 + who.across * rng.normal(0, 0.006), 0.0052))
who.add(Piece("TeethLost", loose(lost), who.teeth_mat, 160, "Skin", bone="jaw", thin=True))
ends = [p + way * s * long for p, way, long in own["bars"] for s in (-1, 1)]
bars = Clay(np.min(ends, 0) - 0.02, np.max(ends, 0) + 0.02, 0.0024)
for p, way, long in own["bars"]:
    bars.add(rope([(*(p - way * long), 0.0030), (*(p - way * long * 0.7), 0.0078), (*(p + who.out * 0.002), 0.0068), (*(p + way * long * 0.7), 0.0080),
                   (*(p + way * long), 0.0030)], 0, 4))
who.add(Piece("BoneBars", loose(bars), who.teeth_mat, 200, "Skin", bone="face", thin=True))
rim, down = who.lip(-0.10, -1, 0.0), V((0, 0, -1))                                  # a long tongue hangs over the lower lip, and it is split
lap = [V((-0.072, -0.145, 0.818)), rim + V((0.0, 0.012, 0.019)), rim + V((0.002, -0.022, 0.006)), rim + V((0.006, -0.040, -0.060)),
       rim + V((0.002, -0.046, -0.125)), rim + V((-0.004, -0.052, -0.190))]
tongue = Clay(np.min(lap, 0) - V((0.09, 0.06, 0.11)), np.max(lap, 0) + V((0.09, 0.05, 0.05)), 0.0021)
for s, ends in ((-1, ((-0.032, -0.008, 0.002), (-0.060, -0.024, 0.014))), (1, ((0.027, 0.0, -0.030), (0.036, -0.004, -0.080))), (0, ())):
    half = [p + V((s * w, 0.0035 * (s == 0), 0)) for p, w in zip(lap, (0.011, 0.0205, 0.0220, 0.0210, 0.0185, 0.0165))] + [lap[-1] + V(e) for e in ends]
    tongue.add(rope([(*p, r - 0.0015 * (s == 0)) for p, r in zip(half, (0.0150, 0.0142, 0.0140, 0.0132, 0.0122, 0.0108, 0.0085, 0.0040))], 0, 5), 0.0070)
tongue.warts(scatter(tongue, 44, 17, lambda p: (p[:, 1] < rim.y - 0.006) * 1.0, 0.009), (0.0020, 0.0046), 18).uneven(45, 0.0035, 19)
middle_ = along([lap[:5]], 0.0075)
who.swap("Tongue", Piece("Tongue", tongue, lick, 420, "Skin",
                         {"stripes": lambda p: smoothstep(rim.z - 0.06, rim.z - 0.20, p[:, 2]), "line": lambda p: middle_(p) * 0.6,
                          "wet": lambda p: np.ones(len(p))},
                         only=["tongue1", "tongue2", "tongue3"], thin=True))
bones.update(chain("tongue", [lap[0], lap[2], lap[3], lap[5]], "jaw", 0.03))

pulled = []                                                                       # strings of drool between the lips
ends = [who.lip(t, up, 0) for t in (-0.6, 0, 0.8) for up in (1, -1)]
drool = Clay(np.min(ends, 0) - 0.05, np.max(ends, 0) + 0.05, 0.0023)
for t, lean, r in ((-0.52, 0.05, 0.0050), (0.16, -0.04, 0.0040), (0.34, 0.07, 0.0058), (0.55, -0.03, 0.0042), (0.74, 0.02, 0.0060)):
    a, b = who.lip(t, 1, 0.000), who.lip(t + lean, -1, 0.006)
    drool.add(rope([(*a, r * 1.9), (*(a + (b - a) * 0.3), r * 0.75), (*(a + (b - a) * 0.65), r * 0.60), (*b, r * 2.1)], 0, 4))
    pulled.append((a, b))


def stretched(p):
    """The upper end of a string stays with the face, the lower one goes with the jaw."""
    best, share = np.full(len(p), 9.0, "f4"), np.zeros(len(p), "f4")
    for a, b in pulled:
        way = np.array(b - a, "f4")
        t = np.clip((p - np.array(a, "f4")) @ way / (way @ way), 0, 1)
        d = np.linalg.norm(p - np.array(a, "f4") - t[:, None] * way, axis=1)
        share, best = np.where(d < best, t, share), np.minimum(best, d)
    return {"jaw": share, "face": 1 - share}


who.add(Piece("Drool", loose(drool), slime, 220, "Skin", weights=stretched, thin=True))
for name, t, long, r in (("drool", 0.74, 0.27, 0.0050), ("drop", 0.34, 0.17, 0.0044)):          # and what has found its way down
    a = who.lip(t, -1, 0.016)
    way = [a, a + V((0.004, -0.012, -long * 0.35)), a + V((-0.003, -0.012, -long * 0.7)), a + V((0.002, -0.010, -long))]
    drop = Clay(np.min(way, 0) - 0.04, np.max(way, 0) + 0.04, 0.0021)
    drop.add(run(way, r, r * 2.5)).add(ball(a, r * 2.2), r)
    who.add(Piece(name.capitalize() + "Run", drop, slime, 90, "Skin", only=[name + "1", name + "2"], thin=True))
    bones.update(chain(name, [way[0], way[1] + (way[2] - way[1]) * 0.4, way[3]], "jaw", 0.02))
for where, bone in (("face", "face"), ("body", None)):
    spots = own["boils"][where]
    blisters = Clay(np.min([p for p, _, _ in spots], 0) - 0.04, np.max([p for p, _, _ in spots], 0) + 0.04, 0.0024)
    for p, way, r in spots:
        blisters.add(ball(p, (r, r, r * 1.05))).add(ball(p + way * r * 0.75, r * 0.38), r * 0.3)
    large = [q for q in spots if q[2] >= 0.016]
    names = [f"boil{len([b for b in bones if b.startswith('boil')]) + i}" for i in range(1, len(large) + 1)]
    for key, (p, way, r) in zip(names, large):
        bones[key] = Bone(p - way * r, p + way * r, bone or trunk[max(i for i in range(5) if i == 0 or bones[trunk[i]].head.z < p.z)], r)
    centres = np.array([tuple(p) for p, _, _ in large], "f4")
    nearest = lambda p, c=centres: np.linalg.norm(p[:, None] - c[None], axis=2).argmin(1)
    ripe = lambda p, all_=tuple(spots): np.max([np.clip(((p - np.array(c, "f4")) @ np.array(w, "f4") / r + 0.1) / 1.15, 0, 1)
                                                * (np.linalg.norm(p - np.array(c, "f4"), axis=1) < r * 1.6)
                                                for c, w, r in all_], 0)
    who.add(Piece("Boils" + where.capitalize(), loose(blisters), pus, 200, "Glow", {"ripe": ripe}, thin=True, weights=lambda p, n=names,
                  f=nearest: {key: (f(p) == i) * 1.0 for i, key in enumerate(n)}))
    reach = [p for p, _, _ in spots] + ([] if bone else [V(q[:3]) for q in own["rim"]])
    rings = Clay(np.min(reach, 0) - 0.05, np.max(reach, 0) + 0.05, 0.0028)
    for p, way, r in spots:
        rings.add(ring(p - way * r * 0.20, way, r * 1.20, r * 0.46, 16), 0.002)
    if not bone:
        rings.add(rope([(*(V(q[:3]) - V((0, 0.004, 0))), q[3] * 0.72) for q in own["rim"]], 0, 3, True))
    who.add(Piece("Sores" + where.capitalize(), loose(rings.uneven(40, 0.004, 81)), sore, 300, "Skin", bone=bone, only=None if bone else trunk, thin=True))

# ------------------------------------------------------------- in the belly

belly = own["belly"]
cubes = Clay(belly.at - V((0.09,) * 3), belly.at + V((0.09,) * 3), 0.0018)
for x, y, z, size, tilt in ((-0.022, -0.030, -0.042, 0.040, (20, 12, 30)), (0.022, -0.024, -0.050, 0.037, (-14, 30, 10)),
                            (0.004, -0.036, -0.008, 0.034, (35, -20, 48))):
    cubes.add(block(belly(x, y, z), (size, size, size), 0.0065, belly.turned(*tilt)), 0.003)
who.add(Piece("IceCubes", cubes.uneven(50, 0.003, 71), ice, 260, "Skin", bone="cubes"))
sac = Clay(belly.at - V((0.10,) * 3), belly.at + V((0.10,) * 3), 0.0022)
sac.add(ball(belly(-0.014, -0.040, 0.042), (0.033, 0.030, 0.034))).add(ball(belly(0.020, -0.034, 0.046), (0.022, 0.024, 0.027)),
                                                                       0.012).add(ball(belly(0.008, -0.046, 0.018), 0.020), 0.012)
who.add(Piece("Gut", sac.uneven(45, 0.005, 73), organ("Gut"), 220, "Glow", bone="gut"))
bones["gut"] = Bone(belly(0, -0.075, 0.036), belly(0, -0.010, 0.036), "body2", 0.04)
bones["cubes"] = Bone(belly(0, -0.060, -0.035), belly(0, 0.0, -0.035), "body2", 0.04)
ribs = Clay(belly.at - V((0.13, 0.12, 0.13)), belly.at + V((0.13, 0.12, 0.13)), 0.0022)
for side, z, far in ((-1, 0.052, 0.012), (1, 0.060, 0.016), (-1, 0.014, 0.008), (1, 0.020, 0.020), (-1, -0.026, 0.020), (1, -0.022, 0.006)):
    ribs.add(rope([(*belly(side * 0.072, -0.030, z + 0.016), 0.0085), (*belly(side * 0.050, 0.012, z + 0.010), 0.0090),
                   (*belly(side * (0.030 + far) * 0.7, 0.020, z - 0.002), 0.0070),
                   (*belly(side * far, 0.014, z - 0.016), 0.0088)], 0, 5))
who.add(Piece("Ribs", loose(ribs.uneven(60, 0.002, 75)), who.teeth_mat, 300, "Skin", only=trunk, thin=True))
strings = Clay(V((-0.30, -0.36, 0.12)), V((0.30, 0.30, 0.68)), 0.0034)
for x0, x1, r in ((-0.018, -0.026, 0.0048), (0.026, 0.018, 0.0056)):
    strings.add(rope([(*belly(x0, 0.002, 0.090), r * 2.2), (*belly(x0 * 0.9 + x1 * 0.1, 0.004, 0.045), r * 0.9),
                      (*belly((x0 + x1) / 2, 0.006, -0.01), r * 0.7), (*belly(x1, 0.010, -0.086), r * 2.2)], 0, 5))
for angle, high_, long in ((26, HEM - 0.01, 0.11), (76, HEM - 0.04, 0.17), (-31, HEM - 0.02, 0.09), (-62, HEM + 0.04, 0.15), (100, HEM + 0.02, 0.08),
                           (128, HEM - 0.03, 0.13), (-125, HEM - 0.04, 0.16), (172, HEM - 0.02, 0.10)):
    p, way = worn(angle, high_, -0.004)
    strings.add(run([p, p + way * 0.006 - V((0, 0, long * 0.4)), p + way * 0.004 - V((0, 0, long))], 0.0052, 0.0125))
who.add(Piece("Strings", loose(strings), slime, 340, "Skin", only=trunk, thin=True))

# -------------------------------------------------------------- nose and peg

tip, nose = V(own["nose"][4][:3]), Clay(V(own["nose"][4][:3]) - V((0.09, 0.10, 0.16)), V(own["nose"][4][:3]) + V((0.09, 0.10, 0.13)), 0.0022)
nose.add(rope([(*V(own["nose"][2][:3]), 0.0155), own["nose"][3], own["nose"][4]], 0, 6))
for s, r in ((-1, 0.022), (1, 0.019)):                                            # its wings
    nose.add(ball(tip + V((s * 0.041, 0.016, 0.002)), (r, r * 1.2, r)), 0.014)
    nose.cut(ball(tip + V((s * 0.020, -0.010, -0.045)), (0.0100, 0.0130, 0.015)), 0.006)
line = [skin_point([nose], tip, tip + V((x, -1, z)), 0.0006, 0.2) for x, z in ((0.5, 1.1), (0.25, 0.6), (0.4, 0.2), (0.1, -0.2), (0.3, -0.6))]
nose.add(rope(line, 0.0038, 3), 0.005).add(run([tip + V((-0.022, -0.012, -0.036)), tip + V((-0.023, -0.014, -0.070)), tip + V((-0.021, -0.013, -0.120))],
                                               0.0060, 0.0135), 0.008)
nose.warts(scatter(nose, 16, 3, lambda p: (p[:, 1] < tip.y) * 1.0, 0.016), (0.0035, 0.0085), 4).uneven(30, 0.004, 21)
who.add(Piece("Nose", nose, bruise, 480, "Skin", {"flush": along([line], 0.008), "wet": lambda p: np.ones(len(p))}, bone="nose", thin=True))
grip = V(own["nose"][2][:3])
bones["nose"] = Bone(grip, tip, "face", 0.05)
peg = Place(grip, (-0.80, -0.58, 0.14), (0, 0, 1), roll=84)                       # y runs along it, from the jaws to the handles
wooden, wire = Clay(grip - V((0.20,) * 3), grip + V((0.20,) * 3), 0.0019), Clay(grip - V((0.11,) * 3), grip + V((0.11,) * 3), 0.0015)
for s in (-1, 1):
    half, gap = wooden.blank(), lambda y: s * (0.0125 + y * 0.125)               # shut at the nose, open at the handles
    half.add(block(peg(gap(0.040) + s * 0.0085, 0.040, 0), (0.0170, 0.170, 0.031), 0.005, peg.turned(0, 0, -s * 7.0)))
    for y, r in ((-0.026, 0.0105), (0.017, 0.0075)):
        half.cut(limb(peg(gap(y) - s * 0.0030, y, -0.03), r, peg(gap(y) - s * 0.0030, y, 0.03), r), 0.002)
    wooden.merge(half)
    wire.add(rope([peg(s * 0.012, 0.017, s * 0.0190), peg(s * 0.026, 0.006, s * 0.0190), peg(s * 0.0350, 0.013, s * 0.013),
                   peg(s * 0.0355, 0.020, -s * 0.013)], 0.0034, 4))
for i in range(4):
    wire.add(ring(peg(0, 0.020, -0.0150 + 0.0100 * i), peg.m @ V((0, 0, 1)), 0.0110, 0.0038, 16))
who.add(Piece("Peg", loose(wooden), pale_wood, 360, bone="nose"), Piece("PegSpring", loose(wire), steel, 220, bone="nose", thin=True))

# ------------------------------------------------------------------- mohawk

SKULL = at["crown"] - V((0, 0, who.top))
rng = np.random.default_rng(4)
swing = Matrix.Rotation(math.radians(-44), 3, "Z")                                 # the comb has slid round a little as well
spikes = []
for n, (angle, long, lean) in enumerate(((24, 0.20, -9), (43, 0.31, 8), (61, 0.41, -7), (79, 0.48, 6), (97, 0.45, -6), (115, 0.37, 8), (134, 0.28, -8),
                                         (154, 0.18, 8))):
    a, b = math.radians(angle), math.radians(lean)
    way = swing @ V((math.sin(b), -math.cos(a), math.sin(a))).normalized()
    root = skin_point([body], SKULL, SKULL + way, -0.02)
    bent = (way + swing @ V((math.sin(b) * 0.8, 0, 0.45))).normalized()          # first away from the head, then up
    line, p = [(*root, 0.050)], V(root)
    for i, t in enumerate(np.linspace(0.16, 1, 7)):
        p = p + (way * (1 - t) + bent * t).normalized() * long / 6.5
        r = 0.044 * (1 - t) ** 0.85 + 0.0022 + (0.0050 if i in (1, 3) else 0.0)
        line.append((*(p + V(rng.normal(0, 0.005, 3))), r))
    spikes.append(line)
low, high = np.min([p[:3] for s in spikes for p in s], 0), np.max([p[:3] for s in spikes for p in s], 0)
mohawk = Clay(low - 0.06, high + 0.04, 0.0034)
for line in spikes:
    mohawk.add(rope(line, 0, 5), 0.026)
for one, two in zip(spikes, spikes[1:]):                                         # below they are frozen into one crest
    for i, r in enumerate((0.034, 0.030, 0.024, 0.017, 0.010)):
        mohawk.add(limb(one[i][:3], r, two[i][:3], r), 0.030)
mohawk.uneven(24, 0.006, 3)
mohawk.warts(scatter(mohawk, 40, 7, lambda p: (np.linalg.norm(p - np.array(SKULL, "f4"), axis=1) < who.top + 0.17) * 1.0, 0.022), (0.004, 0.011), 8)
combed = []
for n, line in enumerate(spikes):
    for side in (-1, 1):
        path = [V(p[:3]) for p in line[:5]]
        combed.append([skin_point([mohawk], p, p + swing @ V((side, 0.9 * math.sin(2.1 * i + n), 0.1)), 0.0005, 0.07) for i, p in enumerate(path)])
        mohawk.add(rope([(*p, 0.0052 * (1 - 0.14 * i)) for i, p in enumerate(combed[-1])], 0, 3), 0.006)
mohawk.folds(46, 0.0024, 5, (1, 1, 0.6))


def risen(p):
    """0 at the root of the nearest spike and 1 at its end."""
    best, out = np.full(len(p), 1e9, "f4"), np.zeros(len(p), "f4")
    for s in spikes:
        pts = np.array([q[:3] for q in s], "f4")
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            ab = b - a
            t = np.clip((p - a) @ ab / float(ab @ ab), 0, 1)
            d = np.linalg.norm(p - a - t[:, None] * ab, axis=1)
            out = np.where(d < best, (i + t) / (len(pts) - 1), out)
            best = np.minimum(best, d)
    return out


who.add(Piece("Mohawk", mohawk, raw, 1700, "Skin", {"stripes": lambda p: risen(p) * 2.2 + 0.22, "tips": lambda p: risen(p) * 3.0 - 1.15,
                                                    "line": lambda p: along(combed, 0.0068)(p) * 0.9, "flush": lambda p: along(combed, 0.018)(p) * 0.6,
                                                      "wet": lambda p: smoothstep(0.2, 0.7, risen(p))}, bone="comb", under=[(body, 0.012)]))
bones["comb"] = Bone(SKULL, SKULL + swing @ V((0, -0.05, 0.12)), "body5", 0.10)

# ----------------------------------------------------------- headband and fan

BAND = at["crown"].z - 0.088
band = Clay(SKULL - V((0.21, 0.21, 0.13)), SKULL + V((0.21, 0.21, 0.13)), 0.0034)
x, y, z = band.grid()
up = even(body.distance(np.stack(np.broadcast_arrays(x, y, z), -1).reshape(-1, 3)).reshape(band.count))
slant = lambda x, y, z: z - BAND - 0.16 * (x - SKULL.x) - 0.14 * (y - SKULL.y)     # sits crooked, and lower at the back
band.d = (np.sqrt(np.maximum(np.abs(slant(x, y, z)) - 0.019, 0) ** 2 + np.maximum(np.abs(up - 0.006) - 0.003, 0) ** 2) - 0.0110).astype("f4")
band.uneven(30, 0.005, 9)
who.add(Piece("Headband", band, terry, 380, fine=band.copy().uneven(260, 0.0016, 11), bone="body5", masks={
    "thread": lambda p: 1 - smoothstep(0.0034, 0.0046, np.abs(np.abs(slant(*p.T)) - 0.0092))}))

temple = V(who.skin(74, BAND + 0.02, 0.014))
brow = who.on(0.05 * k, 0.215 * k)
HUB = brow + V((0.140, -0.155, 0.070))
face = Place(HUB, brow - HUB)                                                     # it blows at the forehead
blow, RIM = face(0, 1, 0) - face.at, 0.086
neck = [temple, temple + V((0.085, 0.000, 0.045)), face(0, -0.13, 0.05) + V((0.02, 0.06, 0.02)), face(0, -0.105, 0.010), face(0, -0.070, 0)]
bent = curve(neck, 7)
cage = Clay(HUB - V((0.14,) * 3), HUB + V((0.14,) * 3), 0.0019)
cage.add(limb(face(0, -0.066, 0), 0.023, face(0, -0.030, 0), 0.027)).add(ball(face(0, -0.074, 0), 0.015), 0.006)
for off in (-0.011, 0.0, 0.011):
    cage.add(ring(face(0, off, 0), blow, RIM, 0.0072, 30), 0.002)
for i in range(5):
    c, s = math.cos(i * math.tau / 5 + 0.3), math.sin(i * math.tau / 5 + 0.3)
    cage.add(rope([face(c * RIM, -0.010, s * RIM), face(c * 0.058, -0.030, s * 0.058), face(c * 0.01, -0.040, s * 0.01)], 0.0046, 4), 0.003)
stalk = Clay(np.min([bent.min(0), temple], 0) - 0.04, np.max([bent.max(0), temple], 0) + 0.04, 0.0019)
stalk.add(rope([(*p, 0.0115 if i % 2 else 0.0080) for i, p in enumerate(bent)], 0, 1)).add(ball(temple, 0.023), 0.004)
who.add(Piece("Gooseneck", stalk, steel, 240, only=["gooseneck1", "gooseneck2"]),
        Piece("FanCage", cage, plastic, 760, bone="gooseneck2", thin=True, masks={"thread": near((face(0, -0.092, 0), 0.026))}))
prop = Clay(HUB - V((0.11,) * 3), HUB + V((0.11,) * 3), 0.0017)
prop.add(limb(face(0, -0.020, 0), 0.016, face(0, 0.010, 0), 0.014))
for i in range(4):
    a = i * 90 + 20
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    prop.add(ball(face(c * 0.045 - s * 0.009, -0.002, s * 0.045 + c * 0.009), (0.036, 0.0056, 0.031), Place(HUB, blow, roll=-a).turned(24, 0, 0)), 0.006)
who.add(Piece("Fan", prop, blades, 320, bone="fan", thin=True))
spot, way = V(who.skin(114, BAND + 0.02, 0.020)), ahead(114)
battery = Place(spot, way, roll=8)
box = Clay(battery.at - V((0.08,) * 3), battery.at + V((0.08,) * 3), 0.0016)
box.add(block(battery(0, 0.006, 0), (0.056, 0.032, 0.084), 0.007, battery.rot)).add(block(battery(0, 0.023, 0.020), (0.017, 0.012, 0.026), 0.003, battery.rot),
                                                                                    0.001)
who.add(Piece("Battery", box, plastic, 180, fine=box.copy().carve([[battery(-0.028, 0.022, -0.012), battery(0.028, 0.022, -0.012)]], 0.0011, 0.003),
              bone="body5",
              masks={"thread": near((battery(0, 0.028, 0.022), 0.022))}))
cable = Clay(np.min([temple, battery.at], 0) - 0.07, np.max([temple, battery.at], 0) + 0.10, 0.0018)
cable.add(rope([battery(0, 0.008, 0.036), battery(0.006, 0.016, 0.066), V(temple) + V((0.045, 0.045, 0.055)), V(bent[7]) + V((0.0, 0.0, 0.010))], 0.0038, 5))
who.add(Piece("Cable", cable, rubber, 100, bone="body5"))
bones["gooseneck1"] = Bone(temple, bent[14], "body5", 0.03, (0, 0, 1), soft=0.02)
bones["gooseneck2"] = Bone(bent[14], face(0, -0.02, 0), "gooseneck1", 0.10, (0, 0, 1), soft=0.02)
at["hub"], at["blow"] = HUB, blow
bones["fan"] = Bone(HUB, HUB + blow * 0.04, "gooseneck2", 0.09)

# ----------------------------------------------------- safety pin and icicle

where = at["eye.R"].z - 0.02
ear = Place(who.skin(-100, where, 0.0), ahead(-100))
pin = Clay(ear.at - V((0.09, 0.09, 0.11)), ear.at + V((0.09, 0.09, 0.08)), 0.0016)
pin.add(rope([ear(-0.014, -0.016, 0.018), ear(-0.012, 0.016, 0.026), ear(0.002, 0.034, 0.008), ear(0.008, 0.034, -0.022), ear(0.010, 0.018, -0.042),
              ear(0.008, -0.012, -0.038)], 0.0042, 6))
ICICLE = [(*ear(0.005, 0.040, -0.016), 0.0045), (*ear(0.006, 0.042, -0.040), 0.0070), (*ear(0.005, 0.043, -0.060), 0.0190),
          (*ear(0.008, 0.043, -0.090), 0.0150),
          (*ear(0.003, 0.044, -0.118), 0.0162), (*ear(0.006, 0.043, -0.152), 0.0100), (*ear(0.005, 0.044, -0.180), 0.0092),
          (*ear(0.006, 0.043, -0.222), 0.0022)]
icicle = Clay(np.min([p[:3] for p in ICICLE], 0) - 0.03, np.max([p[:3] for p in ICICLE], 0) + 0.03, 0.0015)
icicle.add(rope(ICICLE, 0, 6)).uneven(60, 0.0026, 51)
who.add(Piece("EarPin", pin, steel, 140, bone="body5"), Piece("Icicle", icicle, ice, 220, "Skin", only=["earring1", "earring2"]))
bones.update(chain("earring", [ICICLE[0][:3], ICICLE[4][:3], ICICLE[7][:3]], "body5", 0.02))

# ------------------------------------------------------------ jacket, badges

painted = strokes(flake(0.098, 0.35), 0.0062)                                     # a snow crystal that somebody painted on the back
who.add(Piece("Jacket", jacket, leather, 2600, only=trunk, fine=cracked(jacket), thin=True, masks={"thread": most(
    stitches(SHAPE, 180), *[stitches(o, 0, 0.0115) for o in LAPELS], stitches(POCKET, 0, 0.009),
    lambda p: painted(((unroll(who, *p.T) + 4) % 360 - 180) * METRE, p[:, 2] - 0.64) * 1.0)}))
spots = [worn(angle, TOP + h, -0.002, [jacket]) for angle, h in ((62, 0.078), (76, 0.060), (92, 0.045), (-64, 0.078), (-79, 0.058), (-95, 0.045))]
studs = Clay(np.min([p for p, _ in spots], 0) - 0.04, np.max([p for p, _ in spots], 0) + 0.04, 0.0021)
for p, way in spots:
    studs.add(limb(p, 0.0110, p + (way + V((0, 0, 0.10))) * 0.026, 0.0018)).add(disc(p + way * 0.002, way, 0.0140, 0.0025), 0.001)
who.add(Piece("Studs", loose(studs), steel, 260, only=trunk, thin=True))

badges = {}
spots = [(key, *worn(angle, height, 0.003, [jacket]), r, roll) for key, angle, height, r,
         roll in (("suns", 42, 0.590, 0.038, 8), ("flake", 67, 0.548, 0.029, -14), ("drop", -50, 0.560, 0.034, -12))]
tin = Clay(np.min([q[1] for q in spots], 0) - 0.06, np.max([q[1] for q in spots], 0) + 0.06, 0.0020)
for key, on, out, r, roll in spots:
    spot = badges[key] = Place(on, out, roll=roll)
    spot.r = r
    tin.add(disc(on, out, r, 0.0050, 0.003)).add(both(ball(on - out * r * 1.72, r * 2.0), disc(on + out * 0.004, out, r * 0.94, 0.008)), 0.001)


def paint_on(key, fn):
    """Mask on one badge: fn gets the points across and up, in radii of the badge, as seen by somebody in front of it."""
    spot = badges[key]

    def mask(p):
        q = spot.local(p) / spot.r
        return np.where((np.abs(q[:, 1]) < 0.9) & (np.hypot(q[:, 0], q[:, 2]) < 1.25), fn(q[:, 0], q[:, 2]), 0)
    return mask


dot = lambda cx, cz, r: lambda x, z: 1 - smoothstep(r * 0.92, r * 1.08, np.hypot(x - cx, z - cz))
union = lambda *fns: lambda x, z: np.max([f(x, z) for f in fns], 0)
who.add(Piece("Badges", loose(tin), enamel("Enamel"), 300, only=trunk, thin=True, masks={
    "white": paint_on("flake", lambda x, z: np.ones_like(x)), "blue": paint_on("flake", lambda x, z: 1 - strokes(flake(0.74), 0.085)(x, z)),
    "yellow": paint_on("suns", union(dot(-0.05, 0.28, 0.36), dot(-0.38, -0.32, 0.26), dot(0.38, -0.28, 0.22))),
    "red": paint_on("suns", union(strokes([[(-0.62, 0.62), (0.62, -0.62)]], 0.13), lambda x, z: smoothstep(0.78, 0.84, np.hypot(x, z)))),
    "ink": paint_on("drop", strokes([[(-0.56, 0.24), (-0.16, 0.24)], [(0.16, 0.24), (0.56, 0.24)], [(-0.42, -0.26), (0.0, -0.42), (0.48, -0.14)]], 0.11))}))

# ---------------------------------------------------------------- ice pack

a, b = bones["arm1.R"].head, bones["arm1.R"].tail
cuff = Place(a + (b - a) * 0.78, b - a, (0, -1, 0))                               # y runs down the arm
LONG, INNER = 0.064, 0.034
pack = Clay(cuff.at - V((0.15,) * 3), cuff.at + V((0.15,) * 3), 0.0026)
q = cuff.local(np.stack(np.broadcast_arrays(*pack.grid()), -1).reshape(-1, 3)).reshape(*pack.count, 3)
around, down, rho = np.arctan2(q[..., 2], q[..., 0]), q[..., 1], np.hypot(q[..., 0], q[..., 2])
bands = [np.abs(down - off - lean * np.cos(around + 0.5)) for off, lean in ((-0.027, 0.006), (0.026, -0.008))]
pads = np.minimum(np.abs(np.sin((down / LONG + 1) * math.pi * 1.5)), np.abs(np.sin(around * 2.5 + 0.4))) ** 0.45
spiral = ((around / math.tau) % 1.0) * 0.016                                      # it is rolled up, so one end lies on top
outer = INNER + 0.021 + spiral + 0.017 * pads * np.clip((np.minimum(*bands) - 0.006) / 0.016, 0.12, 1)
e = 0.012
flat, deep = np.abs(down) - LONG + e, rho - outer + e
pack.d = (np.sqrt(np.maximum(flat, 0) ** 2 + np.maximum(deep, 0) ** 2) + np.minimum(np.maximum(flat, deep), 0) - e).astype("f4")
pack.cut(limb(cuff(0, -0.12, 0), INNER, cuff(0, 0.12, 0), INNER), 0.006).uneven(28, 0.004, 41).folds(42, 0.0016, 43)
who.add(Piece("IcePack", pack, gel, 480, bone="arm1.R"))
wrapped = pack.blank()
for band_ in bands:
    ribbon = pack.blank()
    flat, deep = band_ - 0.0125 + 0.0025, np.abs(rho - INNER - 0.0245 - spiral) - 0.0034 + 0.0025
    ribbon.d = (np.sqrt(np.maximum(flat, 0) ** 2 + np.maximum(deep, 0) ** 2) + np.minimum(np.maximum(flat, deep), 0) - 0.0025).astype("f4")
    wrapped.merge(ribbon)
for off, a in ((-0.027, 2.4), (0.026, 0.9)):                                      # the ends have come off again
    at_ = lambda r, turn_, y: cuff(math.cos(a + turn_) * r, off + y, math.sin(a + turn_) * r)
    for w in np.linspace(-0.011, 0.011, 7):
        wrapped.add(rope([at_(INNER + 0.030, 0.0, w), at_(INNER + 0.040, 0.30, w), at_(INNER + 0.062, 0.52, w + 0.004)], 0.0036, 3))
who.add(Piece("PackTape", loose(wrapped.uneven(40, 0.001, 45)), tape, 280, bone="arm1.R", thin=True))

# ------------------------------------- wax that has run over all of it again

spill = Clay((-0.32, -0.38, HEM - 0.14), (0.32, 0.30, TOP + 0.13), 0.0042)
for angle, high_, long, thick in ((88, TOP + 0.060, 0.30, 0.0150), (-84, TOP + 0.070, 0.20, 0.0135), (100, TOP - 0.20, 0.16, 0.0115),
                                  (-112, TOP - 0.03, 0.24, 0.0120), (150, TOP + 0.085, 0.30, 0.0135),
                                  (-158, TOP + 0.085, 0.21, 0.0125), (176, TOP + 0.085, 0.13, 0.0100)):
    top, _ = worn(angle, high_, -0.012)
    spill.add(run([top] + [worn(angle + 3 * math.sin(6 * t + angle), high_ - 0.01 - long * t, thick * 0.25)[0] for t in np.linspace(0.06, 1, 7)], thick,
                  thick * 2.1), 0.012)
    spill.add(ball(top, (thick * 2.2, thick * 2.2, thick * 1.5)), 0.014)
for angle, h in ((-28, HEM), (-56, HEM - 0.03), (36, HEM - 0.02), (84, HEM - 0.02), (168, HEM - 0.01), (-122, HEM - 0.01)):
    for side, long in ((-9, 0.055), (0, 0.095), (8, 0.070)):                      # the body takes hold of the hem, with fingers
        spill.add(run([worn(angle + side * (0.7 + 0.5 * t), h - 0.05 + (long + 0.05) * t, 0.002 + 0.004 * t)[0] for t in np.linspace(0, 1, 6)], 0.0095,
                      0.0135), 0.010)
spill.uneven(18, 0.005, 61)
who.add(who.drip("Spill", loose(spill), 620, only=trunk, thin=True, under=[(body, 0.006), (jacket, 0.006)]))

who.face = (tuple(who.on(0.02, -0.02) + V((0.02, 0.05, 0.00))), 0.92)
who.finish("dribbling_wick", card_moment=("idle", 6.5),
           more_views={"chest": ((0.25, -1, 0.1), middle(0.60), 0.66), "pack": ((-1, -0.8, 0.2), V((-0.22, 0, 0.74)), 0.50),
                                        "behind": ((-0.4, 1, 0.15), middle(0.80), 1.00)})
