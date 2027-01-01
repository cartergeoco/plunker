"""Auntie Mildew, a Foggler from Soup, old, and 2.3 m tall with her curlers on. She tied a real knot into her neck so as not to forget
something, and has forgotten what. Above the fog: pearls that go round seven times, curlers, badly put on eye shadow. Below it: an apron,
bloomers, stockings that gave up, checked slippers, and a knitted tube for the neck that she cannot finish, because the knot is in the way."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from fogglers import *

kit.reset()

# ------------------------------------------------------------------- colours


def printed(name, color, prints, rough=0.88, dab=30, contrast=1.3, relief=0.0007, thread="#f3e6c4", stain="#7a5230"):
    """Painted cloth like fabric(), with patterns on it. prints: {mask: colour}. More masks: "thread" for stitches, "stain"."""
    s = Shader(name)
    broad, fine, mottle = s.dabs(dab, (0.45, 1, 1), 0.3), s.dabs(dab * 2.6, (0.4, 1, 1), 0.25), s.noise(dab * 0.25, 4, 0.55)
    up = s.node("ShaderNodeSeparateXYZ", [s.node("ShaderNodeNewGeometry", output="Normal")], output=2) * 0.5 + 0.5
    tone = (broad * 0.32 + fine * 0.2 + mottle * 0.6 - 0.52) * contrast + 0.5 + (up - 0.5) * 0.3

    def shades(base):
        return s.mix(s.mix(rgb(shift(base, -0.40)), rgb(base), tone.step(0.0, 0.5)), rgb(shift(base, 0.3)), tone.step(0.5, 1.0) * 0.7)
    c = shades(color)
    for key, other in prints.items():
        c = s.mix(c, shades(other), (s.mask(key) + (fine - 0.5) * 0.12 * s.mask(key).step(0.02, 0.3)).step(0.35, 0.65))
    c = s.mix(c, rgb(stain), s.mask("stain") * (mottle * 0.7 + 0.3))
    edge, hollow = s.edges(0.004) * fine.step(0.05, 0.6), s.cavity(0.014)
    c = s.mix(c, rgb(shift(color, 0.5)), edge * 0.35)
    c = s.mix(c, rgb(shift(color, -0.70)), hollow * 0.65)
    c = s.mix(c, rgb(thread), s.mask("thread") * 0.9)
    return s.done(c, rough=fine * 0.14 + rough - 0.07 + hollow * 0.08, height=broad * 0.5 + fine * 0.35, depth=relief)


PEACH, PINK, CREAM, SKY, MOSS, TEAL = "#ee7f4f", "#e8759d", "#f3e3c3", "#a3c1cb", "#5f6c40", "#1f6f78"
wool = fabric("Moss", MOSS, light="#8f9a62", dark="#262f18", rough=0.96, dab=55, weave=0, wear=0.45, contrast=1.3, relief=0.0004)
pearl = flesh("Pearl", "#efe0c8", light="#fffaf0", dark="#a5876f", flush="#e9a79f", rough=0.18, dab=90, pores=0.00005)
foam = fabric("Curler", PINK, light="#ffb3cb", dark="#8d2a52", rough=0.42, dab=50, weave=0, contrast=1.1)
hair = fabric("Hair", "#b7b0d2", light="#efebfa", dark="#5f5885", rough=0.5, dab=70, weave=0, contrast=1.4)
elastic = fabric("Band", TEAL, light="#4fa0a6", dark="#0f3f46", rough=0.7, dab=60, weave=0)
linen = printed("Apron", SKY, {"petals": CREAM, "leaves": MOSS, "hearts": PINK, "patch": "#c9858f", "trim": PINK})
cotton = fabric("Bloomers", CREAM, light="#fff8e8", dark="#94795a", accent="#b98e5e", rough=0.92, dab=26, weave=900, amount=0.25, contrast=1.4)
stocking = fabric("Stockings", "#7d5232", light="#b3855a", dark="#35200f", rough=0.9, dab=30, weave=1200, contrast=1.5)
felt = printed("Slippers", "#41687f", {"checks": "#e3d4b4", "cross": "#8ba5aa", "trim": "#2a4352"}, rough=0.95)
fluff = fabric("Fluff", "#eadcc0", light="#fff8e8", dark="#8f7757", rough=0.98, dab=70, weave=0)
steel = fabric("Needles", "#c9a24a", light="#f4dd9a", dark="#6d4d1c", rough=0.3, dab=60, weave=0, metal=0.85, relief=0.0002)
enamel = flesh("Tooth", "#d9bd6e", light="#f3e3a8", dark="#7a5422", flush="#8a4a2c", rough=0.22, dab=60, pores=0.0001)
warty = flesh("Mole", "#8f4436", light="#c2735a", dark="#4a1c1a", rough=0.4, dab=90)

# --------------------------------------------------- the knot, and who wears it

# An overhand knot, pulled tight by a small simulation in which a tube cannot pass through itself: x, y, z, radius.
KNOT = [(0.000, 0.020, 0.800, 0.112), (-0.015, 0.020, 0.880, 0.094), (-0.035, 0.021, 0.994, 0.079), (-0.065, 0.027, 1.114, 0.071),
        (-0.105, 0.038, 1.231, 0.066), (-0.130, 0.056, 1.291, 0.066), (-0.166, 0.091, 1.339, 0.069), (-0.213, 0.097, 1.391, 0.074),
        (-0.244, 0.071, 1.447, 0.077), (-0.246, 0.021, 1.495, 0.077), (-0.218, -0.036, 1.524, 0.075), (-0.164, -0.080, 1.526, 0.072),
        (-0.101, -0.098, 1.503, 0.072), (-0.046, -0.082, 1.463, 0.074), (-0.016, -0.037, 1.419, 0.076), (-0.012, 0.021, 1.380, 0.076),
        (-0.012, 0.079, 1.340, 0.075), (-0.027, 0.133, 1.298, 0.075), (-0.072, 0.164, 1.255, 0.074), (-0.134, 0.163, 1.223, 0.074),
        (-0.194, 0.130, 1.212, 0.076), (-0.236, 0.077, 1.227, 0.076), (-0.249, 0.022, 1.267, 0.074), (-0.231, -0.018, 1.322, 0.071),
        (-0.166, 0.000, 1.415, 0.065), (-0.108, 0.030, 1.504, 0.065), (-0.055, 0.045, 1.635, 0.068), (-0.020, 0.052, 1.780, 0.075),
        (0.000, 0.045, 1.900, 0.084), (0.005, -0.010, 2.005, 0.093), (0.000, -0.140, 2.055, 0.101), (0.000, -0.260, 1.990, 0.105)]
MIDDLE, HEAD = V((-0.130, 0.030, 1.370)), 1.22                                    # of the knot, and how large her head is
fine_line, fine_s = smooth(KNOT, 0.009)


def at_knot(number):
    """How far along the neck, from 0 to 1, a point of KNOT is."""
    return float(fine_s[np.argmin(np.linalg.norm(fine_line - np.array(KNOT[number][:3], "f4"), axis=1))] / fine_s[-1])


class Mildew(Foggler):
    """What is the front of a neck is carried along it, and a knot twists it. She turns it back on the way, so that the top of her head
    is on top. Above and below the knot the blood is stuck: veins, and red skin."""

    own_veins = {}

    def _lay_neck(self, neck, path):
        super()._lay_neck(neck, path)
        first, last = (int(np.argmin(np.abs(self.s / self.length - at_knot(i)))) for i in (5, 25))
        f, l, w = self.front[last], self.left[last], self.way[last]
        ahead = np.array((0, -1, 0)) + w * w[1]
        b = math.atan2(ahead @ l, ahead @ f) * smoothstep(self.s[first], self.s[last], self.s)[:, None]
        self.front = (self.front * np.cos(b) + self.left * np.sin(b)).astype("f4")
        self.left = np.cross(self.way, self.front).astype("f4")

    def skins(self):
        out = super().skins()
        for piece in out:
            def more_of(mask, values):
                layer, known = piece.high.data.attributes.get(mask), np.zeros(len(piece._points), "f4")
                if layer:
                    layer.data.foreach_get("value", known)
                piece._write(mask, np.maximum(known, values))
            if piece.name in self.own_veins:
                more_of("stripes", along(self.own_veins[piece.name], 0.0052)(piece._points) * 0.62)
            if piece.name == "Body":
                more_of("flush", 0.62 * smoothstep(0.29, 0.17, np.linalg.norm(piece._points - np.array(MIDDLE, "f4"), axis=1)))
        return out


end = 1 - 0.17 * HEAD / fine_s[-1]
joints = [0.0, at_knot(2), at_knot(5), at_knot(24)]                               # the whole knot hangs on one bone, neck3
joints += [joints[3] + (end - joints[3]) * k / 5 for k in range(1, 5)]
LOOKS = ((-0.35, -1, -0.45), (0.05, -1, 0.02))
who = Mildew(path=KNOT, joints=joints, belly=1.05, head=HEAD, eyes=(0.057, 0.094), lids=(-0.12, 0.46), age=1.0, tone=PEACH, seed=7, looks=LOOKS,
             hands=((-0.375, -0.130, 0.600), (0.345, -0.085, 0.470)), gape=0.45, blood=0.9, drool=0.5, shadow="#4fb0b4", brows=(-0.05, 0.22))
who.FACES = {**Foggler.FACES, "Body": 7000, "Leg": 700}
F, L = who.FACE, who.length
rng = np.random.default_rng(4)


def squiggle(clay, a, b, u0, u1, angle, seed, steps=11, reach=0.12):
    """A vein that wanders over a limb from a to b. angle: 0 is ahead."""
    way, wild = (b - a).normalized(), np.random.default_rng(seed)
    front = (V((0, -1, 0)) + way * way.y).normalized()
    left, out = way.cross(front), []
    for u in np.linspace(u0, u1, steps):
        angle += wild.normal(0, 0.28)
        c = a.lerp(b, u)
        out.append(skin_point(clay, c, c + front * math.cos(angle) + left * math.sin(angle), 0.0, reach))
    return curve(out, 4)


neck_veins = []
for t0, t1, angle in ((at_knot(25) + 0.045, at_knot(27) + 0.01, -35), (at_knot(25) + 0.050, at_knot(27), 20), (at_knot(25) + 0.05, at_knot(27) + 0.02, 75),
                      (at_knot(2) + 0.02, at_knot(4), 25), (at_knot(2) + 0.02, at_knot(4), -50)):
    wander = angle + np.cumsum(rng.normal(0, 11, 9))
    neck_veins.append(curve([who.round_neck(t, b, 0.0) for t, b in zip(np.linspace(t0, t1, 9), wander)], 4))
for first, last, lean in ((7, 12, 0.25), (9, 14, -0.45), (19, 23, 0.1)):            # over the outside of the knot
    line = []
    for t in np.linspace(at_knot(first), at_knot(last), 10):
        p, way, r = who.neck_at(t)
        out = (p - MIDDLE) - way * way.dot(p - MIDDLE)
        out = (Matrix.Rotation(lean + 0.25 * math.sin(t * 90), 3, way) @ out).normalized()
        line.append(skin_point(who.clays["neck"], p, p + out, 0.0, r + 0.03))
    neck_veins.append(curve(line, 4))
for clay in (who.clays["skin"], who.detail):
    for t, fat in ((at_knot(26) + 0.006 / L, 0.013), (at_knot(26) + 0.250 / L, 0.014), (at_knot(2) + 0.050 / L, 0.012)):   # it bulges where something is tied round it
        p, way, r = who.neck_at(t)
        clay.add(ring(p, way, r * 0.97, fat, 22), 0.016)
    for line in neck_veins:
        for p, q in zip(line, line[1:]):
            clay.add(limb(p, 0.0036, q, 0.0036), 0.006)
who.own_veins = {"Body": neck_veins}
for i, side in enumerate((".R", ".L")):
    b = who.bones
    who.own_veins["Leg" + side] = [squiggle(who.clays["leg" + side], b[bone].head, b[bone].tail, u0, u1, angle, 10 * i + k)
                               for k, (bone, u0, u1, angle) in enumerate((("thigh" + side, 0.4, 1.0, -0.3), ("thigh" + side, 0.5, 1.0, 1.0), ("shin" + side, 0.0, 0.5, -0.5),
                                                                          ("shin" + side, 0.0, 0.5, 0.7)))]
    who.own_veins["Arm" + side] = [squiggle(who.clays["arm" + side], b["forearm" + side].head, b["forearm" + side].tail, 0.05, 1.0, angle, 40 + 10 * i + k)
                               for k, angle in enumerate((-1.0, 0.6))]
for piece in who.pieces:
    if piece.name in ("Lid.R", "Lid.L"):                                          # eye shadow, put on without looking
        c, r = who.eyes[piece.name[3:]]
        p = piece._points
        high = (p[:, 2] - p[:, 2].min()) / r + 0.22 * noise(*p.T, 45, 6) + 0.25 * (p[:, 0] - c.x) / r
        piece._write("tips", smoothstep(0.10, 0.22, high) * (1 - smoothstep(0.80, 1.05, high)))

# ----------------------------------------------------------------- how cloth lies


def form(clays, low, high, voxel, room=0.09):
    """A fresh clay that knows the true distance to others, far enough out for cloth around them."""
    new = Clay(low, high, voxel)
    for clay in clays if isinstance(clays, (list, tuple)) else [clays]:
        ob = clay.mesh("Form")
        new.add_mesh(ob, band=int(room / new.voxel) + 2)
        bpy.data.objects.remove(ob)
    return new


def draped(clay):
    """Cloth does not follow a belly back in: below the widest part it falls straight down."""
    clay.d = np.minimum.accumulate(clay.d[:, :, ::-1], 2)[:, :, ::-1]
    return clay


def wound(line, x, y, z):
    """How points lie to a line of (x, y, z, radius): metres from it, metres along it, the angle round it (0 is ahead, more is to her left), and its radius there."""
    x, y, z = np.broadcast_arrays(x, y, z)
    best, s, angle, r = np.full(x.shape, 1e9, "f4"), *(np.zeros(x.shape, "f4") for _ in range(3))
    start = 0.0
    for a, b in zip(np.array(line, "f4"), np.array(line, "f4")[1:]):
        way = b[:3] - a[:3]
        long = float(np.linalg.norm(way))
        way /= long
        front = np.array((0, -1, 0), "f4") + way * way[1]
        front /= np.linalg.norm(front)
        side = np.cross(way, front)
        q = [x - a[0], y - a[1], z - a[2]]
        t = np.clip(sum(q[i] * way[i] for i in range(3)), 0, long)
        q = [q[i] - way[i] * t for i in range(3)]
        d = np.sqrt(sum(q[i] ** 2 for i in range(3)))
        closer = d < best
        best, s = np.where(closer, d, best), np.where(closer, start + t, s)
        angle = np.where(closer, np.arctan2(sum(q[i] * side[i] for i in range(3)), sum(q[i] * front[i] for i in range(3))), angle)
        r = np.where(closer, a[3] + (b[3] - a[3]) * t / long, r)
        start += long
    return best, s, angle, r


def sleeve(line, outside, voxel, room=0.05):
    """A tube of cloth round a line. outside(s, angle, radius) is how far out it reaches. It ends flat at both ends of the line."""
    line = np.array(line, "f4")
    wide = line[:, 3].max() + room
    clay = Clay(line[:, :3].min(0) - wide, line[:, :3].max(0) + wide, voxel)
    d, s, angle, r = wound(line, *clay.grid())
    clay.d = ((d - outside(s, angle, r)) * 0.8).astype("f4")
    for a, b in ((line[0], line[1]), (line[-1], line[-2])):
        clay.cut(half_space(a[:3], b[:3] - a[:3]), 0.012)
    return clay


def ribbon(clay, line, middle, width, thick=0.0035, melt=0.002):
    """A flat band along points on a surface around middle."""
    line = [V(p[:3]) for p in line]
    for a, b in zip(line, line[1:]):
        across = (b - a).cross((a + b) / 2 - V(middle(a) if callable(middle) else middle)).normalized()
        for w in np.linspace(-width / 2, width / 2, max(3, int(width / (thick * 1.3)))):
            clay.add(limb(a + across * w, thick, b + across * w, thick), melt)
    return clay


# ------------------------------------------------------------ the knitted tube

COLUMNS, ROW = 19, 0.022
tube_line = [(*who.neck_at(t)[0], who.neck_at(t)[2]) for t in np.linspace(at_knot(0) + 0.012, at_knot(2) + 0.032, 24)]
TALL = float(np.linalg.norm(np.diff(np.array(tube_line)[:, :3], axis=0), axis=1).sum())


def knitted(s, angle, r):
    lean = s + 0.012 * np.sin(angle + 0.8) + 0.007 * np.sin(2 * angle)            # it has slipped, and not evenly
    folds = 0.016 * np.exp(-(((lean * 1000 + 20 * np.sin(angle * 0.5)) % 70 - 35) / 15) ** 2) * smoothstep(0.0, 0.06, s) * smoothstep(TALL, TALL - 0.05, s)
    across = np.abs((angle / math.tau * COLUMNS) % 1 * 2 - 1)
    up = (s / ROW + 0.62 * across) % 1
    stitch = np.sqrt(np.clip(1 - (2 * across - 1) ** 2, 0, 1)) * np.sin(np.pi * up) ** 0.55
    end = np.minimum(s, TALL - s)
    rim = np.exp(-((end - 0.016) / 0.014) ** 2)
    ribs = np.abs(np.cos(angle * COLUMNS * 0.75)) ** 0.7
    border = 1 - smoothstep(0.034, 0.038, end)
    return r + 0.008 + folds + rim * 0.016 + 0.0080 * (stitch * (1 - border) + ribs * border)


tube = sleeve(tube_line, knitted, 0.0024)
who.add(Piece("Tube", tube, wool, 1100, weights=who._hold))
who.under.append((tube, 0.014))

# ------------------------------------------------------------- seven rounds of pearls

PEARL, ROUNDS, EACH = 0.0146, 7, 19
strings = Clay((-0.26, -0.24, 1.58), (0.20, 0.26, 1.98), 0.0020)
t0 = at_knot(26) + 0.030 / L
beads = []
for i in range(ROUNDS * EACH):
    turned = 360 * i / EACH
    sag = (0.5 + 0.5 * math.cos(math.radians(turned))) * (0.018 + 0.005 * math.sin(i // EACH * 2.4)) / L
    t = t0 + PEARL * 1.97 * i / EACH / L - sag
    beads.append(V(who.round_neck(t, turned, PEARL * (0.70 + 0.25 * rng.random())).tolist()))
    strings.add(ball(beads[-1], PEARL * rng.uniform(0.88, 1.12)))
who.add(Piece("Pearls", strings, pearl, 1250, "Eye", {"flush": near(*[(p, 0.02) for p in beads[::5]])}, weights=who._hold, thin=True))

# ------------------------------------------------------------- curlers, hair and band

# Metres back from the face, angle round the neck (180 is on top), turn of the axis, length, thickness
ROLLS = [(0.045, 181, 4, 0.128, 0.052), (0.058, 137, 7, 0.118, 0.048), (0.052, 224, -5, 0.122, 0.049),
         (0.118, 102, 82, 0.122, 0.044), (0.124, 259, 97, 0.126, 0.045), (0.178, 179, -8, 0.150, 0.052)]
top_of = [who.clays["head"], who.clays["neck"]]
M = who.neck_at(1 - 0.13 / L)[0]
who.bones["curls"] = Bone(M + V((0, 0, 0.10)), M + V((0, 0, 0.26)), "head", 0.16)


def curler(number, back, angle, spin, long, thick):
    """A pink tube, open at both ends, with a lock of hair wound round its middle."""
    middle, way, _ = who.neck_at(1 - back / L)
    out = who.neck_side(1 - back / L, angle)
    c = V(skin_point(top_of, middle, middle + out, thick * 0.88, 0.26).tolist())
    a = (out.cross(way) * math.cos(math.radians(spin)) + way * math.sin(math.radians(spin))).normalized()
    room = V((1, 1, 1)) * (long * 0.5 + 0.035)
    lock = Clay(c - room, c + room, 0.0019)
    d, s, turned, _ = wound([(*(c - a * long / 2), thick), (*(c + a * long / 2), thick)], *lock.grid())
    s = s - long / 2 + 0.004 * np.sin(turned + number)
    strand = np.abs(noise(s + 0.0006 * turned, 0 * s, 0 * s, 150, number)) ** 0.7
    bulge = thick * (1.13 - 0.20 * np.abs(s / (long * 0.27)) ** 3) + 0.006 * strand
    lock.d = (np.maximum(d - bulge, np.abs(s) - long * 0.27) * 0.85).astype("f4")
    roll = Clay(c - room, c + room, 0.0018)
    roll.add(disc(c, a, thick * 0.90, long / 2, 0.004))
    for e in (-1, 1):
        roll.add(ring(c + a * e * (long / 2 - 0.004), a, thick * 0.91, 0.0068, 22), 0.002)
    roll.cut(disc(c, a, thick * 0.64, long, 0.002), 0.004)
    side = a.orthogonal().normalized()
    for e in (-1, 1):
        for k in range(9):
            roll.cut(ball(c + a * e * (long / 2 - 0.019) + Matrix.Rotation(math.tau * k / 9 + number, 3, a) @ side * thick * 0.91, 0.0052), 0.002)
    who.add(Piece(f"Curler{number}", roll, foam, 150, bone="curls", under=[(lock, 0.004)], thin=True), Piece(f"Lock{number}", lock, hair, 110, bone="curls"))


    return c, a, long


homes = [curler(number, *one) for number, one in enumerate(ROLLS, 1)]
c, a, long = homes[4]                                                             # somebody has moved into the one over her right ear
a = a if a.y < 0 else -a
up = V((-0.25, 0, 1)).normalized()
way = [c - a * 0.02, c + a * (long * 0.5 + 0.006), c + a * (long * 0.5 + 0.030) + up * 0.006, c + a * (long * 0.5 + 0.044) + up * 0.030, c + a * (long * 0.5 + 0.042) + up * 0.052]
worm = Clay(np.min(way, 0) - 0.03, np.max(way, 0) + 0.03, 0.0014)
body_line = curve([(*p, r) for p, r in zip(way, (0.019, 0.0185, 0.0165, 0.0145, 0.0150))], 7)
for k, (p, q) in enumerate(zip(body_line, body_line[1:])):
    worm.add(limb(p[:3], float(p[3]) * (1.10 if k % 3 == 0 else 0.94), q[:3], float(q[3]) * (1.10 if k % 3 == 2 else 0.94)), 0.004)
peep = way[-1] + up * 0.010 + V((0.004, -0.010, 0))
worm.add(ball(peep + V((0, 0.005, 0)), 0.0185), 0.006).cut(ball(peep, 0.0165), 0.001)
who.bones["worm"] = Bone(way[1], way[-1], "curls", 0.02, (0, -1, 0))
who.add(Piece("Worm", worm, flesh("Worm", "#cdbb62", light="#f0e6a0", dark="#6f5a24", flush="#c4564e", rough=0.22, dab=90), 110, "Skin", {"flush": near((peep, 0.03))}, bone="worm"),
        eye(".Worm", peep, 0.0160, iris="#c9443a", look=(0.25, -1, -0.05), iris_size=26, pupil_size=13, slit=0.5, parent="worm", faces=90))

scalp = form(top_of, M - V((0.26, 0.28, 0.16)), M + V((0.26, 0.28, 0.24)), 0.0032, 0.03)
x, y, z = np.broadcast_arrays(*scalp.grid())
s, a, _ = who.along_neck(np.stack((x, y, z), -1).reshape(-1, 3))
s, a = s.reshape(x.shape), a.reshape(x.shape)
outline = np.maximum(np.maximum((1.60 - np.abs(a)) * 0.10 + 0.008 * np.cos(s * 90), L - 0.360 + 0.018 * np.cos(a * 9) - s), F.y - 0.034 - y)
strands = np.abs(noise(a * 7, s * 2.2, 0 * s, 3.0, 12)) ** 0.7
scalp.d = np.maximum(scalp.d - 0.006 - 0.007 * strands, outline * 0.8).astype("f4")
for back, angle, side in ((0.30, 120, 1), (0.33, 160, -1), (0.34, 205, 1), (0.28, 246, -1), (0.06, 196, -1)):       # what would not be wound up
    t = 1 - back / L
    p, out, way = V(who.round_neck(t, angle, -0.004).tolist()), who.neck_side(t, angle), -who.neck_at(t)[1]
    if back < 0.1:
        way = V((side * 0.7, -0.5, 0.2)).normalized()
    left = out.cross(way)
    scalp.add(rope([(*p, 0.0060), (*(p + way * 0.030 + out * 0.012), 0.0056), (*(p + way * 0.052 + out * 0.030 + left * side * 0.012), 0.0046),
                    (*(p + way * 0.056 + out * 0.050 + left * side * 0.030), 0.0036), (*(p + way * 0.040 + out * 0.058 + left * side * 0.044), 0.0028)], 0, 5), 0.004)


def head_or_neck(p, head="head"):
    back = smoothstep(0.03, 0.16, (p[:, 1] - F.y) / HEAD)
    return {"neck8": back, head: 1 - back}


who.add(Piece("Hair", scalp, hair, 480, weights=head_or_neck, thin=True))
band_way = lambda q: M + V((math.sin(w := 1.66 - 0.50 * (0.5 - 0.5 * math.cos(q)) ** 1.4 + 0.03 * math.sin(3 * q)) * math.sin(q), math.sin(w) * math.cos(q), math.cos(w))) * 0.3
band_line = onto([scalp, who.clays["head"]], [band_way(q) for q in np.linspace(0, math.tau, 26, False)], M, 0.003, 3, True)
band = Clay(np.min(band_line, 0) - 0.02, np.max(band_line, 0) + 0.02, 0.0021)
for k, (p, q) in enumerate(zip(band_line, band_line[1:])):
    band.add(limb(p, 0.0066 + 0.0012 * (k % 2), q, 0.0078 - 0.0012 * (k % 2)), 0.002)
who.add(Piece("Band", band, elastic, 260, weights=head_or_neck, thin=True))

# ------------------------------------------------------------------ the apron

body = draped(form(who.clays["body"], (-0.38, -0.44, 0.20), (0.38, 0.24, 0.92), 0.0038))
WAIST, TOP, POCKET, PATCH = 0.655, 0.800, -0.40, (0.50, 0.425)


def apron_sheet(x, y, z):
    """How far the cloth is from the body, how far a point is from its outline (below 0 is inside), and the angle round the body. It hangs crooked."""
    angle = np.arctan2(x, -(y - 0.02))
    hem = 0.345 - 0.080 * smoothstep(0.7, -1.2, angle) + 0.010 * np.sin(angle * 3 + 1)
    low_ = smoothstep(WAIST, hem, z)
    fold = np.cos(angle * 10 + 1.5 * np.sin(angle * 2.3) + 0.4)
    frill = smoothstep(hem + 0.062, hem + 0.02, z)
    off = 0.011 + low_ * (0.034 + 0.020 * fold) + frill * 0.013 * np.cos(angle * 31 + 2 * np.sin(angle * 3)) \
        + 0.005 * np.exp(-((z - hem - 0.066) / 0.006) ** 2) + 0.007 * noise(x, y, z * 0.35, 17, 3) + 0.003 * noise(x, y, z * 0.7, 40, 4)
    wide = 0.118 + 0.33 * smoothstep(0.715, 0.640, z)
    edge = np.maximum(np.maximum(np.abs(angle) * np.hypot(x, y - 0.02) - wide, z - TOP - 0.10 * x - 0.008 * np.cos(x * 30)), hem - z)
    return off, edge, angle


x, y, z = np.broadcast_arrays(*body.grid())
off, edge, angle = apron_sheet(x, y, z)
apron = body.copy()
apron.d = np.maximum(np.abs(body.d - off) * 0.85 - 0.0050 - 0.0030 * np.exp(-(edge / 0.009) ** 2), edge).astype("f4")
pocket = np.maximum(np.abs(angle - POCKET) * np.hypot(x, y) - 0.070 - 0.012 * smoothstep(0.42, 0.53, z), np.abs(z - 0.480) - 0.060)
sack = np.maximum(np.maximum(body.d - off - 0.026 * smoothstep(0.40, 0.50, z) - 0.008, off - body.d), pocket)
apron.d = np.minimum(apron.d, sack.astype("f4"))
places = scatter(apron, 24, 5, lambda p: ((p[:, 1] < -0.02) & (p[:, 2] > 0.36) & (p[:, 2] < TOP - 0.04) & (apron_sheet(*p.T)[1] < -0.035)
                                          & (np.abs(apron_sheet(*p.T)[2] - POCKET) + np.abs(p[:, 2] - 0.48) > 0.10)).astype("f4"), 0.100)
flowers = [(p, outward(apron, p), rng.uniform(0, 6), (0.020, 0.030, 0.041)[k % 3]) for k, p in enumerate(places)]


def blossom(part):
    def fn(p):
        out = np.zeros(len(p), "f4")
        for c, n, spin, r in flowers:
            side = V((0, 0, 1)).cross(n).normalized()
            q = p - c
            u, v = q @ np.array(side, "f4"), q @ np.array(n.cross(side), "f4")
            far, a = np.hypot(u, v) / r, np.arctan2(v, u) + spin
            if part == "petals":
                new = 1 - smoothstep(0.90, 1.05, far / (0.74 + 0.26 * np.cos(5 * a)))
            elif part == "hearts":
                new = 1 - smoothstep(0.26, 0.36, far)
            else:
                leaf = np.minimum(np.hypot(np.cos(a) * far - 1.15, np.sin(a) * far * 2.3), np.hypot(np.cos(a + 2.4) * far - 1.1, np.sin(a + 2.4) * far * 2.3))
                new = 1 - smoothstep(0.40, 0.52, leaf)
            out = np.maximum(out, new)
        return out
    return fn


def trim(p):
    _, edge, angle = apron_sheet(*p.T)
    pouch = np.maximum(np.abs(angle - POCKET) * np.hypot(p[:, 0], p[:, 1]) - 0.082, np.abs(p[:, 2] - 0.531) - 0.011)
    return np.maximum(smoothstep(-0.014, -0.010, edge), 1 - smoothstep(-0.002, 0.002, pouch))


def on_patch(p):
    u, v = (np.arctan2(p[:, 0], -(p[:, 1] - 0.02)) - PATCH[0]) * 0.27, p[:, 2] - PATCH[1]
    return np.maximum(np.abs(u * 0.98 + v * 0.20) * 0.95, np.abs(v * 0.98 - u * 0.20)), u - v


def stitches(p):
    far, run = on_patch(p)
    return (1 - smoothstep(0.0016, 0.0030, np.abs(far - 0.030))) * smoothstep(-0.2, 0.3, np.sin(run * 480))


def tea(p):
    """A ring from a cup, a splash, and what ran down from it."""
    u, v = np.arctan2(p[:, 0], -(p[:, 1] - 0.02)) * 0.27, p[:, 2]
    far = np.hypot(u - 0.030, v - 0.600)
    ring_ = (1 - smoothstep(0.004, 0.009, np.abs(far - 0.038))) * smoothstep(-0.9, 0.2, np.sin(np.arctan2(v - 0.60, u - 0.03) + 0.6))
    blot = 1 - smoothstep(0.016, 0.026, np.hypot(u - 0.066, (v - 0.545) * 0.6) + 0.006 * noise(u, v, 0 * u, 70, 3))
    meal = smoothstep(0.35, 0.75, noise(u, v, 0 * u, 24, 8)) * smoothstep(0.60, 0.68, v) * 0.8 + smoothstep(0.45, 0.80, noise(u, v * 0.5, 0 * u, 17, 9)) * smoothstep(0.50, 0.36, v) * 0.7
    return np.maximum(np.maximum(ring_, blot * 0.9), meal)


def hangs(p):
    """The bib holds to the body, and the skirt swings from the belly."""
    ahead = smoothstep(0.0, -0.20, p[:, 1]) * smoothstep(0.74, 0.60, p[:, 2]) * 0.85
    down, low_ = smoothstep(0.58, 0.44, p[:, 2]), smoothstep(0.46, 0.34, p[:, 2])
    return {"hips": (1 - down) * (1 - ahead), "belly": (1 - down) * ahead, "apron1": down * (1 - low_), "apron2": down * low_}


who.bones.update(chain("apron", [(0, -0.235, 0.60), (0, -0.315, 0.46), (0, -0.335, 0.30)], "belly", 0.20))
who.add(Piece("Apron", apron, linen, 1550, weights=hangs, thin=True,
              masks={"petals": blossom("petals"), "hearts": blossom("hearts"), "leaves": blossom("leaves"), "trim": trim, "stain": tea,
                     "patch": lambda p: 1 - smoothstep(0.036, 0.039, on_patch(p)[0]), "thread": stitches}))

waist = lambda p: (0, 0.02, p[2])
strap, ties = Clay((-0.24, -0.34, 0.74), (0.24, 0.26, 0.96), 0.0026), Clay((-0.34, -0.20, 0.42), (0.34, 0.38, 0.72), 0.0028)
halter = onto([apron, who.clays["skin"]], [(-0.108, -0.20, 0.778), (-0.150, -0.11, 0.826), (-0.155, 0.0, 0.868), (-0.10, 0.13, 0.885), (0.0, 0.17, 0.880),
                                            (0.10, 0.13, 0.880), (0.155, 0.0, 0.866), (0.145, -0.11, 0.835), (0.108, -0.20, 0.798)], waist, 0.003)
pinks = printed("Ties", PINK, {})
ribbon(strap, halter, waist, 0.028, 0.0046)
girdle = onto([who.clays["skin"]], [(0.30 * math.sin(q), 0.02 - 0.30 * math.cos(q), 0.645 - 0.012 * math.sin(q * 2)) for q in np.linspace(1.35, math.tau - 1.35, 15)], waist, 0.010)
ribbon(ties, girdle, waist, 0.030, 0.0042)
back = V(girdle[len(girdle) // 2].tolist())
for s, drop in ((-1, 0.014), (1, -0.008)):
    ties.add(ball(back + V((s * 0.070, 0.026, 0.008 - drop)), (0.064, 0.021, 0.038), (0, s * (10 + 500 * drop), s * 14)), 0.004)
    ties.cut(ball(back + V((s * 0.100, 0.032, 0.008 - drop * 1.3)), (0.042, 0.012, 0.024), (0, s * (10 + 500 * drop), s * 14)), 0.004)
    ribbon(ties, curve([back + V((s * 0.010, 0.020, 0)), back + V((s * 0.035, 0.055, -0.055)), back + V((s * (0.048 + drop), 0.066, -0.140 - 3 * drop))], 5), lambda p: p + V((0, -1, 0)), 0.029, 0.0042)
ties.add(ball(back + V((0, 0.024, 0)), (0.021, 0.021, 0.024)), 0.003)
who.bones["bow"] = Bone(back + V((0, 0.03, -0.01)), back + V((0, 0.06, -0.16)), "hips", 0.05, (0, -1, 0))


def tails(p):
    low_ = smoothstep(back.z - 0.02, back.z - 0.09, p[:, 2]) * smoothstep(back.y - 0.02, back.y + 0.02, p[:, 1])
    return {"hips": 1 - low_, "bow": low_}


who.add(Piece("Strap", strap, pinks, 170, only=["hips", "neck1"], thin=True), Piece("Ties", ties, pinks, 360, weights=tails, thin=True))

# ------------------------------------------------------- what she is knitting, in the pocket

pouch = V((math.sin(POCKET), -math.cos(POCKET), 0))
skein = V(skin_point(apron, (0, 0, 0.560), pouch + V((0, 0, 0.560)), 0.016).tolist())
yarn = Clay(skein - V((0.06, 0.06, 0.06)), skein + V((0.06, 0.06, 0.06)), 0.0018)
yarn.add(ball(skein, (0.047, 0.045, 0.046)))
for k in range(26):
    axis = V(rng.normal(size=3).tolist()).normalized()
    yarn.cut(ring(skein + axis * rng.uniform(-0.020, 0.020), axis, 0.0455, 0.0012, 18), 0.005)
needles = Clay(skein - V((0.17, 0.10, 0.10)), skein + V((0.17, 0.10, 0.22)), 0.0017)
for way in (V((-0.50, -0.10, 0.80)), V((0.28, -0.16, 0.90))):
    way.normalize()
    needles.add(limb(skein - way * 0.05, 0.0044, skein + way * 0.155, 0.0044)).add(ball(skein + way * 0.157, 0.0092), 0.002)
hem_at = V(who.round_neck(at_knot(0) + 0.014, -38, 0.014).tolist())
loose = onto([apron, who.clays["skin"]], [(-0.085, -0.25, 0.760), (-0.115, -0.25, 0.690), (-0.080, -0.25, 0.630), (-0.120, -0.25, 0.590)], waist, 0.013)
thread = Clay(np.minimum(hem_at, skein) - 0.06, np.maximum(hem_at, skein) + 0.06, 0.0019)
thread.add(rope([tuple(hem_at), *[tuple(p) for p in loose[::3]], tuple(skein)], 0.0052, 4))
who.add(Piece("Yarn", yarn, wool, 110, bone="apron1"), Piece("Needles", needles, steel, 70, bone="apron1", thin=True), Piece("Thread", thread, wool, 60, weights=who._hold, thin=True))

# ------------------------------------------------------------- bloomers

pants = form(who.clays["body"], (-0.36, -0.36, 0.18), (0.36, 0.30, 0.66), 0.0040)
x, y, z = pants.grid()
pants.d = np.maximum(pants.d - 0.011 - 0.005 * noise(x, y, z * 0.3, 20, 9), z - 0.600).astype("f4")
for side in (".R", ".L"):
    a, b = who.bones["thigh" + side].head, who.bones["thigh" + side].tail
    leg = [(*(a + V((0, 0, 0.03))), 0.09), (*a.lerp(b, 0.5), 0.088), (*a.lerp(b, 0.92), 0.05)]
    d, s, angle, _ = wound(leg, x, y, z)
    stop = math.dist(leg[0][:3], leg[1][:3]) + math.dist(leg[1][:3], leg[2][:3])
    gather = stop - 0.036
    puff = 0.056 + 0.046 * np.sin(np.pi * np.clip((gather - s) / (gather * 1.5) + 0.02, 0, 0.5)) ** 0.6 + 0.0050 * np.cos(angle * 11 + 2 * np.sin(angle * 2)) * smoothstep(0, gather, s)
    frill = 0.056 + (s - gather) * 0.95 + 0.0060 * np.cos(angle * 15) * smoothstep(gather, stop, s)
    puff = np.where(s > gather, frill, puff) - 0.006 * np.exp(-((s - gather) / 0.006) ** 2)
    way = (b - a).normalized()
    trouser = pants.blank()
    trouser.d = np.maximum((d - puff) * 0.85, (x - leg[2][0]) * way.x + (y - leg[2][1]) * way.y + (z - leg[2][2]) * way.z).astype("f4")
    pants.merge(trouser, 0.030)
    pants.cut(limb(a.lerp(b, 0.86), 0.047, a.lerp(b, 1.2), 0.055), 0.003)
who.add(Piece("Bloomers", pants, cotton, 800, only=["hips", "belly", "thigh.R", "thigh.L"]))
who.under.append((pants, 0.012))

# --------------------------------------------------------------- stockings and slippers

for side, top, pitch, seed in ((".R", 0.42, 0.030, 2.0), (".L", 0.05, 0.036, 5.0)):
    a, b, foot = who.bones["shin" + side].head, who.bones["shin" + side].tail, who.bones["foot" + side]
    ahead = V((foot.tail.x - foot.head.x, foot.tail.y - foot.head.y, 0)).normalized()
    left = V((-ahead.y, ahead.x, 0))
    spin = math.degrees(math.atan2(ahead.x, -ahead.y))

    def spot(f, l, h):
        return V((b.x, b.y, 0)) + ahead * f + left * l + V((0, 0, h))

    def baggy(s, angle, r):
        lean = s / pitch + 0.30 * np.sin(angle + seed) + 0.16 * np.sin(2 * angle + 2 * seed) + 0.25 * np.sin(s * 31 + seed)
        return r + 0.008 + 0.025 * np.sqrt(np.abs(np.sin(np.pi * lean))) * (0.75 + 0.25 * np.sin(angle * 2 + seed * 3)) + 0.06 * s

    shin = [(*a.lerp(b, t), 0.040 - 0.008 * t) for t in np.linspace(top, 1.0, 6)] + [(*spot(0.0, 0, 0.050), 0.032)]
    sock = sleeve(shin, baggy, 0.0026, 0.060)
    who.add(Piece("Stocking" + side, sock, stocking, 380, only=["shin" + side, "foot" + side]))
    who.under.append((sock, 0.008))

    low, high = spot(0.10, 0, 0.06) - V((0.22, 0.22, 0.07)), spot(0.10, 0, 0.06) + V((0.22, 0.22, 0.12))
    shoe = form(who.clays["leg" + side], low, high, 0.0028, 0.03)
    shoe.swell(0.010).cut(half_space(spot(0, 0, 0.070), (0, 0, -1)), 0.010)
    shoe.add(ball(spot(0.165, 0, 0.034), (0.096, 0.112, 0.052), (0, 0, spin)), 0.035)
    shoe.add(limb(spot(0.03, 0, 0.046), 0.056, spot(0.13, 0, 0.040), 0.064), 0.03).add(ball(spot(-0.022, 0, 0.044), (0.058, 0.064, 0.054), (0, 0, spin)), 0.03)
    shoe.uneven(12, 0.006, int(seed)).folds(26, 0.005, int(seed), (1, 1, 0.6))
    sole = shoe.copy()
    draped(sole).swell(0.007).cut(half_space((0, 0, 0.017), (0, 0, -1)), 0.004)
    shoe.merge(sole, 0.002).cut(half_space((0, 0, 0.0), (0, 0, 1)), 0.003)
    shoe.cut(limb(spot(-0.004, 0, 0.088), 0.046, spot(-0.02, 0, 0.20), 0.060), 0.006)
    toe = V(who.at["toes" + side][0 if side == ".R" else 1])                       # a toe has worked its way out of each of them
    shoe.cut(both(ball(toe + ahead * 0.034 + V((0, 0, 0.006)), (0.039, 0.046, 0.036), (0, 0, spin)), half_space((0, 0, 0.018), (0, 0, -1))), 0.006)
    plaster = Clay(toe - V((0.06, 0.06, 0.06)), toe + V((0.06, 0.06, 0.06)), 0.0017)
    if side == ".R":
        for k in (-0.006, 0.0, 0.006):
            plaster.add(ring(toe + ahead * (0.012 + k), ahead, 0.0355, 0.0034, 20), 0.002)
        who.add(Piece("Plaster", plaster.cut(half_space((0, 0, 0.004), (0, 0, 1)), 0.002), fabric("Plaster", "#cfa97c", light="#ecd2ac", dark="#8a6238", rough=0.8, dab=60, weave=0), 60, bone="foot" + side))

    def checks(level):
        def fn(p):
            q = p - np.array(spot(0, 0, 0))
            u, v = q @ np.array(ahead), q @ np.array(left)
            v = v + np.sign(v) * q[:, 2] * 0.9
            on = sum(smoothstep(-0.18, 0.18, np.cos(k * math.tau / 0.046 + 0.6)) for k in (u, v)) * 0.5
            value = smoothstep(0.55, 0.95, on) if level == 2 else smoothstep(0.05, 0.45, on) * (1 - smoothstep(0.55, 0.95, on))
            return value * smoothstep(0.016, 0.020, p[:, 2])
        return fn
    who.add(Piece("Slipper" + side, shoe, felt, 420, bone="foot" + side, thin=True,
                  masks={"checks": checks(2), "cross": checks(1), "trim": lambda p: 1 - smoothstep(0.016, 0.020, p[:, 2])}))
    who.under.append((shoe, 0.010))
    collar = Clay(spot(0, 0, 0.09) - V((0.11, 0.11, 0.05)), spot(0, 0, 0.09) + V((0.11, 0.11, 0.06)), 0.0022)
    collar.add(rope([spot(-0.006 + 0.060 * math.cos(q), 0.050 * math.sin(q), 0.084 + 0.012 * math.cos(q * 2) - 0.006 * math.cos(q)) for q in np.linspace(0, math.tau, 18, False)], 0.0165, 2, True))
    who.add(Piece("Collar" + side, collar.uneven(60, 0.011, 4), fluff, 190, bone="foot" + side))
    if side == ".L":                                                              # the other one has come off
        c = spot(0.185, 0.006, 0.100)
        pompom = Clay(c - V((0.05, 0.05, 0.05)), c + V((0.05, 0.05, 0.05)), 0.0019)
        who.add(Piece("Pompom", pompom.add(ball(c, 0.031)).uneven(75, 0.017, 8), foam, 110, bone="foot" + side))

# ------------------------------------------------ bows on her fingers, a mole, one tooth, earrings

for side, along_, across_ in ((".R", 0.118, 0.032), (".L", 0.112, -0.0345)):
    hand, g = who.bones["hand" + side], who.grip
    palm, flat = (hand.tail - hand.head).normalized(), hand.up
    ahead = flat.cross(palm) if side == ".R" else palm.cross(flat)
    c = hand.head + (palm * along_ + ahead * across_ + flat * 0.010) * g
    bow = Clay(c - V((0.06, 0.06, 0.06)), c + V((0.06, 0.06, 0.06)), 0.0017)
    bow.add(ring(c, palm, 0.0215, 0.0046, 18))
    k = c + flat * 0.0250
    bow.add(ball(k, 0.0072), 0.002)
    for s in (-1, 1):
        bow.add(ring(k + ahead * s * 0.0155 + flat * 0.004, palm + flat * 0.4, (0.0135, 0.0085), 0.0036, 14), 0.001)
        bow.add(rope([k, k + ahead * s * 0.012 + palm * 0.012 + flat * 0.004, k + ahead * s * 0.017 + palm * 0.030], 0.0034, 3), 0.001)
    who.add(Piece("Reminder" + side, bow, foam, 90, bone="fingers" + side, thin=True))

c = V(skin_point(who.clays["head"], F + V((0.02, 0.02, -0.085)) * HEAD, F + V((0.080, -0.10, -0.092)) * HEAD, 0.001, 0.2).tolist())
mole = Clay(c - V((0.045, 0.055, 0.045)), c + V((0.045, 0.045, 0.045)), 0.0010)
mole.add(ball(c, (0.0125, 0.0125, 0.0110))).add(ball(c + V((0.011, -0.002, 0.006)), 0.0060), 0.005).uneven(150, 0.0025, 3)
for way, long in (((0.5, -0.8, 0.5), 0.036), ((0.95, -0.5, -0.1), 0.030), ((0.1, -0.9, -0.5), 0.040), ((0.7, -0.7, -0.6), 0.024)):
    way = V(way).normalized()
    mole.add(rope([(*c, 0.0018), (*(c + way * long * 0.5 + V((0, 0, 0.004))), 0.0015), (*(c + way * long + V((0.005, 0, -0.006))), 0.0010)], 0, 4), 0.001)
who.add(Piece("Mole", mole, warty, 90, "Skin", bone="head", thin=True))

lip = lambda x, y, z: F + V((x, y, z)) * HEAD
teeth = Clay(lip(-0.05, -0.18, -0.20), lip(0.06, -0.06, -0.07), 0.0011)
teeth.add(rope([(*lip(0.020, -0.088, -0.158), 0.0110), (*lip(0.023, -0.122, -0.149), 0.0108), (*lip(0.025, -0.149, -0.124), 0.0096), (*lip(0.018, -0.158, -0.094), 0.0060)], 0, 5))
teeth.add(limb(lip(0.018, -0.086, -0.156), 0.008, lip(-0.020, -0.090, -0.152), 0.008), 0.003).add(limb(lip(-0.018, -0.092, -0.152), 0.0080, lip(-0.022, -0.104, -0.134), 0.0052), 0.003)
who.add(Piece("Tooth", teeth, enamel, 80, "Skin", {"flush": lambda p: smoothstep(-0.128, -0.150, (p[:, 2] - F.z) / HEAD) * 0.8}, bone="jaw"))

for side in (".R", ".L"):
    c = V(who.at["ear" + side]) + V((-0.006 if side == ".R" else 0.006, -0.004, -0.034))
    drop = Clay(c - V((0.03, 0.03, 0.06)), c + V((0.03, 0.03, 0.03)), 0.0016)
    drop.add(ball(c, 0.0135)).add(ball(c + V((0.001, 0, -0.030)), (0.0165, 0.0165, 0.0190)), 0.003)
    who.bones["earring" + side] = Bone(c + V((0, 0, 0.012)), c - V((0, 0, 0.045)), "head", 0.02, (0, -1, 0))
    who.add(Piece("Earring" + side, drop, pearl, 45, "Eye", bone="earring" + side))

who.finish("foggler_mildew", more_views={"knot": ((0.30, -1, 0.06), MIDDLE, 0.72), "hairdo": ((0.35, -0.9, 0.75), F + V((0, 0.06, 0.05)), 0.66),
                                         "behind": ((-0.45, 1, 0.15), (0, 0, 0.55), 1.15)})
