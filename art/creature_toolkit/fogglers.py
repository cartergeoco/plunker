"""Fogglers, from a planet under a fog that is two metres deep: a pear on bandy legs, a neck that never ends, and where it bends
forward like a tap, two wet eyes and a worried little mouth.

    from fogglers import *
    kit.reset()
    who = Foggler(neck=1.35, lids=(0.25, 0.40), age=0.3)
    who.neck_at(0.7)                     # point, direction and radius of the neck, from 0 at its foot to 1 at the face
    who.round_neck(0.7, 90, 0.005)       # a point on the skin of the neck: 0 is its front, 90 its left, 180 its back
    who.add(Piece(...)); who.under.append((shorts, 0.01)); who.finish("foggler_wendell")

The skin becomes a mesh only in finish(), so until then who.clays["skin"] (body and neck), "head", "arm.R" and so on may still be changed.
Bones: root, hips, belly, neck1 to neck8, head, jaw, and on each side eye, lid, low, upperarm, forearm, hand, fingers, thigh, shin, foot.
They move with moves/all_fogglers.py."""
from creature import *

LEG, TAP, VEIN = 0.40, 0.07, "#a2406c"


def smooth(points, gap):
    """A line through points, in even steps of about gap metres, and how far along each step is."""
    dense = curve(points, 16)[:, :3]
    far = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))))
    s = np.linspace(0, far[-1], max(24, int(far[-1] / gap)) + 1)
    return np.stack([np.interp(s, far, dense[:, i]) for i in range(3)], 1).astype("f4"), s.astype("f4")


def wet_eye(name, iris, blood=0.5, white="#f3e9cf", vein="#c0392f"):
    """eyeball() of character.py, with a dark rim round the iris, light round the pupil and as many veins as blood says, 0 to 1.
    More masks: "rim", "inner" and "shot", where the veins are."""
    s = Shader(name)
    veins = s.noise(38, 5, 0.6, distort=2.5)
    line = 1 - (veins - 0.5).step(0.005, 0.045) - (0.5 - veins).step(0.005, 0.045)
    back = s.mask("back")
    shot = s.mask("shot")
    c = s.mix(rgb(white), rgb(shift(vein, 0.45)), back * 0.75 + shot * 0.30 * blood)
    c = s.mix(c, rgb(vein), line.step(0.15, 0.9) * shot.step(0.02, 0.55) * (0.25 + 0.65 * blood))
    thin = s.noise(75, 4, 0.6, distort=3.0)
    c = s.mix(c, rgb(vein), (1 - (thin - 0.5).step(0.0, 0.035) - (0.5 - thin).step(0.0, 0.035)).step(0.2, 1.0) * shot.step(0.15, 0.8) * 0.6 * blood)
    inside = s.mix(rgb(iris), rgb(shift(iris, 0.55)), s.mask("inner") * (s.noise(160, 2, 0.6) * 0.8 + 0.4))
    inside = s.mix(inside, rgb(shift(iris, -0.6)), s.mask("rim"))
    c = s.mix(c, inside, s.mask("iris"))
    c = s.mix(c, rgb("#0b0909"), s.mask("pupil"))
    return s.done(c, rough=0.10 + back * 0.1)


class Ring:
    """One crease round the neck. It leans, it wanders, and it need not go all the way round."""

    def __init__(self, s, wide, deep, rng, short):
        self.s, self.wide, self.deep, self.short = s, wide, deep, short
        self.lean, self.way = rng.normal(0, 0.010), rng.uniform(0, math.tau)
        self.wob, self.phase, self.middle = rng.normal(0, 0.0045), rng.uniform(0, math.tau), rng.uniform(0, math.tau)


class Foggler(Being):
    """neck: its length. path: own points (x, y, z) for the neck instead, from its foot to the face, for knots and bows.
    belly: size of the body. legs: their length. eyes, lids: radius of each eye and how far it is open, right and left.
    age: 0 smooth and plump, 1 full of wrinkles and bags. tone: colour of the skin. thick: of the neck. lift: how high above the ground
    the soles are. head: size of the head with its eyes. gape: 0 a shut mouth, 1 an open one. looks: where the right and the left eye look.
    hands: where the wrists are, right and left. droop: how far the inner ends of the lids rise, for worried eyes. mood: -1 the corners of the
    mouth hang, 1 they rise. brows: how much higher each brow sits, in radii of its eye. joints: where neck1 to neck8 begin and the last one
    ends, from 0 to 1, for a path with a knot. shadow: a colour for the upper lids. drip: the drop under the nose. grip: size of the hands.
    wattle: how much loose skin hangs below the chin, 0 to 1. blood: how bloodshot the eyes are. drool: how far it hangs from the lip, 0 is none."""

    backdrop = "#6f8f8a"
    FACES = {"Body": 8000, "Head": 4600, "Arm": 1200, "Leg": 1200, "Eye": 300, "Lid": 340}

    def __init__(self, neck=1.35, path=None, belly=1.0, legs=LEG, eyes=(0.078, 0.088), lids=(0.25, 0.40), age=0.3, tone="#ef6f3c", seed=1, arms=True,
                 thick=1.0, lift=0.0, head=1.0, gape=0.25, looks=((0.05, -1, -0.02), (-0.02, -1, -0.06)), hands=None, droop=0.22, iris="#3f9a95",
                 iris_size=21, pupil_size=11.5, freckles="#1f6f78", cream="#f7d3a0", mood=-1.0, brows=(0.0, 0.16), joints=None, shadow=None, drip=True,
                 grip=1.28, wattle=None, blood=None, drool=0.5):
        super().__init__()
        self.age, self.size, self.thick, self.seed, self.gape, self.droop, self.big = age, belly, thick, seed, gape, droop, head
        self.up = legs - LEG + lift
        self.mood, self.brows, self.grip, self.drip, self.steps, self.shadow = mood, brows, grip, drip, joints, shadow
        self.lift, self.legs, self.under = lift, legs, []
        self.wattle = max(0.0, age - 0.5) * 1.6 if wattle is None else wattle
        self.blood, self.drool, self.parts = 0.40 + 0.5 * age if blood is None else blood, drool, []
        rng = np.random.default_rng(seed)
        look = dict(light="#ffb27a", dark="#8f2f2a", flush="#d23b4b") if tone == "#ef6f3c" else dict(light=shift(tone, 0.38), dark=shift(tone, -0.45),
                flush="#d23b4b")
        self.skin = hide("Skin", tone, belly=cream, spots=freckles, stripes=VEIN, spot_size=0.046, rough=0.32, dab=22, contrast=1.3, pores=0.0006, **look)
        self.fineskin = hide("FineSkin", tone, belly=cream, spots=freckles, stripes=VEIN, spot_size=0.028, rough=0.31, dab=34, contrast=1.3, pores=0.0005,
                             **look)
        self.lidskin = hide("LidSkin", shift(tone, -0.10), tips=shadow, spots=None if shadow else freckles, spot_size=0.022, rough=0.30, dab=44, contrast=1.3,
                            pores=0.0004, **look)
        self._lay_neck(neck, path)
        self._crease(rng)
        self._sculpt_neck()
        self._sculpt_body()
        self._sculpt_head(eyes, lids, looks, iris, iris_size, pupil_size)
        for side in (".R", ".L"):
            if arms:
                self._sculpt_arm(side, hands[side == ".L"] if hands else None)
            self._sculpt_leg(side)
        for kind in ("arm", "leg"):
            if kind + ".R" in self.clays:
                self.clays[kind] = self.clays[kind + ".R"]
        self._places()

    # ------------------------------------------------------------------ neck

    def _lay_neck(self, neck, path):
        up = self.up
        if path is None:
            f = (neck - TAP) / 1.28
            w = f ** 0.6
            top = 0.80 + 1.28 * f
            path = [(0, 0.02, 0.80), (0.040 * w, 0.085 * w, 0.80 + 0.26 * f), (0.062 * w, 0.015, 0.80 + 0.58 * f), (-0.050 * w, -0.030 * w, 0.80 + 0.94 * f),
                    (-0.020 * w, 0.050 * w, top - 0.02), (0.002, -0.005, top + 0.185), (0.006, -0.145, top + 0.250), (0.004, -0.285, top + 0.170)]
            path = [(x, y, z + up) for x, y, z in path]
        self.line, self.s = smooth(path, 0.009)
        own = None
        if len(path[0]) > 3:
            dense = curve(path, 16)
            far = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(dense[:, :3], axis=0), axis=1))))
            own = np.interp(self.s, far, dense[:, 3])
        self.length = float(self.s[-1])
        way = np.gradient(self.line, axis=0)
        self.way = way / np.linalg.norm(way, axis=1)[:, None]
        front, fronts = np.array((0, -1, 0), "f4"), []
        for w in self.way:                                                       # carried along, so that it never spins round
            front = front - w * (front @ w)
            front = front / np.linalg.norm(front)
            fronts.append(front)
        self.front = np.array(fronts, "f4")
        self.left = np.cross(self.way, self.front).astype("f4")
        bend = np.gradient(self.way, axis=0) / np.gradient(self.s)[:, None]
        blur = np.ones(7) / 7
        self.bend = np.stack([np.convolve(np.pad(bend[:, i], 3, "edge"), blur, "valid") for i in range(3)], 1).astype("f4")
        t = self.s / self.length
        slim = np.interp(t, [0, 0.05, 0.14, 0.30, 0.50, 0.72, 0.86, 1.0], [0.122, 0.100, 0.078, 0.066, 0.062, 0.070, 0.088, 0.096])
        blur = np.ones(13) / 13
        self.radius = (np.convolve(np.pad(slim, 6, "edge"), blur, "valid") * self.thick if own is None else own).astype("f4")
        self.FACE = V(self.line[-1].tolist())

    def _crease(self, rng):
        """Where the creases of the neck are: closer at the bends, none like the other."""
        self.creases, s = [], 0.045
        while s < self.length - 0.02:
            i = int(np.argmin(np.abs(self.s - s)))
            tight = float(np.linalg.norm(self.bend[i])) * float(self.radius[i])
            big = rng.random() < 0.36
            self.creases.append(Ring(s, rng.uniform(0.0085, 0.0115) * (1.35 if big else 0.8), rng.uniform(0.9, 1.25) if big else rng.uniform(0.35, 0.75), rng,
                                     0.0 if big else rng.choice([0.0, 0.7, 1.4])))
            s += rng.uniform(0.022, 0.056) / (1 + 0.9 * min(tight, 1.0))

    def _rolls(self, s, a):
        """How deep in a crease of the neck these places are, 0 to 1."""
        order = np.argsort(s)
        far, round_ = s[order], a[order]
        most = np.zeros(len(far), "f4")
        for ring in self.creases:
            i, j = np.searchsorted(far, (ring.s - 0.06, ring.s + 0.06))
            if j > i:
                b = round_[i:j]
                at = ring.s + ring.lean * np.cos(b - ring.way) + ring.wob * np.sin(2 * b + ring.phase)
                there = np.exp(-(np.abs(far[i:j] - at) / ring.wide) ** 1.5) * ring.deep * (1 - np.clip(1 - np.cos(b - ring.middle), 0, 1.6) * 0.6 * ring.short)
                most[i:j] = np.maximum(most[i:j], there)
        out = np.empty_like(most)
        out[order] = most
        return np.clip(out, 0, 1.25)

    def _squeeze(self, s, a):
        """Above 0 on the inner side of a bend, where skin piles up, and below 0 on the outer side."""
        front, left = np.sum(self.bend * self.front, 1) * self.radius, np.sum(self.bend * self.left, 1) * self.radius
        return np.interp(s, self.s, front) * np.cos(a) + np.interp(s, self.s, left) * np.sin(a)

    def _measure(self, x, y, z, i, far, s, a):
        """Distance to step i of the neck, kept where it is the nearest so far."""
        p, q = self.line[i], self.line[i + 1]
        ab = q - p
        long2 = float(ab @ ab)
        t = (x - p[0]) * ab[0] + (y - p[1]) * ab[1] + (z - p[2]) * ab[2]
        t = np.clip(t / long2, 0, 1)
        dx, dy, dz = x - p[0] - ab[0] * t, y - p[1] - ab[1] * t, z - p[2] - ab[2] * t
        d = np.sqrt(dx * dx + dy * dy + dz * dz) - (self.radius[i] + (self.radius[i + 1] - self.radius[i]) * t)
        better = d < far
        f, l = self.front[i], self.left[i]
        round_ = np.arctan2(dx * l[0] + dy * l[1] + dz * l[2], dx * f[0] + dy * f[1] + dz * f[2])
        return np.where(better, d, far), np.where(better, self.s[i] + (self.s[i + 1] - self.s[i]) * t, s), np.where(better, round_, a)

    def along_neck(self, points):
        """For points (n, 3): how far along the neck (metres), which way round (radians, 0 is the front), and how far from its skin."""
        p = np.asarray(points, "f4")
        key = (len(p), p[0].tobytes(), p[-1].tobytes(), p[len(p) // 2].tobytes())
        if getattr(self, "_known", (None,))[0] == key:
            return self._known[1]
        far, s, a = np.full(len(p), 9.0, "f4"), np.zeros(len(p), "f4"), np.zeros(len(p), "f4")
        x, y, z = p.T
        for i in range(0, len(self.line) - 1):
            far, s, a = self._measure(x, y, z, i, far, s, a)
        self._known = (key, (s, a, far))
        return s, a, far

    def _sculpt_neck(self):
        r = float(self.radius.max()) + 0.05 + 0.08 * self.wattle * self.big
        voxel = 0.0042 * COARSE
        low = np.floor((self.line.min(0) - r) / voxel) * voxel                     # on the same lattice as the body
        clay = Clay(low, self.line.max(0) + r, 0.0042)
        far, s, a = clay.d * 9, np.zeros(clay.count, "f4"), np.zeros(clay.count, "f4")
        for i in range(len(self.line) - 1):
            p, q, m = self.line[i], self.line[i + 1], max(self.radius[i], self.radius[i + 1]) + 0.045
            w = clay._window(np.minimum(p, q) - m, np.maximum(p, q) + m, 0)
            if all(one.stop > one.start for one in w):
                far[w], s[w], a[w] = self._measure(*clay.grid(w), i, far[w], s[w], a[w])
        near_ = np.abs(far) < 0.04
        creases, pressed = self._rolls(s[near_], a[near_]), self._squeeze(s[near_], a[near_])
        high = (0.0060 + 0.0050 * self.age) * np.clip(1 + 1.7 * pressed, 0.35, 2.4)
        top = smoothstep(self.length, self.length - 0.05, s[near_]) * smoothstep(0.0, 0.10, s[near_])
        far[near_] -= high * (0.42 - 1.25 * creases) * top
        far = far + smoothstep(self.length - 0.095, self.length - 0.055, s) * 0.010  # the head begins here, as one more roll
        clay.d = np.minimum(far, 1.0).astype("f4")
        self.clays["neck"] = clay
        if self.wattle > 0:
            reach = self.wattle * self.big
            ends = [self.round_neck(1 - b * self.big / self.length, 0, -0.030) for b in (0.16, 0.24, 0.33, 0.44)]
            for drop, r in ((0.95, 0.017), (0.72, 0.016), (0.50, 0.015), (0.28, 0.014), (0.08, 0.013)):
                hang = [V(ends[0].tolist()), V(ends[1].tolist()) + V((0.006, -0.020, -0.085)) * drop * reach,
                        V(ends[2].tolist()) + V((-0.004, -0.050, -0.065)) * drop * reach, V(ends[3].tolist())]
                clay.add(rope([(*q, r * (1.25 if 0 < i < 3 else 1)) for i, q in enumerate(hang)], 0, 7), 0.022)
        clay.uneven(9, 0.006 + 0.005 * self.age, self.seed + 11)

    def neck_at(self, t):
        """Point, direction and radius of the neck, from 0 at its foot to 1 at the face."""
        s = float(np.clip(t, 0, 1)) * self.length
        pick = lambda rows: V([float(np.interp(s, self.s, rows[:, k])) for k in range(3)])
        return pick(self.line), pick(self.way).normalized(), float(np.interp(s, self.s, self.radius))

    def neck_side(self, t, angle=0.0):
        """The direction out of the neck: 0 is its front, 90 its left, 180 its back."""
        s = float(np.clip(t, 0, 1)) * self.length
        pick = lambda rows: V([float(np.interp(s, self.s, rows[:, k])) for k in range(3)])
        b = math.radians(angle)
        return (pick(self.front) * math.cos(b) + pick(self.left) * math.sin(b)).normalized()

    def round_neck(self, t, angle=0.0, lift=0.0):
        """A point on the skin of the neck, and lift metres above it."""
        p, _, r = self.neck_at(t)
        return skin_point(self.clays["neck"], p, p + self.neck_side(t, angle), lift, r + 0.03)

    # ------------------------------------------------------------------ body

    def _sculpt_body(self):
        up, k, old = self.up, self.size, self.age
        neck = self.clays["neck"]
        foot = V(self.line[0].tolist())
        low = np.array((-0.33 * max(k, 1), -0.36 * max(k, 1), 0.28 + up))
        low = neck.low + np.floor((low - neck.low) / neck.voxel) * neck.voxel
        body = Clay(low, (0.33 * max(k, 1), 0.30 * max(k, 1), 1.0 + up), 0.0042)
        z = lambda h: h + up
        body.add(ball((0, 0.012, z(0.610)), (0.192 * k, 0.168 * k, 0.215)))
        body.add(ball((0.014, -0.074 * k, z(0.505)), (0.240 * k, 0.216 * k, 0.162)), 0.08)         # the belly hangs, more to his left
        body.add(limb(foot + V((0, 0, -0.14)), 0.146 * k, foot + V((0, 0, 0.02)), 0.108 * self.thick), 0.12)
        for s in (-1, 1):
            body.add(ball((s * 0.082, 0.100, z(0.440 - 0.006 * s)), (0.100, 0.092, 0.088)), 0.05)  # small bottom
            body.add(ball((s * 0.110, 0.0, z(0.412)), (0.085, 0.085, 0.075)), 0.06)
            body.add(ball((s * 0.100 * k, -0.096 * k, z(0.705 + 0.008 * s)), (0.078, 0.050, 0.040), (16, s * 10, s * -18)), 0.030)   # what was a chest once
            body.add(ball((s * 0.200 * k, 0.030, z(0.512 + 0.01 * s)), (0.062, 0.110, 0.040)), 0.04)   # and on the hips
        # one fold right round him, under what was a chest once, and shorter ones at his sides, above and below his belly
        sag = [[(-0.30, 0.20, z(0.668), 0.0050), (-0.32, 0.04, z(0.640), 0.0065), (-0.24, -0.14, z(0.618), 0.0070), (-0.12, -0.30, z(0.622), 0.0045),
                (0.02, -0.34, z(0.634), 0.0030),
                (0.14, -0.30, z(0.630), 0.0045), (0.24, -0.14, z(0.632), 0.0070), (0.32, 0.04, z(0.655), 0.0065), (0.30, 0.20, z(0.680), 0.0050)],
               [(0.30, 0.18, z(0.580), 0.0050), (0.34, 0.02, z(0.556), 0.0065), (0.28, -0.12, z(0.560), 0.0025)],
               [(-0.30, 0.16, z(0.592), 0.0050), (-0.34, 0.0, z(0.572), 0.0060), (-0.28, -0.12, z(0.580), 0.0025)],
               [(-0.16, 0.30, z(0.560), 0.0030), (0.02, 0.30, z(0.545), 0.0050), (0.17, 0.30, z(0.565), 0.0030)],
               [(-0.12, 0.30, z(0.700), 0.0025), (0.0, 0.30, z(0.690), 0.0045), (0.13, 0.30, z(0.704), 0.0025)]]
        for line in sag:                                                         # folds where the weight pulls
            wide = curve(line, 5)[:, 3]
            body.cut(rope([(*q, w * (0.9 + 0.6 * old)) for q, w in zip(onto(body, line, lambda p: (0, 0.0, p[2]), -0.001), wide)], 0, 1), 0.030)
        body.cut(ball((0.014, -0.300 * k, z(0.505)), (0.019, 0.040, 0.013)), 0.020)                # belly button
        body.add(ball((0.014, -0.276 * k, z(0.503)), 0.011), 0.005)
        body.uneven(7, 0.014, self.seed + 3).folds(13, 0.0032 + 0.0048 * old, self.seed + 5, (0.35, 0.35, 1.5), 0.25,
                                                   lambda x, y, z_: 0.35 + smoothstep(0.66, 0.80, z_ - up) + 0.8 * smoothstep(0.50, 0.44, z_ - up))
        self.clays["body"] = body
        whole = Clay(np.minimum(body.low, neck.low), np.maximum(body.low + body.voxel * (body.count - 1), neck.low + neck.voxel * (neck.count - 1)), 0.0042)
        for one, melt in ((body, 0), (neck, 0.035)):
            at = np.rint((one.low - whole.low) / whole.voxel).astype(int)
            w = tuple(slice(int(a), int(a + min(n, m - a))) for a, n, m in zip(at, one.count, whole.count))
            part = one.d[tuple(slice(0, v.stop - v.start) for v in w)]
            whole.d[w] = sculpt._melt(whole.d[w], part, melt)
        self.clays["skin"] = whole
        self.detail, rng = whole.copy(), np.random.default_rng(self.seed + 43)
        self.veins = []
        for start, stop, angle in ((0.10, 0.52, 72), (0.44, 0.90, -82), (0.60, 0.97, 104)):
            at = np.linspace(start, stop, int((stop - start) * self.length / 0.030))
            drift = np.cumsum(rng.normal(0, 7, len(at)))
            self.veins.append([self.round_neck(u, angle + 14 * math.sin(u * 31 + angle) + d - drift.mean(), 0.0005) for u, d in zip(at, drift)])
            u = len(at) // 2                                                     # and a branch
            self.veins.append([self.round_neck(at[u] + 0.012 * k, angle + 14 * math.sin(at[u] * 31 + angle) + drift[u] - drift.mean() + 11 * k, 0.0005)
                               for k in range(4)])
        for line in self.veins:
            self.detail.add(rope([(*q, 0.0036 * (1 - 0.6 * i / len(line))) for i, q in enumerate(line)], 0, 2), 0.007)
        sides = lambda q: (self.along_neck(q)[0] > 0.10) * (np.cos(self.along_neck(q)[1]) < 0.45) * 0.7 + (q[:, 2] > 0.50 + up) * (q[:, 1] > 0.0) * 0.4
        self.detail.warts(scatter(whole, 44, self.seed + 40, sides, 0.042), (0.0040, 0.0100 + 0.004 * old), self.seed + 41, 0.9)
        self.detail.folds(46, 0.0013 + 0.0015 * old, self.seed + 42, (0.8, 0.8, 1.5), 0.24)
        self._known = (None, None)

    def _sculpt_arm(self, side, wrist=None):
        s, up, k = (-1 if side == ".R" else 1), self.up, self.size
        a = V((s * 0.112 * k, 0.012, 0.785 + up))
        c = V(wrist) if wrist is not None else V((s * (0.315 * k if s < 0 else 0.300 * k), -0.020 - (0.04 if s > 0 else 0), (0.400 if s < 0 else 0.425) + up))
        long1, long2, g = 0.235, 0.225, self.grip
        way = c - a
        far = min(way.length, (long1 + long2) * 0.995)
        way.normalize()
        out = V((s * 0.75, 0.65, 0)) - way * way.dot(V((s * 0.75, 0.65, 0)))
        cos = (long1 ** 2 + far ** 2 - long2 ** 2) / (2 * long1 * far)
        b = a + way * long1 * cos + out.normalized() * long1 * math.sqrt(max(0.0, 1 - cos * cos))
        c = a + way * far
        down = (c - b).normalized()
        palm = (down + V((0, -0.12, 0))).normalized()
        ahead = (V((0, -1, 0)) - palm * palm.dot(V((0, -1, 0)))).normalized()
        flat = palm.cross(ahead) * (1 if s < 0 else -1)                            # out of the back of the hand
        spot = lambda d, f, n: c + (palm * d + ahead * f + flat * n) * g
        digits = {"fore": [(0.075, 0.022, 0.004, 0.0215), (0.115, 0.032, 0.010, 0.0180), (0.150, 0.034, 0.002, 0.0195), (0.172, 0.032, -0.010, 0.0215)],
                  "back": [(0.072, -0.022, 0.004, 0.0215), (0.110, -0.034, 0.012, 0.0180), (0.142, -0.040, 0.006, 0.0190), (0.162, -0.042, -0.006, 0.0210)],
                  "thumb": [(0.028, 0.030, -0.002, 0.0190), (0.058, 0.062, -0.006, 0.0165), (0.086, 0.076, -0.012, 0.0190)]}
        ends = [V(a), V(b), V(c)] + [spot(*p[:3]) for line in digits.values() for p in line]
        digits = {key: [(*one[:3], one[3] * (g * 0.5 + 0.5)) for one in line] for key, line in digits.items()}
        clay = Clay(np.min(ends, 0) - 0.075, np.max(ends, 0) + 0.075, 0.0029)
        clay.add(limb(a, 0.040, a.lerp(b, 0.45), 0.030)).add(limb(a.lerp(b, 0.45), 0.030, b, 0.026), 0.02)
        clay.add(ball(a.lerp(b, 0.55) + V((0, 0.016, -0.012)), (0.026, 0.030, 0.050)), 0.03)        # loose skin under the arm
        clay.add(ball(b + out.normalized() * 0.006, 0.0305), 0.016).add(limb(b, 0.0265, b.lerp(c, 0.35), 0.0300), 0.02)
        clay.add(limb(b.lerp(c, 0.35), 0.0300, c, 0.0230), 0.02)
        clay.add(limb(c, 0.0235, spot(0.03, 0, 0), 0.030 * g), 0.016)
        clay.add(ball(spot(0.046, 0.001, 0.002), 0.039 * g), 0.02)
        for line in digits.values():
            clay.add(rope([(*spot(*p[:3]), p[3]) for p in line], 0, 4), 0.014)
        clay.uneven(20, 0.004, self.seed + 50 + s)
        fine, lines = clay.copy(), []
        for line in digits.values():
            pts = curve([(*spot(*p[:3]), p[3]) for p in line], 6)
            for j in (len(pts) // 3, len(pts) // 2, len(pts) * 2 // 3):
                lines.append([V(pts[j][:3].tolist()) + (flat * math.cos(q) + (V((pts[j + 1] - pts[j - 1])[:3].tolist()).normalized().cross(flat))
                                                        * math.sin(q)) * float(pts[j][3])
                              for q in np.linspace(-1.2, 1.2, 7)])
        for j in range(4):
            lines.append([b + down * (0.011 * (j - 1.5)) + (out.normalized() * math.cos(q) + down.cross(out.normalized()) * math.sin(q)) * 0.033
                          for q in np.linspace(-1.3, 1.3, 8)])
            lines.append([c + palm * (0.008 * (j - 2)) + (flat * math.cos(q) + palm.cross(flat) * math.sin(q)) * 0.0245 for q in np.linspace(-1.4, 1.4, 8)])
        fine.carve(lines, 0.0011 + 0.0006 * self.age, 0.006)
        fine.folds(45, 0.0009 + 0.0014 * self.age, self.seed + 60, (0.5, 0.5, 1.6), 0.25)
        tips = [spot(*p[-1][:3]) for p in digits.values()]
        red = near((b + out.normalized() * 0.03, 0.055), *[(t, 0.055) for t in tips], *[(spot(0.078, f, 0.02), 0.030) for f in (0.022, -0.022)])
        self.clays["arm" + side] = clay
        self.parts += [lambda under, side=side: Piece("Arm" + side, clay, self.fineskin, self.FACES["Arm"], "Skin",
                                                   {"flush": red, "line": lambda p: along(lines, 0.003)(p) * 0.5,
                                                    "spots": lambda p: smoothstep(0.0, 0.02, (p - np.array(b)) @ np.array(flat)) * 0.8}, fine=fine, under=under,
                                                   only=["upperarm" + side, "forearm" + side, "hand" + side, "fingers" + side])]
        self.at["hand" + side] = spot(0.055, 0, 0)
        self.at["wrist" + side] = c
        knuckle = spot(0.078, 0, 0)
        self.bones.update({"upperarm" + side: Bone(a, b, "hips", 0.045, (0, -1, 0), soft=0.035),
                           "forearm" + side: Bone(b, c, "upperarm" + side, 0.040, (0, -1, 0), soft=0.030),
                           "hand" + side: Bone(c, knuckle, "forearm" + side, 0.045, flat, soft=0.020),
                           "fingers" + side: Bone(knuckle, spot(0.18, 0, 0), "hand" + side, 0.04, flat, soft=0.018)})

    def _sculpt_leg(self, side):
        s, up, low = (-1 if side == ".R" else 1), self.up, self.lift
        f = self.legs / LEG
        turned = math.radians(14 if s < 0 else 27)                                  # the feet point outwards, one more than the other
        a, b, c = V((s * 0.098, 0.012, 0.430 + up)), V((s * 0.192, -0.034, 0.235 * f + low)), V((s * 0.116, 0.030, 0.074 + low))
        fw, side_ = V((s * math.sin(turned), -math.cos(turned), 0)), V((math.cos(turned), s * math.sin(turned), 0))
        spot = lambda ahead, out, h: V((c.x, c.y, low)) + fw * ahead + side_ * out + V((0, 0, h))
        clay = Clay(V((c.x, c.y, low)) + V((-0.24, -0.32, -0.006)), V((c.x, c.y, a.z)) + V((0.24, 0.17, 0.07)), 0.0032)
        clay.add(limb(a, 0.062, a.lerp(b, 0.5), 0.049)).add(limb(a.lerp(b, 0.5), 0.049, b, 0.040), 0.03)
        clay.add(ball(b + V((s * 0.004, -0.010, 0.004)), (0.043, 0.041, 0.040)), 0.02)               # knobbly knee
        clay.add(limb(b, 0.038, b.lerp(c, 0.4) + V((0, 0.010, 0)), 0.037), 0.02).add(limb(b.lerp(c, 0.4) + V((0, 0.010, 0)), 0.037, c, 0.029), 0.02)
        clay.add(ball(spot(-0.018, 0, 0.034), (0.042, 0.046, 0.036)), 0.03)                        # heel
        clay.add(limb(spot(0.02, 0, 0.042), 0.038, spot(0.13, 0.004 * s, 0.022), 0.036), 0.04)
        clay.add(ball(spot(0.130, 0.004 * s, 0.019), (0.078, 0.070, 0.028), (0, 0, math.degrees(math.atan2(fw.x, -fw.y)))), 0.03)
        toes = [(0.214, -0.058 * s, 0.030, 0.0350), (0.236, 0.006 * s, 0.027, 0.0310), (0.206, 0.064 * s, 0.025, 0.0285)]
        for ahead, out, h, r in toes:
            clay.add(limb(spot(0.13, out * 0.8, 0.020), 0.022, spot(ahead, out * 1.15, h), r), 0.014)
            clay.add(ball(spot(ahead + 0.006, out * 1.15, h), (r * 1.1, r * 1.15, r)), 0.006)
        clay.uneven(16, 0.005, self.seed + 70 + s).cut(half_space((0, 0, low), (0, 0, 1)), 0.010)
        fine, lines = clay.copy(), []
        for j in range(4):
            lines.append([b + V((s * 0.004, -0.010, 0.030 - 0.017 * j)) + V((math.sin(q) * 0.047, -math.cos(q) * 0.047, 0.006 * math.cos(q * 2)))
                          for q in np.linspace(-1.1, 1.1, 8)])
            lines.append([c + V((math.sin(q) * 0.036, -math.cos(q) * 0.036, 0.020 - 0.011 * j)) for q in np.linspace(-1.5, 1.5, 9)])
        fine.carve(lines, 0.0014 + 0.0008 * self.age, 0.008)
        fine.folds(40, 0.0012 + 0.0016 * self.age, self.seed + 80, (0.6, 0.6, 1.5), 0.25)
        red = near((b + V((0, -0.05, 0)), 0.07), *[(spot(t[0] + 0.02, t[1] * 1.15, t[2]), 0.045) for t in toes], (spot(-0.06, 0, 0.03), 0.05))
        self.clays["leg" + side] = clay
        self.parts += [lambda under, side=side: Piece("Leg" + side, clay, self.skin, self.FACES["Leg"], "Skin",
                                                   {"flush": red, "line": lambda p: along(lines, 0.0035)(p) * 0.5}, fine=fine, under=under,
                                                   only=["thigh" + side, "shin" + side, "foot" + side])]
        self.at["foot" + side] = spot(0.09, 0, 0)
        self.at["knee" + side] = b
        self.at["toes" + side] = [spot(*t[:3]) for t in toes]
        self.bones.update({"thigh" + side: Bone(a, b, "hips", 0.065, (0, -1, 0), soft=0.05),
                           "shin" + side: Bone(b, c, "thigh" + side, 0.045, (0, -1, 0), soft=0.035),
                           "foot" + side: Bone(c, spot(0.20, 0, 0.02), "shin" + side, 0.06, (0, 0, 1), soft=0.03)})

    # ------------------------------------------------------------------ head

    def _sculpt_head(self, eyes, lids, looks, iris, iris_size, pupil_size):
        F, h, old = self.FACE, self.big, self.age
        at = lambda x, y, z: F + V((x, y, z)) * h
        r1, r2 = eyes[0] * h, eyes[1] * h
        whole = (r1 + r2) * 1.03
        self.eyes = {".R": (V((F.x - whole * r2 / (r1 + r2) + (r2 - r1) * 0.5, F.y - 0.050 * h, F.z + 0.040 * h)), r1),
                     ".L": (V((F.x + whole * r1 / (r1 + r2) + (r2 - r1) * 0.5, F.y - 0.046 * h, F.z + 0.026 * h)), r2)}
        clay = Clay(at(-0.25, -0.22, -0.24), at(0.25, 0.30, 0.24), 0.0029)
        stub = [(*p.tolist(), float(r) + 0.003) for p, s, r in zip(self.line, self.s, self.radius) if s > self.length - 0.115 * h]
        for p, q in zip(stub, stub[1:]):
            clay.add(limb(p[:3], p[3], q[:3], q[3]))
        clay.add(ball(at(0, 0.045, 0.012), (0.132 * h, 0.088 * h, 0.120 * h)), 0.05 * h)
        for (c, r), rise in zip(self.eyes.values(), self.brows):
            clay.add(ball(c + V((0, 0.040 * h, 0.002)), r + 0.012 * h), 0.040 * h)                  # cups for the eyes
            clay.add(ball(c + V((0, 0.040 * h, r * 0.34)), r * 0.97), 0.030 * h)                     # and the forehead that hangs over them
            clay.add(ball(c + V((0, 0.030 * h, r * (0.34 + max(rise, 0) * 0.85))), (r * 0.90, r * 0.84, r * 0.95)), 0.030 * h)   # it goes up with the brow
            # a floor below them, or large eyes fall through the cheek
            clay.add(ball(c + V((0, 0.018 * h, -0.011 * h)), (r * 0.80, r + 0.006 * h, r + 0.009 * h)), 0.030 * h)
        clay.add(ball(at(0.004, -0.052, -0.094), (0.064 * h, 0.062 * h, 0.044 * h)), 0.040 * h)       # muzzle
        bow, wide = 9.0 * self.mood, 0.0022 + 0.0105 * self.gape                     # how far the corners of the mouth hang, and half its opening
        edge = lambda x: -0.124 + bow * x * x - 0.07 * x
        clay.add(ball(at(0.004, -0.050, -0.151 - wide), (0.046 * h, 0.050 * h, 0.027 * h)), 0.028 * h)  # chin, hardly any
        mouth = clay.blank()
        for x in np.linspace(-0.038, 0.040, 26):
            slim = wide * (1 - (abs(x - 0.001) / 0.046) ** 2)
            mouth.add(limb(at(x, -0.122 + 9 * x * x, edge(x) - slim + 0.002), (slim + 0.0006) * h, at(x * 0.6, -0.074, edge(x * 0.6) - slim),
                           (slim + 0.003) * h), 0.002)
        lip = [(x, y, edge(x) + up_, r) for x, y, up_, r in
               ((-0.050, -0.076, -0.001, 0.0120), (-0.036, -0.101, 0.0120, 0.0150), (-0.016, -0.118, 0.0150, 0.0170),
               (0.004, -0.129, 0.0100, 0.0210), (0.024, -0.118, 0.0150, 0.0175), (0.041, -0.100, 0.0110, 0.0150), (0.053, -0.074, -0.002, 0.0120))]
        low = [(x, y, edge(x) - 2 * wide * f - 0.0105, r) for x, y, f, r in
               ((-0.043, -0.074, 0.1, 0.0100), (-0.022, -0.092, 0.8, 0.0125), (0.003, -0.097, 1.0, 0.0140),
               (0.026, -0.091, 0.8, 0.0125), (0.046, -0.072, 0.1, 0.0100))]
        clay.add(rope([(*at(*p[:3]), p[3] * h) for p in low], 0, 5), 0.012 * h)
        clay.add(rope([(*at(*p[:3]), p[3] * h) for p in lip], 0, 5), 0.013 * h)
        lines = []
        for name, (c, r) in self.eyes.items():
            s = -1 if name == ".R" else 1
            for k, (drop, thick) in enumerate(((0.000, 0.0095), (0.016, 0.0085))[:2 if old > 0.15 else 1]):        # bags
                line = [c + V((math.cos(q) * (r + 0.010 * h + 0.006 * k), -0.020 * h + 0.030 * h * abs(math.cos(q)) + 0.008 * k,
                               math.sin(q) * (r + (0.006 + drop * (0.6 + old)) * h))) for q in np.linspace(math.pi + 0.45, math.tau - 0.45, 11)]
                clay.add(rope(line, thick * h * (0.8 + 0.5 * old), 3), 0.010 * h)
            b = self.brows[name == ".L"] * r
            brow = [(c.x + s * r * 1.04, c.y + 0.022 * h, c.z + r * 0.48 + b * 0.2, 0.011),
                    (c.x + s * r * 0.60, c.y - 0.020 * h, c.z + r * 1.00 + b * 0.8, 0.018),
                    (c.x - s * r * 0.08, c.y - 0.028 * h, c.z + r * 1.26 + b, 0.021), (c.x - s * r * 0.58, c.y + 0.002 * h, c.z + r * 1.20 + b * 0.9, 0.013)]
            clay.add(rope([(*p[:3], p[3] * h) for p in brow], 0, 5), 0.030 * h)
            clay.cut(ball(c, r + 0.0015), 0.003).cut(ball(c + V((0, -0.014 * h, 0)), r + 0.001), 0.005)   # twice, or the rim is too thin to hold
            clay.cut(ball(at(s * 0.0165 + 0.004, -0.120, -0.0835 - 0.003 * s), (0.0075 * h, 0.016 * h, 0.0052 * h), (22, 0, s * 24)), 0.007 * h)   # nostrils
            ear = skin_point(clay, at(0, 0.055, 0.012), at(s * 0.3, 0.075, 0.004))
            clay.add(ring(ear, (s, 0.25, 0.1), (0.018 * h, 0.022 * h), 0.0075 * h, 16), 0.008 * h)
            clay.cut(ball(ear, (0.022 * h, 0.012 * h, 0.015 * h)), 0.006 * h)
            self.at["ear" + name] = ear
            # from the nose round the mouth
            lines.append([at(s * 0.026 + 0.004, -0.20, -0.062), at(s * 0.052, -0.20, -0.084), at(s * 0.070, -0.17, -0.118), at(s * 0.072, -0.14, -0.150)])
            lines.append([at(s * 0.034, -0.16, -0.172 - wide), at(0.006, -0.20, -0.166 - wide)])
        clay.without(mouth, 0, 0.005)
        lines = [onto(clay, line, lambda p: (F.x, F.y + 0.01 * h, p[2])) for line in lines]
        clay.carve(lines, 0.0030 * h, 0.012 * h)
        clay.uneven(13, 0.005 * h, self.seed + 21)
        fine = clay.copy()
        fine.folds(34, 0.0024 + 0.0024 * old, self.seed + 31, (0.45, 1, 1.4), 0.24, lambda x, y, z: 0.35 + 0.65 * smoothstep(F.y - 0.06 * h, F.y + 0.05 * h, y))
        fine.folds(80, 0.0009 + 0.0009 * old, self.seed + 32, (0.6, 1, 1.3), 0.24)
        fine.carve([[at(0.004, -0.150, -0.098), at(0.005, -0.150, -0.112)]], 0.0016 * h, 0.006 * h)
        veins = []
        for s in (-1, 1):
            temple = [at(s * 0.20, -0.005, 0.105), at(s * 0.20, 0.030, 0.082 + 0.008 * s), at(s * 0.20, 0.060, 0.100), at(s * 0.20, 0.098, 0.070 + 0.01 * s),
                      at(s * 0.20, 0.145, 0.088)]
            veins += [temple, [temple[1], at(s * 0.20, 0.052, 0.045), at(s * 0.20, 0.050, 0.010), at(s * 0.20, 0.030, -0.020)]]
        veins = [onto(clay, line, lambda p: (F.x, p[1], min(p[2], F.z + 0.05 * h)), 0.0002, 4) for line in veins]
        for line in veins:
            fine.add(rope([(*q, 0.0030 * h * (1 - 0.6 * i / len(line))) for i, q in enumerate(line)], 0, 1), 0.006)
        free = lambda q: ((q[:, 1] > F.y - 0.005 * h) * (q[:, 2] > F.z - 0.06 * h)
                          * (np.min([np.linalg.norm(q - np.array(c), axis=1) / r for c, r in self.eyes.values()], 0) > 1.10))
        fine.warts(scatter(clay, 15, self.seed + 33, free, 0.030 * h), (0.0032 * h, 0.0085 * h), self.seed + 34, 0.9)
        in_mouth = lambda p: 1 - smoothstep(0.0, 0.008 * h, mouth.distance(p))
        lips = near(*[(at(*p[:3]), 0.030 * h) for p in lip + low], (at(0.004, -0.11, -0.09), 0.050 * h))
        sockets = near(*[(c + V((0, -0.02, -r - 0.010)), 0.060 * h) for c, r in self.eyes.values()], *[(self.at["ear" + n], 0.035 * h) for n in self.eyes])

        def weights(p):
            x, y, z = (p - np.array(F, "f4")).T / h
            below = 1 - smoothstep(-0.003, 0.003, z - edge(np.clip(x, -0.045, 0.045)) + wide * 0.8)
            jaw = below * (1 - smoothstep(-0.080, -0.010, y)) * (1 - smoothstep(0.038, 0.066, np.abs(x)))
            neck = smoothstep(0.03, 0.16, y)
            return {"jaw": jaw, "neck8": (1 - jaw) * neck, "head": (1 - jaw) * (1 - neck)}
        self.clays["head"], self.mouth = clay, mouth
        self.parts += [lambda under: Piece("Head", clay, self.fineskin, self.FACES["Head"], "Skin",
                                                   {"flush": lambda p: np.maximum(np.maximum(lips(p) * 0.85, sockets(p) * 0.65), in_mouth(p)), "deep": in_mouth,
                                                    "line": lambda p: np.maximum(in_mouth(p) * 0.9, along(lines, 0.005 * h)(p) * 0.6),
                                                    "stripes": lambda p: along(veins, 0.0062 * h)(p) * 0.6,
                                                    "wet": near(*[(at(*p[:3]), 0.034 * h) for p in lip[1:6]]),
                                                    "spots": lambda p: (smoothstep(0.02, 0.10, (p[:, 2] - F.z) / h)
                                                                        * smoothstep(-0.06, 0.01, (p[:, 1] - F.y) / h))},
                                                   fine=fine, weights=weights, thin=True, under=under)]
        mat = wet_eye("EyeMat", iris, self.blood)
        self.water = flesh("Water", "#a5d9d0", light="#e9fffa", dark="#5faaa6", flush="#a5d9d0", rough=0.08, dab=90, pores=0.0)
        for i, (name, (c, r)) in enumerate(self.eyes.items()):
            s = -1 if name == ".R" else 1
            self.add(self._eye(name, c, r, V(looks[i]).normalized(), mat, iris_size, pupil_size))
            self.add(self.lid(name, lids[i], tilt=-s * self.droop))
            self.add(self.lid(name, -0.58 - 0.05 * i, tilt=s * 0.10, lower=True))
        if self.gape > 0.35:
            tongue = Clay(at(-0.05, -0.14, -0.20), at(0.06, -0.03, -0.08), 0.0018)
            tongue.add(ball(at(0.004, -0.088, edge(0) - wide * 1.9), (0.026 * h, 0.026 * h, 0.0075 * h)))
            tongue.cut(rope([at(0.004, -0.12, edge(0) - wide * 1.9 + 0.008), at(0.004, -0.07, edge(0) - wide * 1.9 + 0.008)], 0.0016, 3), 0.004)
            self.add(Piece("Tongue", tongue, flesh("TongueSkin", "#b84a62", dark="#7a2440", rough=0.25, dab=60), 90, "Skin", bone="jaw"))
        if self.drip:                                                            # always a little runny, like a tap
            way = onto(clay, [at(-0.0125, -0.2, -0.0865), at(-0.0140, -0.2, -0.096), at(-0.0135, -0.2, -0.1055), at(-0.0130, -0.2, -0.1130)],
                       lambda p: (F.x, F.y - 0.02 * h, p[2]), 0.001)[::5]
            drop = sculpt.Clay(np.min(way, 0) - 0.016, np.max(way, 0) + 0.016, 0.0010)
            drop.add(rope([(*q, r * h) for q, r in zip(way, (0.0030, 0.0036, 0.0058, 0.0074))], 0, 4)).add(
                ball(way[-1] + np.array((0, -0.001, -0.002)), 0.0086 * h), 0.004)
            self.add(Piece("Drop", drop, self.water, 70, "Eye", bone="head"))
        if self.drool > 0:                                                       # from the lower lip, on one side
            x, long = -0.027, 0.030 + 0.075 * self.drool
            p = V(skin_point(clay, at(x, -0.086, edge(x) - 2 * wide * 0.7 - 0.010), at(x, -0.092, edge(x) - 2 * wide * 0.7 - 0.2), -0.004, 0.08).tolist())
            string = [p, p + V((0.001, -0.002, -0.25 * long)), p + V((-0.0015, -0.001, -0.62 * long)), p + V((0.001, 0, -long))]
            drool_ = sculpt.Clay(np.min(string, 0) - 0.014, np.max(string, 0) + 0.014, 0.0010)
            drool_.add(rope([(*q, r) for q, r in zip(string, (0.0052, 0.0026, 0.0022, 0.0034))], 0, 6)).add(
                ball(string[-1] + V((0, 0, -0.003)), (0.0056, 0.0056, 0.0070)), 0.005)
            self.add(Piece("Drool", drool_, self.water, 70, "Eye", bone="jaw"))
        self.bones["jaw"] = Bone(at(0.004, 0.010, -0.122), at(0.004, -0.110, -0.152), "head", 0.05 * h)
        self.at.update({"mouth": at(0.0, -0.118, edge(0) + 0.001), "crown": skin_point(clay, at(0, 0.02, 0), at(0, 0.03, 1))})
        between = (self.eyes[".R"][0] + self.eyes[".L"][0]) / 2
        self.at["face"] = V((F.x, skin_point(clay, between + V((0, 0.03, 0)), between + V((0, -1, 0))).tolist()[1], between.z))
        self.face = (at(0, -0.02, 0.0), 0.60 * h)

    def _eye(self, name, c, r, way, mat, iris_size, pupil_size, flat=1.5):
        """An eyeball. Its pupil is wider than high, from a life of looking along a horizon."""
        clay = sculpt.Clay(c - V((r, r, r)) * 1.1, c + V((r, r, r)) * 1.1, r / 56)
        clay.add(ball(c, r))
        side = way.cross(V((0, 0, 1))).normalized()
        up = side.cross(way)

        def angles(p):
            q = (p - np.array(c, "f4")) / r
            across, high, ahead = q @ np.array(side, "f4"), q @ np.array(up, "f4"), q @ np.array(way, "f4")
            return np.degrees(np.arctan2(np.hypot(across, high), ahead)), np.where(ahead > 0, np.degrees(np.sqrt(across ** 2 / flat + high ** 2 * flat)), 180.0)
        masks = {"iris": lambda p: 1 - smoothstep(iris_size - 0.8, iris_size + 0.8, angles(p)[0]),
                 "pupil": lambda p: 1 - smoothstep(pupil_size - 0.7, pupil_size + 0.7, angles(p)[1]),
                 "rim": lambda p: smoothstep(iris_size - 6.0, iris_size - 0.5, angles(p)[0]),
                 "inner": lambda p: 1 - smoothstep(pupil_size * 0.8, pupil_size + 6.5, angles(p)[0]),
                 "back": lambda p: smoothstep(38, 95, angles(p)[0]), "shot": lambda p: smoothstep(iris_size + 5, 72, angles(p)[0])}
        return [Piece("Eye" + name, clay, mat, self.FACES["Eye"], "Eye", masks, bone="eye" + name)], {"eye" + name: Bone(c, c + way * r, "head", r)}

    def lid(self, name, open_, tilt=0.0, lower=False, thick=0.105, bend=0.16):
        """A heavy lid with a soft rolled edge. open_: height of its edge in radii, -1 is shut and 1 wide open. tilt: its rise to the left of the creature."""
        c, r = self.eyes[name]
        t, flip = r * thick, -1 if lower else 1
        clay = Clay(c - V((r, r, r)) * 1.35, c + V((r, r, r)) * 1.35, r / 38)
        clay.add(ball(c, r + t))
        height = lambda x, y: c.z + r * open_ + tilt * (x - c.x) - flip * bend * (x - c.x) ** 2 / r - 0.10 * flip * (y - c.y) * 1.0
        spread = np.linspace(-1.50, 1.50, 23)
        if lower:
            clay.cut((np.full(3, -9.0), np.full(3, 9.0), lambda x, y, z: (height(x, y) - z) * 0.9), t * 0.5)
            rise = np.zeros(23)
            for _ in range(14):
                seen = c.x + np.sin(spread) * np.cos(rise) * (r + t * 0.62), c.y - np.cos(spread) * np.cos(rise) * (r + t * 0.62)
                rise = np.clip(rise + (height(*seen) - c.z - np.sin(rise) * (r + t * 0.62)) / r * 0.8, -1.45, 1.45)
            line = np.stack((np.sin(spread) * np.cos(rise), -np.cos(spread) * np.cos(rise), np.sin(rise)), 1)
        else:
            across, ahead, rise = np.sin(spread), np.cos(spread), np.zeros(23)      # a visor: it turns round the two corners of the eye and covers its
            for _ in range(20):                                                      # back as well, or there would be a hole above it when it is shut
                seen = height(c.x + across * (r + t * 0.62), c.y - ahead * np.cos(rise) * (r + t * 0.62)) - c.z
                rise = np.arcsin(np.clip(seen / (ahead * (r + t * 0.62)), -0.95, 0.95))
            turned = lambda x: np.interp((x - c.x) / (r + t * 0.62), across, rise)
            clay.cut((np.full(3, -9.0), np.full(3, 9.0), lambda x, y, z: ((y - c.y) * np.sin(turned(x)) + (z - c.z) * np.cos(turned(x))) * 0.9), t * 0.5)
            line = np.stack((across, -ahead * np.cos(rise), ahead * np.sin(rise)), 1)
        rim = [(*p, t * (0.62 + 0.14 * math.cos(q))) for p, q in zip(line * (r + t * 0.62) + np.array(c), spread)]
        clay.add(rope(rim, 0, 2), t * 0.5)
        clay.cut(ball(c, r * 1.012), 0)
        fine = clay.copy()
        for k, deep in ((0.24, 1.0), (0.46, 1.5), (0.72, 1.1)):
            line = []
            for q in np.linspace(-1.15, 1.15, 13):
                p = V(rim[int(round((q + 1.5) / 3 * 22))][:3]) - c
                el = math.asin(max(-1, min(1, p.z / p.length))) + flip * k * (1 + 0.15 * math.sin(q * 3 + k * 20))
                line.append(c + V((math.sin(q) * math.cos(el), -math.cos(q) * math.cos(el), math.sin(el))) * (r + t * 1.02))
            fine.cut(rope(line, r * 0.019 * deep * (0.7 + 0.6 * self.age), 2), r * 0.10)
        bone = ("low" if lower else "lid") + name
        self.at[bone] = V(rim[len(rim) // 2][:3])                                    # the movements read from it how far it is to shut
        line = np.array([p[:3] for p in rim], "f4")
        edge = along([line], t * 2.2)
        lowest = float(line[4:-4, 2].min())
        painted = lambda p: (smoothstep(0.02, 0.10, (p[:, 2] - lowest) / r) * (1 - smoothstep(0.55, 0.85, (p[:, 2] - lowest) / r))
                             * (0 if lower or not self.shadow else 1))
        return [Piece(("Low" if lower else "Lid") + name, clay, self.lidskin, self.FACES["Lid"], "Skin",
                      {"flush": lambda p: edge(p) * (0.35 if self.shadow and not lower else 0.75), "wet": edge, "tips": painted,
                       "spots": lambda p: smoothstep(0.35, 0.8, (p[:, 2] - c.z) / r) * (0 if lower else 1)}, fine=fine, bone=bone, thin=True)], \
            {bone: Bone(c, c + V((0, -1.2 * r, 0)), "head", r)}

    def slime(self, name, points, bone, faces=80):
        """A run of slime along points (x, y, z, radius) that lie on something, with a drop at its end."""
        line = np.array([tuple(p) for p in points], "f4")
        clay = sculpt.Clay(line[:, :3].min(0) - 0.025, line[:, :3].max(0) + 0.025, 0.0012)
        clay.add(rope(line, 0, 5)).add(ball(line[-1, :3] - (0, 0, line[-1, 3] * 0.4), float(line[-1, 3]) * 1.2), 0.004)
        return Piece(name, clay, self.water, faces, "Eye", bone=bone)

    # ---------------------------------------------------------------- places

    def _places(self):
        up, k = self.up, self.size
        self.joints = np.linspace(0, self.length - 0.17 * self.big, 9)
        if self.steps:
            self.joints = np.array([*self.steps, 1 - 0.17 * self.big / self.length][:9]) * self.length
        ends = np.interp(self.joints, self.s, np.arange(len(self.s)))
        spots = [V([float(np.interp(i, np.arange(len(self.s)), self.line[:, n])) for n in range(3)]) for i in ends]
        self.bones["hips"] = Bone((0, 0.010, 0.45 + up), (0, 0.015, 0.74 + up), "root", 0.24 * k, (0, -1, 0), soft=0.10)
        self.bones["belly"] = Bone((0, -0.06 * k, 0.53 + up), (0, -0.27 * k, 0.50 + up), "hips", 0.17 * k, soft=0.10)
        self.bones.update(chain("neck", spots, "hips", [float(np.interp(s, self.s, self.radius)) for s in self.joints]))
        self.bones["head"] = Bone(spots[-1], self.FACE + V((0, -0.06, 0)) * self.big, "neck8", 0.14 * self.big)
        self.bones = dict(sorted(self.bones.items(), key=lambda one: {"root": 0, "hips": 1, "belly": 2}.get(
            one[0], 3 if one[0].startswith("neck") else 4 if one[0] == "head" else 5)))
        body = self.clays["body"]
        self.collar = 1 - 0.40 * self.big / self.length                              # where on the neck a collar sits
        self.at.update({"neck": V(self.line[0].tolist()), "collar": V(self.round_neck(self.collar).tolist()), "waist": V((0, 0, 0.455 + up)),
                        "belly": V(skin_point(body, (0, 0, 0.53 + up), (0, -1, 0.53 + up)).tolist())})

    def _hold(self, points):
        """Which bones hold the skin of the body and the neck, by the way along the neck. So even a knot moves as one thing."""
        s, _, far = self.along_neck(points)
        foot = float(self.line[0][2])
        neck = smoothstep(foot - 0.05, foot + 0.07, points[:, 2]) * smoothstep(0.10, 0.04, far)
        long_ = np.diff(self.joints)
        soft = [min(a, b) * 0.48 for a, b in zip(long_, long_[1:])]                  # how far the bend at each joint reaches
        on = [np.ones(len(s), "f4")] + [smoothstep(j - w, j + w, s) for j, w in zip(self.joints[1:-1], soft)] + [np.zeros(len(s), "f4")]
        out = {f"neck{i}": neck * (on[i - 1] - on[i]) for i in range(1, 9)}
        ahead = smoothstep(0.0, -0.20, points[:, 1]) * smoothstep(0.74, 0.60, points[:, 2] - self.up) * smoothstep(0.34, 0.42, points[:, 2] - self.up) * 0.85
        out["belly"] = (1 - neck) * ahead
        out["hips"] = (1 - neck) * (1 - ahead)
        return out

    def _front(self, points):
        """1 where the skin is cream: the belly and the front of the neck."""
        s, a, _ = self.along_neck(points)
        ragged = noise(s * 1.0, np.sign(a) * 3.0, s * 0 + 0.5, 26, self.seed + 90) * 0.13 + noise(*points.T, 30, self.seed + 91) * 0.05
        neck = smoothstep(0.70, 0.84, np.cos(a) + ragged) * smoothstep(self.length * 1.01, self.length * 0.90, s)
        x, h = points[:, 0] / self.size, points[:, 2] - self.up
        wide = (np.interp(h, [0.33, 0.37, 0.46, 0.56, 0.68, 0.80, 0.90], [0.04, 0.085, 0.145, 0.150, 0.105, 0.072, 0.064])
                + noise(points[:, 1], points[:, 2], x, 16, self.seed + 92) * 0.020)
        belly = (1 - smoothstep(-0.016, 0.016, np.abs(x - 0.008) - wide)) * smoothstep(-0.02, -0.06, points[:, 1]) * smoothstep(0.31, 0.37, h)
        up = smoothstep(0.80, 0.90, h)
        return np.where(h > 0.95, neck, belly * (1 - up) + neck * up)

    def skins(self):
        """The Pieces of the body, neck, head, arms and legs."""
        s_of = lambda p: self.along_neck(p)
        spots = lambda p: smoothstep(0.15, 0.55, -np.cos(s_of(p)[1])) * smoothstep(0.02, 0.30, s_of(p)[0] / self.length)
        self.freckled = spots
        red = near((self.at["belly"], 0.16), (V(self.line[0].tolist()) + V((0, -0.1, 0.02)), 0.10))
        whole = self.clays["skin"]
        out = [Piece("Body", whole, self.skin, self.FACES["Body"], "Skin",
                     {"belly": self._front, "spots": spots,
                      "flush": lambda p: np.maximum(red(p) * 0.30, 0.55 * smoothstep(0.35, 1.0, self._rolls(*s_of(p)[:2]))),
                      "line": lambda p: smoothstep(0.35, 1.0, self._rolls(*s_of(p)[:2])) * 0.85 * smoothstep(0.03, 0.0, np.abs(s_of(p)[2])),
                      "stripes": lambda p: along(self.veins, 0.0075)(p) * 0.62,
                      "wet": lambda p: smoothstep(0.05, 0.5, noise(*p.T, 7, self.seed + 95)) * 0.8 * smoothstep(0.55, 0.9, p[:, 2] - self.up)},
                      weights=self._hold, under=self.under, fine=self.detail)]
        return out + [part(self.under) for part in self.parts]

    def finish(self, name, size=2048, **options):
        up = self.up
        views = {"low": ((0.55, -1, 0.12), (0, -0.04, 0.42 + up), 1.05), "collar": ((0.5, -1, 0.05), self.neck_at(self.collar)[0], 0.55)}
        views.update(options.pop("more_views", {}))
        self.pieces = self.skins() + self.pieces
        super().finish(name, size, more_views=views, **options)
