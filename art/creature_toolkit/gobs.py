"""The Gobs from Leasehold, toads as big as a sofa, and the lodgers who rent a room in their mouths.

    from gobs import *
    who = Gob(width=1.5, gape=0.60, lids=(0.15, 0.35), seed=1)      # the bare Gob: skin, eyes, lids, teeth, tongue, lamp and bones
    who.floor(0.1, -0.2)                                            # a point on the tongue, where things stand
    who.lip(0.5, lift=0.01)                                         # a point on the front of the lower lip, 0 is the right corner, 1 the left one
    lodger = Lodger(who.floor(0, 0), turn=10, tone="#8fc3df")
    who.add(lodger.pieces); who.bones.update(lodger.bones)
"""
import creature
from creature import *

# A Gob is as large as three of the others. With the finest clay a real build needs 8 GB and ten minutes, and the pictures could not show the difference.
creature.COARSE = max(creature.COARSE, 1.2)
GREEN, MUSTARD, CREAM, MAGENTA, BRUISE = "#86a323", "#c9982f", "#dccd86", "#a82a50", "#552a55"


def tinted(mat, key, color, much=0.85):
    """Paints one more colour onto a finished material, where the mask key is."""
    s = Shader.__new__(Shader)
    s.mat, s.nt, s.bsdf = mat, mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
    before = kit.Value(s, s.bsdf.inputs["Base Color"].links[0].from_socket)
    s.plug(s.mix(before, rgb(color), s.mask(key) * much), s.bsdf.inputs["Base Color"])
    return mat


def cover(name, c, r, mat, open_, lean=0.0, spin=None, parent="head", look=(0, -1, 0), **more):
    """An eyelid that can shut all the way: half a bowl from corner to corner of the eye, open_ radii high in front. lean: its edge rises to the left.
    Its bone points at the edge, so that the movements know how far it is down to the lower rim."""
    spin, a = spin or Matrix.Identity(3), math.asin(max(min(open_, 0.94), -0.94))
    tilt = spin @ V((lean, -math.tan(a), 0))
    over = np.array(V((-tilt.x, -tilt.y, 1)).normalized(), "f4")
    (piece,), _ = lid(name, c, r, mat, 0.0, (tilt.x, tilt.y), parent=parent, look=look,
                      masks={"flush": lambda p: (1 - smoothstep(0, r * 0.3, np.abs((p - np.array(c, "f4")) @ over))) * 0.6}, **more)
    return [piece], {"lid" + name: Bone(c, V(c) + spin @ V((0, -math.cos(a), math.sin(a))) * r * 1.2, parent, r)}


def hanging(lines):
    """Weights for a piece made of things that hang, such as spit: lines {name: (points from the hinge to the end, parent, how many bones)}.
    Whatever is above a hinge stays with the parent."""
    def fn(p):
        p = np.asarray(p, "f4")
        gap, at, whose = np.full(len(p), 9.0, "f4"), np.zeros(len(p), "f4"), np.zeros(len(p), "i4")
        for i, (pts, _, _) in enumerate(lines.values()):
            pts = np.array([q[:3] for q in pts], "f4")
            steps = np.maximum(np.linalg.norm(np.diff(pts, axis=0), axis=1), 1e-6)
            starts = np.concatenate(([0], np.cumsum(steps)))
            for a, b, long_, before in zip(pts, pts[1:], steps, starts):
                s = np.clip((p - a) @ (b - a) / long_ ** 2, 0, 1)
                d = np.linalg.norm(p - a - s[:, None] * (b - a), axis=1)
                closer = d < gap - 1e-6
                gap[closer], whose[closer], at[closer] = d[closer], i, ((before + s * long_) / starts[-1])[closer]
        out = {}
        for i, (name, (_, parent, count)) in enumerate(lines.items()):
            left = (whose == i).astype("f4")
            for n in range(count, 0, -1):
                w = left * smoothstep((n - 1) / count - (0.15 if n > 1 else 0), (n - 1) / count + 0.15, at)
                out[f"{name}{n}"], left = w, left - w
            out[parent] = out.get(parent, 0) + left
        return out
    return fn


def hang_bones(lines, radius=0.02):
    """The bones for the same lines: <name>1, <name>2 ..."""
    bones = {}
    for name, (pts, parent, count) in lines.items():
        pts = [V(q[:3]) for q in curve([tuple(q[:3]) for q in pts], 4)] if len(pts) > 2 else [V(q[:3]) for q in pts]
        steps = [(b - a).length for a, b in zip(pts, pts[1:])]
        joints, gone, goal = [pts[0]], 0.0, sum(steps) / count
        for a, b, long_ in zip(pts, pts[1:], steps):
            while len(joints) < count and gone + long_ >= goal * len(joints):
                joints.append(a.lerp(b, (goal * len(joints) - gone) / long_))
            gone += long_
        bones.update(chain(name, [*joints, pts[-1]], parent, radius))
    return bones


class Gob(Being):
    """A sack of wet skin slung between four thin legs, whose mouth is a stage. All the numbers are metres.
    gape: height of the open mouth. eyes: radius of the small one in its bag and of the large one on its stalk. lids: how far each is open, -1 shut to 1 wide.
    sag: 0 firm, 1 everything hangs. teeth, gaps: how many in the front row, and the numbers of those that fell out.
    shine: what the lamp paints onto the walls.
    clear: from and to which x no long teeth and no spit hang in front of the lodger.
    firm: every finger keeps four fifths of its thickness, however uneven the skin is.
    more_eyes, sacs, drool, feelers: how much of each. sac_colors: two colours for the glowing egg sacs."""

    backdrop = "#8d84a8"

    def __init__(self, width=1.5, height=1.4, gape=0.60, eyes=(0.095, 0.160), lids=(-0.05, 0.40), warts=60, sag=0.5, tone=GREEN, seed=1, lamp=True,
                 iris="#d99a1e", vein="#b8242c", look=(0.0, -0.10), teeth=11, gaps=(), shine="#ff9c45", more_eyes=3, sacs=12, drool=1.0, feelers=7,
                 sac_colors=("#c9d437", "#e0b23a"), clear=(9, 9), voxel=0.0056, firm=False):
        super().__init__()
        self.k, self.h, self.seed, self.sag, self.warts = width / 1.5, height / 1.4, seed, sag, warts
        self.half, self.low_z, self.top_z, self.back = 0.575 * self.k, 0.42, 0.475 + gape, 0.31
        self.rng, self.clear, self.firm = np.random.default_rng(seed), clear, firm
        skin = hide("GobSkin", tone, light=shift(tone, 0.45), dark="#2f2433", flush="#b8405c", belly=CREAM, stripes=MAGENTA, tips=MUSTARD,
                    spots=BRUISE, spot_size=0.13, rough=0.27, dab=13, contrast=1.5, pores=0.0012)
        for key, color, much in (("warm", shine, 0.85), ("lip", "#9c465a", 0.85), ("veins", "#5b2450", 0.7)):
            tinted(skin, key, color, much)
        self.skin = skin
        self.lid_skin = flesh("GobLid", shift(tone, -0.12), light=shift(tone, 0.4), dark="#33263a", flush="#b8405c", rough=0.22, dab=24, contrast=1.5)
        self.face = ((0, -0.30, 0.90), 1.75)
        self._places(eyes)
        # what carries the large eye bends as a whole
        self.stalk = V((0.335 * self.k, 0.11, 1.04 * self.h)), self.eyes[".L"][0] + V((0, 0.16, -0.14))
        # where the upper lip can curl
        self.curls = {"sneer" + side: (V(self._rim(u, True)[:3].tolist()), 0.9) for side, u in ((".R", -0.46), (".L", 0.52))}
        self._body(voxel, more_eyes, sacs)
        self._legs()
        self._tongue()
        self._teeth(teeth, gaps)
        self._eyes(lids, iris, vein, look)
        self._slime(drool, feelers)
        self._lamp(lamp)
        self._skeleton()
        self._sacs(sac_colors)

    # ---------------------------------------------------------------- where things are

    def _rim(self, u, upper=False):
        """The middle line of a lip: u from -1, his right corner, to 1. Gives x, y, z and the radius."""
        u = np.clip(np.asarray(u, "f4"), -1, 1)
        a = np.abs(u)
        corner = self.low_z - 0.07 - 0.06 * self.sag
        if upper:
            z = (corner + (self.top_z - corner) * np.maximum(1 - a ** 2.3, 0) ** 0.52 - 0.055 * np.exp(-((u - 0.03) / 0.13) ** 2)
                 + 0.012 * np.sin(u * 7 + self.seed))
            r = 0.058 + 0.013 * np.exp(-((a - 0.32) / 0.20) ** 2) - 0.013 * a ** 2 - 0.006 * np.exp(-(u / 0.10) ** 2)
        else:
            z = corner + (self.low_z - corner) * (1 - a ** 2.2) + 0.012 * np.sin(u * 5 + self.seed * 2)
            r = 0.070 - 0.022 * a ** 2
        y = 0.12 - (0.575 + (0.050 if not upper else 0) * (1 - a ** 2)) * np.sqrt(1 - (0.83 * a) ** 2.3)
        return np.stack(np.broadcast_arrays(u * self.half, y, z + 0.026 * u, r), -1)

    def lip(self, t, upper=False, lift=0.0, angle=0.0):
        """A point on the skin of a lip. angle: 0 in front of it, 90 on top, -90 below, 180 on the side of the mouth."""
        x, y, z, r = (float(v) for v in self._rim(2 * t - 1, upper))
        out = V((x * 0.75, y - 0.12, 0)).normalized()
        a = math.radians(angle)
        return V((x, y, z)) + (out * math.cos(a) + V((0, 0, math.sin(a)))) * (r + lift)

    def floor(self, x, y, lift=0.0):
        """The point on the tongue under (x, y)."""
        p = outermost([self.clays["tongue"]], (x, y, 0.30), (x, y, 1.0), 0.6)
        return V((x, y, float(p[2]) + lift))

    def _places(self, eyes):
        k, h = self.k, self.h
        self.eyes = {".R": (V((-0.430 * k, -0.235, 1.215 * h)), eyes[0]), ".L": (V((0.390 * k, -0.300, 1.400 * h)), eyes[1])}
        mid = lambda upper: V(self._rim(0, upper)[:3].tolist())
        self.at = {"lip_top": mid(True), "lip_bottom": mid(False), "corner.R": V(self._rim(-1)[:3].tolist()), "corner.L": V(self._rim(1)[:3].tolist()),
                   "brow": V((0, -0.36, self.top_z + 0.10)), "back": V((0, self.back, 0.72)), "uvula": V((-0.06, 0.08, self.top_z - 0.250)),
                   **{"eye" + side: c for side, (c, r) in self.eyes.items()}}

    # ---------------------------------------------------------------- the big lump

    def _body(self, voxel, more_eyes, sacs):
        k, h, sag = self.k, self.h, self.sag
        tall = max(c.z + r * 1.2 + 0.05 for c, r in self.eyes.values())
        body = Clay((-0.86 * k, -0.71, -0.012), (0.86 * k, 0.87, max(tall, 1.50 * h)), voxel)
        body.add(ball((0, 0.16, 0.66 * h), (0.71 * k, 0.65, 0.58 * h)))
        body.add(ball((0.03, 0.26, 0.31), (0.77 * k, 0.56, 0.33)), 0.12)                                  # the seat
        body.add(ball((0, -0.05, self.top_z - 0.03), (0.60 * k, 0.395, 0.215)), 0.12)                     # the forehead
        body.add(ball((0, -0.12, 0.33), (0.56 * k, 0.40, 0.165)), 0.10)                                   # the lower jaw
        body.add(ball((-0.30 * k, 0.34, 1.10 * h), (0.37 * k, 0.33, 0.31 * h), (0, -14, 10)), 0.07)       # a hump on his right shoulder
        body.add(ball((0.56 * k, 0.08, 0.62 * h), (0.24 * k, 0.40, 0.33 * h), (0, 14, 0)), 0.08)          # the other shoulder has slid down
        for s, low in ((-1, 0.07), (1, 0.0)):
            # jowls beside the corners
            body.add(ball((s * 0.615 * k, -0.13, 0.40 - low - 0.07 * sag), (0.155, 0.25, 0.21 + 0.07 * sag), (0, s * 10, 0)), 0.045)
        body.add(ball((0, -0.24, 0.22), (0.38 * k, 0.27, 0.20)), 0.08)                                    # the throat: two folds and a goitre
        body.add(rope([(-0.36 * k, -0.28, 0.27, 0.05), (-0.20 * k, -0.43, 0.235, 0.070), (0.0, -0.46, 0.22, 0.070), (0.20 * k, -0.40, 0.24, 0.06),
                       (0.38 * k, -0.26, 0.30, 0.05)], 0, 4), 0.025)
        body.add(rope([(-0.38 * k, -0.22, 0.12, 0.07), (-0.22 * k, -0.43, 0.08, 0.080), (0.0, -0.45, 0.06, 0.08), (0.2 * k, -0.38, 0.09, 0.08),
                       (0.35 * k, -0.20, 0.16, 0.06)], 0, 4), 0.018)
        body.add(ball((0.19 * k, -0.43, 0.175), (0.165 * k, 0.165, 0.155), (0, 12, 0)), 0.022)
        (small, r0), (large, r1) = self.eyes[".R"], self.eyes[".L"]
        body.add(ball(small + V((0, 0.115, -0.035)), (r0 + 0.075, r0 + 0.080, r0 + 0.060)), 0.08)         # one eye deep in a bag
        body.add(limb((0.33 * k, 0.12, 1.00 * h), 0.19, large + V((-0.01, 0.15, -0.05)), r1 * 0.86), 0.10)  # the other one on a stalk
        body.add(ball(large + V((0, r1 * 0.72, -0.012)), r1 * 1.10), 0.035)
        body.uneven(2.6, 0.030, self.seed).uneven(7, 0.016, self.seed + 3)

        room = body.blank()
        room.d = self._room(*room.grid())
        body.without(room, 0, 0.05)
        line = np.linspace(-1, 1, 25)
        for upper in (True, False):
            body.add(rope(self._rim(line, upper), 0, 2), 0.045)
        room.d = np.maximum(room.d, -body.d)
        for s in (-1, 1):                                                                                 # a dark fold closes the throat
            body.add(rope([(s * 0.045, self.back + 0.02, 0.92, 0.05), (s * 0.055, self.back - 0.02, 0.74, 0.075), (s * 0.10, self.back - 0.01, 0.52, 0.06)],
                          0, 4), 0.03)
        for side, (c, r) in self.eyes.items():                                                            # bags below the eyes, a brow above them
            s = -1 if side == ".R" else 1
            if s > 0:
                for i, tilt in enumerate((0.10, -0.06, 0.16)):                                            # rings of skin round the stalk
                    at = V((0.345 * k, 0.05, 1.06 * h)).lerp(c + V((0, 0.13, -0.06)), 0.25 + 0.27 * i)
                    body.cut(ring(at, (tilt, -0.35, 1), r * (1.12 - 0.05 * i), 0.008, 18), 0.030)
            arc = lambda out, ahead, start_, stop_, squash=1.0: [c + V((math.cos(a) * out, -ahead * r + 0.42 * r * abs(math.cos(a)),
                                                                        math.sin(a) * out * squash - 0.03 * s * math.cos(a)))
                                                                 for a in np.linspace(start_, stop_, 9)]
            fat = [0.35, 0.6, 0.85, 1.0, 1.05, 1.0, 0.85, 0.6, 0.35]
            body.add(rope(arc(r + 0.011, 0.55, math.pi + 0.1, math.tau - 0.1), 0.021, 3), 0.014)
            for out, thick in ((r + 0.058, 0.036), (r + 0.118 + 0.03 * sag, 0.036), (r + 0.185 + 0.05 * sag, 0.030)) if s < 0 else ((r + 0.040, 0.026),):
                bag = onto(body, arc(out, 0.5, math.pi + 0.35, math.tau - 0.35), c + V((0, 0.25, -0.06)), -0.008, 1)
                body.add(rope([(*p, thick * f) for p, f in zip(bag, fat)], 0, 3), 0.020)
            if s < 0:
                body.add(rope([(*p, 0.036 * f) for p, f in zip(arc(r * 1.15 + 0.012, 0.16, 0.75, math.pi - 0.05), fat)], 0, 3), 0.045)
            body.cut(ball(c, r + 0.003), 0.006)
        for s in (-1, 1):
            nose = V((s * 0.115 * k + 0.02, -0.45, self.top_z + 0.100 + 0.022 * s))
            nose = V(skin_point(body, (nose.x, 0.05, nose.z - 0.14), nose))
            body.add(ball(nose, (0.062, 0.050, 0.044)), 0.035).cut(
                ball(nose + V((s * 0.010, -0.040, 0.004)), (0.026 - 0.008 * s, 0.055, 0.021 + 0.007 * s), (20, s * 20, s * 30)), 0.014)
        creases = []
        # a deep line round the lips, a second one at the corners
        for upper in (True, False):
            rim = self._rim(line, upper)
            way = rim[:, [0, 2]] - np.array((0, 0.70), "f4")
            way = way / np.linalg.norm(way, axis=1)[:, None]
            for out, picked in ((1.55, np.abs(line) < 2), (3.1, (line < -0.55) & upper), (3.2, (line > 0.5) & upper)):
                if picked.sum() > 2:
                    pts = [(p[0] + w[0] * p[3] * out, p[1], p[2] + w[1] * p[3] * out) for p, w in zip(rim[picked], way[picked])]
                    creases.append(onto(body, pts, lambda p: (0, 0.20, 0.55 + 0.3 * (p[2] - 0.55)), 0.0, 1))
        for i in range(3):
            brow = [(x_ * k, -0.40, self.top_z + 0.155 + 0.036 * i + 0.014 * math.cos(x_ * 14 + i) * (1 if i != 1 else 0.3))
                    for x_ in np.linspace(-0.20 + 0.02 * i, 0.19 - 0.03 * i, 7)]
            creases.append(onto(body, brow, (0, 0.20, 0.95), 0.0, 1))
        body.carve(creases[:-3], 0.007, 0.034).carve(creases[-3:], 0.006, 0.030)
        for side, (c, r) in self.eyes.items():                                                            # ear drums behind the eyes
            s = -1 if side == ".R" else 1
            ear = skin_point(body, (0, 0.10, 0.80), (s * 0.62 * k, 0.03, c.z - 0.20))
            way = outward(body, ear, 0.03)
            body.add(ring(V(ear) - way * 0.004, way, 0.050, 0.014, 18), 0.018).cut(ball(V(ear) + way * 0.022, 0.040), 0.014)
            self.at["ear" + side] = V(skin_point(body, V(ear) - way * 0.1, V(ear) + way * 0.1, 0.0, 0.2))

        x, y, z = body.grid()
        outside = smoothstep(0.02, 0.06, room.d)
        outside = outside * (0.35 + 0.65 * smoothstep(-0.28, 0.10, y))
        body.d = body.d + (np.exp(-(noise(x * 0.35, y * 0.35, z * 1.5 + np.abs(x) * 0.5, 9, self.seed + 11) / 0.25) ** 2) - 0.3) * 0.022 * outside
        # cysts on the roof of the mouth
        for p_ in scatter(body, 22, self.seed + 8, lambda p: (room.distance(p) < 0.02) * (p[:, 1] > -0.30) * (p[:, 2] > 0.62), 0.09):
            r = self.rng.uniform(0.014, 0.036)
            body.add(ball(p_, (r, r, r * 1.3)), r * 0.7)
        self.small_eyes = []
        for i, (to, r) in enumerate((((-0.17 * k, -0.42, self.top_z + 0.20), 0.044), ((-0.66 * k, -0.20, 0.98 * h), 0.056),
                                     ((0.10 * k, -0.34, self.top_z + 0.24), 0.030),
                                     ((-0.24 * k, -0.12, 1.45 * h), 0.040), ((0.70 * k, -0.18, 0.86 * h), 0.036),
                                     ((0.62 * k, -0.10, 1.05 * h), 0.027))[:more_eyes]):
            p_ = V(skin_point(body, (0, 0.15, 0.85), to))
            way = (outward(body, p_, 0.03) * 0.5 + V((0, -1, 0.1))).normalized()
            body.add(ball(p_ + way * r * 0.10, r * 1.42), 0.035).cut(ball(p_ + way * r * 0.95, r * 1.06), 0.010)
            self.small_eyes.append((p_ + way * r * 0.62, r, way))
        up = lambda p: smoothstep(0.35, 1.05, p[:, 2]) * (0.25 + 0.75 * smoothstep(-0.25, 0.15, p[:, 1])) * (room.distance(p) > 0.05) \
            * np.min([np.linalg.norm(p - np.array(c, "f4"), axis=1) > r * 1.5 for c, r, *_ in [*self.eyes.values(), *self.small_eyes]], axis=0)
        spots = scatter(body, self.warts, self.seed + 5, up, 0.075)
        sizes = 0.015 + 0.045 * self.rng.random(len(spots)) ** 2.2
        for p, r in zip(spots, sizes):
            body.add(ball(p, (r, r, r * 0.85)), r * 0.8)
        self.wart_spots = [(p, r) for p, r in zip(spots, sizes)]
        thorny = lambda p: up(p) * (1 - smoothstep(0.10, 0.45, np.linalg.norm(p - np.array((-0.34 * k, 0.15, 1.36 * h), "f4"), axis=1)))
        for p in scatter(body, 13, self.seed + 9, thorny, 0.075):                                         # crooked thorns on the hump
            way, long_ = (outward(body, p, 0.03) + V((0, 0.1, 0.5))).normalized(), self.rng.uniform(0.07, 0.17)
            mid, tip = V(p) + way * long_ * 0.55, V(p) + way * long_ + V((self.rng.uniform(-0.04, 0.02), 0.035, 0.0))
            body.add(rope([(*(V(p) - way * 0.02), 0.027), (*mid, 0.015), (*tip, 0.0065)], 0, 3), 0.022)
            self.wart_spots.append((np.array(tip, "f4"), 0.030))
        bed = lambda p: up(p) ** 0.5 * np.maximum(1 - smoothstep(0.12, 0.30, np.linalg.norm(p - np.array((-0.62 * k, 0.0, 1.06 * h), "f4"), axis=1)),
                                                  1 - smoothstep(0.08, 0.20, np.linalg.norm(p - np.array((0.72 * k, -0.06, 0.62), "f4"), axis=1)))
        self.sac_spots = []
        for p in scatter(body, sacs, self.seed + 10, bed, 0.062):                                         # beds of skin for the egg sacs
            way, r = outward(body, p, 0.03), 0.033 + 0.050 * self.rng.random() ** 1.5
            body.add(ball(V(p) - way * r * 0.15, r * 1.20), r * 0.5)
            self.sac_spots.append((V(p) + way * r * 0.55, r, way))
        self.veins = []
        for start_, way, long_ in (((0.20 * k, -0.62, 0.24), (0.3, 0, 1), 0.34), ((0.10 * k, -0.62, 0.16), (-1, 0, 0.3), 0.40),
                                   ((0.27 * k, -0.60, 0.15), (1, 0, 0.5), 0.34),
                                   ((-0.20 * k, -0.60, 0.20), (-1, 0, 0.5), 0.34), ((0.34 * k, -0.14, 1.18 * h), (0.3, 0, -1), 0.45),
                                   ((0.26 * k, -0.20, 1.14 * h), (-0.8, -0.2, -1), 0.40),
                                   ((0.45 * k, 0.0, 1.16 * h), (0.6, 0.3, -1), 0.5), ((-0.30 * k, -0.34, 1.12 * h), (1, -0.2, 0.3), 0.34),
                                   ((-0.60 * k, -0.20, 0.90 * h), (-0.2, 0.2, -1), 0.5),
                                   ((0.66 * k, -0.18, 0.80 * h), (0.1, 0.2, -1), 0.5), ((0.70 * k, 0.20, 0.80), (-0.2, 1, 0.4), 0.6),
                                   ((-0.70 * k, 0.20, 0.70), (0.2, 1, 0.5), 0.6)):
            at = V(skin_point(body, (0, 0.10, 0.25 if start_[2] < 0.3 else 0.72), start_))
            line_ = self._vein(body, at, V(way), long_, 0.0095)
            self.veins += [line_, self._vein(body, V(line_[len(line_) // 3][:3]), V(way) + V((0.8, 0.1, 0.5)), long_ * 0.5, 0.0070)]
        for line_ in self.veins:
            body.add(rope(line_, 0, 2), 0.013)
        body.cut(half_space((0, 0, 0), (0, 0, 1)), 0.015)
        fine = body.copy()
        fine.warts(scatter(body, 220, self.seed + 6, lambda p: (room.distance(p) > 0.07) * (0.25 + 0.75 * smoothstep(0.2, 0.9, p[:, 2])), 0.03),
                   (0.005, 0.012), self.seed, 0.9)
        cracks = []
        for upper in (True, False):                                                                       # the lips are chapped
            for t in np.linspace(0.04, 0.96, 52):
                t = t + self.rng.uniform(-0.006, 0.006)
                turns = np.linspace(-95, 60, 7) if upper else np.linspace(-45, 105, 7)
                cracks.append([self.lip(t + 0.004 * math.sin(i * 1.3 + t * 40), upper, 0.0010, a) for i, a in enumerate(turns)])
                fine.cut(rope(cracks[-1], 0.0040, 2), 0.018)
        fine.uneven(38, 0.0040, self.seed + 20).folds(30, 0.0034, self.seed + 21, (0.6, 0.6, 1.3))
        self.clays["body"], self.clays["mouth"] = body, room

        lips = along([self._rim(line, True)[:, :3], self._rim(line, False)[:, :3]], 0.112)
        inner = lambda p: 1 - smoothstep(-0.02, 0.035, room.distance(p))
        wart = lambda p: (np.max([1 - smoothstep(r * 0.8, r * 1.9, np.linalg.norm(p - c, axis=1)) for c, r in self.wart_spots], axis=0)
                          if self.wart_spots else np.zeros(len(p)))
        sore = near(*[(c + V((0, -0.05, -r * 1.0)), r * 1.7) for c, r in self.eyes.values()],
                    *[((s * 0.115 * k + 0.02, -0.42, self.top_z + 0.10), 0.08) for s in (-1, 1)], *[(c, r * 2.0) for c, r, _ in self.small_eyes],
                    *[(c, r * 1.9) for c, r, _ in self.sac_spots])
        skin_ = lambda p: 1 - np.maximum(inner(p), lips(p))

        def belly(p):
            x, y, z = p.T
            a = np.abs(x) / k
            return (1 - smoothstep(0.38, 0.52, a)) * (1 - smoothstep(0.27, 0.39, z)) * (1 - smoothstep(-0.16, 0.08, y))
        masks = {"stripes": lambda p: np.maximum(inner(p), lips(p)), "lip": lambda p: lips(p) * (1 - inner(p)),
                 "veins": along([[q[:3] for q in line_] for line_ in self.veins], 0.019), "belly": lambda p: belly(p) * skin_(p),
                 "tips": lambda p: np.maximum(wart(p), 0.60 * (1 - smoothstep(0.10, 0.80, p[:, 2])) * (1 - belly(p))) * skin_(p),
                 "deep": lambda p: inner(p) * smoothstep(0.02, self.back + 0.10, p[:, 1]) * 0.85,
                 "warm": lambda p: inner(p) * near((self.at["uvula"], 0.46))(p) * 0.6,
                 "spots": lambda p: np.maximum(skin_(p) * smoothstep(0.30, 0.90, p[:, 2]) * (1 - belly(p)) * 0.8, lips(p) * 0.55),
                 "flush": lambda p: np.maximum(lips(p) * (1 - inner(p)) * 0.60, sore(p) * 0.62),
                 "line": lambda p: np.maximum(along(creases, 0.014)(p) * 0.45, along(cracks, 0.0075)(p) * 0.5),
                 "wet": lambda p: np.maximum(np.maximum(inner(p), lips(p)) * 0.65, 0.25)}
        # thin: the walls of the mouth are so thin that even faces would leave holes as large as a hand
        self.add(Piece("Body", body, self.skin, 6500, "Skin", masks, fine=fine, grain=1, weights=self.weights, thin=True))

    def _vein(self, clay, at, way, long_, r, step=0.030):
        """A line that wanders over the skin."""
        pts, count = [], max(3, int(long_ / step))
        for i in range(count):
            out = outward(clay, at, 0.02)
            at = at - out * float(clay.distance(np.array(at, "f4")[None])[0])
            pts.append((*at, r * (1 - 0.55 * i / count)))
            way = (way - out * way.dot(out)).normalized()
            way = (way + out.cross(way) * self.rng.normal(0, 0.42)).normalized()
            at = at + way * step
        return pts

    def _legs(self):
        """Long, thin and knobbly, with the knees beside the head. Six fingers in front, five toes behind."""
        k, h = self.k, self.h
        self.leg_lines = {
            "backleg.R": [(-0.56 * k, 0.40, 0.46), (-0.90 * k, 0.24, 1.04 * h), (-0.84 * k, -0.02, 0.14), (-0.88 * k, -0.11, 0.050)],
            "backleg.L": [(0.56 * k, 0.42, 0.42), (0.885 * k, 0.32, 0.86 * h), (0.91 * k, 0.06, 0.13), (0.95 * k, -0.04, 0.050)],
            "frontleg.R": [(-0.54 * k, -0.10, 0.42), (-0.82 * k, -0.28, 0.66), (-0.60 * k, -0.58, 0.125), (-0.58 * k, -0.64, 0.050)],
            "frontleg.L": [(0.54 * k, -0.10, 0.40), (0.79 * k, -0.20, 0.53), (0.66 * k, -0.50, 0.110), (0.63 * k, -0.58, 0.046)]}
        self.fingers = {}
        for i, (name, line) in enumerate(self.leg_lines.items()):
            back, s = name.startswith("back"), -1 if name.endswith(".R") else 1
            hip, knee, ankle, foot = (V(p) for p in line)
            thick = (0.115, 0.058, 0.040, 0.036) if back else (0.095, 0.050, 0.036, 0.032)
            tips, knots = [], []
            count, long_, turn_ = (5, 0.20, s * 22) if back else (6, 0.175, s * -8)
            for j, a in enumerate(np.linspace(-66, 66, count)):
                a = math.radians(a + turn_ + self.rng.uniform(-8, 8))
                reach = long_ * self.rng.uniform(0.72, 1.18)
                tips.append(foot + V((math.sin(a) * reach, -math.cos(a) * reach, 0.016 - foot.z)))
                knots.append(foot + V((math.sin(a) * reach * 0.52, -math.cos(a) * reach * 0.52, 0.052 - foot.z)))
            spots, own, side = [hip, knee, ankle, foot, *tips], [name, name[:-2] + "2" + name[-2:], name.replace("leg", "foot")], name[-2:]
            if not back:                                         # not at the back, because the hips reach so far that they would hold on to the outer toes
                own.insert(0, "hips")
            if not back:
                self.fingers.update({f"finger{j}{side}": (foot.lerp(knot, 0.72), tip, own[-1]) for j, (knot, tip) in enumerate(zip(knots, tips), 1)})
            clay = Clay(np.min(spots, 0) - (0.14, 0.13, 0.06), np.max(spots, 0) + (0.14, 0.13, 0.13), 0.0044)
            # skin hangs from the thigh
            clay.add(limb(hip, thick[0], knee, thick[1])).add(ball(hip.lerp(knee, 0.35) + V((0, 0, -0.055)), (0.085, 0.10, 0.075)), 0.05)
            clay.add(ball(knee, thick[1] * 1.28), 0.022).add(limb(knee, thick[1] * 0.92, ankle, thick[2]), 0.018)
            clay.add(ball(knee.lerp(ankle, 0.30) + V((0, 0.018, 0)), (0.050, 0.052, 0.100)), 0.04)
            clay.add(ball(ankle, thick[2] * 1.30), 0.018).add(limb(ankle, thick[2], foot, thick[3]), 0.018)
            for knot, tip in zip(knots, tips):
                clay.add(limb(foot, 0.024, knot, 0.0165), 0.014).add(ball(knot, 0.0215), 0.008).add(limb(knot, 0.0155, tip, 0.0125), 0.008)
                clay.add(ball(tip, (0.031, 0.031, 0.017)), 0.008)
            clay.uneven(6, 0.014, self.seed + 50 + i).uneven(17, 0.008, self.seed + 60 + i)
            for knot, tip in zip(knots, tips) if self.firm else ():          # the unevenness may have gnawed a finger down to a hair
                clay.add(limb(foot, 0.021, knot, 0.0150), 0.012).add(limb(knot, 0.0142, tip, 0.0118), 0.010).add(ball(tip, (0.029, 0.029, 0.0165)), 0.010)
            warts = scatter(clay, 14, self.seed + 70 + i, lambda p: smoothstep(0.10, 0.3, p[:, 2]), 0.06)
            clay.warts(warts, (0.007, 0.017), self.seed, 0.8)
            veins = [self._vein(clay, V(skin_point(clay, a, a + V((s, -0.8 + 0.6 * n, 0)), 0.0, 0.3)), b - a, (b - a).length * 0.85, 0.0062) for n, (a, b) in
                     enumerate(((hip.lerp(knee, 0.45), knee), (knee, ankle), (knee.lerp(ankle, 0.2), ankle)))]
            for vein in veins:
                clay.add(rope(vein, 0, 2), 0.008)
            clay.cut(half_space((0, 0, 0), (0, 0, 1)), 0.008)
            fine = clay.copy().folds(34, 0.0034, self.seed + 80 + i, (0.5, 0.5, 1.6)).uneven(60, 0.0024, self.seed + 90 + i)
            red = near((knee, 0.11), (ankle, 0.08), *[(t, 0.06) for t in tips], *[(t, 0.032) for t in knots])
            dots = lambda p, warts=warts: np.max([1 - smoothstep(0.010, 0.024, np.linalg.norm(p - c, axis=1)) for c in warts], axis=0)
            self.clays[name] = clay
            self.add(Piece(name[:-2].capitalize() + name[-2:], clay, self.skin, 800, "Skin", {
                "flush": lambda p, red=red: red(p) * 0.75, "tips": lambda p, dots=dots: np.maximum(dots(p), 0.45 * (1 - smoothstep(0.08, 0.5, p[:, 2]))),
                "spots": lambda p: np.full(len(p), 0.75, "f4"), "veins": along([[q[:3] for q in vein] for vein in veins], 0.013),
                "wet": lambda p: np.full(len(p), 0.25, "f4")},
                under=[(self.clays["body"], 0.015)], fine=fine, only=own, thin=True,
                weights=None if back else lambda p, own=own, side=side: self._hand(p, own, side)))

    def _hand(self, p, own, side):
        """Weights of a front leg: as usual, but each finger has a bone of its own."""
        held, names = share(p, self.bones, own)
        lines = [(np.array(a, "f4"), np.array(b, "f4"), n) for n, (a, b, _) in self.fingers.items() if n.endswith(side)]
        s = np.stack([(p - a) @ (b - a) / np.sum((b - a) ** 2) for a, b, _ in lines], 1)
        gap = np.stack([np.linalg.norm(p - a - np.clip(s[:, i], 0, 1)[:, None] * (b - a), axis=1) for i, (a, b, _) in enumerate(lines)], 1)
        first, out = gap.argmin(1), {}
        for i, (_, _, n) in enumerate(lines):
            out[n] = (first == i) * smoothstep(-0.10, 0.22, s[:, i]) * (1 - smoothstep(0.035, 0.06, gap[:, i]))
        rest = 1 - sum(out.values())
        return {**{n: held[:, i] * rest for i, n in enumerate(names)}, **out}

    def _sacs(self, colors):
        """Eggs of something, half sunk into the skin. They glow a little, and something dark sits in each."""
        if not self.sac_spots:
            return
        pts = [c for c, r, _ in self.sac_spots]
        clay = Clay(np.min(pts, 0) - 0.09, np.max(pts, 0) + 0.09, 0.0044)
        for c, r, _ in self.sac_spots:
            clay.add(ball(c, r))
        clay.mesh = lambda name, smooth=0: Clay.mesh(clay, name, smooth, False)
        s = Shader("GobSacs")
        c = s.mix(rgb(shift(colors[0], -0.1)), rgb(shift(colors[1], 0.1)), s.mask("second"))
        c = s.mix(c, rgb(shift(colors[0], 0.55)), s.noise(30, 3).step(0.5, 0.75) * 0.6)
        c = s.mix(s.mix(c, rgb("#7a2338"), s.mask("rim") * 0.7), rgb("#221a14"), s.mask("core") * 0.9)
        cores = [(c_ + way * r * 0.8 + V((r * 0.15, 0, -r * 0.2)), r) for c_, r, way in self.sac_spots]
        where = lambda p, fn: np.max([fn(p, i) for i in range(len(pts))], axis=0)
        self.add(Piece("Sacs", clay, s.done(c, rough=0.10, emit=s.mix(c, rgb("#050301"), 0.55), strength=1.0), 500, "Glow", {
            "core": lambda p: where(p, lambda p, i: 1 - smoothstep(cores[i][1] * 0.30, cores[i][1] * 0.62,
                                                                   np.linalg.norm(p - np.array(cores[i][0], "f4"), axis=1))),
            "rim": lambda p: 1 - smoothstep(0.0, 0.016, self.clays["body"].distance(p)),
            "second": lambda p: where(p, lambda p, i: (i % 2) * (np.linalg.norm(p - np.array(pts[i], "f4"), axis=1) < self.sac_spots[i][1] * 1.06))},
            weights=self.weights, thin=True))

    def _slime(self, drool, feelers):
        """Spit hangs from the lips, and feelers from the chin. Each has bones of its own, feeler1_1, feeler1_2, spit1_1 and so on."""
        if feelers:
            clay = Clay((-0.66 * self.k, -0.80, 0.02), (0.66 * self.k, -0.08, 0.50), 0.0042)
            ends, lines = [], {}
            for i, t in enumerate(np.linspace(0.10, 0.90, feelers) if feelers > 1 else [0.3]):
                a, long_ = self.lip(t + self.rng.uniform(-0.03, 0.03), angle=-62, lift=-0.016), self.rng.uniform(0.13, 0.28)
                bend = self.rng.uniform(-0.05, 0.05)
                pts = [(*a, 0.021), (a.x + bend * 0.4, a.y - 0.030, a.z - long_ * 0.35, 0.0145), (a.x + bend, a.y - 0.028, a.z - long_ * 0.75, 0.0105),
                       (a.x + bend * 1.6, a.y - 0.050, max(a.z - long_, 0.05), 0.0085),
                       (a.x + bend * 1.6 + 0.02, a.y - 0.080, max(a.z - long_ * 0.93, 0.07), 0.0070)]
                clay.add(rope(pts, 0, 4), 0.006)
                ends.append((pts[-1][:3], 0.09))
                lines[f"feeler{i + 1}_"] = (pts, "jaw", 2)
            clay.add(rope([self.lip(t, angle=-62, lift=-0.030) for t in np.linspace(0.06, 0.94, 15)], 0.016, 2), 0.012).uneven(24, 0.005, self.seed + 33)
            self.bones.update(hang_bones(lines))
            self.add(Piece("Feelers", clay, self.skin, 80 + 60 * feelers, "Skin", {"flush": near(*ends), "lip": lambda p: np.full(len(p), 0.35, "f4"),
                           "wet": lambda p: np.full(len(p), 0.5, "f4"), "tips": lambda p: np.full(len(p), 0.30, "f4")}, weights=hanging(lines), thin=True))
        if drool:
            clay, lines = Clay((-0.62 * self.k, -0.68, 0.10), (0.62 * self.k, -0.28, self.top_z + 0.02), 0.0032), {}
            for t, long_ in ((0.16, 0.20), (0.245, 0.34), (0.325, 0.12), (0.665, 0.17), (0.775, 0.44), (0.85, 0.17)):
                a = self.lip(t, True, -0.010, -104)
                if self.clear[0] < a.x < self.clear[1]:
                    continue
                end = max(a.z - long_ * drool, 0.47)
                clay.add(rope([(*a, 0.017), (a.x, a.y, a.z - 0.035, 0.0075), (a.x + 0.006, a.y - 0.004, (a.z + end) / 2, 0.0048),
                               (a.x, a.y, end + 0.02, 0.0070), (a.x, a.y, end, 0.0125)], 0, 4), 0.004)
                parent = next((n for n, (c, _) in self.curls.items() if (a - c).length < 0.13), "head")
                lines[f"spit{len(lines) + 1}_"] = ([a, (a.x, a.y, end)], parent, 2 if a.z - end > 0.14 else 1)
            # a film of it runs over the lip and lets go below
            for t, long_ in ((0.11, 0.17), (0.30, 0.10), (0.445, 0.20), (0.70, 0.24), (0.87, 0.12)):
                over = [self.lip(t, False, lift, angle) for lift, angle in ((-0.006, 100), (-0.003, 70), (-0.002, 35), (-0.001, 0), (0.001, -32))]
                b = over[-1]
                end = max(b.z - long_ * drool, 0.12)
                clay.add(rope([*((*q, r) for q, r in zip(over, (0.010, 0.0135, 0.0125, 0.0105, 0.0085))), (b.x + 0.001, b.y - 0.003, b.z - 0.030, 0.0052),
                               (b.x + 0.004, b.y - 0.004, (b.z + end) / 2, 0.0044), (b.x + 0.001, b.y - 0.004, end + 0.022, 0.0058),
                               (b.x, b.y - 0.004, end, 0.0130)], 0, 4), 0.005)
                lines[f"spit{len(lines) + 1}_"] = ([b, (b.x, b.y - 0.004, end)], "jaw", 2 if b.z - end > 0.14 else 1)
            clay.mesh = lambda name, smooth=0: Clay.mesh(clay, name, smooth, False)
            self.bones.update(hang_bones(lines))
            spit = flesh("GobSpit", "#a3aa52", light="#dfe49c", dark="#65702c", flush="#b3b964", rough=0.04, dab=40, contrast=0.9, pores=0.0001)
            self.add(Piece("Drool", clay, spit, 60 + 44 * len(lines), "Skin", thin=True, weights=hanging(lines)))

    def _room(self, x, y, z):
        """The empty space of the mouth: the outline of the lips, drawn in and rounded off towards the back, with ribs on the roof."""
        line = np.linspace(-1, 1, 33)
        pts = np.concatenate((self._rim(line, True)[:, [0, 2]], self._rim(line, False)[1:-1][::-1][:, [0, 2]]))
        flat = plate(pts, 0, 10, 0.0)[2](x, np.zeros_like(y[:, :1]), z)
        s = np.maximum((y + 0.42) / 0.73, 0)
        ribs = 0.012 * np.sin(y * math.tau / 0.10 + 1.5 * np.abs(x)) * smoothstep(0.58, 0.72, z) * smoothstep(-0.36, -0.28, y)
        return -sculpt._melt(-(flat + 0.085 * s ** 2 + ribs), -(y - self.back), 0.22)

    def weights(self, p):
        """How strongly each bone holds points (n, 3) of the skin. For things that lie on it, such as scarves: Piece(..., weights=who.weights)."""
        x, y, z = np.asarray(p, "f4").T
        k, a = self.k, np.abs(x) / self.k
        hold_ = {"hips": np.ones(len(x), "f4")}

        def take(name, share_):
            for key in hold_:
                hold_[key] = hold_[key] * (1 - share_)
            hold_[name] = hold_.get(name, 0) + share_
        ahead = 1 - smoothstep(-0.02, 0.42, y)
        above = smoothstep(0.45, 0.74, z)
        take("head", ahead * above)
        take("jaw", ahead * (1 - above) * smoothstep(0.24, 0.38, z) * (1 - smoothstep(0.60, 0.76, a)))
        sack = (1 - smoothstep(0.30, 0.46, a)) * (1 - smoothstep(-0.20, 0.10, y)) * (1 - smoothstep(0.26, 0.40, z))
        take("throat1", sack)
        take("throat2", sack * (1 - smoothstep(0.10, 0.22, z)))
        p = np.asarray(p, "f4")
        foot, top = (np.array(q, "f4") for q in self.stalk)
        s = (p - foot) @ (top - foot) / np.sum((top - foot) ** 2)
        take("stalk", smoothstep(0.05, 0.75, s) * (1 - smoothstep(0.14, 0.25, np.linalg.norm(p - foot - np.clip(s, 0, 1.5)[:, None] * (top - foot), axis=1))))
        for name, (c, much) in self.curls.items():
            take(name, much * (1 - smoothstep(0.05, 0.19, np.linalg.norm(p - np.array(c, "f4"), axis=1))))
        for side, s in ((".R", -1), (".L", 1)):
            own = s * x > 0
            take("cheek" + side, own * 0.7 * (1 - smoothstep(0.08, 0.24, np.sqrt((x - s * 0.62 * k) ** 2 + (y + 0.12) ** 2 + (z - 0.46) ** 2))))
            c, r = self.eyes[side]
            take("bump" + side, own * (1 - smoothstep(r + 0.03, r + 0.14, np.sqrt((x - c.x) ** 2 + (y - c.y) ** 2 + (z - c.z) ** 2))))
        return hold_

    # ---------------------------------------------------------------- inside the mouth

    def _tongue(self):
        k = self.k
        tongue = Clay((-0.52 * k, -0.52, 0.34), (0.52 * k, 0.34, 0.60), 0.0045)
        tongue.add(block((0, -0.055, 0.445), (0.86 * k, 0.70, 0.105), 0.050))
        tongue.add(ball((0, -0.28, 0.440), (0.36 * k, 0.16, 0.060)), 0.04)
        tongue.uneven(5, 0.010, self.seed + 30)
        tongue.cut(rope([(0.01, -0.44, 0.512), (-0.01, -0.2, 0.507), (0.01, 0.1, 0.507), (0, 0.3, 0.50)], 0.004, 4), 0.022)
        fine = tongue.copy().warts(
            scatter(tongue, 160, self.seed + 32, lambda p: p[:, 2] > 0.47, 0.026), (0.005, 0.011), self.seed, 0.8).uneven(60, 0.0030, self.seed + 31)
        self.tongue_skin = flesh("GobTongue", "#b54a63", light="#dba98e", dark="#5c1d3c", flush="#8a1f45", rough=0.20, dab=16, contrast=1.5, pores=0.0012)
        self.clays["tongue"] = tongue
        self.at["floor"] = V((0, -0.06, 0.5))
        self.at["floor"] = self.floor(0, -0.06)
        self.add(Piece("Tongue", tongue, self.tongue_skin, 600, "Skin", {"flush": lambda p: smoothstep(0.05, 0.3, p[:, 1]), "wet": lambda p: np.ones(len(p))},
                       fine=fine, bone="tongue", thin=True))

    def _teeth(self, count, gaps):
        """Crooked brown stumps along the lower lip, like a rotten garden fence, a second row behind them, and needles above.
        self.teeth: (tip, half of its width) of each in the front row, from his right to his left."""
        k, rng = self.k, self.rng
        clear_ = lambda p: self.clear[0] < p.x < self.clear[1]
        horn = flesh("GobTeeth", "#bfa459", light="#e8dca4", dark="#4d3a17", flush="#7c2c3a", rough=0.20, dab=34, contrast=1.6, pores=0.0005)
        low = Clay((-0.62 * k, -0.64, 0.31), (0.62 * k, 0.06, 0.74), 0.0040)
        self.teeth = []

        def tooth(clay, root, tall, wide, lean, nod, blunt, sign=1):
            out = V((root.x * 0.75, root.y - 0.12, 0)).normalized()
            side = V((-out.y, out.x, 0))
            way = (V((0, 0, sign)) + side * lean + out * nod).normalized()
            mid, tip = root + way * tall * 0.55 + side * rng.uniform(-0.1, 0.1) * tall, root + way * tall + side * lean * tall * 0.35
            clay.add(rope([(*(root - way * 0.025), wide * 0.95), (*mid, wide), (*tip, wide * blunt)], 0, 3), 0.004)
            return tip + way * wide * blunt
        for i, t in enumerate(np.linspace(0.09, 0.91, count)):
            root = self.lip(t + rng.uniform(-0.014, 0.014), angle=118, lift=-0.022)
            tall, wide, lean = 0.050 + 0.085 * rng.random(), 0.0235 * rng.uniform(0.78, 1.35), rng.uniform(-0.42, 0.42)
            if i % 5 == (self.seed + 1) % 5:
                tall += 0.065
            blunt, nod = rng.choice((0.42, 0.55, 0.85)), rng.uniform(-0.15, 0.30)
            if i not in gaps:
                self.teeth.append((tooth(low, root, tall, wide, lean, nod, blunt), wide * 0.7))
        for t in np.linspace(0.14, 0.86, 10):
            tooth(low, self.lip(t + rng.uniform(-0.03, 0.03), angle=140, lift=0.006), rng.uniform(0.03, 0.065), rng.uniform(0.009, 0.015),
                  rng.uniform(-0.5, 0.5), -0.25, 0.4)
        low.add(rope([self.lip(t, angle=122, lift=-0.030) for t in np.linspace(0.07, 0.93, 17)], 0.021, 2), 0.010)      # the gum
        high = Clay((-0.62 * k, -0.60, 0.30), (0.62 * k, 0.06, self.top_z + 0.06), 0.0040)
        for t in np.linspace(0.07, 0.93, 21):
            root, long_ = self.lip(t + rng.uniform(-0.014, 0.014), True, -0.014, -112), 0.030 + 0.075 * rng.random() ** 1.8
            long_ = 0.024 if clear_(root) else long_
            tooth(high, root, long_, rng.uniform(0.010, 0.0165), rng.uniform(-0.35, 0.35), rng.uniform(-0.2, 0.2), 0.34, -1)
        high.add(rope([self.lip(t, True, -0.022, -112) for t in np.linspace(0.05, 0.95, 21)], 0.019, 2), 0.010)
        for clay in (low, high):
            clay.uneven(36, 0.0045, self.seed + 40)
        self.clays["teeth"] = low
        rotten = lambda p: 1 - smoothstep(0.47, 0.53, p[:, 2])
        self.add(Piece("Teeth", low, horn, 800, "Skin", {
            "flush": rotten, "line": lambda p: smoothstep(0.1, 0.5, noise(*p.T, 21, 5)) * 0.35, "wet": lambda p: np.full(len(p), 0.3, "f4")},
            bone="jaw", thin=True))
        self.add(Piece("TeethTop", high, horn, 700, "Skin", {
            "line": lambda p: smoothstep(0.1, 0.5, noise(*p.T, 21, 6)) * 0.35, "wet": lambda p: np.full(len(p), 0.3, "f4"),
            "flush": lambda p: smoothstep(-0.050, -0.024, p[:, 2] - self._rim(p[:, 0] / self.half, True)[:, 2])}, bone="head", thin=True))

    def _lamp(self, lamp):
        c = self.at["uvula"]
        top = V((c.x - 0.01, c.y + 0.02, self.top_z - 0.02))
        stalk = Clay((c.x - 0.10, c.y - 0.10, c.z - 0.02), (c.x + 0.10, c.y + 0.12, top.z + 0.05), 0.0028)
        stalk.add(rope([(*top, 0.055), (c.x - 0.004, c.y + 0.012, c.z + 0.125, 0.026), (c.x + 0.004, c.y, c.z + 0.07, 0.022),
                        (c.x, c.y, c.z + 0.035, 0.036)], 0, 4))
        self.add(Piece("Stalk", stalk, self.tongue_skin, 200, "Skin",
                       {"flush": lambda p: smoothstep(c.z + 0.05, c.z + 0.2, p[:, 2]), "wet": lambda p: np.ones(len(p))}, bone="uvula", thin=True))
        if lamp:
            bulb = Clay(c - V((0.08,) * 3), c + V((0.08,) * 3), 0.0026)
            bulb.add(ball(c, (0.050, 0.050, 0.056))).add(ball(c + V((0, 0, 0.030)), 0.032), 0.02)
            self.add(Piece("Lamp", bulb, kit.glow("GobLamp", "#ffc766", 1.0), 120, "Glow", bone="uvula", thin=True))
            self.light(c - V((0, 0.02, 0.085)))

    def light(self, at, color="#ffb066", watts=2.2, size=0.05):
        """A light in the room, only for our pictures. The game needs one of its own in the same place."""
        if kit.LOOK:
            data = bpy.data.lights.new("RoomLight", "POINT")
            data.color, data.energy, data.shadow_soft_size = rgb(color)[:3], watts, size
            lamp = bpy.data.objects.new("RoomLight", data)
            lamp.location = at
            bpy.context.scene.collection.objects.link(lamp)

    # ---------------------------------------------------------------- face and bones

    def _eyes(self, lids, iris, vein, look):
        for (side, (c, r)), open_ in zip(self.eyes.items(), lids):
            s = -1 if side == ".R" else 1
            way = V((s * 0.06 + look[0], -1, look[1])).normalized()
            (ball_,), bones = eye(side, c, r, white="#e6dca6", iris=iris, vein=vein, look=way, iris_size=29, pupil_size=14, parent="bump" + side, faces=300)
            self._bloodshot(ball_, c, r, way, 18 if s > 0 else 30)
            self.add(([ball_], bones))
            self.add(cover(side, c, r, self.lid_skin, open_, -s * 0.24, thick=0.16, parent="bump" + side, faces=300))
        for i, (c, r, way) in enumerate(self.small_eyes, 1):
            way = (way + V((self.rng.uniform(-0.45, 0.45), 0, self.rng.uniform(-0.35, 0.25)))).normalized()
            (ball_,), bones = eye(f"X{i}", c, r, white="#e6dca6", iris=iris, vein=vein, look=way, iris_size=33, pupil_size=15, slit=0.4, faces=90)
            self._bloodshot(ball_, c, r, way, 24, False)
            self.add(([ball_], bones), cover(f"X{i}", c, r, self.lid_skin, self.rng.uniform(-0.1, 0.5), self.rng.uniform(-0.4, 0.4), thick=0.22, faces=100))

    def _bloodshot(self, ball_, c, r, way, clean, slot=True):
        """Veins nearly up to the iris, and for the two large eyes the wide slot of a toad as the pupil."""
        q = (ball_._points - np.array(c, "f4")) / r
        across = way.cross(V((0, 0, 1))).normalized()
        wide, high, ahead = q @ np.array(across, "f4"), q @ np.array(across.cross(way), "f4"), np.clip(q @ np.array(way, "f4"), -1, 1)
        ball_._write("back", smoothstep(clean, 82, np.degrees(np.arccos(ahead))) ** 0.8)
        if slot:
            away = np.abs(high + 0.015 - 0.05 * wide) - 0.100 * np.sqrt(np.maximum(1 - (wide / 0.40) ** 2, 0)) + 0.2 * (np.abs(wide) > 0.40)
            ball_._write("pupil", np.where(ahead > 0, 1 - smoothstep(-0.012, 0.030, away), 0))

    def _skeleton(self):
        k, a = self.k, self.at
        self.bones.update(mirror_bones({
            "hips": Bone((0, 0.28, 0.30), (0, 0.28, 0.72), "root", 0.62, (0, -1, 0)),
            "head": Bone((0, 0.42, 0.74), (0, -0.28, self.top_z + 0.03), "hips", 0.42),
            "jaw": Bone((0, 0.34, 0.42), a["lip_bottom"], "hips", 0.30),
            "tongue": Bone((0, 0.26, 0.47), (0, -0.38, 0.48), "jaw", 0.25),
            "throat1": Bone((0, -0.30, 0.34), (0, -0.37, 0.19), "jaw", 0.20, (0, -1, 0)),
            "throat2": Bone((0, -0.37, 0.19), (0, -0.36, 0.03), "throat1", 0.20, (0, -1, 0)),
            "uvula": Bone((a["uvula"].x, a["uvula"].y + 0.02, self.top_z - 0.03), a["uvula"], "head", 0.06, (0, -1, 0)),
            "cheek.R": Bone((-0.46 * k, 0.02, 0.50), (-0.70 * k, -0.18, 0.46), "jaw", 0.18)}))
        for name, line in self.leg_lines.items():
            back, side = name[:-2], name[-2:]
            hip, knee, ankle, foot = (V(p) for p in line)
            self.bones[name] = Bone(hip, knee, "hips", 0.10, (0, -1, 0), soft=0.07)
            self.bones[back + "2" + side] = Bone(knee, ankle, name, 0.08, (0, -1, 0), soft=0.05)
            self.bones[name.replace("leg", "foot")] = Bone(ankle, foot + V((0, -0.15, -0.03)), back + "2" + side, 0.10, soft=0.04)
        for side, (c, r) in self.eyes.items():
            self.bones["bump" + side] = Bone(c + V((0, 0.16, -0.14)), c, "head" if side == ".R" else "stalk", 0.17)
        self.bones["stalk"] = Bone(*self.stalk, "head", 0.19, (0, -1, 0))
        self.bones.update({name: Bone(c + V((0, 0.04, 0.10)), c, "head", 0.10) for name, (c, _) in self.curls.items()})
        self.bones.update({name: Bone(a_, b_, parent, 0.022, (0, 0, 1)) for name, (a_, b_, parent) in self.fingers.items()})


class Lodger:
    """The small one: a gaunt, hunched tenant with ribs, a pot belly, long fingers, torn ears, a dripping nose and bad teeth.
    at: the floor between the feet, or with sit=True the top of the seat right under the bottom. turn: degrees, positive turns to its left.
    hands, feet: (right, left) as points (x, y, z) from at, x to its left, -y ahead, z up, before turning. legs="crossed": right one over the left.
    ears: how long they hang, 0 leaves them out. lids: how far the eyes are open. mood: corners of the mouth, -1 down to 1 up.
    Use .pieces and .bones for the Gob, .clays["body"] to lay clothes onto (all of it, or only "arm.R", "arm.L", "leg.R", "leg.L"),
    .at for places and .point(x, y, z) to turn a point of its own into one of the world."""

    BEAN = (((0.003, -0.008, 0.058), (0.056, 0.055, 0.050)), ((0, 0.016, 0.126), (0.043, 0.036, 0.052)), ((0, -0.006, 0.205), (0.056, 0.056, 0.062)))

    def __init__(self, at, turn=0, sit=False, tone="#93b3b4", eyes=(0.021, 0.034), ears=0.12, scale=1.0, seed=1, hands=None, feet=None, legs="",
                 lids=(0.1, 0.55), nose=1.0, mood=-0.5, iris="#c7a32c", look=(0.0, 0.0), voxel=0.0018):
        self.origin, self.turn, self.scale, self.lift = V(at), turn, scale, 0.0 if sit else 0.085
        self.spin = Matrix.Rotation(math.radians(turn), 3, "Z")
        self.pieces, self.bones, self.clays, self.at = [], {}, {}, {}
        b, P, r_ = self.lift, self.point, lambda *r: tuple(v * scale for v in r)
        hands = hands or (((-0.046, -0.070, 0.092), (0.050, -0.066, 0.080)) if sit else ((-0.082, -0.030, b + 0.050), (0.084, -0.022, b + 0.046)))
        feet = feet or (((-0.040, -0.100, -0.062), (0.040, -0.094, -0.066)) if sit else ((-0.032, -0.004, 0.011), (0.034, 0.0, 0.011)))
        knees = [((f[0] - s * 0.002, -0.084, 0.030) if sit else (f[0] * 1.15, f[1] * 0.5 - 0.008, b * 0.55)) for f, s in zip(feet, (-1, 1))]
        if legs == "crossed":
            feet, knees = ((0.066, -0.128, 0.000), feet[1]), [(0.016, -0.092, 0.058), knees[1]]
        reach_ = [V(p) for p in (*hands, *feet, *knees, (-0.10, 0.07, b), (0.10, -0.11, b + 0.29))]
        reach_ += [V((s * (0.05 + ears * 0.5), 0.03, b + 0.24 - ears)) for s in (-1, 1)]
        corners = [P(x, y, z) for x in (min(p.x for p in reach_) - 0.045, max(p.x for p in reach_) + 0.045)
                   for y in (min(p.y for p in reach_) - 0.050, max(p.y for p in reach_) + 0.035)
                   for z in (min(p.z for p in reach_) - 0.03, max(p.z for p in reach_) + 0.045)]
        body = Clay(np.min(corners, 0), np.max(corners, 0), voxel * scale)
        rot = (0, 0, turn)
        for i, (c, r) in enumerate(self.BEAN):
            body.add(ball(P(c[0], c[1], c[2] + b), r_(*r), rot), (0, 0.040, 0.020)[i] * scale)
        body.add(ball(P(0.006, 0.040, b + 0.158), r_(0.034, 0.026, 0.032), rot), 0.022 * scale)                                     # a hunched back
        face = b + 0.205
        for s in (-1, 1):
            body.add(ball(P(s * 0.043, -0.032, face - 0.022), r_(0.021, 0.022, 0.018), rot), 0.018 * scale)                       # cheeks
        body.add(ball(P(0, -0.040, face - 0.044), r_(0.040, 0.026, 0.016), rot), 0.018 * scale)                                   # chin
        mouth = [(x, -0.060 + 9 * x * x, face - 0.030 + 0.004 * math.cos(x * 60) + mood * 11 * x * x + 0.0015 * s_)
                 for x, s_ in zip(np.linspace(-0.036, 0.036, 9), (0, 1, -1, 0, 1, 0, -1, 1, 0))]
        lips = [P(*p) for p in mouth]
        body.add(rope([P(x, y - 0.001, z + 0.0065) for x, y, z in mouth], 0.0070 * scale, 2), 0.008 * scale)
        body.add(rope([P(x * 0.9, y - 0.001, z - 0.0070) for x, y, z in mouth], 0.0078 * scale, 2), 0.008 * scale)
        gap = body.blank().add(rope([P(x, y - 0.006, z) for x, y, z in mouth], 0.0030 * scale, 2))
        gap.add(ball(P(0, -0.040, face - 0.030), r_(0.026, 0.020, 0.006), rot), 0.004 * scale)
        body.without(gap, 0, 0.003 * scale)
        tip = P(0.004, -0.086, face - 0.030)
        body.add(rope([(*P(-0.002, -0.048, face + 0.014), 0.009 * scale), (*P(0.002, -0.070, face + 0.000), 0.0115 * scale), (*tip, 0.0160 * nose * scale)],
                      0, 4), 0.008 * scale)
        body.add(ball(tip, r_(0.0185 * nose, 0.0185 * nose, 0.0175 * nose), rot), 0.006 * scale)                                     # the nose
        body.add(rope([(*P(0.007, -0.094, face - 0.044), 0.0050 * scale), (*P(0.007, -0.096, face - 0.058), 0.0028 * scale),
                       (*P(0.007, -0.096, face - 0.066), 0.0046 * scale)], 0, 3), 0.002 * scale)
        for s in (-1, 1):
            body.cut(ball(P(0.004 + s * 0.008 * nose, -0.098 - 0.006 * (nose - 1), face - 0.038 * nose), r_(0.0034, 0.0050, 0.0036)), 0.004 * scale)
        spots = {".R": (P(-0.0270, -0.043, face + 0.018), eyes[0] * scale), ".L": (P(0.0270, -0.044, face + 0.033), eyes[1] * scale)}
        for side, (c, r) in spots.items():
            body.add(ball(c + self.spin @ V((0, 0.010 * scale, 0)), r * 1.14), 0.010 * scale)
            arc = [c + self.spin @ V((math.cos(a) * r * 1.08, -r * 0.45 + r * 0.45 * abs(math.cos(a)), math.sin(a) * r * 1.12))
                   for a in np.linspace(math.pi + 0.4, math.tau - 0.4, 7)]
            body.add(rope(arc, r * 0.17, 3), 0.005 * scale)
        ear_lines = []
        for s, side in ((-1, ".R"), (1, ".L")):
            self.at["ear" + side] = P(s * 0.050, 0.006, face + 0.040)
            if ears:
                droop = ears * (1.0 if s < 0 else 0.92)
                line = [(s * 0.040, 0.006, face + 0.030, 0.010), (s * 0.066, 0.008, face + 0.056, 0.0125), (s * 0.088, 0.010, face + 0.040, 0.015),
                        (s * 0.096, 0.008, face + 0.040 - droop * 0.5, 0.019), (s * 0.090, 0.000, face + 0.040 - droop, 0.014)]
                ear_lines.append([P(*p[:3]) for p in line])
                pts = curve(line, 5)
                for p, q in zip(pts, pts[1:]):                                                                                    # flat and soft
                    for w in (-0.45, 0.0, 0.45):
                        body.add(limb(P(p[0], p[1] + w * p[3] * 1.5, p[2]), p[3] * 0.50 * scale, P(q[0], q[1] + w * q[3] * 1.5, q[2]), q[3] * 0.50 * scale),
                                 0.005 * scale)
                knots = ear_lines[-1]
                self.bones["lodger_ear1" + side] = Bone(knots[1], knots[3], "lodger_head", 0.02 * scale, (0, -1, 0), soft=0.02 * scale)
                self.bones["lodger_ear2" + side] = Bone(knots[3], knots[4] - V((0, 0, 0.012 * scale)), "lodger_ear1" + side, 0.02 * scale, (0, -1, 0),
                                                        soft=0.02 * scale)
        joints = []
        for i, (s, side) in enumerate(((-1, ".R"), (1, ".L"))):
            shoulder, hand = V((s * 0.044, 0.002, b + 0.142)), V(hands[i])
            way = hand - shoulder
            bend = math.sqrt(max(0.0, 0.066 ** 2 - (way.length / 2) ** 2))
            elbow = (shoulder + hand) / 2 + V((s * 0.8, 0.5, -0.45)).normalized() * max(bend, 0.006)
            arm = body.blank().add(limb(P(*shoulder), 0.0095 * scale, P(*elbow), 0.0060 * scale)).add(ball(P(*elbow), 0.0098 * scale), 0.004 * scale)
            arm.add(limb(P(*elbow), 0.0066 * scale, P(*hand), 0.0058 * scale), 0.005 * scale)
            on = (hand - elbow).normalized()
            arm.add(ball(P(*hand), 0.0115 * scale), 0.006 * scale)
            across = on.cross(V((0, 0, 1)) if abs(on.z) < 0.8 else V((0, 1, 0))).normalized()
            # long fingers with thick knuckles
            for q, long_ in ((-1.3, 0.024), (-0.45, 0.037), (0.45, 0.040), (1.3, 0.030)):
                root, mid = hand + across * 0.0055 * q, hand + on * long_ * 0.55 + across * 0.0110 * q
                end = hand + on * long_ + across * 0.0085 * q + V((0, -0.002, -0.006))
                arm.add(rope([(*P(*root), 0.0044 * scale), (*P(*mid), 0.0054 * scale), (*P(*end), 0.0040 * scale)], 0, 3), 0.002 * scale)
            knee, foot, hip = V(knees[i]), V(feet[i]), V((s * 0.032, -0.004, b + 0.022))
            leg = body.blank().add(limb(P(*hip), 0.0130 * scale, P(*knee), 0.0078 * scale)).add(ball(P(*knee), 0.0125 * scale), 0.005 * scale)
            leg.add(limb(P(*knee), 0.0085 * scale, P(*foot), 0.0068 * scale), 0.005 * scale)
            leg.add(ball(P(foot.x + s * 0.003, foot.y - 0.016, foot.z + 0.001), r_(0.0165, 0.030, 0.0115), (0, 0, turn + s * 10)), 0.008 * scale)
            self.clays["arm" + side], self.clays["leg" + side] = arm, leg
            self.at["hand" + side], self.at["elbow" + side], self.at["foot" + side], self.at["knee" + side] = P(*hand), P(*elbow), P(*foot), P(*knee)
            joints += [(P(*hand), 0.020), (P(*elbow), 0.014), (P(*knee), 0.018), (P(*foot), 0.030)]
            body.merge(arm, 0.010 * scale).merge(leg, 0.012 * scale)
            self.bones["lodger_arm1" + side] = Bone(P(*shoulder), P(*elbow), "lodger_chest", 0.016 * scale, (0, -1, 0), soft=0.012 * scale)
            self.bones["lodger_arm2" + side] = Bone(P(*elbow), P(*hand), "lodger_arm1" + side, 0.020 * scale, (0, -1, 0), soft=0.010 * scale)
            self.bones["lodger_leg1" + side] = Bone(P(*hip), P(*knee), "lodger_hips", 0.018 * scale, (0, -1, 0), soft=0.014 * scale)
            self.bones["lodger_leg2" + side] = Bone(P(*knee), P(*foot), "lodger_leg1" + side, 0.022 * scale, (0, -1, 0), soft=0.012 * scale)
        for s in (-1, 1):
            for i in range(4):
                z_ = b + 0.152 - 0.016 * i
                rib = [P(s * (0.006 + 0.003 * i), -0.030, z_), P(s * 0.028, -0.024, z_ - 0.004), P(s * 0.046, 0.002, z_ + 0.004),
                       P(s * 0.040, 0.034, z_ + 0.014)]
                line = onto(body, rib, P(0, 0.012, z_), 0.0, 3)
                body.carve([line], 0.0017 * scale, 0.009 * scale)
        body.cut(ball(P(0.002, -0.066, b + 0.050), 0.0060 * scale), 0.006 * scale)                                                  # a navel
        body.uneven(28 / scale, 0.0042 * scale, seed)
        for side, (c, r) in spots.items():
            body.cut(ball(c, r * 1.02), 0.002 * scale)
        liver = scatter(body, 46, seed + 4, lambda p: np.linalg.norm(p - np.array(P(0, -0.05, face + 0.02), "f4"), axis=1) > 0.045 * scale, 0.014 * scale)
        fine = body.copy().folds(70 / scale, 0.0016 * scale, seed + 1, (0.5, 0.5, 1.7)).warts(liver, (0.0016 * scale, 0.0044 * scale), seed, 0.8)
        fine.carve([[P(s * 0.020, -0.070, face - 0.014), P(s * 0.040, -0.058, face - 0.026), P(s * 0.047, -0.040, face - 0.046)] for s in (-1, 1)],
                   0.0012 * scale)
        self.clays["body"] = body
        self.at.update({"head": P(0, 0, face), "lap": P(0, -0.050, b + 0.075), "mouth": P(0, -0.062, face - 0.030), "nose": tip,
                        "chest": P(0, -0.040, b + 0.13),
                        "eye.R": spots[".R"][0], "eye.L": spots[".L"][0], "crown": P(0, 0, face + 0.066)})
        self.skin = hide("LodgerSkin", tone, light=shift(tone, 0.45), dark=shift(tone, -0.5), flush="#b5566c", spots="#5b4a63", spot_size=0.020, rough=0.27,
                         dab=60, contrast=1.5, pores=0.0003)
        rosy = [(tip, 0.036), *[(P(s * 0.044, -0.045, face - 0.018), 0.030) for s in (-1, 1)], *joints, *[(line[-1], 0.045) for line in ear_lines]]
        self.bones.update({
            "lodger_hips": Bone(P(0, 0, b + 0.012), P(0, 0.004, b + 0.095), "tongue", 0.066 * scale, (0, -1, 0)),
            "lodger_chest": Bone(P(0, 0.004, b + 0.095), P(0, 0.006, b + 0.158), "lodger_hips", 0.055 * scale, (0, -1, 0), soft=0.025 * scale),
            "lodger_head": Bone(P(0, 0.006, b + 0.158), P(0, 0, b + 0.265), "lodger_chest", 0.062 * scale, (0, -1, 0), soft=0.018 * scale),
            "lodger_jaw": Bone(P(0, -0.010, face - 0.028), P(0, -0.062, face - 0.040), "lodger_head", 0.016 * scale, soft=0.010 * scale)})
        self.pieces.append(Piece("Lodger", body, self.skin, 2600, "Skin", {
            "flush": near(*[(p, r * scale) for p, r in rosy]), "line": lambda p: along([lips], 0.006 * scale)(p) * 0.9,
            "spots": lambda p: np.full(len(p), 0.55, "f4"),
            "wet": lambda p: np.full(len(p), 0.3, "f4"),
            "deep": lambda p: 1 - smoothstep(-0.001, 0.002, gap.distance(p))}, fine=fine, only=list(self.bones), thin=True))
        rng = np.random.default_rng(seed + 12)
        stumps = Clay(P(0, -0.050, face - 0.030) - V((0.05, 0.05, 0.04)) * scale, P(0, -0.050, face - 0.030) + V((0.05, 0.05, 0.04)) * scale, 0.0011 * scale)
        # teeth like a broken comb
        for x in (-0.024, -0.011, 0.003, 0.018, 0.027):
            at_, up_ = P(x, -0.060 + 9 * x * x, face - 0.040 + mood * 11 * x * x), rng.uniform(0.009, 0.020) * scale
            stumps.add(rope([(*at_, 0.0040 * scale), (*(at_ + V((rng.uniform(-0.003, 0.003) * scale, -0.004 * scale, up_))),
                                                      rng.uniform(0.0022, 0.0036) * scale)], 0, 2), 0.001 * scale)
        stumps.add(rope([P(x, -0.055 + 9 * x * x, face - 0.042 + mood * 11 * x * x) for x in np.linspace(-0.030, 0.032, 7)], 0.0032 * scale, 2), 0.002 * scale)
        horn = flesh("LodgerTeeth", "#b99f4e", light="#e6d99c", dark="#4d3a17", flush="#7c2c3a", rough=0.2, dab=120, contrast=1.5, pores=0.0001)
        self.pieces.append(Piece("LodgerTeeth", stumps, horn, 160, "Skin", bone="lodger_jaw", thin=True))
        for (side, (c, r)), open_ in zip(spots.items(), lids):
            s, ahead = -1 if side == ".R" else 1, self.spin @ V((look[0] + (0.05 if side == ".R" else -0.05), -1, look[1]))
            (ball_,), _ = eye("Lodger" + side, c, r, white="#e8dfae", iris=iris, vein="#b3202c", look=ahead, iris_size=24, pupil_size=10 if s > 0 else 14,
                              parent="lodger_head", faces=150)
            Gob._bloodshot(self, ball_, c, r, ahead.normalized(), 22, False)
            (shell,), edge = cover("Lodger" + side, c, r, self.skin, open_, -s * 0.22, self.spin, "lodger_head", ahead, thick=0.17, faces=180)
            ball_.bone, shell.bone = "lodger_eye" + side, "lodger_lid" + side
            self.pieces += [ball_, shell]
            self.bones["lodger_eye" + side] = Bone(c, c + ahead.normalized() * r, "lodger_head", r)
            self.bones["lodger_lid" + side] = edge["lidLodger" + side]

    def point(self, x, y, z):
        """Its own (x to its left, -y ahead, z up from at) turned into a point of the world."""
        return self.origin + self.spin @ V((x, y, z)) * self.scale
