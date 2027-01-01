"""The Slats from the Crack: people as flat as a board, with both eyes on the same side of the face.

    from slats import *
    who = Slat(width=0.7, height=1.25, lids=(0.5, 0.0), mouth=0.1)
    coat = who.wear([(x, z), ...], lift=0.012)                 # cloth that lies on the plate, all round it, inside an outline
    who.add(Piece("Coat", coat, wool, 3000, weights=who.drape)) # how the bones of the plate move it. who.hold is the same for skin: the jaw takes it along
    who.finish("slat_sole")

Nearly everything here is drawn in two dimensions, across (x) and up (z), and only then gets its little bit of depth.
The face looks to the right hand of the character, which is -X."""
import sculpt
from creature import *

GOLD_EYE = "#d9bd28"

# The usual shape: (across from -0.5 to 0.5, up from 0 to 1), from the feet round the back of the head to the face. The nose comes on top.
SHAPE = [(-0.06, 0.0), (0.14, 0.004), (0.30, 0.035), (0.415, 0.115), (0.485, 0.24), (0.505, 0.37), (0.48, 0.50), (0.452, 0.60), (0.44, 0.70), (0.415, 0.80),
         (0.345, 0.905), (0.215, 0.978), (0.05, 1.0), (-0.11, 0.985), (-0.24, 0.935), (-0.325, 0.865), (-0.355, 0.79), (-0.365, 0.715), (-0.385, 0.66),
         (-0.392, 0.60), (-0.385, 0.545), (-0.37, 0.50), (-0.425, 0.455), (-0.492, 0.375), (-0.495, 0.265), (-0.44, 0.135), (-0.335, 0.045), (-0.20, 0.008)]


# --------------------------------------------------------- drawing in the plane

def _around(points, x, z):
    """How far x, z are from a closed line (below 0 inside), and how far along the line the nearest point is."""
    pts = np.array(points, "f4")
    best = inside = where = None
    done = 0.0
    for a, b in zip(pts, np.roll(pts, -1, axis=0)):
        ex, ez = b - a
        wx, wz = x - a[0], z - a[1]
        length2 = max(float(ex * ex + ez * ez), 1e-12)
        t = np.clip((wx * ex + wz * ez) / length2, 0, 1)
        d = (wx - ex * t) ** 2 + (wz - ez * t) ** 2
        crosses = ((a[1] <= z) != (b[1] <= z)) & (x < a[0] + (z - a[1]) * ex / (ez if abs(ez) > 1e-9 else 1e-9))
        at = done + t * math.sqrt(length2)
        best, inside, where = (d, crosses, at) if best is None else (np.minimum(best, d), inside ^ crosses, np.where(d < best, at, where))
        done += math.sqrt(length2)
    return np.sqrt(best) * np.where(inside, -1.0, 1.0), where


def _stroke(line, x, z):
    """How far x, z are from a stroke: points of (x, z, half its width)."""
    best = None
    for a, b in zip(line, line[1:]):
        ex, ez = b[0] - a[0], b[1] - a[1]
        t = np.clip(((x - a[0]) * ex + (z - a[1]) * ez) / max(float(ex * ex + ez * ez), 1e-12), 0, 1)
        d = np.sqrt((x - a[0] - ex * t) ** 2 + (z - a[1] - ez * t) ** 2) - (a[2] + (b[2] - a[2]) * t)
        best = d if best is None else np.minimum(best, d)
    return best


def _thicken(flat, deep, rounding):
    flat, deep = flat + rounding, deep + rounding
    return np.sqrt(np.maximum(flat, 0) ** 2 + np.maximum(deep, 0) ** 2) + np.minimum(np.maximum(flat, deep), 0) - rounding


def flat_rope(points, middle, half, steps=4, rounding=None):
    """Like rope(), but pressed flat: points are (x, z, half its width), around y = middle, and half thick to each side."""
    line = curve(points, steps) if steps > 1 else np.array(points, "f4")
    r = half * 0.85 if rounding is None else rounding
    low, high = (line[:, :2] - line[:, 2:]).min(0), (line[:, :2] + line[:, 2:]).max(0)
    return (np.array((low[0], middle - half, low[1]), "f4"), np.array((high[0], middle + half, high[1]), "f4"),
            lambda x, y, z: _thicken(_stroke(line, x, z), np.abs(y - middle) - half, r))


def gauss(x, z, centre, wide, tall):
    return np.exp(-((x - centre[0]) / wide) ** 2 - ((z - centre[1]) / tall) ** 2)


# ------------------------------------------------------------------- somebody

class _Clays(dict):
    """"arm" and "leg" are both arms or both legs in one block, made when somebody asks for them."""

    def __init__(self, maker):
        super().__init__()
        self.maker = maker

    def __missing__(self, key):
        if key not in ("arm", "leg"):
            raise KeyError(f"{key}. There are {', '.join(self)}, arm and leg.")
        self[key] = self.maker(key)
        return self[key]


class Slat(Being):
    """width, height: of the plate, without fin and legs. thick: its depth.
    outline: own list of (x, z) in metres instead of SHAPE. If nose and chin are drawn in it, nose=0.
    eyes, lids: radius and how far open (-1 shut .. 1), the upper eye first. eye_at: their places (across, up) as in SHAPE. look: where they look.
    nose: size, 1 is usual. mouth: 0 shut .. 1 singing. smile: -1 .. 1 for the corner. mouth_long: share of the width. mouth_up: height as in SHAPE.
    lips: how thick above and below. lip_tone: their colour. teeth: how many below, or (above, below).
    tongue: True for a flat one, if the mouth is open. drool: how many strings of it. stance: how far the legs are from the middle, as in SHAPE.
    fin: width, a number or a function of (angle in degrees) that gives one. No fin where it is 0.
    arms: False, or True. hands: two points (x, z) for right and left where they are. fists: (right, left). brawn: how thick the arms are.
    lean: degrees to the side. bend: how warped the board is. tone, light, dark, shadow (lids): colours.
    neck: two points (x, z) in metres, from the throat to the nape: what is above this line moves with the head. Without it, the upper third does.
    shape: a function (clay, who) that carves the body further before it becomes a Piece."""

    def __init__(self, width=1.0, height=1.55, thick=0.08, outline=None, eyes=(0.095, 0.066), lids=(0.3, 0.2), legs=0.30, lean=0.0, tone="#2fa391",
                 seed=1, arms=True, eye_at=((-0.120, 0.850), (-0.232, 0.712)), look=((-0.30, -1, -0.05), (-0.42, -1, 0.02)), nose=1.0, mouth=0.2, smile=-0.5,
                 mouth_long=0.52, mouth_up=0.600, lips=(0.024, 0.034), lip_tone=None, teeth=3, fin=0.056, hands=None, fists=(False, False), brawn=1.0,
                 bend=1.0, stance=0.165, neck=None, tongue=False, light="#93cf9f", dark="#3d2a66", shadow=None,
                 iris=GOLD_EYE, pupil_size=(7.5, 10.5), drool=0, shape=None, voxel=0.0038, faces=6000):
        super().__init__()
        self.shape, self.stance, self.neck, self.tongue, self.drool = shape, stance, neck, tongue, drool
        self.width, self.height, self.thick, self.legs, self.lean, self.bend, self.seed = width, height, thick, legs, math.tan(math.radians(lean)), bend, seed
        self.size = height / 1.55                                               # one number for things that grow with the whole
        own = outline is not None
        self.rim_line = curve([p[:2] for p in outline] if own else [self.spot(u, v) for u, v in SHAPE], 3, True)[:-1, :2]
        self.outline = [tuple(map(float, p)) for p in self.rim_line]
        self.long = float(np.linalg.norm(self.rim_line - np.roll(self.rim_line, -1, 0), axis=1).sum())
        self.fin_width = fin
        self.centre = self.spot(0, 0.5)
        self.nose = nose
        root, tip = self.spot(-0.33, 0.775), self.spot(-0.33, 0.705)
        self.nose_line = [(root[0] + 0.02, root[1], 0.030 * nose * self.size), (tip[0] - 0.085 * nose * self.size, tip[1] + 0.012, 0.058 * nose * self.size),
                          (tip[0] - 0.125 * nose * self.size, tip[1] - 0.016, 0.062 * nose * self.size)] if nose else None
        self._materials(tone, light, dark, shadow)
        self._mouth_line(mouth, smile, mouth_long, mouth_up, lips)
        self.eyes = {}
        for side, (u, v), r in zip((".R", ".L"), eye_at, eyes):
            ex, ez = self.spot(u, v)
            self.eyes[side] = (V((ex, float(self.surface(ex, ez)) + 0.40 * r, ez)), r)
        self._bones()
        self.clays = _Clays(self._both)
        self._body(voxel, faces, lids)
        self._face(lids, look, iris, pupil_size, teeth, lip_tone, lips)
        self._limbs(arms, hands, fists, brawn)
        self._places()
        up = self.spot(0, 0.745)[1]
        self.face = ((self.spot(-0.14, 0)[0], 0, up), 0.66 * max(self.size, width * 0.9))

    # ------------------------------------------------------------- the plate

    def spot(self, u, v):
        """Metres for a place in SHAPE: across from -0.5 to 0.5, up from 0 to 1."""
        z = self.legs + v * self.height
        return float(u * self.width + self.lean * (z - self.legs - 0.3 * self.height)), float(z)

    def share(self, x, z):
        """The other way round."""
        return (x - self.lean * (z - self.legs - 0.3 * self.height)) / self.width, (z - self.legs) / self.height

    def rim(self, x, z):
        """How far from the rim (below 0 inside), and how far along it, both in metres."""
        d, s = _around(self.rim_line, x, z)
        d = d + 0.005 * np.sin(s * 11 + self.seed) + 0.004 * np.sin(s * 23 + 2 * self.seed)
        if self.nose_line:
            d = sculpt._melt(d, _stroke(self.nose_line, x, z), 0.06 * self.size)
        return d, s

    def middle(self, x, z):
        """y of the middle of the board: it has been damp, and is warped."""
        u, v = self.share(x, z)
        return self.bend * (0.022 * np.sin(4.4 * v + 0.4) + 0.075 * u * (v - 0.45) + 0.05 * (u * u - 0.06) + 0.010 * np.sin(7 * u + 3 * v))

    def relief(self, x, z):
        """What stands out of the front: cheek, belly, and the fold under the chin."""
        k = self.size
        out = 0.026 * gauss(x, z, (self.corner[0] + 0.10 * k, self.corner[1] + 0.045 * k), 0.13 * k, 0.09 * k)
        out = out + 0.034 * gauss(x, z, self.spot(0.04, 0.22), 0.30 * self.width, 0.15 * self.height)
        out = out + 0.014 * gauss(x, z, self.spot(-0.22, 0.42), 0.17 * self.width, 0.07 * self.height) \
            + 0.014 * gauss(x, z, self.spot(0.20, 0.44), 0.18 * self.width, 0.07 * self.height)
        for line, deep, wide in self._folds():
            d = _stroke(line, x, z)
            out = out - deep * np.exp(-(d / wide) ** 2) + deep * 0.8 * np.exp(-((d - wide * 2.6) / (wide * 1.8)) ** 2)
        return out * (0.4 + 0.6 * k)

    def _folds(self):
        chin = [(*self.spot(u, v), 0.0) for u, v in ((-0.42, 0.512), (-0.30, 0.497), (-0.10, 0.484), (0.12, 0.496), (0.30, 0.535), (0.40, 0.60))]
        second = [(*self.spot(u, v), 0.0) for u, v in ((-0.34, 0.470), (-0.16, 0.452), (0.06, 0.458), (0.20, 0.478))]
        sides = [[(*self.spot(u, v), 0.0) for u, v in line] for line in (((0.52, 0.335), (0.38, 0.300), (0.25, 0.310)),
                                                                         ((0.50, 0.215), (0.37, 0.185), (0.27, 0.190)),
                                                                         ((-0.51, 0.300), (-0.38, 0.262), (-0.27, 0.268)),
                                                                         ((-0.46, 0.180), (-0.36, 0.158), (-0.29, 0.162)))]
        return [(curve(chin, 4), 0.015, 0.010), (curve(second, 4), 0.009, 0.009)] + [(curve(line, 4), 0.010, 0.011) for line in sides]

    def _half(self, d):
        return self.thick * 0.5 * (0.80 + 0.32 * smoothstep(0, 0.20, -d))

    def surface(self, x, z):
        """y of the bare front, before eyes, lips and wrinkles."""
        x, z = np.asarray(x, "f4"), np.asarray(z, "f4")
        return self.middle(x, z) - self._half(self.rim(x, z)[0]) - self.relief(x, z)

    def solid(self, clay, grow=0.0, round_=0.030):
        """The whole plate as distances in a block of clay, larger by grow."""
        x, y, z = clay.grid()
        d, _ = self.rim(x, z)
        mid, half = self.middle(x, z), self._half(d) + grow
        return _thicken(d - grow, np.maximum(mid - y - self.relief(x, z), y - mid) - half, min(round_, self.thick * 0.42))

    def wear(self, outline, lift=0.012, hem=0.008, voxel=0.0036, smooth=True):
        """Clay for cloth that goes all round the plate, lift metres above the skin, inside an outline of (x, z) points."""
        line = np.array(curve([p[:2] for p in outline], 3, True) if smooth else outline, "f4")[:, :2]
        pad = lift + 0.03
        low, high = line.min(0) - pad, line.max(0) + pad
        clay = Clay((low[0], -0.16, low[1]), (high[0], 0.16, high[1]), voxel)
        x, _, z = clay.grid()
        clay.d = -sculpt._melt(-self.solid(clay, lift), -np.broadcast_to(_around(line, x, z)[0], clay.d.shape), hem)
        return clay

    def bury(self, *clays, depth=0.012, pieces=("Body", "Fin", "Arm.R", "Arm.L", "Leg.R", "Leg.L")):
        """Takes the faces of the skin out that lie deeper than depth inside these clothes, where nobody sees them."""
        for piece in self.pieces:
            if piece.name in pieces:
                piece.under = [(clay, depth) for clay in clays]
                if piece.low:
                    character._drop_hidden(piece)

    def front(self, x, z, lift=0.0):
        """The point on the front at x, z. lift: that far out of it."""
        m = float(self.middle(np.float32(x), np.float32(z)))
        return skin_point([self.clays["body"]], (x, m, z), (x, m - 1, z), lift, 0.3)

    def back(self, x, z, lift=0.0):
        m = float(self.middle(np.float32(x), np.float32(z)))
        return skin_point([self.clays["body"]], (x, m, z), (x, m + 1, z), lift, 0.3)

    def on_front(self, points, lift=0.0, steps=5):
        """Lays a line of (x, z) points onto the front."""
        return [self.front(float(p[0]), float(p[1]), lift) for p in curve([p[:2] for p in points], steps)]

    def edge(self, angle, lift=0.0):
        """The point of the rim in a direction, seen from the middle: 0 to the character's left, 90 up. lift: that far out of it."""
        a = math.radians(angle)
        cx, cz = self.centre
        far = np.linspace(0.05, 2.0, 1200, dtype="f4")
        d = self.rim(cx + math.cos(a) * far, cz + math.sin(a) * far)[0]
        r = float(far[len(far) - 1 - int(np.argmax(d[::-1] < 0))]) + lift
        x, z = cx + math.cos(a) * r, cz + math.sin(a) * r
        return np.array((x, float(self.middle(np.float32(x), np.float32(z))), z), "f4")

    # ------------------------------------------------------------- materials

    def _materials(self, tone, light, dark, shadow):
        look = dict(light=light, dark=dark, flush="#c23f62", rough=0.42, pores=0.0009)
        self.skin = hide("Skin", tone, belly="#e4dcc2", stripes="#d3c437", tips="#dd4a3c", spots="#5a2f78", spot_size=0.034, dab=40, contrast=1.15, **look)
        self.lid_skin = flesh("LidSkin", shadow or shift(tone, -0.10), light=shift(shadow, 0.35) if shadow else light,
                              dark=shift(shadow, -0.45) if shadow else dark,
                              flush="#e0566a", rough=0.38, dab=34, contrast=1.3)

    # ----------------------------------------------------------------- mouth

    def _mouth_line(self, open_, smile, long, up, lips):
        k = self.size
        self.mouth_open = 0.004 + 0.078 * open_ * k
        far = np.linspace(0.02, 1.2, 600, dtype="f4")
        cx, zm = self.spot(0.0, up)
        d = self.rim(cx - far, np.float32(zm))[0]
        edge = cx - float(far[len(far) - 1 - int(np.argmax(d[::-1] < 0))])
        self.mouth_edge = (edge, zm)
        corner = (edge + long * self.width, zm + 0.11 * smile * k)
        t = np.linspace(0, 1, 15)
        x = edge - 0.045 + (corner[0] - edge + 0.045) * t
        z = zm + (corner[1] - zm) * t ** 1.9 + 0.012 * k * np.sin(t * 7.0 + self.seed)
        wide = self.mouth_open * np.sqrt(np.clip(1 - t ** 1.7, 0, 1)) + 0.002
        self.corner = corner
        self.gap = np.stack((x, z - wide * 0.75, wide), 1)                       # the opening, as a stroke

        def lip(side, thick):
            line = []
            for (px, pz, w), s in zip(self.gap, t):
                r = thick * (0.50 + 0.62 * math.sin(min(1.0, 0.25 + s * 1.05) * math.pi) ** 0.8) * (1 if s < 0.9 else 0.75)
                line.append((px, pz + side * (w + r * 0.62), r))
            return line
        self.lip_lines = {"upper": lip(1, lips[0]), "lower": lip(-1, lips[1])}

    def lip(self, which, grow=0.0):
        """A lip as a shape: it starts round the back of the rim and runs across the front to the corner."""
        line = self.lip_lines[which]
        x0, z0, r0 = line[0]
        mid = float(self.middle(np.float32(x0), np.float32(z0)))
        points = [(self.mouth_edge[0] + 0.045, mid + self.thick * 0.42, z0, r0 * 0.6 + grow),
                  (self.mouth_edge[0] - r0 * 0.15, mid + self.thick * 0.20, z0, r0 * 0.95 + grow)]
        for x, z, r in line[1:]:
            skin_y = float(self.surface(max(x, self.mouth_edge[0] + 0.012), z))
            points.append((x, skin_y - r * 0.42, z, r + grow))
        return rope(points, 0, 2)

    # ----------------------------------------------------------------- body

    def _body(self, voxel, faces, lids):
        k = self.size
        reach = self.rim_line.min(0), self.rim_line.max(0)
        left = min(float(reach[0][0]), min((p[0] - p[2] for p in self.nose_line), default=0) if self.nose_line else 0, self.mouth_edge[0] - 0.05)
        low, high = (left - 0.05, -0.19, self.legs - 0.04), (float(reach[1][0]) + 0.05, 0.14, float(reach[1][1]) + 0.05)
        body = Clay(low, high, voxel)
        body.d = self.solid(body).astype("f4")
        self.clays["plate"] = body.copy()
        if self.nose_line:
            (x, z, r), up = self.nose_line[2], self.nose_line[1]
            m = float(self.middle(np.float32(x), np.float32(z)))
            body.add(ball((x + 0.006, m - 0.004, z), (r * 1.02, min(r * 1.0, self.thick * 0.72), r * 0.95)), 0.03)
            body.add(ball((up[0] + r * 0.75, m - self.thick * 0.48, z - r * 0.10), (r * 0.62, 0.022, r * 0.50), (0, 20, 0)), 0.018)     # the wing of the nose
            body.cut(ball((x + r * 0.30, m - self.thick * 0.62, z - r * 0.42), (r * 0.34, 0.030, r * 0.20), (0, 25, 0)), 0.010)             # a nostril
        bed = [(x, float(self.surface(x, z)) + 0.022, z, r * 1.25 + 0.006) for x, z, r in self.lip_lines["upper"][3:-1] + self.lip_lines["lower"][-2:2:-1]]
        body.add(rope(bed, 0, 1), 0.045)                                         # a mound for the lips to lie on
        creases = []
        for side, (c, r) in self.eyes.items():
            skin_y = c.y - 0.40 * r
            body.add(ball((c.x, skin_y + 0.012, c.z), (r * 1.22, r * 0.52, r * 1.20)), 0.045)                                                 # sockets
            # the ball shows on the back
            body.add(ball((c.x + 0.004, c.y + r * 0.28, c.z), (r * 1.10, r * 0.74, r * 1.10)), 0.05)
            # the brow goes with the lid
            lift = 1.16 + 0.22 * lids[0 if side == ".R" else 1]
            brow = [(c.x + math.cos(a) * r * 1.26, c.y - r * 0.46 - 0.12 * r * math.sin(a),
                     c.z + math.sin(a) ** 0.8 * r * lift + 0.10 * r * math.cos(a)) for a in np.linspace(0.18, math.pi - 0.10, 9)]
            body.add(rope([(*p, r * 0.20 * (1 + 0.45 * math.sin(i * 0.45))) for i, p in enumerate(brow)], 0, 3), 0.026)
            for n, (drop, fat) in enumerate(((1.10, 0.15), (1.34, 0.12))):                                                                    # bags
                bag = [(c.x + math.cos(a) * r * (1.06 + 0.12 * n), c.y - r * (0.46 - 0.10 * n),
                        c.z + math.sin(a) * r * drop) for a in np.linspace(math.pi + 0.25, math.tau - 0.25, 9)]
                body.add(rope([(*p, r * fat * (0.6 + 0.6 * math.sin(math.pi * i / 8))) for i, p in enumerate(bag)], 0, 3), 0.012)
            # crow's feet at the back
            for n in range(3):
                a = 0.35 - 0.35 * n
                creases.append([(c.x + math.cos(a) * r * 1.30, c.z + math.sin(a) * r * 1.2), (c.x + math.cos(a) * r * 1.6, c.z + math.sin(a) * r * 1.5),
                                (c.x + math.cos(a) * r * 1.85, c.z + math.sin(a) * r * 1.9 - 0.012)])
            body.cut(both(ball(c, r * 0.97), half_space(c + V((0, r * 0.66, 0)), (0, 1, 0))), 0.004)
        for n in range(3):                                                       # the forehead
            creases.append([self.spot(u, 0.945 + 0.012 * n - 0.55 * (u + 0.02) ** 2 * (1 + 0.1 * n) - 0.02 * (n == 1) * u)
                            for u in (-0.16, -0.06, 0.04, 0.14, 0.22)])
        cx, cz = self.corner
        # the corner of the mouth
        creases.append([(cx - 0.005, cz + 0.045 * k), (cx + 0.030 * k, cz + 0.005), (cx + 0.030 * k, cz - 0.050 * k), (cx + 0.005, cz - 0.095 * k)])
        creases.append([self.spot(u, v) for u, v in ((-0.285, 0.655), (-0.17, 0.652), (-0.05, 0.645), (0.06, 0.620))])
        gill = [[self.spot(0.285 + 0.042 * n + 0.030 * math.sin(a * 3.1), 0.600 + 0.13 * a) for a in np.linspace(0, 1, 5)] for n in range(3)]
        self.crease_lines = [self._lay(body, line) for line in creases]
        self.gill_lines = [self._lay(body, line) for line in gill]
        body.carve(self.crease_lines, 0.0026 + 0.0010 * k, 0.012)
        body.carve(self.gill_lines, 0.0058 * k, 0.014)
        hole = body.blank()                                                      # the mouth, right through at the rim
        x, y, z = hole.grid()
        wall = self.middle(x, z) + self._half(self.rim(x, z)[0]) - 0.016 + 0.08 * (1 - smoothstep(0.03, 0.15 * self.width, x - self.mouth_edge[0]))
        hole.d = np.maximum(_stroke(self.gap, x, z), y - wall).astype("f4")
        body.without(hole, 0.0, 0.008)
        self.hole = hole
        body.uneven(9, 0.008, self.seed + 3)
        self.warts = scatter(body, int(75 * k), self.seed + 60, self._warty, 0.017)
        body.warts(self.warts, (0.0045, 0.0125 * k ** 0.5 + 0.002), self.seed + 61, 0.9)
        body.folds(13, 0.0060, self.seed + 5, (0.6, 1, 1.5), where=lambda x, y, z: 0.35 + 0.65 * smoothstep(0.55, 0.45, (z - self.legs) / self.height))
        if self.shape:
            self.shape(body, self)
        fine = body.copy()
        x, y, z = fine.grid()
        d, _ = self.rim(x, z)
        fine.d = fine.d + (self._scales(x, z) * smoothstep(0.02, 0.06, -d) * (1 - self._calm(x, z)) * 0.0017).astype("f4")
        fine.folds(60, 0.0013, self.seed + 9, (1, 1, 1.6), 0.22)
        fine.d = fine.d - (self._veins(x, z) * 0.0022).astype("f4")
        self.clays["body"] = body
        masks = {"stripes": self.stripes, "belly": lambda p: np.maximum(self._pale(p), self._throat(p)) * smoothstep(0.0, 0.012, hole.distance(p)),
                 "deep": lambda p: 0.55 * (1 - smoothstep(0.0, 0.010, hole.distance(p))), "flush": self._flush,
                 "spots": lambda p: smoothstep(0.0, 0.5, noise(p[:, 0], p[:, 1] * 0, p[:, 2], 4.0, self.seed)) * 0.8, "wet": self._wet,
                 "line": lambda p: np.maximum(np.maximum(along(self.crease_lines, 0.007)(p) * 0.7, along(self.gill_lines, 0.012)(p)),
                                              np.maximum(self._veins(p[:, 0], p[:, 2]), self._bruise(p)))}
        self.add(Piece("Body", body, self.skin, faces, "Skin", masks, fine=fine, weights=self.hold, thin=True))
        self._fin(low, high)

    def _lay(self, clay, line):
        out = []
        for p in curve(line, 4):
            m = float(self.middle(p[0], p[1]))
            out.append(skin_point([clay], (float(p[0]), m, float(p[1])), (float(p[0]), m - 1, float(p[1])), 0, 0.3))
        return out

    def _veins(self, x, z):
        """Thin lines that wander and branch under the skin."""
        wx, wz = x + 0.03 * noise(x, z * 0, z, 9, self.seed + 70), z + 0.03 * noise(x, z * 0, z, 9, self.seed + 71)
        out = 0.0
        for n, (scale, wide, often) in enumerate(((3.6, 0.055, -0.70), (8.0, 0.075, -0.35))):
            here = smoothstep(often, often + 0.3, noise(wx, wz * 0, wz, 2.6, self.seed + 74 + n))
            out = np.maximum(out, np.exp(-(noise(wx, wz * 0 + n, wz, scale, self.seed + 72 + n) / wide) ** 2) * here * (1 - 0.3 * n))
        return out

    veins = _veins                                                               # for the masks of things that the others make

    def _warty(self, p):
        """Where warts grow: in clusters, on brow, chin and shoulders, never on the eyes."""
        x, z = p[:, 0], p[:, 2]
        out = smoothstep(0.05, 0.5, noise(x, z * 0, z, 5.0, self.seed + 62)) * (0.25 + 0.75 * (p[:, 1] < self.middle(x, z)))
        for c, r in self.eyes.values():
            out = out * smoothstep(1.15, 1.35, np.sqrt((x - c.x) ** 2 + (z - c.z) ** 2) / r)
        return out * smoothstep(0.02, 0.05, _stroke(self.gap, x, z) - 0.03)

    def _wet(self, p):
        """Slime: in patches, and all round eyes, mouth and gills."""
        x, z = p[:, 0], p[:, 2]
        return np.maximum(smoothstep(-0.25, 0.25, noise(x, z * 0, z * 0.6, 7.0, self.seed + 80)), self._calm(x, z))

    def _scales(self, x, z, size=0.046):
        """Lines between scales that lie over each other like tiles, here more and there less."""
        up = z / (size * 0.62)
        row = np.floor(up)
        across = x / size + 0.5 * (row % 2)
        fx, fz = across - np.floor(across) - 0.5, up - row
        patchy = smoothstep(-0.25, 0.45, noise(x, z * 0, z, 4.5, self.seed + 7))
        return np.exp(-((fz - 0.85 * (1 - np.sqrt(np.clip(1 - (2 * fx) ** 2, 0, 1)))) / 0.17) ** 2) * patchy

    def _calm(self, x, z):
        """1 in the face, where stripes and scales would only disturb."""
        out = 0.0
        for c, r in self.eyes.values():
            out = np.maximum(out, 1 - smoothstep(1.25, 1.9, np.sqrt((x - c.x) ** 2 + (z - c.z) ** 2) / r))
        if self.nose_line:
            out = np.maximum(out, 1 - smoothstep(-0.02, 0.05, _stroke(self.nose_line, x, z)))
        return np.maximum(out, 1 - smoothstep(0.04, 0.095, _stroke(self.gap, x, z)))

    def stripes(self, p):
        """Mask: wavy stripes that follow the rim, broken here and there."""
        x, z = p[:, 0], p[:, 2]
        d, s = self.rim(x, z)
        deep = -d + 0.014 * np.sin(s * 15.0 + 1.3 * self.seed) + 0.024 * noise(x, z * 0, z, 5.5, self.seed + 1)
        out = np.zeros(len(p), "f4")
        for n, (at, wide) in enumerate(((0.052, 0.024), (0.128, 0.020), (0.205, 0.017), (0.285, 0.014))):
            k = self.size ** 0.5
            # they swell, taper off and break
            wide = wide * k * smoothstep(-0.50, 0.25, noise(s, s * 0 + n, s * 0, 2.6, self.seed + 20 + n)) + 1e-4
            out = np.maximum(out, 1 - smoothstep(wide * 0.40, wide * 1.40, np.abs(deep - at * k)))
        out = out * (1 - self._calm(x, z)) * (1 - self._pale(p))
        return np.maximum(out, near(*[(q, 0.0085) for q in self.warts[1::3]])(p))                     # some warts are ripe

    def _pale(self, p):
        """1 on the back, which nobody is supposed to see."""
        x, z = p[:, 0], p[:, 2]
        return smoothstep(0.004, 0.028, p[:, 1] - self.middle(x, z))

    def _throat(self, p):
        """Chin, throat and belly are as white as that of a fish."""
        x, z = p[:, 0], p[:, 2]
        below = np.interp(x, self.gap[:, 0], self.gap[:, 1]) - z + 0.05 * noise(x, z * 0, z, 8.0, self.seed + 95) \
            - 0.10 * smoothstep(self.corner[0], self.corner[0] + 0.25, x)
        return smoothstep(-0.005, 0.045, below) * smoothstep(0.05, 0.13, -self.rim(x, z)[0] + 0.05 * noise(x, z * 0 + 3, z, 7.0, self.seed + 96)) * 0.9

    def _bruise(self, p):
        """Violet patches, and rings round the eyes that have not slept."""
        x, z = p[:, 0], p[:, 2]
        out = smoothstep(0.10, 0.60, noise(x, z * 0, z, 4.2, self.seed + 97)) * 0.42
        for c, r in self.eyes.values():
            out = np.maximum(out, 0.62 * (1 - smoothstep(1.02, 1.55, np.sqrt((x - c.x) ** 2 + (z - c.z + 0.18 * r) ** 2) / r)))
        return out * (1 - 0.6 * self._pale(p))

    def _flush(self, p):
        spots = [((*self.front_guess(c.x, c.z - r * 1.15),), r * 0.95) for c, r in self.eyes.values()]
        if self.nose_line:
            x, z, r = self.nose_line[2]
            spots.append(((x - r * 0.2, float(self.middle(np.float32(x), np.float32(z))) - 0.02, z - r * 0.1), r * 1.9))
        spots.append((self.front_guess(self.corner[0] + 0.09 * self.size, self.corner[1] + 0.05 * self.size), 0.17 * self.size))
        gills = along(self.gill_lines, 0.030)(p)
        lips = 1 - smoothstep(0.02, 0.055, _stroke(self.gap, p[:, 0], p[:, 2]))
        warts = near(*[(q, 0.019) for q in self.warts[::2]])(p) * 0.8
        inside = np.maximum(warts, 1 - smoothstep(0.0, 0.012, self.hole.distance(p)))
        return np.maximum(np.maximum(np.maximum(near(*spots)(p) * 0.85, gills * 0.8), lips * 0.55 * (1 - self._pale(p))), inside)

    def front_guess(self, x, z):
        return (x, float(self.surface(x, z)), z)

    def _fin(self, low, high):
        """The fin round the rim, its own piece: waves, and rays like a fan."""
        width = self.fin_width
        angles = np.arange(-180, 181, 4)
        if callable(width):
            given = [float(width(a)) for a in angles]
        else:                                                                    # none in the face, a mane on the crown, and less below
            face = lambda a: smoothstep(0.0, 1.0, (abs((a - 152 + 180) % 360 - 180) - 26) / 14)
            mane = lambda a: 0.72 + 0.85 * math.exp(-(((a - 62 + 180) % 360 - 180) / 48) ** 2)
            given = [float(width * face(a) * mane(a) * (0.92 + 0.14 * math.sin(a * 0.11 + self.seed))) for a in angles]
        most = max(given) * 1.45 + 0.02
        clay = Clay((low[0] + 0.05 - most, -0.13, low[2] + 0.04 - most), (high[0] - 0.05 + most, 0.13, high[2] - 0.05 + most), 0.0036)
        x, y, z = clay.grid()
        d, s = self.rim(x, z)
        cx, cz = self.centre
        wide = np.interp(np.degrees(np.arctan2(z - cz, x - cx)), angles, given)
        count = round(self.long / 0.066)
        phase = s / self.long * count * math.tau
        ray = (0.5 + 0.5 * np.cos(phase)) ** 1.5
        t = np.clip(d / np.maximum(wide, 1e-3), 0, 1.5)
        long = np.random.default_rng(self.seed + 90).uniform(0.15, 0.85, count + 2).astype("f4")[np.clip(np.round(phase / math.tau).astype(int), 0, count + 1)]
        web = 0.60 + 0.34 * noise(s, s * 0, s * 0, 13.0, self.seed + 91)                                                 # torn here and there
        flat = np.maximum(d - wide * (web + long * ray ** 2), -d - 0.018)
        mid = self.middle(x, z) + 0.020 * np.sin(phase * 0.37 + 1.0) * t + 0.006 * np.sin(phase * 0.9) * t
        half = 0.0052 + 0.0045 * ray * (1 - 0.4 * t) + 0.006 * (1 - smoothstep(0, 0.35, t))
        clay.d = (_thicken(flat, np.abs(y - mid) - half, 0.0045) + np.where(wide < 0.004, 0.05, 0.0)).astype("f4")
        self.clays["fin"] = clay
        if not (clay.d < 0).any():
            return

        def part(p):
            d, s = self.rim(p[:, 0], p[:, 2])
            w = np.maximum(np.interp(np.degrees(np.arctan2(p[:, 2] - cz, p[:, 0] - cx)), angles, given), 1e-3)
            return d / w, 0.5 + 0.5 * np.cos(s / self.long * count * math.tau)
        self.add(Piece("Fin", clay, self.skin, 2400, "Skin",
                       {"tips": lambda p: smoothstep(0.30, 0.85, part(p)[0]), "line": lambda p: (1 - part(p)[1]) ** 3 * 0.35,
                                                              "stripes": lambda p: part(p)[1] ** 6 * 0.9 * smoothstep(0.65, 0.3, part(p)[0])},
                       weights=self.hold, thin=True))

    # ------------------------------------------------------------------ face

    def _face(self, lids, look, iris, pupil_size, teeth, lip_tone, lips):
        pupils = pupil_size if isinstance(pupil_size, tuple) else (pupil_size, pupil_size)
        for (side, (c, r)), open_, way, pupil in zip(self.eyes.items(), lids, look, pupils):
            self.add(self._eye(side, c, r, iris, way, pupil), self._lid(side, c, r, open_))
        paint = flesh("Lips", lip_tone or "#a8546c", light=shift(lip_tone, 0.4) if lip_tone else "#dca398",
                      dark=shift(lip_tone, -0.5) if lip_tone else "#47203f",
                      flush="#e0566a", rough=0.22 if lip_tone else 0.34, dab=46, contrast=1.1)
        for which, name in (("upper", "LipUpper"), ("lower", "LipLower")):
            shape = self.lip(which)
            clay = Clay(shape[0] - 0.02, shape[1] + 0.02, 0.0024)
            clay.add(shape)
            clay.without(_like(self.hole, clay), 0.0, 0.006)
            fine = clay.copy()
            # little wrinkles across
            for n, (x, z, r) in enumerate(curve(self.lip_lines[which], 3)[4:-3]):
                if n % 2 == 0:
                    y = float(self.surface(max(x, self.mouth_edge[0] + 0.012), z))
                    fine.cut(rope([(x + 0.002 * math.sin(n), y - r * 1.02, z + a * r * 0.9) for a in (-0.7, 0, 0.7)], 0.0009, 1), 0.004)
            self.add(Piece(name, clay, paint, 620, "Skin", {"deep": lambda p: 1 - smoothstep(0.0, 0.006, self.hole.distance(p)),
                                                            "wet": lambda p: np.ones(len(p)) * 0.6},
                           fine=fine, weights=self.hold, thin=True))
        self._inside(teeth)

    def _inside(self, teeth):
        """Small uneven teeth, and a flat tongue for a mouth that is open. teeth: how many below, or (above, below)."""
        above, below = teeth if isinstance(teeth, tuple) else (0, teeth)
        rng, k = np.random.default_rng(self.seed + 40), self.size
        ivory = flesh("Teeth", "#d3bf72", light="#efe5ae", dark="#6f4f22", flush="#9a3f4c", rough=0.24, dab=60, contrast=1.3, pores=0.0001)
        at = lambda i, j: float(np.interp(i, range(len(self.gap)), self.gap[:, j]))
        self.teeth_spots = {}
        for count, name, bone, up in ((below, "Teeth", "jaw", -1), (above, "TeethUp", "head", 1)):
            if not count:
                continue
            spots = []
            for n in range(count):
                i = 1.6 + (n + 0.35 * (up > 0)) * 8.5 / max(count, 4) + rng.uniform(-0.3, 0.3)
                x, z, w = at(i, 0) + 0.03, at(i, 1), at(i, 2)
                spots.append((x, float(self.surface(max(x, self.mouth_edge[0] + 0.03), z)) + 0.012, z + up * (w + 0.012)))
            self.teeth_spots[name] = spots
            row = teeth_row(spots, 0.034 * k + self.mouth_open * 0.42, 0.0125 * k, self.seed + 41 + up, 0.5, down=up > 0, pointed=0.38)
            gum = [(x, y + 0.006, z + up * 0.006) for x, y, z in spots]          # behind the lip: it makes one piece of them
            if count > 1:
                row.add(rope(gum, 0.0075, 2), 0.004)
            self.add(Piece(name, row, ivory, 90 * count, "Skin", {"flush": lambda p, z=np.mean([q[2] for q in gum]): near(*[(q, 0.012) for q in gum])(p)},
                           bone=bone))
        if self.drool:
            line, slime = self.lip_lines["lower"], flesh("Drool", "#cfdca0", light="#f2f6d2", dark="#7d9a5c", flush="#cfdca0", rough=0.07, dab=40, pores=0.0)
            film = [(x, float(self.surface(max(x, self.mouth_edge[0] + 0.012), z)) - r * 1.18, z - r * 0.55, 0.0055) for x, z, r in line[2:12]]
            shape = rope(film, 0, 2)
            clay = Clay(shape[0] - (0.03, 0.05, 0.30), shape[1] + 0.03, 0.0022)
            clay.add(shape)
            for n in range(self.drool):
                x, y, z, _ = curve(film, 2)[int(rng.integers(0, 2 * len(film) - 3))]
                far = float(rng.uniform(0.05, 0.19)) * k
                clay.add(rope([(x, y, z + 0.004, 0.0080), (x + 0.002, y - 0.006, z - far * 0.35, 0.0034), (x - 0.002, y - 0.009, z - far, 0.0042)], 0, 3),
                         0.008)
                clay.add(ball((x - 0.002, y - 0.009, z - far - 0.006), (0.0088, 0.0088, 0.0125)), 0.008)
            self.add(Piece("Drool", clay, slime, 260, "Skin", {"wet": lambda p: np.ones(len(p))}, bone="jaw", thin=True))
        if self.tongue:
            line = [(at(i, 0), at(i, 1) - at(i, 2) * 0.62, 0.0) for i in (13.0, 10.5, 8.0, 5.5, 3.6)]
            tongue = [(x, float(self.surface(max(x, self.mouth_edge[0] + 0.03), z)) + 0.030 - 0.004 * n, z + 0.006 * math.sin(n * 1.6),
                       (0.010, 0.019, 0.023, 0.022, 0.014)[n] * k)
                      for n, (x, z, _) in enumerate(line)]
            shape = rope(tongue, 0, 4)
            clay = Clay(shape[0] - 0.02, shape[1] + 0.02, 0.0024)
            clay.add(shape)
            clay.cut(rope([(x, y - r * 1.02, z + r * 0.2) for x, y, z, r in tongue], 0.0022, 3), 0.008)
            pink = flesh("Tongue", "#c2475c", light="#ea8d90", dark="#6d1f36", flush="#e0566a", rough=0.24, dab=50)
            self.add(Piece("Tongue", clay, pink, 220, "Skin", bone="jaw"))

    def _eye(self, side, c, r, iris, look, pupil_size):
        """A ball without its back, which would look out of the back of the plate."""
        clay = sculpt.Clay(c - V((r, r, r)) * 1.1, c + V((r, r, r)) * 1.1, r / 34)
        clay.add(ball(c, r))
        clay.cut(half_space(c + V((0, r * 0.62, 0)), (0, -1, 0)), r * 0.2)
        way = V(look).normalized()

        def angle(p):
            q = p - np.array(c, "f4")
            return np.degrees(np.arccos(np.clip(q @ np.array(way, "f4") / np.maximum(np.linalg.norm(q, axis=1), 1e-6), -1, 1)))
        piece = Piece("Eye" + side, clay, eyeball("EyeMat" + side, "#f0e6c0", iris, "#b8322f"), 420, "Eye",
                      {"iris": lambda p: 1 - smoothstep(18.5, 20.5, angle(p)), "pupil": lambda p: 1 - smoothstep(pupil_size, pupil_size + 1.5, angle(p)),
                       "back": lambda p: smoothstep(20, 74, angle(p))}, bone="eye" + side)
        return [piece], {"eye" + side: Bone(c, c + way * r, "head", r)}

    def _lid(self, side, c, r, open_, thick=0.15):
        """A heavy hood over the eye. It ends behind the ball, so that nothing looks out of the back."""
        t = r * thick
        clay = Clay(c - V((r, r, r)) * 1.35, c + V((r, r, r)) * 1.35, r / 34)
        clay.add(ball(c, r + t))
        down = V((-0.16 if side == ".R" else 0.10, -0.12, -1)).normalized()
        clay.cut(half_space(c + V((0, 0, r * open_)), -down), t * 0.9)
        edge = [c + V((math.sin(a) * r * 1.07 * math.cos(math.asin(np.clip(open_, -0.9, 0.9))),
                       -math.cos(a) * r * 1.07 * math.cos(math.asin(np.clip(open_, -0.9, 0.9))), 0)) for a in np.linspace(-1.45, 1.45, 15)]
        edge = [V((p.x, p.y, c.z + r * open_ - (down.x * (p.x - c.x) + down.y * (p.y - c.y)) / down.z + t * 0.25)) for p in edge]
        clay.add(rope(edge, t * 0.62, 2), t * 0.5)                                # a fat rim
        clay.cut(ball(c, r * 1.02), 0)
        clay.cut(half_space(c + V((0, r * 0.50, 0)), (0, -1, 0)), r * 0.1)
        fine = clay.copy()
        for k in np.linspace(math.asin(np.clip(open_, -0.9, 0.85)) + 0.48, 1.32, 3):
            line = [c + V((math.cos(a) * math.cos(k + 0.05 * math.sin(3 * a)), -math.sin(a) * math.cos(k),
                           math.sin(k + 0.05 * math.sin(3 * a)))) * (r + t * 1.02)
                    for a in np.linspace(0.3, math.pi - 0.3, 14)]
            fine.cut(rope(line, r * 0.018, 2), r * 0.08)
        height = lambda p: p[:, 2] - c.z - r * open_ + (down.x * (p[:, 0] - c.x) + down.y * (p[:, 1] - c.y)) / down.z
        piece = Piece("Lid" + side, clay, self.lid_skin, 520, "Skin", {"flush": lambda p: (1 - smoothstep(0, r * 0.16, np.abs(height(p)))) * 0.45},
                      fine=fine, bone="lid" + side, thin=True)
        return [piece], {"lid" + side: Bone(c, c + V((0, -1, 0)) * r * 1.2, "head", r)}

    # ------------------------------------------------------------------ bones

    def _bones(self):
        def at(u, v):
            x, z = self.spot(u, v)
            return V((x, float(self.middle(np.float32(x), np.float32(z))), z))
        up = (0, -1, 0)
        self.bones.update({"hips": Bone(at(0, 0.03), at(0, 0.18), "root", 0.3, up), "spine": Bone(at(0, 0.18), at(0, 0.36), "hips", 0.3, up),
                           "chest": Bone(at(0, 0.36), at(0, 0.58), "spine", 0.3, up), "head": Bone(at(0, 0.58), at(0, 0.95), "chest", 0.3, up)})
        x, z = self.corner
        inner, chin = V((x, self.front_guess(x, z)[1] + 0.03, z)), V((self.mouth_edge[0] + 0.02, self.front_guess(self.mouth_edge[0] + 0.05, z)[1] + 0.03,
                                                                      self.mouth_edge[1] - 0.09 * self.size))
        self.bones["jaw"] = Bone(inner, chin, "head", 0.12, up)
        for side, s in ((".R", -1), (".L", 1)):
            self.bones["flap" + side] = Bone(at(s * 0.17, 0.38), at(s * 0.45, 0.38), "chest", 0.2, (0, 0, 1))

    def hold(self, p):
        """Weights: how the bones of the plate move the skin. The jaw takes lip and chin along, and less and less of the throat below them."""
        x, k = p[:, 0], self.size
        below = np.interp(x, self.gap[:, 0], self.gap[:, 1]) - p[:, 2]
        jaw = smoothstep(-0.003, 0.003, below) * (1 - smoothstep(0.05 * k, 0.30 * k, below)) * (1 - smoothstep(-0.10 * k, 0.02, x - self.corner[0]))
        return {**{name: w * (1 - jaw) for name, w in self.drape(p).items()}, "jaw": jaw}

    def drape(self, p):
        """The same for clothes and for what is under them, which stays where it is when the jaw moves."""
        x, z = p[:, 0], p[:, 2]
        u, v = self.share(x, z)
        head, above, chest, spine = smoothstep(0.50, 0.62, v), smoothstep(0.47, 0.58, v), smoothstep(0.27, 0.44, v), smoothstep(0.09, 0.26, v)
        if self.neck:
            (ax, az), (bx, bz) = self.neck
            head = above = smoothstep(-0.05, 0.05, ((x - ax) * (az - bz) + (z - az) * (bx - ax)) / math.hypot(bx - ax, bz - az) / self.height)
        side = smoothstep(0.13, 0.33, np.abs(u)) * (1 - above) * smoothstep(0.02, 0.16, v)
        rest = 1 - side
        return {"hips": (1 - spine) * (1 - head) * rest, "spine": (spine - spine * chest) * (1 - head) * rest, "chest": spine * chest * (1 - head) * rest,
                "head": head * rest, "flap.R": side * (u < 0), "flap.L": side * (u >= 0)}

    # ------------------------------------------------------------------ limbs

    def _limbs(self, arms, hands, fists, brawn):
        k = self.size
        self.joints = {}
        y_at = lambda x, z: float(self.middle(np.float32(x), np.float32(z)))
        if arms:
            for n, (side, s) in enumerate(((".R", -1), (".L", 1))):
                x, z = self.spot(0, (0.435, 0.475)[n])
                x = float(self.edge(math.degrees(math.atan2(z - self.centre[1], s)))[0]) - s * 0.045 * k
                a = V((x, y_at(x, z), z))
                long = (0.300 * k, 0.270 * k)
                if hands and hands[n] is not None:
                    c = V((hands[n][0], a.y, hands[n][1]))
                else:
                    c = a + V((s * 0.235, 0, -0.505)) * k
                way = c - a
                far = min(max(way.length, abs(long[0] - long[1]) + 0.01), sum(long) * 0.985)
                c = a + way.normalized() * far
                out = V((s, 0, 0)) - way.normalized() * way.normalized().dot(V((s, 0, 0)))
                cos = (long[0] ** 2 + far ** 2 - long[1] ** 2) / (2 * long[0] * far)
                b = a + way.normalized() * long[0] * cos + out.normalized() * long[0] * math.sqrt(max(0.0, 1 - cos * cos))
                self.joints["arm" + side] = (a, b, c, fists[n], brawn)
                end = c + (c - b).normalized() * 0.12 * k
                up = (0, -1, 0)
                self.bones.update({"upperarm" + side: Bone(a, b, "flap" + side, 0.07 * k * brawn, up),
                                   "forearm" + side: Bone(b, c, "upperarm" + side, 0.06 * k * brawn, up),
                                   "hand" + side: Bone(c, end, "forearm" + side, 0.09 * k * brawn, up)})
        for side, s in ((".R", -1), (".L", 1)):
            x, z = self.spot(s * self.stance + 0.01, 0.045)
            y = y_at(x, z)
            hip, ankle = V((x, y, z)), V((x - 0.012 * s, y, 0.078 * (self.legs / 0.3)))
            self.joints["leg" + side] = (hip, ankle)
            self.bones.update({"thigh" + side: Bone(hip, ankle, "hips", 0.09 * k, (0, -1, 0)),
                               "foot" + side: Bone(ankle, ankle + V((-0.17 * k, 0, -0.03)), "thigh" + side, 0.08 * k, (0, 0, 1))})
        for key in self.joints:
            clay = self._block([key])
            self._limb(clay, key)
            self.clays[key] = clay
            part, side = key.split(".")
            fine = clay.copy()
            x, y, z = fine.grid()
            fine.d = fine.d + (self._scales(x, z, 0.024) * 0.0012).astype("f4")
            fine.folds(55, 0.0010, self.seed + 9, (1, 1, 1.6), 0.22)
            a, b = self.joints[key][:2]
            tip = self.knuckles.get(key, [])
            mask = {"belly": self._pale, "flush": near(*[(p, 0.05 * k) for p in tip], ((b.x, b.y - 0.03, b.z), 0.075 * k)) if part == "arm"
                    else near(*[(p, 0.05 * k) for p in tip]),
                    "stripes": lambda p, a=a, b=b: self._bands(p, a, b), "spots": lambda p: np.full(len(p), 0.5), "wet": self._wet,
                    "line": lambda p: np.maximum(self._veins(p[:, 0], p[:, 2]), self._bruise(p))}
            only = [n + "." + side for n in (("upperarm", "forearm", "hand") if part == "arm" else ("thigh", "foot"))] \
                + (["flap." + side] if part == "arm" else ["hips"])
            self.add(Piece(part.capitalize() + "." + side, clay, self.skin, 1100 if part == "arm" else 700, "Skin", mask, fine=fine, only=only, thin=True))

    def _bands(self, p, a, b):
        way = np.array((b - a).normalized(), "f4")
        t = (p - np.array(a, "f4")) @ way
        lines = np.sin(t * 62 / self.size + 1.5 * np.sin(p[:, 0] * 40 + p[:, 2] * 9))
        return smoothstep(0.60, 0.85, lines) * (1 - self._pale(p)) * smoothstep(1.15, 0.85, t / (b - a).length) * smoothstep(0.02, 0.06, t)

    def _block(self, keys):
        pts = np.array([list(p) for key in keys for p in self.joints[key] if isinstance(p, Vector)], "f4")
        pad = (0.24 * self.size * max(1, self.joints[keys[0]][4] ** 0.5)) if keys[0].startswith("arm") else 0.26 * self.size
        low, high = pts.min(0) - pad, pts.max(0) + pad
        low[1], high[1] = pts[:, 1].min() - 0.085, pts[:, 1].max() + 0.085
        if keys[0].startswith("leg"):
            low[2] = -0.02
        return Clay(low, high, 0.0032)

    def _both(self, part):
        keys = [part + ".R", part + ".L"]
        clay = self._block(keys)
        for key in keys:
            self._limb(clay, key)
        return clay

    knuckles = {}

    def _limb(self, clay, key):
        k = self.size
        if key.startswith("leg"):
            hip, ankle = self.joints[key]
            y, r = hip.y, 0.072 * k
            clay.add(flat_rope([(hip.x, hip.z + 0.05, r * 1.25), (hip.x + 0.006, (hip.z + ankle.z) * 0.55, r * 0.98), (ankle.x, ankle.z, r * 0.74)], y, 0.040))
            toe = ankle.x - 0.185 * k
            clay.add(flat_rope([(ankle.x + 0.040 * k, 0.040, 0.040), (ankle.x - 0.05 * k, 0.046, 0.046), (toe, 0.040, 0.038)], y, 0.044), 0.03)
            for n in range(3):
                clay.add(ball((toe - 0.016 * k, y - 0.030 + 0.030 * n, 0.032), (0.040 * k, 0.019, 0.030)), 0.008)
            clay.add(rope([(hip.x - r * 0.8, y - 0.036, ankle.z + 0.035), (ankle.x, y - 0.044, ankle.z + 0.022),
                           (ankle.x + r * 0.7, y - 0.034, ankle.z + 0.034)], 0.010, 3), 0.014)
            clay.cut(half_space((0, 0, 0), (0, 0, 1)), 0.006)
            self.knuckles = {**self.knuckles, key: [(toe - 0.02 * k, y - 0.03, 0.035), (hip.x, y - 0.04, (hip.z + ankle.z) * 0.55)]}
            return
        a, b, c, fist, brawn = self.joints[key]
        s = -1 if key.endswith(".R") else 1
        y, half = a.y, 0.030 * (0.8 + 0.2 * brawn)
        w = brawn * k
        clay.add(flat_rope([(a.x, a.z, 0.066 * w), ((a.x * 0.45 + b.x * 0.55), (a.z * 0.45 + b.z * 0.55), 0.062 * w), (b.x, b.z, 0.050 * w),
                            ((b.x * 0.6 + c.x * 0.4), (b.z * 0.6 + c.z * 0.4), 0.054 * w), (c.x, c.z, 0.036 * w)],
                           y, half))
        clay.add(rope([(b.x + s * 0.040 * w, y - half * 0.7, b.z + 0.016), (b.x, y - half * 1.02, b.z), (b.x - s * 0.042 * w, y - half * 0.7, b.z + 0.010)],
                      0.008, 3), 0.012)
        way = (c - b).normalized()
        across = V((way.z, 0, -way.x)) * (1 if s < 0 else -1)                     # towards the body: where the thumb is
        palm = c + way * 0.055 * k
        w = k * (0.75 + 0.25 * brawn)
        clay.add(flat_rope([(c.x, c.z, 0.036 * w), (palm.x, palm.z, 0.054 * w)], y, 0.025, 1), 0.02)
        tips = []
        for off, long, spread, fat in ((0.040, 0.115, 0.34, 0.0225), (0.0, 0.135, 0.02, 0.0240), (-0.042, 0.105, -0.40, 0.0215)):
            root = palm + across * off * w + way * 0.022 * w
            if fist:
                mid, tip = root + way * 0.040 * w, root + way * 0.030 * w - across * 0.004
                clay.add(ball(mid + V((0, -0.006, 0)), (fat * 1.25 * w, 0.034, fat * 1.7 * w)), 0.006)
                clay.add(ball(tip - way * 0.030 * w + V((0, -0.030, 0)), (fat * 1.1 * w, 0.014, fat * 1.2 * w)), 0.005)
                tips.append(tuple(mid + V((0, -0.03, 0))))
                continue
            dir_ = (way + across * spread).normalized()
            knuckle, tip = root + dir_ * long * 0.5 * w, root + (dir_ + across * spread * 0.25).normalized() * long * w
            line = [(p.x, p.z, fat * w * wide) for p, wide in ((root, 1.05), (knuckle, 0.95), (tip, 1.08))]
            clay.add(flat_rope(line, y, 0.0175, 3), 0.010)
            tips += [tuple(tip + V((0, -0.01, 0))), tuple(knuckle + V((0, -0.015, 0)))]
        self.knuckles = {**self.knuckles, key: tips}

    # ------------------------------------------------------------------ places

    def _places(self):
        self.at = {"crown": self.edge(88), "eye.R": self.eyes[".R"][0], "eye.L": self.eyes[".L"][0], "chest": self.front(*self.spot(0, 0.42)),
                   "waist": self.front(*self.spot(0, 0.20)),
                   "mouth": self.front(self.mouth_edge[0] + 0.03, self.mouth_edge[1] + self.lip_lines["upper"][3][2] * 2), "nose": self.edge(150)}
        if self.nose_line:
            x, z, r = self.nose_line[2]
            self.at["nose"] = np.array((x - r, float(self.middle(np.float32(x), np.float32(z))), z), "f4")
        for side in (".R", ".L"):
            if "arm" + side in self.joints:
                a, b, c = self.joints["arm" + side][:3]
                self.at.update({"shoulder" + side: a, "elbow" + side: b, "wrist" + side: c, "hand" + side: c + (c - b).normalized() * 0.075 * self.size})
            hip, ankle = self.joints["leg" + side]
            self.at.update({"hip" + side: hip, "ankle" + side: ankle, "foot" + side: ankle + V((-0.10 * self.size, 0, -0.04))})


def _like(clay, other):
    """One clay, read at the cubes of another."""
    x, y, z = other.grid()
    pts = np.stack([a.ravel() for a in np.broadcast_arrays(x, y, z)], 1)
    new = other.blank()
    inside = np.all((pts > clay.low) & (pts < clay.low + clay.voxel * (clay.count - 1)), axis=1)
    d = np.full(len(pts), 0.1, "f4")
    d[inside] = clay.distance(pts[inside])
    new.d = d.reshape(other.d.shape)
    return new
