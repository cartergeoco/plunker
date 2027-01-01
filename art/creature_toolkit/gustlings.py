"""The Gustlings, mangy people from Blusteria, where a storm has blown from the same side since the beginning of time.
A head that is too large on a scrawny, hunched body with sticks for arms and legs. The wind comes from their right (-X) and has pulled the lips
off their gums and one eye nearly out of its socket, and everything loose on them streams to their left (+X). See docs/creatures/SPECIES.md.

    from gustlings import *
    who = Gustling(height=1.45, legs=0.5, seed=3)
    who.spot(x, y, z)                 # a place on the body: metres for a height of 1.4 m, upright, from the ground between the feet
    who.up(x, y, z)                   # the same, but z counts from the lower end of the trunk, which is 0.84 high with the head
    who.on_face(x, y, z)              # from the middle of the face: x to the lee side, -y ahead, z up
    who.clays["bare"], who.at["crown"], who.furs["raw"], who.skin("MadeUp", stripes="#e0407f")
"""
from creature import *

WIND = V((1, 0, 0.15))
TONE, TIPS, FACE, FLUSH, TEAL = "#5a2f9e", "#d3a9cf", "#ecd569", "#dc4f5e", "#1e9c94"      # bruised purple, sickly yellow, teal
# raw flesh, what creases look like, and what flies out of the nose
RAW, BRUISE, SNOT = "#dd7480", "#6e3556", "#c3cf4a"


# ------------------------------------------------------------- what the wind does

def streamer(start, length, thick, droop=0.1, wave=0.03, seed=0, steps=9, tip=0.35):
    """Points (x, y, z, radius) of something soft that flies in the wind: scarf ends, hair, strings.
    droop: how far its end hangs down, as a part of its length. wave: how far it swings, in metres. tip: how thick its end is."""
    a, b = np.random.default_rng(seed).uniform(0, math.tau, 2)
    out = []
    for t in np.linspace(0, 1, steps):
        p = V(start) + WIND * length * t
        p.z += wave * math.sin(a + t * 7.5) * t ** 0.7 - droop * length * t * t
        p.y += wave * 1.2 * math.sin(b + t * 6.0) * t
        out.append((*p, thick * (1 - (1 - tip) * t ** 1.6)))
    return out


def ribbon(clay, line, across, thick, melt=0.003, lanes=7):
    """A flat band along points (x, y, z, half its width). across: the direction of its width, or a list with one for each point."""
    line = [np.array(p, "f4") for p in line]
    sides = across if isinstance(across, list) else [across] * len(line)
    for w in np.linspace(-1, 1, lanes):
        r = thick * (1 - 0.35 * abs(w) ** 3)
        clay.add(rope([(*(p[:3] + np.array(V(s).normalized(), "f4") * p[3] * w), r) for p, s in zip(line, sides)], 0, 3), melt if w > -1 else 0)
    return clay


def _lock(clay, tone, line, melt):
    """One tuft along points (x, y, z, radius). tone keeps for each cube how far it is on the way to the tip."""
    pts = np.array(line, "f4")
    fat = float(pts[:, 3].max())
    window = clay._window(pts[:, :3].min(0) - fat, pts[:, :3].max(0) + fat, max(melt * 2, clay.voxel * 3))
    if any(w.stop <= w.start for w in window):
        return
    x, y, z = clay.grid(window)
    best, at = None, None
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        ab = b[:3] - a[:3]
        t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1] + (z - a[2]) * ab[2]) / max(float(ab @ ab), 1e-9), 0, 1)
        d = np.sqrt((x - a[0] - ab[0] * t) ** 2 + (y - a[1] - ab[1] * t) ** 2 + (z - a[2] - ab[2] * t) ** 2) - (a[3] + (b[3] - a[3]) * t)
        way = (i + t) / (len(pts) - 1)
        if best is None:
            best, at = d, way
        else:
            closer = d < best
            best, at = np.where(closer, d, best), np.where(closer, way, at)
    old = clay.d[window]
    if tone is not None:
        tone.d[window] = np.where(best < old, at, tone.d[window])
    clay.d[window] = sculpt._melt(old, best, melt)


def _profile(t):
    return np.interp(t, [0, 0.25, 0.55, 0.8, 1.0], [0.75, 1.0, 0.86, 0.50, 0.07])


def blown(bare, root, length, lift=0.2, droop=0.0, steps=6, swirl=0.35, seed=0):
    """The way a tuft takes from a point on a clay: along the surface where the wind presses it on, and off into the air behind."""
    w, p, out = WIND.normalized(), V(root), [V(root)]
    shape = np.random.default_rng(9).uniform(0, 50, 3)                            # the same gusts for all neighbours
    for k in range(steps):
        n = outward(bare, p)
        into = w.dot(n)
        way = (w - n * into).normalized() if into < 0 else w.copy()
        way += n * lift * (0.4 + k / steps) + V((0, 0, -droop * k / steps))
        q = np.array(p, "f4") + shape
        way += V([float(noise(*[np.array([c]) for c in q + 7 * i], 5.0, seed + i)[0]) for i in range(3)]) * swirl
        p = p + way.normalized() * length / steps
        out.append(p)
    return out


def clump(clay, tone, bare, root, length, thick, rng, melt=0.012, strands=3, **more):
    """A few tufts that start side by side and end in nearly the same point."""
    main = blown(bare, root, length, **more)
    first = (main[1] - main[0]).normalized()
    side = first.cross(outward(bare, root))
    side = side.normalized() if side.length > 1e-3 else V((0, 1, 0))
    for k in range(strands):
        off = 0.0 if k == 0 else thick * rng.uniform(0.9, 1.7) * (1 if k % 2 else -1)
        less = 1.0 if k == 0 else rng.uniform(0.55, 0.9)
        r = thick * (1.0 if k == 0 else rng.uniform(0.55, 0.8))
        line = [main[0].lerp(p, less) + side * off * (1 - 0.65 * t) for t, p in zip(np.linspace(0, 1, len(main)), main)]
        _lock(clay, tone, [(*p, r * float(_profile(t))) for t, p in zip(np.linspace(0, 1, len(line)), line)], melt)


def _tone(clay):
    new = clay.blank()
    new.d = np.zeros(clay.count, "f4")
    return new


def tip_mask(tone, start=0.35, stop=0.95):
    """Mask "tips" for a clay with tufts."""
    return lambda p: smoothstep(start, stop, tone.distance(p))


def _strands(x, y, z, centre, scale, seed):
    """Lines that run with the wind, from the windy side round the body."""
    w = WIND.normalized()
    x, y, z = x - centre[0], y - centre[1], z - centre[2]
    way = x * w.x + y * w.y + z * w.z
    x, y, z = x - way * w.x, y - way * w.y, z - way * w.z
    far = np.sqrt(x * x + y * y + z * z) + 1e-4
    return noise(y / far * 0.3, z / far * 0.3, way * 0.13, scale, seed)


def comb(clay, centre, amount=0.004, scale=70, seed=5, band=0.03):
    """Carves the lines of the hair into a clay, only near its surface."""
    at = np.nonzero(np.abs(clay.d) < band)
    p = [clay.low[i] + at[i].astype("f4") * clay.voxel for i in range(3)]
    n = _strands(*p, centre, scale, seed)
    clay.d[at] += (np.exp(-(n / 0.20) ** 2) - 0.25 - 0.5 * np.abs(n)) * amount
    return clay


def _veins(p, way, scale, seed):
    """Thin lines that wander along a direction."""
    way = np.array(V(way).normalized(), "f4")
    p = p - (p @ way)[:, None] * way * 0.72
    return np.exp(-(fbm(*p.T, scale, 2, seed) / 0.045) ** 2)


def valleys(centre, scale=70, seed=5):
    """Mask that darkens the lines that comb() carves."""
    return lambda p: np.exp(-(_strands(*p.T, centre, scale, seed) / 0.16) ** 2)


def apart(clay, other, gap=0.0, melt=0.0):
    """Takes another clay away that has a block of its own. gap below 0 leaves so much of the overlap."""
    window = clay._window(other.low, other.low + other.voxel * (other.count - 1), 0)
    part = clay.d[window]
    at = np.nonzero(part < clay.voxel * 2)
    if len(at[0]):
        base = [clay.low[i] + (at[i] + window[i].start).astype("f4") * clay.voxel for i in range(3)]
        part[at] = -sculpt._melt(-part[at], other.distance(np.stack(base, 1)).astype("f4") - gap, melt)
    return clay


def join(clay, other):
    """Puts another clay on that has a block of its own."""
    window = clay._window(other.low, other.low + other.voxel * (other.count - 1), 0)
    x, y, z = clay.grid(window)
    shape = np.broadcast_shapes(x.shape, y.shape, z.shape)
    points = np.stack([np.broadcast_to(a, shape).ravel() for a in (x, y, z)], 1)
    clay.d[window] = np.minimum(clay.d[window], other.distance(points).reshape(shape).astype("f4"))
    return clay


def knee(a, c, upper, lower, pole):
    """Where the joint between two bones is, and where the end comes to lie."""
    a, way = V(a), V(c) - V(a)
    far = min(way.length, (upper + lower) * 0.985)
    way.normalize()
    cos = (upper * upper + far * far - lower * lower) / (2 * upper * far)
    side = V(pole) - way * way.dot(V(pole))
    return a + way * upper * cos + side.normalized() * upper * math.sqrt(max(0, 1 - cos * cos)), a + way * far


# ------------------------------------------------------------------------- the body

class Gustling(Being):
    """height: to the top of the head (without legs: of the ball). girth: 0.85 is slim. lean: degrees into the wind. tufts, tuft: how many, and how long.
    eyes, lids: right and left. lids: height of the edge, -1 shut, 1 wide open. legs: 0 leaves them out. base: where it stands.
    hands: where the right and the left hand are, in the measure of spot(), or None. grip: 0 open hand, 1 fist, for each.
    palms: where each palm faces. boots=False: no boots, for boots of your own at who.at["foot.R"].
    iris_size, pupil_size: right and left, in degrees. brow_color, brow_long: the brows, and how much longer they are. lid_color: eyelids.
    paint: (colour, function of points -> 0..1) for lipstick or dirt on the face. bald: function of points -> 0..1, 1 where clothes lie and no
    tufts grow. ears: True, False, ".R" or ".L". ear_back: how far behind the crown the right ear lies. flags: how many of the longest tufts.
    third: size of the small eye on the windy side of the forehead, 0 for none. mange: how much of the fur is gone.
    cheeks: windy side and lee side, 0 as the wind leaves them, 1 a round ball full of air.
    shape: {"body", "face", "arm.R" or "arm.L": function of (who, clay, bare)} to cut or add something right before the Piece is made."""

    backdrop = "#8fa7a0"

    def __init__(self, height=1.4, girth=1.0, lean=15, tufts=300, tuft=(0.10, 0.24), eyes=(0.055, 0.09), lids=(0.05, 0.9), legs=0.36,
                 tone=TONE, tips=TIPS, seed=1, arms=True, ears=True, base=(0, 0, 0), hands=(None, None), grip=(0.3, 0.15), palms=(None, None),
                 boots=True, iris="#e8812a", iris_size=(19, 16), pupil_size=(10, 6.5), boot_color="#5a4338", third=0.036, brow_color=None, brow_long=1.0,
                 lid_color="#efbd62", paint=None, bald=None, ear_back=0.0, flags=16, shape=None, cheeks=(0, 0), mange=0.45):
        super().__init__()
        self.s = s = height / (1.4 if legs else 0.93)
        self.f = s ** 0.68
        self.base, self.girth, self.lean, self.legs, self.seed = V(base), girth, lean, legs, seed
        self.tilt = Matrix.Rotation(math.radians(-lean), 3, "Y")
        self.face_tilt = Matrix.Rotation(math.radians(-lean * 0.55), 3, "Y")
        self.low = legs + 0.07 if legs else 0.03                                 # where the trunk begins
        self.bald, self.paint, self.pupils, self.brows, self.shape = bald, paint, (iris_size, pupil_size), brow_long, shape or {}
        self.ear_sides, self.ear_back = (".R", ".L") if ears is True else (ears,), ear_back
        self.furs = self._materials(tone, tips, brow_color, lid_color)
        self.middle = self.up(0, 0, 0.42)
        self.third, self.mange, self.loose = third, mange, {}                     # loose: what hangs, {name of its bones: points}
        self._face(eyes, lids, iris, cheeks)
        self._fur(tufts, tuft, legs, flags)
        if arms:
            self._arms(hands, grip, palms)
        if ears:
            self._ears()
        if legs and boots:
            self._boots(boot_color)
        self._bones(legs, arms)
        self.face = (self.on_face(0.07, 0, -0.01), 0.74 * self.f)

    # places

    def spot(self, x, y, z):
        """A place in the measure of the body: metres for a height of 1.4 m, upright, from the ground between the feet."""
        return self.base + self.tilt @ V((x, y, z)) * self.s

    def up(self, x, y, z):
        """Like spot(), but z counts from the lower end of the trunk, which is 0.84 high with the head."""
        return self.spot(x, y, z + self.low)

    def on_face(self, x, y, z):
        return self.up(0.045, -0.225 * self.girth, 0.545) + self.face_tilt @ V((x, y, z)) * self.f

    def _ball(self, c, r, rot=(0, 0, 0)):
        """A ball in the measure of the face."""
        return ball(self.on_face(*c), tuple(v * self.f for v in r), (rot[0], rot[1] - self.lean * 0.55, rot[2]))

    def _rope(self, line, steps=4):
        return rope([(*self.on_face(*p[:3]), p[3] * self.f) for p in line], 0, steps)

    def _block(self, points, pad, voxel):
        pts = np.array([tuple(p)[:3] for p in points], "f4")
        return Clay(pts.min(0) - pad, pts.max(0) + pad, voxel)

    def _corners(self, low, high):
        """The corners of a box in the measure of the face."""
        return [self.on_face(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]

    def _materials(self, tone, tips, brow, lid_color):
        own = tone != TONE
        light, dark = (shift(tone, 0.35) if own else "#9a63cf"), (shift(tone, -0.5) if own else "#1e0d40")
        fur = dict(color=tone, light=light, dark=dark, stripes=shift(tone, 0.16), tips=tips, flush="#c23c50", belly=RAW, spots="#e9d98a", spot_size=0.022,
                   rough=0.50, contrast=1.2,
                   pores=0.0006)
        return {"fur": hide("Fur", dab=26, **fur), "arm": hide("ArmFur", dab=30, **fur), "skin": self.skin(stripes=self.paint[0] if self.paint else None),
                "lid": flesh("LidSkin", lid_color, light=shift(lid_color, 0.3), dark=BRUISE, flush="#d8404e", rough=0.22, dab=40, contrast=1.3),
                "raw": flesh("Raw", "#cf5468", light="#f0a09c", dark="#5c1c38", flush="#a81f3a", rough=0.14, dab=44, contrast=1.4, pores=0.0004),
                "teal": flesh("Teal", TEAL, light="#62d0c0", dark="#0c4a54", flush="#e8745a", rough=0.16, dab=36, contrast=1.3),
                "slime": flesh("Slime", SNOT, light="#eef2a4", dark="#7f8a24", flush=SNOT, rough=0.08, dab=24, contrast=0.9, pores=0.0001),
                "brow": hide("BrowFur", brow or shift(tone, -0.25), light=shift(brow or tone, 0.1), dark=shift(brow or tone, -0.55),
                             stripes=shift(brow or tone, 0.15 if brow else -0.05),
                             tips=shift(brow, 0.4) if brow else tips, rough=0.55, dab=40),
                "teeth": flesh("Teeth", "#dcc270", light="#f6ebb8", dark="#7c5a20", flush="#8a5a2a", rough=0.18, dab=60, contrast=1.3, pores=0.0001)}

    def skin(self, name="FaceSkin", **more):
        """The skin of the face. more: other colours for it, such as stripes= for lipstick."""
        return hide(name, FACE, **{**dict(light="#faf0a8", dark=BRUISE, flush=FLUSH, belly=TEAL, spots="#a4517a", spot_size=0.030, rough=0.24, dab=32,
                                          contrast=1.35, pores=0.0007), **more})

    # the face: pressed flat on the windy side, blown out of shape on the other

    def mouth(self, x):
        """Height of the middle of the mouth, and half of how far it is open, at x in the measure of the face."""
        xs, high = (-0.100, -0.05, 0.0, 0.06, 0.12, 0.18, 0.232), (-0.130, -0.126, -0.122, -0.114, -0.101, -0.084, -0.064)
        return float(np.interp(x, xs, high)), float(np.interp(x, xs, (0.005, 0.014, 0.028, 0.043, 0.056, 0.061, 0.036)))

    def _face(self, eyes, lids, iris, cheeks):
        f, F, skin = self.f, self.on_face, self.furs["skin"]
        clay = self._block(self._corners((-0.29, -0.26, -0.28), (0.43, 0.20, 0.27)), 0.03 * f, 0.003 * f ** 0.8)
        clay.add(self._ball((0.0, 0.06, 0.03), (0.235, 0.15, 0.20)))
        clay.add(self._ball((0.075, -0.030, -0.100), (0.175, 0.105, 0.090)), 0.06 * f)                     # the muzzle
        clay.add(self._ball((0.055, -0.045, -0.178), (0.115, 0.075, 0.045)), 0.04 * f)                     # the chin
        clay.add(self._ball((0.262, -0.030, -0.028), (0.100, 0.062, 0.084), (0, -18, 0)), 0.05 * f)          # the cheek is a sail
        clay.add(self._ball((0.338, 0.000, -0.020), (0.088, 0.024, 0.074), (0, -16, 14)), 0.045 * f)         # and its hem flaps behind it
        clay.add(self._ball((-0.10, -0.045, -0.02), (0.09, 0.06, 0.07)), 0.05 * f)                         # the cheek under the wind
        clay.add(self._ball((-0.055, -0.020, -0.140), (0.095, 0.090, 0.075)), 0.05 * f)
        for full, c, r in ((cheeks[0], (-0.150, -0.045, -0.075), 0.100), (cheeks[1], (0.222, -0.045, -0.050), 0.130)):
            if full:
                clay.add(self._ball(c, (r * full, r * 0.9 * full, r * full)), 0.05 * f)
        place = {".R": (V((-0.128, -0.070, 0.070)), eyes[0]), ".L": (V((0.062, -0.100, 0.100)), eyes[1])}
        balls = {side: (F(*c), r * f) for side, (c, r) in place.items()}
        for side, (c, r) in place.items():
            clay.add(self._ball(c + V((0, 0.035, 0)), (r + 0.016,) * 3), 0.03 * f)
            for k in range(2 if side == ".L" else 3):                                                       # bags
                arc = [(c.x + math.cos(a) * (r + 0.006 + 0.012 * k), c.y - 0.028 + 0.014 * k + 0.030 * abs(math.cos(a)),
                        c.z + math.sin(a) * (r + 0.010 + 0.012 * k), 0.012 - 0.002 * k) for a in np.linspace(math.pi + 0.3, math.tau - 0.3, 9)]
                clay.add(self._rope(arc, 3), 0.012 * f)
        xs = np.linspace(-0.098, 0.230, 17)
        ahead = lambda x, z: np.array(self._front(clay, x, z))
        rims = {way: [(*(self.face_back(ahead(x, self.mouth(x)[0] + way * (self.mouth(x)[1] + 0.013)))), 0.0115 + 0.006 * smoothstep(0.02, 0.2, x))
                      for x in xs] for way in (1, -1)}
        inside = clay.blank()
        for x in np.linspace(-0.095, 0.226, 44):
            z, h = self.mouth(x)
            inside.add(self._ball((x, -0.075, z), (0.012, 0.105, h)), 0.004 * f)
        for way, line in rims.items():                                                                       # lips, flapping at their end
            wavy = [(x, y - 0.004 - 0.006 * max(0, x) * 10 * math.sin(x * 62 + way), z + 0.006 * smoothstep(0.05, 0.2, x) * math.sin(x * 75 + way), r)
                    for x, y, z, r in line]
            clay.add(self._rope(wavy, 3), 0.014 * f)
        clay.without(inside, 0, 0.006 * f)
        for side, (c, r) in balls.items():
            clay.cut(ball(c, r * 1.025), 0.004 * f)
        x, y, z = clay.grid()                                                                                # the skin runs in waves with the wind
        q = [x - F(0, 0, 0).x, y - F(0, 0, 0).y, z - F(0, 0, 0).z]
        lee = smoothstep(0.12 * f, 0.25 * f, q[0]) * (1 - smoothstep(0.04 * f, 0.12 * f, q[2]))
        clay.d = clay.d + np.sin(q[0] / f * 105 + 9 * q[2] / f + 1.6 * noise(x, y, z, 14 / f, 3)) * 0.0062 * f * lee * (1 - 0.8 * cheeks[1])
        clay.uneven(13 / f, 0.005 * f, self.seed + 7)
        lines = [[(-0.19, -0.09, 0.062 + 0.030 * k), (-0.21, -0.06, 0.066 + 0.050 * k), (-0.235, 0.0, 0.07 + 0.07 * k)] for k in (-1, 0, 1)]
        lines += [[(-0.10, -0.1, 0.150 + 0.022 * k), (-0.02, -0.1, 0.190 + 0.016 * k), (0.07, -0.1, 0.212 + 0.014 * k),
                   (0.16, -0.08, 0.195 + 0.012 * k)] for k in range(2)]
        lines += [[(-0.085, -0.15, -0.015), (-0.115, -0.13, -0.065), (-0.125, -0.10, -0.120), (-0.10, -0.08, -0.175)]]
        lines += [[(-0.185, -0.1, 0.02 - 0.03 * k), (-0.15, -0.1, -0.005 - 0.035 * k), (-0.135, -0.1, -0.03 - 0.045 * k)] for k in range(3)]
        if self.third:
            place["3"] = (V((-0.140, -0.016, 0.172)), self.third)
            balls["3"] = (F(*place["3"][0]), self.third * f)
            clay.add(self._ball(place["3"][0] + V((0, 0.012, 0)), (self.third + 0.013,) * 3), 0.022 * f)
            clay.cut(ball(balls["3"][0], balls["3"][1] * 1.025), 0.003 * f)
        q = lambda p, c: np.linalg.norm(p - np.array(c, "f4"), axis=1)
        open_ = lambda p: np.min([smoothstep(r * 1.25, r * 1.45, q(p, c)) for c, r in balls.values()], 0) * smoothstep(0.014 * f, 0.022 * f,
                                                                                                                       inside.distance(p))
        self.warts = scatter(clay, 34, self.seed + 21, lambda p: open_(p) * (p[:, 1] < F(0, 0.03, 0).y), 0.026 * f)
        clay.warts(self.warts, (0.0032 * f, 0.0100 * f), 4, 0.5)
        veins = [[(0.172, -0.08, 0.165), (0.190, -0.08, 0.110), (0.180, -0.08, 0.060), (0.205, -0.08, 0.030)],
                 [(0.188, -0.08, 0.105), (0.220, -0.06, 0.120), (0.232, -0.04, 0.150)],
                 [(-0.050, -0.1, 0.180), (-0.015, -0.1, 0.215), (0.030, -0.1, 0.208), (0.060, -0.1, 0.228), (0.110, -0.1, 0.215)],
                 [(-0.07, -0.1, -0.165), (-0.02, -0.1, -0.190), (0.04, -0.1, -0.180)],
                 [(-0.16, -0.1, -0.02), (-0.150, -0.1, -0.06), (-0.165, -0.1, -0.10)]]
        veins = [onto_near(clay, [F(*p) for p in line], F(0.02, 0.10, 0.0), 0.5 * f) for line in veins]
        for line in veins:
            clay.add(rope([(*p, 0.0042 * f) for p in line], 0, 1), 0.006 * f)
        laid = [onto_near(clay, [F(*p) for p in line], F(0.02, 0.10, 0.0), 0.5 * f) for line in lines]
        clay.carve(laid, 0.0024 * f, 0.010 * f)
        self.shape.get("face", lambda *_: None)(self, clay, clay)
        fine = clay.copy().folds(70 / f, 0.0010 * f, 21, (1.5, 1, 0.7), 0.24)
        in_mouth = lambda p: 1 - smoothstep(0.0, 0.010 * f, inside.distance(p))
        deep = lambda p: in_mouth(p) * smoothstep(0.02 * f, 0.075 * f, (p - np.array(F(0, -0.13, 0)))[:, 1])
        sore = near(*[(c, r * 1.5) for c, r in balls.values()], *[(p, 0.014 * f) for p in self.warts[::2]])
        rosy = lambda p: np.maximum(sore(p), blush(p))
        blush = near((F(0.27, -0.06, -0.03), 0.13 * f), (F(-0.13, -0.10, -0.02), 0.07 * f), (F(0.05, -0.11, -0.19), 0.06 * f),
                     (F(-0.13, -0.1, 0.15), 0.06 * f),
                    *[(F(*p[:3]), 0.024 * f) for p in rims[1] + rims[-1]])
        self.clays["face"], self.inside = clay, inside
        self.add(Piece("Face", clay, skin, 3400, "Skin", {"flush": lambda p: rosy(p) * 0.85 * (1 - in_mouth(p)), "belly": in_mouth,
                                                           "line": lambda p: np.maximum(along(laid, 0.005 * f)(p) * 0.6, along(veins, 0.007 * f)(p) * 0.38),
                                                           "deep": deep,
                                                           "spots": lambda p: 0.75 * smoothstep(0.02 * f, 0.16 * f,
                                                                                                np.abs((p - np.array(F(0.04, 0, -0.02)))[:, 0])),
                                                           "wet": in_mouth}, fine=fine, weights=self._face_weights, thin=True))
        self.eyes, self.open = balls, {}
        for side, (c, r) in balls.items():
            way = {".R": (0.10, -1, 0.02), ".L": (-0.04, -1, 0.0), "3": (-0.20, -1, 0.10)}[side]
            i, wide = (0 if side == ".R" else 1), {".R": lids[0], ".L": lids[1], "3": 0.30}[side]
            ball_, bone = eye(side, c, r, white="#efe2ae", vein="#b3202c", iris=iris if side != "3" else "#8fb52e", look=way,
                              iris_size=26 if side == "3" else self.pupils[0][i], pupil_size=12 if side == "3" else self.pupils[1][i],
                              slit=2.6 if side == "3" else 1)
            turned = np.degrees(np.arccos(np.clip((ball_[0]._points - np.array(c, "f4")) @ np.array(V(way).normalized(), "f4") / r, -1, 1)))
            ball_[0]._write("back", smoothstep(18, 66, turned))                                             # bloodshot nearly to the iris
            self.add((ball_, bone), self._lid(side, c, r, wide if wide < 0.5 else wide - 0.22, (-0.34 if side == ".L" else -0.16, -0.22), 0.16),
                     self._lid(side, c, r, -0.38 - 0.44 * wide, (0.30 if side == ".L" else 0.10, -0.10), 0.20 if side == ".L" else 0.16, True))
            self.open[side] = wide
        nose = self._block(self._corners((-0.12, -0.27, -0.10), (0.13, -0.04, 0.09)), 0.01, 0.0024 * f)
        nose.add(self._rope([(-0.055, -0.075, 0.030, 0.034), (-0.050, -0.135, 0.018, 0.036), (-0.018, -0.182, -0.004, 0.043), (0.034, -0.196, -0.020, 0.050)]))
        nose.add(self._ball((0.046, -0.196, -0.024), (0.056, 0.050, 0.050)), 0.02 * f)
        for z in (-0.016, 0.018):
            nose.cut(self._ball((0.094, -0.206 , -0.030 + z), (0.016, 0.012, 0.008), (0, -20, 0)), 0.008 * f)
        nose.uneven(20 / f, 0.006 * f, 3).folds(45 / f, 0.0016 * f, 4, (1.4, 1, 1), 0.3)
        self.add(Piece("Nose", nose, self.furs["teal"], 320, "Skin", {"flush": near((F(0.07, -0.22, -0.01), 0.05 * f))}, bone="head"))
        for name, way, xs_, tall, bone in (("TeethUp", 1, (-0.040, -0.008, 0.022, 0.050, 0.086, 0.112, 0.150, 0.184), 0.042, "head"),
                                          # the lips are gone from them
                                          ("TeethLow", -1, (-0.022, 0.012, 0.052, 0.078, 0.122, 0.150, 0.186), 0.032, "jaw")):
            row = [F(*(self.face_back(ahead_in(self, clay, x, way)) + V((0, 0.028, -0.006 * way)))) for x in xs_]
            teeth = teeth_row(row, tall * f, 0.0120 * f, 15 + way, 0.55, way > 0, 0.0017 * f, 0.55)
            # joined in the gum, or all but one are lost
            teeth.add(rope([(*(p + V((0, 0.004, -0.008 * way)) * f), 0.0070 * f) for p in row], 0, 3), 0.002 * f)
            self.add(Piece(name, teeth, self.furs["teeth"], 380, "Skin",
                           {"flush": near(*[(p, 0.020 * f) for p in row])}, bone=bone))
            gum = self._block(row, 0.05 * f, 0.0022 * f)
            ends = [F(*(self.face_back(ahead_in(self, clay, x, way)) + V((0, 0.032, -0.016 * way)))) for x in np.linspace(-0.055, 0.196, 9)]
            gum.add(rope([(*p, (0.0130 + 0.006 * (k % 2)) * f) for k, p in enumerate(ends)], 0, 4))
            for p in row:
                gum.add(ball(p + V((0, -0.004, -0.006 * way)) * f, 0.0125 * f), 0.006 * f)
            gum.uneven(40 / f, 0.004 * f, 3)
            self.add(Piece(name + "Gum", gum, self.furs["raw"], 260, "Skin", {"wet": lambda p: np.ones(len(p))}, bone=bone))
        slime = self._block([F(0.05, -0.26, -0.16), F(0.42, -0.08, 0.06)], 0.05 * f, 0.0020 * f)                                # snot, blown to the lee side
        for k, (y, z, far, thick) in enumerate(((-0.200, -0.050, 0.27, 0.0085), (-0.206, -0.014, 0.17, 0.0065))):
            line = streamer(F(0.090, y, z), far * f, thick * f, 0.20 - 0.25 * k, 0.014 * f, 4 + k, 10, 0.30)
            slime.add(rope([(*p[:3], p[3] * (0.75 + 0.55 * max(0, math.sin(i * 1.9 + k)))) for i, p in enumerate(line)], 0, 3), 0.004 * f)
            slime.add(ball(line[-1][:3], (0.0155 * f, 0.0110 * f, 0.0115 * f)), 0.008 * f)
        slime.add(limb(F(0.088, -0.200, -0.050), 0.012 * f, F(0.090, -0.206, -0.014), 0.010 * f), 0.008 * f)
        self.add(Piece("Snot", slime, self.furs["slime"], 240, "Skin", {"wet": lambda p: np.ones(len(p))}, only=["snot1", "snot2"], thin=True))
        lip = F(*(self.face_back(ahead_in(self, clay, 0.170, -1)) + V((0, -0.006, 0.010))))
        spit = self._block([lip, lip + V((0.36, 0, -0.20)) * f, lip + V((0, 0, 0.14)) * f], 0.05 * f, 0.0020 * f)
        self.loose["snot"] = [F(0.088, -0.203, -0.032), F(0.190, -0.205, -0.030), F(0.350, -0.200, -0.030)]
        for k, (far, droop) in enumerate(((0.30, 0.55), (0.18, 0.95))):
            line = streamer(lip + V((-0.03 * k, 0, -0.004)) * f, far * f, 0.0075 * f, droop, 0.014 * f, 11 + k, 10, 0.25)
            spit.add(rope(line, 0, 3), 0.004 * f).add(ball(line[-1][:3], (0.0140 * f, 0.0100 * f, 0.0105 * f)), 0.008 * f)
        top = F(*(self.face_back(ahead_in(self, clay, 0.150, 1)) + V((0, 0.002, -0.006))))
        spit.add(rope([(*lip, 0.0100 * f), (*lip.lerp(top, 0.35), 0.0034 * f), (*lip.lerp(top, 0.7), 0.0030 * f), (*top, 0.0090 * f)], 0, 4), 0.004 * f)
        spit.add(limb(lip, 0.010 * f, lip + V((-0.045, 0, -0.008)) * f, 0.007 * f), 0.006 * f)
        self.add(Piece("Drool", spit, flesh("Drool", "#dfe6b4", light="#fbfde6", dark="#a9b56c", flush="#dfe6b4", rough=0.06, dab=20, contrast=0.6,
                                            pores=0.0001), 240, "Skin", only=["drool1", "drool2"], thin=True))
        self.loose["drool"] = [lip, lip + V((0.12, 0, -0.01)) * f, lip + V((0.30, 0, -0.12)) * f]
        c, r = place[".L"]
        trail = onto_near(clay, [F(c.x + r * 0.98, c.y - 0.01, c.z - 0.045), F(c.x + r + 0.040, -0.08, c.z - 0.030), F(c.x + r + 0.085, -0.05, c.z - 0.006)],
                          F(0.05, 0.10, 0.02), 0.5 * f)
        end = trail[-1] + np.array(WIND * 0.060 * f, "f4") + np.array((0, -0.012 * f, 0))
        self.loose["tear"] = [V(trail[0]), V(end)]
        drops = self._block([*trail, end], 0.03 * f, 0.0016 * f)
        drops.add(rope([(*trail[0], 0.0060 * f), (*trail[len(trail) // 2], 0.0034 * f), (*trail[-1], 0.0030 * f),
                        (*(V(trail[-1]).lerp(V(end), 0.6)), 0.0050 * f), (*end, 0.0130 * f)], 0, 5))
        self.add(Piece("Tear", drops, flesh("Tear", "#b9dbe0", light="#eafaff", dark="#6fa3b4", flush="#b9dbe0", rough=0.10, dab=20, pores=0.0001), 130, "Eye",
                       bone="tear"))
        line = [(0.05, -0.050, -0.128, 0.030), (0.13, -0.085, -0.112, 0.034), (0.205, -0.105, -0.088, 0.034), (0.275, -0.112, -0.070, 0.033),
                (0.335, -0.100, -0.092, 0.035),
                (0.395, -0.090, -0.072, 0.033), (0.450, -0.095, -0.040, 0.018)]
        turns = [(0, -1, 0.15), (0, -1, 0.3), (0, -0.8, 0.6), (0, -0.55, 0.85), (0.1, -0.3, 1), (0, -0.6, 0.8), (0, -0.8, 0.5)]
        tongue = self._block([F(*p[:3]) for p in line], 0.055 * f, 0.0024 * f)
        ribbon(tongue, [(*F(*p[:3]), p[3] * f) for p in line], turns, 0.0095 * f, 0.004 * f)
        tongue.cut(rope([(*(F(*p[:3]) + V(t).normalized() * 0.2 * p[3] * f + V((0, -0.010 * f, 0.004 * f))), 0.002 * f) for p,
                         t in zip(line[1:-1], turns[1:-1])], 0, 4), 0.006 * f)
        self.add(Piece("Tongue", tongue, self.furs["teal"], 420, "Skin", {"wet": lambda p: np.ones(len(p)) * 0.6, "flush": near((F(*line[-1][:3]), 0.07 * f))},
                       only=["tongue1", "tongue2", "tongue3"], thin=True))
        self.tongue = [F(*p[:3]) for p in line]
        rng = np.random.default_rng(self.seed + 3)
        for side, (c, r) in [(k, v) for k, v in place.items() if len(k) > 1]:                                  # brows
            many, long_ = (8, 0.15 * self.brows) if side == ".R" else (11, 0.22 * self.brows)
            top = [c + V((math.cos(a) * (r + 0.020), -0.012, math.sin(a) * (r + 0.022))) for a in np.linspace(2.55, 0.75, many)]
            brow = self._block([F(*p) for p in top] + [F(top[-1].x + long_ * 1.3, -0.05, top[-1].z + 0.10 + long_ * 0.5)], 0.07 * f, 0.003 * f)
            tone_ = _tone(brow)
            for i, p in enumerate(top):
                length = long_ * f * rng.uniform(0.7, 1.2) * (0.70 + 0.40 * i / many)
                rise = rng.uniform(0.15, 0.80)
                hair = [V(q[:3]) + V((0, 0.02 * t, rise * length * t * (1 - 0.5 * t))) for t, q in zip(np.linspace(0, 1, 7),
                                                                                                       streamer(F(*p), length, 0.01, 0.10, 0.014 * f, i, 7))]
                _lock(brow, tone_, [(*q, 0.0115 * f * float(_profile(t))) for t, q in zip(np.linspace(0, 1, 7), hair)], 0.0030 * f)
            self.add(Piece("Brow" + side, brow, self.furs["brow"], 320, "Skin", {"tips": tip_mask(tone_)}, bone="brow" + side, thin=True))
            self.at["brow" + side] = F(*top[many // 2])
            self.at["eye" + side] = F(*c)
        self.at.update({"nose": F(0.03, -0.20, -0.02), "mouth": F(0.10, -0.13, -0.10), "chin": F(0.055, -0.10, -0.20), "corner": F(0.235, -0.10, -0.065),
                        "jaw.R": F(-0.10, -0.06, -0.175), "jaw.L": F(0.20, -0.05, -0.130)})

    def _lid(self, side, c, r, edge, tilt, thick, lower=False):
        """A lid with a plump wet rim. edge: its height in radii, as in lid() of creature.py."""
        t, sign = r * thick, -1 if lower else 1
        up = V((-tilt[0], -tilt[1] * sign, 1)).normalized() * sign
        clay = Clay(c - V((r, r, r)) * 1.5, c + V((r, r, r)) * 1.5, r / 34)
        clay.add(ball(c, r + t))
        middle = c + V((0, 0, r * edge))
        clay.cut(half_space(middle, up), t * 0.8)
        over = (middle - c).dot(up)
        clay.add(ring(c + up * over, up, math.sqrt(max(r * r - over * over, 0)) + t * 0.55, t * 0.62, 32), t * 0.8)
        clay.cut(ball(c, r * 1.02), 0)
        clay.uneven(2.2 / r, r * 0.035, 3 + lower)
        clay.cut(ball(c, r * 1.015), 0)
        fine = clay.copy()
        for k in (0.42, 0.72, 1.0):
            fold = [c + V((math.cos(a) * math.cos(k), -math.sin(a) * math.cos(k), math.sin(k) * sign)) * (r + t * 1.04)
                    for a in np.linspace(0.3, math.pi - 0.3, 14)]
            fine.cut(rope(fold, r * 0.02, 2), r * 0.08)
        bone, flat = ("low" if lower else "lid") + side, -tilt[1] * sign
        self.at.setdefault("edges", {})[bone] = [math.degrees(math.asin(edge / math.hypot(1, flat)) + math.atan(flat)), math.degrees(math.atan(tilt[0]))]
        rim = lambda p: 1 - smoothstep(0, r * 0.2, np.abs((p - np.array(c)) @ np.array(up) - over))
        return [Piece(("Low" if lower else "Lid") + side, clay, self.furs["raw" if lower else "lid"], 280 if len(side) > 1 else 140, "Skin",
                      {"flush": rim, "wet": rim}, fine=fine, bone=bone, thin=True)], \
            {bone: Bone(c, c + V((0, -r * 1.2, 0)), "head", r)}

    def face_back(self, p):
        """From the world into the measure of the face."""
        return self.face_tilt.inverted() @ (V(p) - self.on_face(0, 0, 0)) / self.f

    def _front(self, clay, x, z):
        return V(onto_near(clay, [self.on_face(x, -1, z)] * 2, self.on_face(x, 0.05, z), 0.45 * self.f)[0])

    def _face_weights(self, p):
        q = (p - np.array(self.on_face(0, 0, 0), "f4")) @ np.array(self.face_tilt, "f4") / self.f
        mid = np.interp(q[:, 0], np.linspace(-0.1, 0.232, 12), [self.mouth(x)[0] for x in np.linspace(-0.1, 0.232, 12)])
        x, y, z = q.T
        jaw = (1 - smoothstep(-0.004, 0.004, z - mid)) * (1 - smoothstep(-0.06, 0.02, y)) * smoothstep(-0.15, -0.09, x)
        jaw = jaw * (1 - smoothstep(0.20, 0.27, x))
        cheek = smoothstep(0.19, 0.27, x) * (1 - smoothstep(0.04, 0.10, z)) * (1 - jaw)
        return {"jaw": jaw, "cheek": cheek, "head": 1 - jaw - cheek}

    # the fur: clumps of tufts, flat on the windy side, far out in the air on the other

    def _fur(self, tufts, tuft, legs, flags):
        s, g, up = self.s, self.girth, self.up
        # leaning people need larger blocks
        edge = np.array([tuple(up(x * g, y * g, z)) for x in (-0.36, 0.36) for y in (-0.40, 0.40) for z in (-0.06, 0.94)])
        low = V((min(edge[:, 0].min(), self.base.x - 0.34 * s), edge[:, 1].min(), self.base.z + 0.05 * s if legs else edge[:, 2].min() - 0.08 * s))
        high = V((edge[:, 0].max() * 0.35 + up(0.36 * g, 0, 0.35).x * 0.65 + tuft[1] * 2.1 * s, edge[:, 1].max(),
                  edge[:, 2].max() + 0.06 * s))
        bare = Clay(low, high, 0.0046 * s ** 0.8)
        rot = (0, -self.lean, 0)
        bare.add(ball(up(0.00, 0.000, 0.610), (0.285 * s * g, 0.258 * s * g, 0.240 * s), rot))                        # the head is too large for the rest
        bare.add(ball(up(0.02, 0.035, 0.350), (0.215 * s * g, 0.190 * s * g, 0.190 * s), rot), 0.10 * s)                  # ribs
        bare.add(ball(up(0.045, -0.040, 0.165), (0.225 * s * g, 0.215 * s * g, 0.165 * s), rot), 0.07 * s)                # a belly that hangs
        bare.add(ball(up(0.00, 0.03, 0.060), (0.165 * s * g, 0.140 * s * g, 0.100 * s), rot), 0.06 * s)
        bare.add(ball(up(0.120 * g, 0.150 * g, 0.480), (0.165 * s, 0.150 * s, 0.165 * s), rot), 0.07 * s)                 # a hump behind
        self.feet = {".R": self.base + V((-0.205, -0.015, 0.0)) * s, ".L": self.base + V((0.215, 0.025, 0.0)) * s}
        self.hip = {".R": up(-0.110 * g, 0, 0.06), ".L": up(0.120 * g, 0, 0.06)}
        self.knees = {}
        if legs:
            for side, foot in self.feet.items():
                ankle = foot + V((0, 0.015, 0.11)) * s
                half = (ankle - self.hip[side]).length / 2 * 1.055
                self.knees[side], _ = knee(self.hip[side], ankle, half, half, (0, -1, 0))
                joint = self.knees[side]
                bare.add(limb(self.hip[side], 0.078 * s, joint, 0.040 * s), 0.05 * s)
                bare.add(limb(joint, 0.038 * s, ankle + V((0, 0, 0.03)) * s, 0.033 * s), 0.02 * s)
                bare.add(ball(joint + V((0, -0.008, 0)) * s, (0.056 * s, 0.054 * s, 0.050 * s)), 0.02 * s)                 # knobbly knees
                bare.add(ball(joint.lerp(ankle, 0.35) + V((0, 0.014, 0)) * s, (0.043 * s, 0.045 * s, 0.075 * s)), 0.03 * s)
        for k in range(5):                                                                                            # ribs on both sides
            for side in (-1, 1):
                rib = onto_near(bare, [up(0.02 + math.sin(a) * 0.3 * side, 0.03 - math.cos(a) * 0.3,
                                          0.270 + 0.036 * k - 0.05 * (1 - math.sin(a))) for a in np.linspace(0.35, 2.3, 7)],
                                up(0.02, 0.03, 0.33), 0.4 * s)
                bare.add(rope([(*p, 0.0105 * s) for p in rib], 0, 1), 0.012 * s)
        body, tone = bare.copy(), _tone(bare)
        face, w = self.clays["face"], np.array(WIND.normalized(), "f4")
        rng = np.random.default_rng(self.seed)

        def mangy(p):
            """Where the fur has fallen out."""
            return smoothstep(0.02, 0.16, fbm(*p.T, 3.6 / s, 2, self.seed + 40) + 0.55 * (self.mange - 0.45))

        def where(p):
            free = smoothstep(0.0, 0.02 * s, face.distance(p))
            free = free * (1 - self.bald(p)) if self.bald else free
            free = free * (1 - mangy(p)) * np.where(p[:, 2] < up(0, 0, -0.02).z, 0.30, 1.0)
            return np.where((p[:, 2] < self.base.z + 0.10 * s) & bool(legs), 0, free)
        behind, air = self.middle.x + 0.16 * s * g, join(bare.copy(), face)                 # the wind also goes round the face
        fringe = lambda p: where(p) * np.exp(-((face.distance(p) - 0.014 * s) / (0.014 * s)) ** 2)
        for p in scatter(bare, 24, self.seed + 9, fringe, 0.050 * s):
            lee = float(smoothstep(-0.3, 0.5, outward(bare, p).dot(WIND)))
            clump(body, tone, air, p, (0.085 + 0.08 * lee) * s * rng.uniform(0.8, 1.2), 0.019 * s, rng, 0.010 * s, 3, lift=0.22, steps=6)
        for p in scatter(bare, flags, self.seed + 5, lambda p: where(p) * (p[:, 0] > behind) * (p[:, 2] > self.up(0, 0, 0.02).z), 0.13 * s):
            high_ = float((p[2] - self.up(0, 0, 0).z) / (0.84 * s))
            clump(body, tone, air, p, tuft[1] * s * rng.uniform(1.35, 2.0) * (1.15 - 0.5 * abs(high_ - 0.55)), 0.034 * s * rng.uniform(0.75, 1.15), rng,
                  0.016 * s, 5, lift=0.15,
                  droop=0.12, steps=8)
        roots = scatter(bare, tufts // 3, self.seed, where, 0.084 * s * (100 / max(tufts / 3, 10)) ** 0.5)
        for p in roots:
            n = outward(bare, p)
            into = float(np.array(n) @ w)
            lee = float(smoothstep(-0.25, 0.75, into))
            leg = p[2] < self.up(0, 0, 0.02).z
            length = (tuft[0] + (tuft[1] - tuft[0]) * lee) * (1 + 0.55 * lee * rng.random()) * rng.uniform(0.8, 1.15) * s * (0.6 if leg else 1)
            clump(body, tone, air, p, length * 1.15, (0.016 + 0.013 * lee) * s * rng.uniform(0.75, 1.25), rng, 0.011 * s, 4,
                  lift=0.30 + 0.05 * lee, droop=0.35 if leg else 0.1)
        comb(body, self.middle, 0.0050 * s, 62 / s, 5)
        near_skin = lambda p: 1 - smoothstep(0.004 * s, 0.012 * s, bare.distance(p))
        legs_ = lambda p: 1 - smoothstep(up(0, 0, -0.03).z, up(0, 0, 0.05).z, p[:, 2]) if legs else 0.0
        raw = lambda p: near_skin(p) * np.maximum(mangy(p), legs_(p))
        sores = scatter(bare, 70, self.seed + 31, lambda p: np.maximum(mangy(p), legs_(p) * 0.6), 0.030 * s)
        body.warts(sores, (0.0045 * s, 0.0135 * s), 6, 0.5)
        vein = lambda p: _veins(p, self.tilt @ V((0, 0, 1)), 21 / s, self.seed + 33) * raw(p)
        apart(body, self.inside, 0.010 * s, 0.004 * s)                           # no fur in the mouth
        apart(body, face, -0.008 * s, 0.004 * s)                                 # a tuft that goes through the face would come out of it again
        self.shape.get("body", lambda *_: None)(self, body, bare)
        fine = comb(body.copy(), self.middle, 0.0026 * s, 150 / s, 6)
        self.clays["bare"], self.clays["body"], self.tone = bare, body, tone
        streak = lambda p: smoothstep(0.05, 0.6, _strands(*p.T, self.middle, 62 / s, 5) * -1)
        shade = lambda p: tip_mask(tone, 0.45, 1.0)(p) * (0.20 + 0.80 * smoothstep(-0.12 * s, 0.22 * s, p[:, 0] - self.middle.x))
        self.add(Piece("Body", body, self.furs["fur"], 5500, "Skin", {"tips": shade, "stripes": streak, "belly": raw, "spots": lambda p: raw(p) * 0.5,
                                                                      "line": lambda p: np.where(raw(p) > 0.5, vein(p) * 0.45,
                                                                                                 valleys(self.middle, 62 / s, 5)(p) * 0.55),
                                                                      "flush": lambda p: near(*[(q, 0.024 * s) for q in sores])(p) * raw(p),
                                                                      "wet": lambda p: raw(p) * 0.8}, fine=fine, thin=True,
                       only=["hips", "spine", "chest", "head", "fur1", "fur2", "fur3", "fur4", "thigh.R", "thigh.L", "shin.R", "shin.L"]))
        self.at.update({"crown": up(0, 0, 0.845), "neck": up(0, 0, 0.36)})
        self.mangy, self.raw = mangy, raw
        for side, foot in self.feet.items():
            self.at["foot" + side] = foot

    def _ears(self):
        s = self.s
        ways = {".R": ([(-0.165, 0.015, 0.74, 0.026), (-0.150, 0.000, 0.845, 0.045), (-0.060, -0.015, 0.915, 0.060), (0.060, -0.010, 0.915, 0.066),
                        (0.175, 0.0, 0.925, 0.055), (0.265, 0.01, 0.965, 0.022)],
                       [(0.3, -1, 0), (0.4, -1, 0.3), (-0.2, -0.75, 0.8), (-0.1, -0.6, 0.9), (0, -0.5, 1), (0, -0.4, 1)]),
                ".L": ([(0.190, 0.03, 0.690, 0.026), (0.270, 0.02, 0.740, 0.044), (0.370, 0.01, 0.745, 0.060), (0.480, 0.02, 0.710, 0.064),
                        (0.580, 0.02, 0.715, 0.050), (0.660, 0.03, 0.755, 0.018)],
                       [(-0.3, -0.5, 1), (-0.2, -0.4, 1), (0, -0.3, 1), (0.1, -0.35, 1), (0, -0.45, 1), (-0.1, -0.5, 1)])}
        self.ears = {}
        for side in self.ear_sides:
            line, turns = ways[side]
            away = self.ear_back if side == ".R" else 0.0
            pts = [(*(self.up(p[0] * (self.girth * 0.5 + 0.5), p[1] + away, p[2] - away * 0.35)), p[3] * s) for p in line]
            ear = self._block(pts, 0.09 * s, 0.0032 * s ** 0.8)
            ribbon(ear, pts, turns, 0.0125 * s, 0.006 * s)
            hollow = [(p[0], p[1] - 0.016 * s, p[2] + 0.002 * s, p[3] * 0.52) for p in pts[1:-1]]
            groove = self._block(pts, 0.09 * s, 0.0032 * s ** 0.8)
            ribbon(groove, hollow, turns[1:-1], 0.0080 * s, 0.006 * s)
            tone = _tone(ear)
            rng = np.random.default_rng(self.seed + 11)
            for p, t in list(zip(pts, turns))[1:]:
                for way in (-1, 1):
                    edge = V(p[:3]) + V(t).normalized() * p[3] * way
                    line_ = [V(edge) + WIND * L * 0.075 * s * rng.uniform(0.8, 1.3) + V(t).normalized() * way * 0.014 * s * L for L in np.linspace(0, 1, 5)]
                    _lock(ear, tone, [(*q, 0.0135 * s * float(_profile(L))) for L, q in zip(np.linspace(0, 1, 5), line_)], 0.008 * s)
            ear.without(groove, 0, 0.010 * s)
            comb(ear, self.middle, 0.003 * s, 90 / s, 8)
            self.add(Piece("Ear" + side, ear, self.furs["arm"], 380, "Skin",
                           {"belly": lambda p, g=groove: 1 - smoothstep(0.002 * s, 0.008 * s, g.distance(p)), "tips": tip_mask(tone, 0.3, 0.9),
                            "flush": lambda p, g=groove: (1 - smoothstep(0.0, 0.004 * s, g.distance(p))) * 0.8,
                            "stripes": lambda p: smoothstep(0.05, 0.6, _strands(*p.T, self.middle, 62 / s, 5))},
                           only=["ear1" + side, "ear2" + side], thin=True))
            self.ears[side] = [V(p[:3]) for p in pts]
            self.at["ear" + side] = V(pts[0][:3])

    def _arms(self, hands, grip, palms):
        """Shoulder, elbow and wrist. The hands are where they are wanted, as far as the arms reach."""
        a = self.s ** 0.8
        default = ((-0.44, -0.20, 0.27), (0.56, -0.12, 0.43))
        self.arm, self.tips = {}, {}
        for i, side in enumerate((".R", ".L")):
            out = -1 if i == 0 else 1
            shoulder = self.up(out * 0.255 * self.girth, -0.055, 0.50)
            goal = self.spot(*hands[i]) if hands[i] else self.up(*default[i])
            elbow, wrist = knee(shoulder, goal, 0.255 * a, 0.260 * a, (out * 0.5, 0.35, -1))
            way = (wrist - elbow).normalized()
            palm = V(palms[i]) if palms[i] else V((-out * 0.3, 0.2, -1))
            palm = (palm - way * way.dot(palm)).normalized()
            across = way.cross(palm) * -out                                      # to the thumb
            h = 1.22 * a
            at = lambda along_, side_, deep: wrist + (way * along_ + across * side_ + palm * deep) * h
            clay = self._block([shoulder, elbow, wrist, at(0.24, 0, 0), at(0.1, 0.1, 0), at(0.1, 0, 0.14), at(0.1, -0.1, -0.05)], 0.09 * a, 0.0033 * a ** 0.8)
            clay.add(limb(shoulder, 0.058 * a, elbow, 0.031 * a)).add(limb(elbow, 0.030 * a, wrist, 0.026 * a), 0.02 * a)
            clay.add(ball(elbow + V((0, 0.006, -0.006)) * a, 0.043 * a), 0.018 * a)
            clay.add(ball(elbow.lerp(wrist, 0.35), 0.036 * a), 0.03 * a)
            bare, tone, rng = clay.copy(), _tone(clay), np.random.default_rng(self.seed + i)
            skin_ends = lambda p: (p - np.array(wrist)) @ np.array(way) < -0.045 * a
            for p in scatter(clay, 13, self.seed + i, lambda p: skin_ends(p) * (1.0 - self.bald(p) if self.bald else 1.0), 0.045 * a):
                lee = float(smoothstep(-0.3, 0.8, outward(bare, p).dot(WIND)))
                clump(clay, tone, bare, p, (0.070 + 0.090 * lee) * a * rng.uniform(0.7, 1.3), 0.0125 * a, rng, 0.008 * a, 3, lift=0.15, droop=0.15)
            comb(clay, self.middle, 0.002 * a, 75 / a, 9)
            hand = clay.blank()
            hand.add(limb(wrist - way * 0.06 * h, 0.023 * h, wrist, 0.023 * h)).add(ball(wrist - palm * 0.006 * h, 0.029 * h), 0.012 * h)
            hand.add(limb(at(0.040, 0.020, 0), 0.027 * h, at(0.048, -0.022, 0), 0.025 * h), 0.020 * h)
            g, tips, knuckles = grip[i], [], []
            # one finger too many, each crooked in its own way
            for k, (off, long_) in enumerate(((0.040, 1.12), (0.014, 1.42), (-0.013, 1.25), (-0.038, 0.95))):
                bend, root = math.radians(8 + 72 * g + 7 * math.sin(k * 2.3)), (0.066, off, 0.0)
                mid = (root[0] + 0.050 * long_ * math.cos(bend), off * 1.25, 0.050 * long_ * math.sin(bend))
                bend *= 1.9 - 0.25 * (k % 2)
                end = (mid[0] + 0.050 * long_ * math.cos(bend), off * 1.45 + 0.007 * math.sin(k * 3.1), mid[2] + 0.050 * long_ * math.sin(bend))
                hand.add(limb(at(*root), 0.0150 * h, at(*mid), 0.0125 * h), 0.010 * h).add(ball(at(*mid), 0.0172 * h), 0.006 * h)
                hand.add(limb(at(*mid), 0.0125 * h, at(*end), 0.0115 * h), 0.005 * h).add(ball(at(*end), 0.0155 * h), 0.006 * h)
                tips.append(at(*end))
                knuckles.append(at(*mid))
                self.tips.setdefault(side, []).append((at(*end), (at(*end) - at(*mid)).normalized()))
            bend = math.radians(10 + 50 * g)
            one, two, three = (0.020, 0.030, 0.004), (0.048, 0.068 - 0.02 * g, 0.020), (0.078 + 0.01 * g, 0.082 - 0.055 * g, 0.030 + 0.040 * math.sin(bend))
            hand.add(limb(at(*one), 0.019 * h, at(*two), 0.0150 * h), 0.012 * h).add(limb(at(*two), 0.0145 * h, at(*three), 0.0165 * h), 0.006 * h)
            tips.append(at(*three))
            self.tips[side].append((at(*three), (at(*three) - at(*two)).normalized()))
            hand.uneven(26 / h, 0.0035 * h, 5 + i)
            hand.warts(scatter(hand, 12, 8 + i, None, 0.02 * h), (0.0025 * h, 0.0060 * h), 3, 0.5)
            clay.merge(hand, 0.006 * a)
            self.shape.get("arm" + side, lambda *_: None)(self, clay, bare)
            fine = clay.copy()
            for c in knuckles:
                fine.carve([[c - palm * 0.02 * a + across * 0.014 * a * u + way * (0.006 * k - 0.006) * a for u in (-1, 0, 1)] for k in range(3)], 0.0014 * a,
                           0.005 * a)
            self.clays["arm" + side] = clay
            self.add(Piece("Arm" + side, clay, self.furs["arm"], 900, "Skin",
                           {"belly": lambda p, h=hand, b=bare: 1 - smoothstep(0.003 * a, 0.010 * a, np.minimum(h.distance(p), b.distance(p))),
                            "tips": tip_mask(tone, 0.4, 1.0), "wet": lambda p: np.ones(len(p)) * 0.6,
                            "line": lambda p, b=bare, w=way: _veins(p, w, 24 / a, 51) * (1 - smoothstep(0.003 * a, 0.010 * a, b.distance(p))) * 0.40,
                            "flush": near((elbow, 0.07 * a), *[(c, 0.034 * a) for c in tips], *[(c - palm * 0.015 * a, 0.022 * a) for c in knuckles]),
                            "stripes": lambda p: smoothstep(0.05, 0.6, _strands(*p.T, self.middle, 75 / a, 9) * -1)},
                           fine=fine, only=["chest", "upperarm" + side, "forearm" + side, "hand" + side], thin=True))
            self.arm[side] = (shoulder, elbow, wrist, way, palm, across)
            self.at["hand" + side] = at(0.052, 0, 0.044) if g > 0.6 else at(0.07, 0, 0.030)                           # what is held goes through here
            self.at["shoulder" + side] = shoulder

    def _boots(self, color):
        s = self.s
        leather = fabric("Boots", color, light=shift(color, 0.45), dark=shift(color, -0.55), rough=0.45, dab=26, weave=0, wear=0.9, relief=0.001, contrast=1.5)
        for side, foot in self.feet.items():
            out = -1 if side == ".R" else 1
            at = lambda x, y, z: foot + Matrix.Rotation(math.radians(9 * out), 3, "Z") @ V((x, y, z)) * s
            one = Clay(foot + V((-0.14, -0.27, -0.006)) * s, foot + V((0.14, 0.17, 0.25)) * s, 0.0030 * s ** 0.8)
            one.add(limb(at(0, 0.020, 0.09), 0.078 * s, at(0, 0.012, 0.185), 0.094 * s))
            one.add(ball(at(0, 0.028, 0.065), (0.080 * s, 0.098 * s, 0.075 * s)), 0.04 * s)
            one.add(ball(at(0, -0.110, 0.064), (0.096 * s, 0.122 * s, 0.072 * s)), 0.05 * s)
            one.folds(24 / s, 0.006 * s, 31, (0.6, 0.6, 1.4), 0.25, lambda x, y, z: smoothstep(0.07 * s, 0.12 * s, z - foot.z))
            one.cut(half_space(at(0, 0, 0.190), (0, 0, -1)), 0.003)
            one.add(ring(at(0, 0.012, 0.186), (0, 0, 1), 0.094 * s, 0.012 * s, 28), 0.004 * s)
            one.cut(limb(at(0, 0.012, 0.17), 0.078 * s, at(0, 0.012, 0.26), 0.086 * s), 0.004)
            sole = one.blank()
            sole.add(ball(at(0, 0.028, 0.04), (0.092 * s, 0.112 * s, 0.11 * s))).add(ball(at(0, -0.110, 0.04), (0.108 * s, 0.135 * s, 0.11 * s)), 0.05 * s)
            sole.cut(half_space(at(0, 0, 0.036), (0, 0, -1)), 0.006 * s)
            one.merge(sole, 0.003 * s)
            one.cut(half_space(at(0, 0, 0), (0, 0, 1)), 0.003)
            one.cut(block(at(0, -0.020, 0.0), (0.26 * s, 0.045 * s, 0.026 * s), 0.008 * s, (0, 0, 9 * out)), 0.006 * s)
            self.clays["boot" + side] = one
            self.add(Piece("Boot" + side, one, leather, 800, bone="foot" + side))
        self.clays["boot"] = self.clays["boot.L"]

    def _bones(self, legs, arms):
        s, f, up, F = self.s, self.f, self.up, self.on_face
        ahead = (0, -1, 0)
        b = {"hips": Bone(up(0, 0, 0.06), up(0, 0, 0.24), "root", 0.27 * s, ahead), "spine": Bone(up(0, 0, 0.24), up(0, 0, 0.40), "hips", 0.27 * s, ahead,
                                                                                                  soft=0.08 * s),
             "chest": Bone(up(0, 0, 0.40), up(0, 0, 0.54), "spine", 0.26 * s, ahead, soft=0.07 * s),
             "head": Bone(up(0, 0, 0.54), up(0, 0, 0.84), "chest", 0.26 * s, ahead, soft=0.07 * s),
             "jaw": Bone(F(-0.02, 0.0, -0.115), F(0.06, -0.13, -0.165), "head", 0.08 * f), "cheek": Bone(F(0.19, -0.02, -0.055), F(0.345, -0.01, -0.02),
                                                                                                         "head", 0.08 * f, ahead),
             **chain("tongue", [self.tongue[1], self.tongue[2], self.tongue[4], self.tongue[6]], "jaw", 0.035 * f)}
        for name, line in self.loose.items():
            b.update(chain(name, line, "jaw" if name == "drool" else "head", 0.05 * f) if len(line) > 2 else {name: Bone(*line, "head", 0.05 * f, ahead)})
        for i, (x, z) in enumerate(((0.25, 0.16), (0.23, 0.36), (0.27, 0.56), (0.22, 0.76)), 1):
            root = up(x * self.girth, 0.03, z)
            b[f"fur{i}"] = Bone(root, root + WIND * 0.26 * s, ("hips", "spine", "chest", "head")[i - 1], 0.13 * s, ahead, soft=0.06 * s)
        for side in (".R", ".L"):
            b["brow" + side] = Bone(self.at["brow" + side], self.at["brow" + side] + WIND * 0.15 * f, "head", 0.05 * f, ahead)
            if side in getattr(self, "ears", {}):
                e = self.ears[side]
                b["ear1" + side] = Bone(e[0], e[2], "head", 0.06 * s, ahead, soft=0.05 * s)
                b["ear2" + side] = Bone(e[2], e[-1], "ear1" + side, 0.06 * s, ahead, soft=0.06 * s)
            if arms:
                shoulder, elbow, wrist, way, palm, _ = self.arm[side]
                a = s ** 0.8
                b["upperarm" + side] = Bone(shoulder, elbow, "chest", 0.055 * a, ahead, soft=0.045 * a)
                b["forearm" + side] = Bone(elbow, wrist, "upperarm" + side, 0.042 * a, ahead, soft=0.030 * a)
                b["hand" + side] = Bone(wrist, wrist + way * 0.15 * a, "forearm" + side, 0.055 * a, palm, soft=0.03 * a)
            if legs:
                foot, joint = self.feet[side], self.knees[side]
                ankle = foot + V((0, 0.015, 0.11)) * s
                b["thigh" + side] = Bone(self.hip[side], joint, "hips", 0.085 * s, ahead, soft=0.05 * s)
                b["shin" + side] = Bone(joint, ankle, "thigh" + side, 0.065 * s, ahead, soft=0.035 * s)
                b["foot" + side] = Bone(ankle, foot + V((0, -0.17, 0.03)) * s, "shin" + side, 0.09 * s, soft=0.04 * s)
        self.bones.update(b)

    def finish(self, name, **options):
        held = {n for p in self.pieces for n in ([p.bone] if p.bone else p.only or [])}
        # some have things of their own instead
        for n in ("snot2", "snot1", "drool2", "drool1", "tear", "brow.R", "brow.L", "ear2.R", "ear1.R", "ear2.L", "ear1.L"):
            if n not in held and not any(b.parent == n for b in self.bones.values()):
                self.bones.pop(n, None)
        super().finish(name, **options)


def ahead_in(who, clay, x, way):
    """A point on the skin just inside the lips, above (1) or below (-1) the open mouth."""
    z, h = who.mouth(x)
    return outermost([clay], who.on_face(x, 0.05, z + way * (h + 0.016)), who.on_face(x, -1, z + way * (h + 0.016)), 0.45 * who.f)


def onto_near(clay, line, middle, reach):
    """onto() for small things, where every millimetre counts. A point that misses the clay stays near the middle, and does not fly off."""
    out = []
    for p in curve([tuple(q)[:3] for q in line], 5):
        ray = np.array(middle, "f4") + np.array((V(p) - V(middle)).normalized(), "f4") * np.linspace(0, reach, 500)[:, None]
        inside = clay.distance(ray) < 0
        out.append(ray[len(ray) - 1 - int(np.argmax(inside[::-1]))] if inside.any() else ray[len(ray) // 6])
    return out
