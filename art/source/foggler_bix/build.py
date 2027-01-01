"""Bix, the youngest Foggler, and too short for the fog. So the right eye looks up into a drain pipe and comes out again at the top,
above the fog, while the left one looks at you. Tin cans on strings as stilts, a bow tie for somebody three times as big, plasters,
pimples, a runny mouth. Faces -Y, 1.6 m tall on the cans, and the pipe ends at 2.1 m."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from fogglers import *

kit.reset()

GAZE = V((-0.10, -0.50, 0.86)).normalized()                                     # of the right eye, up into the pipe
TIN = 0.21                                                                      # how high the cans are

# ------------------------------------------------------------------- colours

silk = fabric("Bow", "#701a26", light="#9c3a3c", dark="#300910", accent="#5f5226", rough=0.50, dab=20, weave=1000, amount=0.50, contrast=1.3, thread="#a8924f")
denim = fabric("Shorts", "#4b7697", light="#90b4c9", dark="#213b54", accent="#7d6440", rough=0.9, dab=24, weave=900, amount=0.45, contrast=1.5,
               thread="#f0c65a")
pvc = fabric("Pipe", "#8b949a", light="#c9d0d1", dark="#3f4238", accent="#7a4a26", rough=0.48, dab=20, weave=0, wear=0.8, amount=0.55, contrast=1.4,
             relief=0.0008)
rubber = fabric("Cuff", "#4b4347", light="#857a7c", dark="#231d22", rough=0.5, dab=30, weave=0, contrast=1.3)
mustard = fabric("SeatPatch", "#dba032", light="#f3cf74", dark="#85561a", rough=0.9, dab=30, weave=900, contrast=1.3, thread="#f6ecd2")
tape = fabric("Tape", "#f0bd24", light="#ffe07a", dark="#9c6a14", rough=0.5, dab=28, weave=0, contrast=1.2)
leather = fabric("Strap", "#744430", light="#8d583c", dark="#52301f", rough=0.55, dab=40, weave=0, wear=0.8, contrast=0.8, thread="#ecd9a6")
tin = fabric("Tin", "#a7aaa5", light="#eceee6", dark="#4c4a46", accent="#8a4a22", rough=0.34, dab=34, weave=0, wear=0.9, amount=0.62, metal=0.80,
             relief=0.0006)
label = hide("Label", "#efb52c", light="#ffd76a", dark="#a66d1a", flush="#7a4a24", belly="#f8ecd0", stripes="#cf3a2c", tips="#2f8f8a", rough=0.72, dab=30,
             contrast=0.9, pores=0.0002)
twine = fabric("String", "#e9dab2", light="#fff6da", dark="#8f7b55", rough=0.9, dab=70, weave=0, contrast=1.2)
plaster_mat = fabric("Plaster", "#b9917a", light="#dbb8a0", dark="#6e3e30", accent="#7a2a20", rough=0.8, dab=40, weave=0, amount=0.40, contrast=0.9,
                     thread="#e8d8bc")
bone_white = flesh("Teeth", "#e6d193", light="#fbf3cf", dark="#9c7a38", flush="#b06a3c", rough=0.22, dab=60, pores=0.0001)
worm_skin = flesh("WormSkin", "#a877a8", light="#e3bcd6", dark="#4f2c58", flush="#d2586a", rough=0.22, dab=60, pores=0.0002)
scab = hide("Scab", "#7a2a22", light="#b0503a", dark="#3c1414", flush="#9c2f2c", rough=0.6, dab=70, contrast=1.6)
zit = hide("Zit", "#d8453c", light="#f0705a", dark="#8f2230", flush="#c02e3a", tips="#fff0ae", rough=0.25, dab=60, contrast=0.8, pores=0.0)



def sore_eyes(name, iris="#3f9a95", blood="#ab0f1c"):
    s = Shader(name)
    fine = s.noise(75, 4, 0.6, distort=3.0)
    c = s.mix(rgb("#efe0ae"), rgb("#e0594a"), s.mask("sore"))
    c = s.mix(c, rgb(blood), (1 - (fine - 0.5).step(0.0, 0.035) - (0.5 - fine).step(0.0, 0.035)).step(0.2, 1.0) * s.mask("shot").step(0.10, 0.8) * 0.5)
    c = s.mix(c, rgb(blood), s.mask("veins") * 0.95)
    inside = s.mix(rgb(iris), rgb(shift(iris, 0.55)), s.mask("inner") * (s.noise(160, 2, 0.6) * 0.8 + 0.4))
    c = s.mix(c, s.mix(inside, rgb(shift(iris, -0.6)), s.mask("rim")), s.mask("iris"))
    return s.done(s.mix(c, rgb("#0b0909"), s.mask("pupil")), rough=0.08)


sore = sore_eyes("SoreEye")

# ------------------------------------------------------------------- helpers


def resampled(clay, low, high, voxel):
    """A piece of another clay with cubes of its own."""
    new = Clay(low, high, voxel)
    x, y, z = np.broadcast_arrays(*new.grid())
    new.d = clay.distance(np.stack((x, y, z), -1).reshape(-1, 3)).reshape(new.count).astype("f4")
    return new


def round_about(clays, centre, way, lift=0.0, count=40, start=(0, 0, 1), reach=0.6):
    """A line once round the clays, across way. It begins on the side of start."""
    centre, way = V(centre), V(way).normalized()
    u = (V(start) - way * way.dot(V(start))).normalized()
    v = way.cross(u)
    return [V(skin_point(clays, centre, centre + u * math.cos(a) + v * math.sin(a), lift, reach).tolist()) for a in np.linspace(0, math.tau, count, False)]


def band(line, across, width, thick, voxel=0.0024, closed=True, steps=2):
    """A flat strap along a line. across: where its width points, one direction or a function of the number of the point."""
    line = curve(line, steps, closed)
    pad = width + thick * 2
    clay = Clay(line.min(0) - pad, line.max(0) + pad, voxel)
    for i, (a, b) in enumerate(zip(line, line[1:])):
        w = np.array(V(across(i / (len(line) - 1)) if callable(across) else across).normalized(), "f4")
        for k in np.linspace(-width / 2, width / 2, max(4, int(width / thick * 1.3))):
            clay.add(limb(a + w * k, thick, b + w * k, thick), thick * 0.4)
    return clay


def lying(clays, line):
    """For each point of a closed line on the clays: which way is out, and which way the width of a band points that lies flat there."""
    count = len(line)
    outs = [outward(min(clays, key=lambda c: abs(float(c.distance(np.array([p], "f4"))[0]))), p, 0.012) for p in line]
    outs = [(outs[i - 1] + outs[i] * 2 + outs[(i + 1) % count]).normalized() for i in range(count)]
    return outs, [(line[(i + 1) % count] - line[i - 1]).normalized().cross(outs[i]).normalized() for i in range(count)]


def taut(line, centre, slack=0.010):
    """The same line round something, pulled tight: it bridges small hollows, but never further than slack away from the skin."""
    ways, far, count = [(p - centre).normalized() for p in line], [(p - centre).length for p in line], len(line)
    now = list(line)
    for _ in range(30):
        now = [centre + w * min(max(((now[i - 1] + now[(i + 1) % count]) / 2 - centre).dot(w), r), r + slack) for i, (w, r) in enumerate(zip(ways, far))]
    return now


def bent(shape, by):
    """The same shape, pushed along y by an amount that depends on x and z."""
    low, high, distance = shape
    return low - np.array((0, 0.1, 0), "f4"), high + np.array((0, 0.1, 0), "f4"), lambda x, y, z: distance(x, y - by(x, z), z)


# ----------------------------------------------------------------- the things

def bow_tie(at, holder):
    """Two puffed loops, two wings behind them and a fat knot, red with white dots."""
    c = V(at)
    clay = Clay(c + V((-0.42, -0.14, -0.23)), c + V((0.42, 0.12, 0.23)), 0.0032)
    hems = []
    for s, reach, lean, high, low_ in ((-1, 0.325, 12, 0.130, 0.112), (1, 0.350, -11, 0.118, 0.146)):
        way = V((s * math.cos(math.radians(lean)), 0, math.sin(math.radians(lean))))
        side = V((-way.z * s, 0, way.x * s))
        place = lambda u, v: (c.x + way.x * u + side.x * v, c.z + way.z * u + side.z * v)
        loop = ((0.02, 0.030), (0.20, 0.052), (0.45, high * 0.74), (0.72, high * 0.95), (0.93, high), (1.01, high * 0.86), (1.0, 0.045), (0.965, 0.0),
                (1.005, -0.05), (1.02, -low_ * 0.86), (0.93, -low_), (0.70, -low_ * 0.90), (0.44, -low_ * 0.70), (0.20, -0.050), (0.02, -0.030))

        def puff(x, z, way=way, side=side, reach=reach, high=high, low_=low_):
            u = np.clip(((x - c.x) * way.x + (z - c.z) * way.z) / reach, 0, 1)
            v = (x - c.x) * side.x + (z - c.z) * side.z
            edge = 0.03 + (np.where(v > 0, high, low_) - 0.03) * np.minimum(u * 1.15, 1)
            q = np.clip(v / edge, -1, 1)
            body = 0.030 + 0.098 * np.sin(np.pi * np.clip(u * 0.86 + 0.10, 0, 1)) ** 0.8 * np.sqrt(1 - q * q * 0.92)
            return body * (1 - 0.30 * np.cos(q * 8.5 + 0.6 * s) * np.clip(1.15 - u, 0, 1) ** 1.3)
        flop = lambda x, z, s=s: 0.30 * np.maximum(np.abs(x - c.x) - 0.10, 0) ** 1.5 * (1 if s < 0 else -0.4)
        clay.add(bent(plate([place(u * reach, v) for u, v in loop], c.y, puff, 0.012), flop), 0.004)
        wing = ((0.0, 0.02), (0.55, high * 1.02), (0.80, high * 1.22), (0.90, high * 0.9), (0.86, 0.0), (0.93, -low_ * 0.8), (0.78, -low_ * 1.22),
                (0.52, -low_ * 1.0), (0.0, -0.02))
        clay.add(bent(plate([place(u * reach, v) for u, v in wing], c.y + 0.050, 0.014, 0.006), lambda x, z: 0.010 * np.sin((x + z) * 60)), 0.002)
        hems.append([place(reach * (0.925 - 0.03 * (1 - abs(q))), q * (high if q > 0 else low_)) for q in np.linspace(-0.84, 0.84, 9)])
        for q in (0.35, -0.42):                                                  # pleats that run out of the knot
            a, b = place(0.03, q * 0.03), place(reach * 0.62, q * high * 0.95)
            line = [skin_point(clay, (p[0], c.y, p[1]), (p[0], c.y - 1, p[1]), 0.0, 0.2) for p in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b)]
            clay.cut(rope([(*line[0], 0.007), (*line[1], 0.005), (*line[2], 0.0015)], 0, 4), 0.016)
    knot = clay.blank().add(ball(c + V((0, -0.030, 0)), (0.046, 0.042, 0.056))).add(block(c + V((0, -0.01, 0)), (0.072, 0.09, 0.096), 0.03), 0.02)
    for x in (-0.018, 0.004, 0.024):
        knot.cut(rope([c + V((x * 1.3, -0.072, 0.06)), c + V((x * 0.7, -0.080, 0.0)), c + V((x * 1.4, -0.070, -0.06))], 0.0025, 4), 0.012)
    clay.without(knot, 0.001, 0.006).merge(knot, 0.002)
    clay.folds(16, 0.004, 3, (0.5, 1, 1.5)).uneven(11, 0.006, 5)
    fine = clay.copy().folds(44, 0.0016, 9, (0.5, 1, 1.4))
    fine.carve([[skin_point(clay, (x, c.y, z), (x, c.y - 1, z), 0, 0.2) for x, z in line] for line in hems], 0.0018, 0.008)
    spots = [(ix * 0.064 + (0.032 if iz % 2 else 0) + 0.008, iz * 0.054 + 0.004) for ix in range(-8, 9) for iz in range(-5, 6)]

    def dots(p):
        x, z = p[:, 0] - c.x, p[:, 2] - c.z
        lean = np.where(x < 0, math.radians(-14), math.radians(8))
        a, b = x * np.cos(lean) - z * np.sin(lean), x * np.sin(lean) + z * np.cos(lean)
        near_ = np.min([np.hypot(a - u, b - v) for u, v in spots], axis=0)
        return 1 - smoothstep(0.0172, 0.0196, near_)
    bones = {"bow": Bone(c + V((0, 0.05, 0)), c + V((0, -0.05, 0)), holder, 0.07),
             "bow.R": Bone(c + V((-0.05, 0, 0)), c + V((-0.32, 0, 0.06)), "bow", 0.13, soft=0.03),
             "bow.L": Bone(c + V((0.05, 0, 0)), c + V((0.34, 0, -0.06)), "bow", 0.13, soft=0.03)}
    return [Piece("Bow", clay, silk, 1200, masks={"thread": dots}, fine=fine, only=list(bones), thin=True)], bones


def make_sore(who, side, seed, how):
    """New colours for an eye: yellow where it should be white, red at the rims, and veins that one can count. how: how sore it is, 0 to 1."""
    piece, bone = next(p for p in who.pieces if p.name == "Eye" + side), who.bones["eye" + side]
    c, r, way = bone.head, bone.radius, (bone.tail - bone.head).normalized()
    right = way.cross(V((0, 0, 1))).normalized()
    up, rng, thick, thin = right.cross(way), np.random.default_rng(seed), [], []
    spot = lambda far, turn: c + (way * math.cos(far) + (right * math.cos(turn) + up * math.sin(turn)) * math.sin(far)) * r
    for turn in np.linspace(0, math.tau, 13, False) + rng.normal(0, 0.13, 13):
        line = []
        for i, far in enumerate(np.linspace(math.radians(100), math.radians(rng.uniform(27, 42)), 13)):
            turn += rng.normal(0, 0.085)
            line.append(spot(far, turn))
            if i in (3, 6, 9):                                                   # a twig
                drift = rng.choice((-1, 1)) * rng.uniform(0.06, 0.12)
                thin.append([line[-1]] + [spot(far - 0.09 * k, turn + drift * k) for k in range(1, 5)])
        thick.append(line[:8])
        thin.append(line[7:])
    p = piece._points
    far = np.degrees(np.arccos(np.clip((p - np.array(c)) @ np.array(way) / r, -1, 1)))
    piece._write("veins", np.maximum(along(thick, r * 0.040)(p), along(thin, r * 0.027)(p)))
    piece._write("sore", np.clip(smoothstep(60 - 32 * how, 92 - 20 * how, far) * 0.8 + along(thick + thin, r * 0.11)(p) * 0.3, 0, 1))
    piece.high.data.materials.clear()
    piece.high.data.materials.append(sore)


def bow_band(who, t):
    """What the bow is tied with, once round the neck."""
    spot, way, _ = who.neck_at(t)
    skin = who.clays["skin"]
    line = taut(round_about([skin], spot, (way + V((0, -0.12, 0))).normalized(), 0.001, 36, (0, -1, 0), 0.20), spot, 0.006)
    sides = lying([skin], line)[1]
    return Piece("BowBand", band(line, lambda t: sides[int(t * 36) % 36], 0.030, 0.0050, 0.0028), silk, 160, only=["hips", "neck1", "neck2"], thin=True)


def plumbing(points, bend):
    """A line of straight pipes with round elbows, and where the sockets of its elbows sit: (point, direction)."""
    points, line, sockets = [V(p) for p in points], [], []
    line.append(points[0])
    for a, b, c in zip(points, points[1:], points[2:]):
        one, two = (b - a).normalized(), (c - b).normalized()
        start, stop = b - one * bend, b + two * bend
        line += [start.lerp(b, t).lerp(b.lerp(stop, t), t) for t in np.linspace(0, 1, 8)]
        sockets += [(start, one), (stop, two)]
    return [*line, points[-1]], sockets


def shutter(name, c, r, mat, edge, back, thick, parent):
    """An eyelid cut out of a bowl like a slice of melon, from its edge to its back in degrees above the straight look.
    It turns round its own corners, so nothing stays open when it shuts."""
    t, bone = r * thick, name.lower()[:3] + name[3:]
    clay = Clay(c - V((r, r, r)) * 1.3, c + V((r, r, r)) * 1.3, r / 34).add(ball(c, r + t))
    for degrees, s in ((min(edge, back), 1), (max(edge, back), -1)):
        a = math.radians(degrees)
        clay.cut(half_space(c, V((0, math.sin(a), math.cos(a))) * s), t * 0.7)
    clay.cut(ball(c, r * 1.012), 0)
    a = math.radians(edge)
    rim = along([[c + V((math.sin(q), -math.cos(q) * math.cos(a), math.cos(q) * math.sin(a))) * (r + t) for q in np.linspace(-1.4, 1.4, 15)]], 0.011)
    return [Piece(name, clay, mat, 90, "Skin", {"flush": rim, "wet": rim}, bone=bone, thin=True)], {bone: Bone(c, c + V((0, -1.2 * r, 0)), parent, r)}


def periscope(who, top):
    """Drain pipe with a rubber cup on the right eye. The same eye looks out at the top."""
    (e, r), R = who.eyes[".R"], 0.043
    cup_end, knee1 = e + GAZE * (r + 0.050), e + GAZE * (r + 0.112)
    knee2 = knee1 + V((-0.020, 0.135, 0.095))
    joint = V((knee2.x - 0.052, knee2.y + 0.022, knee2.z + (top - knee2.z) * 0.50))
    knee3 = V((joint.x + 0.034, joint.y + 0.004, top))
    mouth = knee3 + V((0.026, -0.120, -0.006))
    path, sockets = plumbing([cup_end, knee1, knee2, joint, knee3, mouth], 0.050)
    way, up = (mouth - knee3).normalized(), (knee3 - joint).normalized()
    pipe = Clay(np.min(path, 0) - 0.080, np.max(path, 0) + 0.080, 0.0026)
    pipe.add(rope([(*p, R) for p in path], 0, 1))
    for i, (p, d) in enumerate(sockets):
        if i not in (4, 5):
            pipe.add(disc(p - d * (0.010 if i % 2 else -0.010), d, R + 0.0095, 0.021, 0.004), 0.003)
    pipe.add(limb(mouth - way * 0.058, R + 0.006, mouth - way * 0.006, R + 0.020), 0.004)
    pipe.cut(both(half_space(mouth, -way), ball(mouth, 0.11)), 0.003)
    pipe.add(ring(mouth - way * 0.004, way, R + 0.0175, 0.0062, 30), 0.003)
    pipe.cut(limb(mouth - way * 0.030, R - 0.004, mouth + way * 0.030, R + 0.016), 0.003)
    pipe.cut(ball(joint.lerp(knee3, 0.45) + V((-0.045, -0.034, 0)), (0.026, 0.026, 0.045)), 0.012)          # a dent
    pipe.uneven(14, 0.0025, 8)
    cup = Clay(e + GAZE * r - V((0.11, 0.11, 0.11)), e + GAZE * r + V((0.11, 0.11, 0.13)), 0.0024)
    cup.add(limb(e + GAZE * (r - 0.004), 0.062, cup_end + GAZE * 0.012, 0.043)).add(ring(e + GAZE * (r - 0.006), GAZE, 0.061, 0.0105, 28), 0.006)
    for k, wide in ((0.012, 0.0610), (0.026, 0.0565), (0.040, 0.0515)):
        cup.cut(ring(e + GAZE * (r + k), GAZE, wide, 0.0024, 26), 0.006)
    cup.cut(ball(e, r + 0.0015), 0.002)
    cup.cut(half_space(cup_end + GAZE * 0.022, -GAZE), 0.004)
    wrap = Clay(joint - V((0.08, 0.08, 0.08)), joint + V((0.08, 0.08, 0.08)), 0.0022)
    wrap.add(disc(joint, up, R + 0.012, 0.036, 0.005)).add(disc(joint + up * 0.020, up + V((0.22, 0.1, 0)), R + 0.015, 0.014, 0.004), 0.002)
    wrap.add(disc(joint - up * 0.022, up + V((-0.16, 0.1, 0)), R + 0.0145, 0.012, 0.004), 0.002).folds(50, 0.0022, 4, (0.5, 0.5, 2.0)).uneven(30, 0.003, 2)
    low = knee1.lerp(knee2, 0.52)
    slope = (knee2 - knee1).normalized()
    wrap2 = Clay(low - V((0.08, 0.08, 0.08)), low + V((0.08, 0.08, 0.08)), 0.0022)
    wrap2.add(disc(low, slope, R + 0.012, 0.026, 0.005)).add(disc(low + slope * 0.012, slope + V((0.2, 0, 0.1)), R + 0.0145, 0.014, 0.004), 0.002)
    wrap2.folds(50, 0.0022, 6, (0.5, 0.5, 2.0)).uneven(30, 0.003, 5)
    c, ball_, look = mouth - way * 0.020, R + 0.0085, (way + V((0.10, 0, -0.05))).normalized()
    seen = who._eye(".P", c, ball_, look, sore, 26, 15)[0]
    bones = {"scope1": Bone(cup_end, joint, "head", 0.05, (0, -1, 0)), "scope2": Bone(joint, knee3, "scope1", 0.05, (0, -1, 0), soft=0.02),
             "eye.P": Bone(c, c + look * ball_, "scope2", ball_)}
    for name, edge, thick in (("Lid.P", 36, 0.10), ("Low.P", -42, 0.07)):
        piece, bone = shutter(name, c, ball_, who.lidskin, edge, math.copysign(120, edge), thick, "scope2")
        seen += piece
        bones.update(bone)
    return [Piece("Pipe", pipe, pvc, 900, only=["scope1", "scope2"]), Piece("Cuff", cup, rubber, 260, bone="scope1"),
            Piece("Tape", wrap, tape, 150, bone="scope1"), Piece("Tape2", wrap2, tape, 130, bone="scope1"),
            plaster("PipePlaster", pipe, knee2.lerp(joint, 0.42), (0.35, -1, 0), 24, "scope1", size=(0.032, 0.088)), *seen], bones


def stilt(foot, hand, wrist, side, tall, seed):
    """A tin can, or two, with its label and a string up to the hand. Its bone lets go of the foot in the trick."""
    f = V((foot[0], foot[1] + 0.005, 0))
    r, pieces = (0.082, [])
    drum = Clay(f - V((0.24 if tall else 0.11, 0.20 if tall else 0.11, 0.004)), f + V((0.11, 0.11, TIN + 0.006)), 0.0024)
    levels = [(0, TIN, r)] if tall else [(0, 0.066, r + 0.010), (0.066, TIN, r - 0.008)]
    for low, high, w in levels:
        drum.add(disc(f + V((0, 0, (low + high) / 2)), (0, 0, 1), w, (high - low) / 2 - 0.001, 0.003))
        for z in (low + 0.005, high - 0.005):
            drum.add(ring(f + V((0, 0, z)), (0, 0, 1), w + 0.001, 0.0052, 36), 0.002)
        drum.cut(disc(f + V((0, 0, high + 0.002)), (0, 0, 1), w - 0.006, 0.006, 0.001), 0.002)
    for z in ((0.026, 0.038, 0.160, 0.172) if tall else (0.026, 0.038)):
        drum.cut(ring(f + V((0, 0, z)), (0, 0, 1), (r if tall else r + 0.010) + 0.003, 0.0035, 36), 0.004)
    drum.cut(ball(f + V((-0.082 if tall else 0.088, -0.078, 0.150 if tall else 0.03)), (0.036, 0.032, 0.030)), 0.016)
    if tall:                                                                     # the lid still hangs on
        d = V((-0.86, -0.50, 0))
        c, n = f + d * (r + 0.060) + V((0, 0, 0.026)), (V((0, 0, 1)) - d * 0.32).normalized()
        drum.add(disc(c, n, 0.066, 0.0034, 0.001), 0.002)
        u = n.orthogonal().normalized()
        for a in np.linspace(0, math.tau, 22, False):
            drum.cut(ball(c + (u * math.cos(a) + n.cross(u) * math.sin(a)) * 0.069, 0.0062), 0.001)
    drum.uneven(13, 0.004, seed)
    pieces.append(Piece("Can" + side, drum, tin, 420, bone="tin" + side))
    low, high, w = (0.050, 0.150, r) if tall else (0.082, 0.184, r - 0.008)
    paper = Clay(f + V((-0.11, -0.11, low - 0.02)), f + V((0.11, 0.11, high + 0.02)), 0.0024)
    paper.add(disc(f + V((0, 0, (low + high) / 2)), (0, 0, 1), w + 0.0035, (high - low) / 2, 0.0015))
    paper.cut(ball(f + V((0.085, -0.055, high + 0.006)), (0.05, 0.05, 0.042)), 0.002)          # torn
    paper.uneven(13, 0.004, seed).uneven(60, 0.0018, seed + 1)
    mid = (low + high) / 2
    turned = math.radians(-12 if tall else 16)

    def flat(p):
        q = p - np.array(f, "f4")
        return (np.arctan2(q[:, 0], -q[:, 1]) - turned) * w, p[:, 2] - mid
    oval = lambda p: 1 - smoothstep(0.92, 1.02, np.hypot(flat(p)[0] / 0.050, flat(p)[1] / 0.036))

    def bowl(p):                                                                 # soup, with stripes above and below
        a, h = flat(p)
        half = (np.hypot(a / 0.033, (h + 0.002) / 0.024) < 1) & (h < -0.002)
        return half.astype("f4") + (1 - smoothstep(0.0045, 0.006, np.abs(np.abs(h) - (high - low) / 2 + 0.006)))

    def steam(p):
        a, h = flat(p)
        return sum((1 - smoothstep(0.0020, 0.0036, np.abs(a - k * 0.015 - 0.003 * np.sin(h * 420)))) * (np.abs(h - 0.013) < 0.011) for k in (-1, 0, 1))
    pieces.append(Piece("Label" + side, paper, label, 200, masks={"belly": oval, "stripes": bowl, "tips": steam}, bone="tin" + side))
    h, palm = V(hand), (V(hand) - V(wrist)).normalized()
    cord = Clay(np.minimum(np.array(f) - 0.12, np.array(h) - 0.09), np.maximum(np.array(f) + (0.12, 0.12, TIN), np.array(h) + 0.09), 0.0023)
    grip = h + palm * 0.004 + V((0, -0.012, -0.044))
    for k in (-0.006, 0.006):                                                    # wound twice round the hand
        cord.add(ring(h + palm * k, palm + V((k * 20, 0, 0)), (0.0550, 0.0500), 0.0054, 24), 0.002)
    for s in (-1, 1):
        start = f + V((s * (w + 0.004), 0.004, TIN - 0.020))
        middle = start.lerp(grip, 0.5) + V((s * 0.016, -0.010, -0.006))
        cord.add(ball(start + V((s * 0.004, 0, 0)), 0.010)).add(rope([start, start + V((s * 0.006, 0, 0.03)), middle, grip], 0.0050, 7), 0.003)
    cord.add(ball(grip, (0.013, 0.013, 0.014)), 0.006)
    span = (np.array(grip) - np.array(f) - (0, 0, TIN - 0.02))[2]
    rise = lambda p: np.clip((p[:, 2] - TIN + 0.02) / max(span, 0.01), 0, 1)
    pieces.append(Piece("String" + side, cord, twine, 240, weights=lambda p: {"tin" + side: 1 - rise(p), "hand" + side: rise(p)}, thin=True))
    return pieces, {"tin" + side: Bone(f + V((0, 0, TIN)), f + V((0, 0, 0.02)), "foot" + side, r)}


def leftover(foot, side):
    """Something in the tin is not finished yet, and looks out from under the rim."""
    f, d = V((foot[0], foot[1] + 0.005, 0)), V((0.766, -0.643, 0))
    bends = ((-0.020, 0, 0.013), (0.018, 0, 0.013), (0.048, 0.004, 0.028), (0.050, 0.002, 0.064), (0.030, -0.004, 0.094), (0.024, 0.004, 0.122))
    line = [f + d * (0.082 + out) + V((x, 0, z)) for out, x, z in bends]
    thick = [(*p, w) for p, w in zip(line, (0.0130, 0.0135, 0.0125, 0.0115, 0.0105, 0.0135))]
    worm = Clay(np.min(line, 0) - 0.03, np.max(line, 0) + 0.03, 0.0015)
    worm.add(rope(thick, 0, 6))
    path = curve(thick, 6)
    for a, b in zip(path[3:-3:2], path[4:-2:2]):
        worm.cut(ring(a[:3], b[:3] - a[:3], float(a[3]) + 0.0010, 0.0013, 14), 0.004)
    worm.uneven(40, 0.0025, 4)
    bones = chain("worm", [line[1], line[3], line[5]], "tin" + side, 0.016)
    seen, bone = eye(".W", line[-1] + V((0.002, -0.006, 0.004)), 0.0122, iris="#c9a23a", look=(0.3, -1, 0.25), iris_size=28, pupil_size=15,
                     parent="worm2", faces=70)
    body = Piece("Worm", worm, worm_skin, 160, "Skin", masks={"flush": near((line[-1], 0.03))}, only=["tin" + side, "worm1", "worm2"])
    return [body, *seen], {**bones, **bone}


def plaster(name, under, at, out, tilt, bone, size=(0.040, 0.118), mat=None, pad=True, thick=0.0045, corner=0.46, crust=0.0):
    """A patch that follows whatever is below it. tilt: degrees from upright."""
    at, out = V(at), V(out).normalized()
    spot = V(skin_point(under, at, at + out, 0, 0.25).tolist())
    half = max(size) * 0.5 + 0.02
    here = resampled(under, np.array(spot) - half, np.array(spot) + half, 0.0019)
    turned = (0, tilt, math.degrees(math.atan2(out.x, -out.y)))
    outline = block(spot, (size[0], 0.10, size[1]), size[0] * corner, turned)
    patch = here.copy().swell(thick).uneven(60, crust, 3).keep(outline, 0.002).uneven(45, crust, 7)
    if pad:
        patch.merge(here.copy().swell(thick + 0.0025).keep(block(spot, (size[0] * 0.78, 0.10, size[0] * 0.95), 0.006, turned), 0.004), 0.003)
    patch.without(here, -0.002)
    middle = block(spot, (size[0] * 0.74, 0.2, size[0] * 0.9), 0.006, turned)[2]

    def sewn(p):
        q = p - np.array(spot, "f4")
        return (np.abs(outline[2](*p.T) + 0.007) < 0.0017) * (np.sin(np.arctan2(q[:, 2], np.hypot(q[:, 0], q[:, 1]) * np.sign(q[:, 0])) * 26) > -0.2)
    padded = lambda p: (1 - smoothstep(-0.002, 0.001, middle(*p.T))) * 0.9
    return Piece(name, patch, mat or plaster_mat, 140, masks={"thread": padded if pad else sewn}, bone=bone, thin=True)


def short_trousers(who):
    """Wide and blue. They hang on below the belly, nobody knows how."""
    body = who.clays["body"]
    hip, knee = who.bones["thigh.R"].head, who.bones["shin.R"].head
    low = float(knee.z) + 0.02
    need = Clay((-0.33, -0.36, low - 0.05), (0.33, 0.30, float(who.at["waist"].z) + 0.16), 0.0036)
    cloth = resampled(body, need.low, need.low + need.voxel * (need.count - 1), need.voxel).swell(0.016)
    ends = []
    for s in (-1, 1):
        a = V((hip.x * -s * 1.05, hip.y + 0.005, hip.z + 0.02))
        b = a.lerp(V((knee.x * -s, knee.y, knee.z)), 0.62) + V((s * 0.014, 0.004, 0))
        cloth.add(limb(a, 0.095, b, 0.106), 0.04)
        ends.append((b, (b - a).normalized()))
    w = V(who.at["waist"])
    tip = V((0, -0.34, 1)).normalized()                                        # low in front, below the belly
    cloth.folds(15, 0.010, 4, (0.7, 0.7, 1.2), where=lambda x, y, z: 1 - smoothstep(w.z - 0.10, w.z + 0.02, z) * 0.6)
    for b, way in ends:
        cloth.cut(half_space(b, -way), 0.004)
        for k, wide in ((0.012, 0.108), (0.030, 0.107)):                         # turned up
            cloth.add(ring(b - way * k, way, wide, 0.0125, 30), 0.004)
        cloth.cut(limb(b - way * 0.060, 0.062, b + way * 0.10, 0.098), 0.006)
    cloth.cut(half_space(w + V((0, 0, 0.02)), -tip), 0.003)
    rim = round_about([body], (0, 0.0, w.z + 0.020), tip, 0.008, 44, (0, -1, 0))
    cloth.add(rope(rim, 0.0135, 2, True), 0.005)
    cloth.uneven(9, 0.006, 6)
    who.under.append((cloth, 0.012))
    # One brace, and no shoulder to put it on, so it goes round the neck
    way = [(0.105, -0.27, -0.045), (0.065, -0.27, 0.06), (0.015, -0.22, 0.17), (-0.045, -0.16, 0.27), (-0.082, -0.07, 0.355), (-0.086, 0.02, 0.385),
           (-0.066, 0.10, 0.345), (-0.03, 0.16, 0.25), (0.02, 0.19, 0.14), (0.05, 0.19, 0.06)]
    line = onto([who.clays["skin"], cloth], [(x, y, w.z + h) for x, y, h in way], lambda p: (p[0] * 0.3, 0.01, min(p[2], w.z + 0.30)), 0.003, 4)
    line = [V(p.tolist()) for p in line]
    strap = Clay(np.min(line, 0) - 0.04, np.max(line, 0) + 0.04, 0.0026)
    for a, b in zip(line, line[1:]):
        side = (b - a).normalized().cross(((a + b) / 2 - V((0, 0.01, (a.z + b.z) / 2 - 0.02))).normalized()).normalized()
        for k in np.linspace(-0.017, 0.017, 7):
            strap.add(limb(a + side * k, 0.0062, b + side * k, 0.0062), 0.002)
    knob = line[1] + (line[1] - V((0, 0, line[1].z))).normalized() * 0.008
    button = Clay(knob - V((0.04, 0.04, 0.04)), knob + V((0.04, 0.04, 0.04)), 0.0017)
    out = (knob - V((0, 0.02, knob.z))).normalized()
    button.add(disc(knob, out, 0.024, 0.0065, 0.003)).add(ring(knob + out * 0.005, out, 0.020, 0.0042, 24), 0.002)
    for k in (-0.007, 0.007):
        button.cut(ball(knob + out * 0.009 + V((k, 0, 0)), 0.0038), 0.001)
    fine, seams = cloth.copy(), []
    for s, (b, way) in zip((-1, 1), ends):
        seams.append([skin_point(cloth, (-s * 0.06, 0.02, z), (-s * 0.5, 0.05, z), 0, 0.4) for z in np.linspace(w.z + 0.03, float(b.z) + 0.05, 9)])
    fine.carve(seams, 0.0022, 0.009).folds(42, 0.0020, 8, (0.6, 0.6, 1.4))

    def sewn(p):                                                                 # above the turned up ends and below the rim
        out = np.zeros(len(p), bool)
        for b, way in ends:
            q = p - np.array(b, "f4")
            up, round_ = -(q @ np.array(way, "f4")), np.arctan2(q[:, 0], -q[:, 1])
            out |= (np.abs(up - 0.050) < 0.0018) & (np.sin(round_ * 46) > -0.2) & (np.hypot(q[:, 0], q[:, 1]) < 0.15)
        return out.astype("f4")
    seat = plaster("SeatPatch", cloth, (0.07, 0.05, w.z + 0.005), (0.35, 1, 0), 12, "hips", (0.085, 0.085), mustard, False, 0.005, 0.12)
    return [Piece("Shorts", cloth, denim, 1200, masks={"thread": sewn}, fine=fine, only=["hips", "belly", "thigh.R", "thigh.L"]), seat,
            Piece("Brace", strap, denim, 300, only=["hips", "belly", "neck1"], thin=True), Piece("Button", button, tape, 100, bone="belly")]


def front_teeth(at, h):
    """Two, with a door between them."""
    m = V(at) + V((0, -0.002, 0.010))
    clay = Clay(m + V((-0.06, -0.04, -0.07)), m + V((0.06, 0.06, 0.03)), 0.0015)
    back = lambda x: 9 * x * x / h
    for x, wide, tall, lean, twist in ((-0.0205, 0.030, 0.053, 7, -17), (0.0200, 0.026, 0.043, -9, 18)):
        clay.add(block(m + V((x, back(x) - 0.002, -tall * 0.38)), (wide, 0.013, tall), 0.0062, (-12, lean, twist)))
    clay.add(rope([m + V((x, back(x) + 0.008, 0.003)) for x in (-0.030, -0.015, 0, 0.015, 0.030)], 0.0058, 3), 0.002)
    clay.cut(ball(m + V((0.033, -0.006, -0.036)), 0.0085), 0.002)                 # one is chipped
    brown = lambda p: np.maximum(smoothstep(m.z - 0.008, m.z + 0.006, p[:, 2]), 0.75 * (p[:, 0] > m.x))
    return Piece("FrontTeeth", clay, bone_white, 200, "Skin", masks={"flush": brown}, bone="head")


def head_strap(who):
    """Over the forehead, behind the eyes and under the chin. It holds the cup on the eye, more or less."""
    spot, way, _ = who.neck_at(0.955)
    both_ = [who.clays["head"], who.clays["skin"]]
    above, below = round_about(both_[:1], spot, way, 0.002, 60, reach=0.30), round_about(both_, spot, way, 0.002, 60, reach=0.17)
    line = taut([b if b.z < spot.z - 0.03 else a for a, b in zip(above, below)], spot)
    count = len(line)
    outs, sides = lying(both_, line)
    strap = band(line, lambda t: sides[int(t * count) % count], 0.034, 0.0058, 0.0026)
    even, seam = [V(p.tolist()) for p in curve(line, 4, True)], []
    for i in range(0, count * 4, 2):
        k = i // 4 % count
        seam += [(even[i] + outs[k] * 0.0054 + sides[k] * w, even[i + 1] + outs[k] * 0.0054 + sides[k] * w) for w in (-0.0135, 0.0135)]
    i = int(np.argmax([(p - spot).normalized().dot(V((0.55, 0, 0.83))) for p in line]))                     # the buckle sits on the left brow
    p, out, side = line[i], outs[i], sides[i]
    along_ = side.cross(out).normalized()
    buckle = Clay(p - V((0.05, 0.05, 0.05)), p + V((0.05, 0.05, 0.05)), 0.0016)
    corners = [p + out * 0.006 + along_ * a * 0.018 + side * b * 0.023 for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        buckle.add(limb(a, 0.0048, b, 0.0048), 0.002)
    buckle.add(limb(p + out * 0.009 - along_ * 0.018, 0.0038, p + out * 0.009 + along_ * 0.021, 0.0034), 0.001)
    return [Piece("HeadStrap", strap, leather, 360, masks={"thread": along(seam, 0.0024)}, bone="head", thin=True),
            Piece("Buckle", buckle, tape, 110, bone="head")]


def at_that_age(who):
    """Pimples, the first three hairs on the chin, a thread of spit, and slime that runs out of the rubber cup."""
    F, h, head, out, bones = who.FACE, who.big, who.clays["head"], [], {}
    inside = F + V((0, 0.045, -0.01)) * h
    for i, (way, r) in enumerate((((0.078, -0.200, -0.118), 0.0140), ((0.034, -0.200, -0.064), 0.0100), ((0.105, -0.160, 0.185), 0.0090))):
        spot = V(skin_point(head, inside, inside + V(way), 0, 0.24).tolist())
        d = outward(head, spot, 0.008)
        lump = Clay(spot - V((0.03, 0.03, 0.03)), spot + V((0.03, 0.03, 0.03)), 0.0012)
        lump.add(ball(spot - d * r * 0.35, (r * 1.25, r * 1.25, r * 1.05))).add(ball(spot + d * r * 0.62, r * 0.52), r * 0.35)
        ripe = near((spot + d * r * 1.05, r * 0.95))
        out.append(Piece(f"Pimple{i + 1}", lump, zit, 50, "Skin", masks={"tips": ripe}, bone="head"))
    start = F + V((0.030, -0.04, -0.158)) * h
    a = V(skin_point(head, start, start + V((0.1, -1, 0)), -0.004, 0.3).tolist())
    line = [a, a + V((0.001, -0.005, -0.018)), a + V((0.002, -0.006, -0.050)), a + V((0.000, -0.006, -0.082))]
    drool = Clay(line[-1] - V((0.03, 0.03, 0.03)), a + V((0.03, 0.03, 0.03)), 0.0014)
    drool.add(rope([(*q, r) for q, r in zip(line, (0.0085, 0.0048, 0.0030, 0.0034))], 0, 6))
    drool.add(ball(line[-1] - V((0, 0, 0.004)), (0.0074, 0.0074, 0.0092)), 0.006)
    out.append(Piece("Drool", drool, who.water, 100, "Eye", only=["jaw", "drool1", "drool2"], thin=True))
    bones.update(chain("drool", [line[0], line[2], line[3] - V((0, 0, 0.012))], "jaw", 0.012))
    e, r = who.eyes[".R"]
    spin = lambda degrees, axis: Matrix.Rotation(math.radians(degrees), 3, axis)
    on_eye = lambda turned, high, out=1.0: e + spin(turned, "Z") @ spin(-high, "X") @ V((0, -r * out, 0))
    edge = [on_eye(-36, -42, 1.21), on_eye(11, -42, 1.21)]                        # of the lower lid
    runs = [[on_eye(-44, 30), on_eye(-46, 12), on_eye(-41, -12), on_eye(-37, -32, 1.17), edge[0], edge[0] + V((0, -0.002, -0.040)),
             edge[0] + V((0.001, -0.002, -0.080))],
            [on_eye(20, 30), on_eye(22, 10), on_eye(16, -14), on_eye(12, -32, 1.17), edge[1], edge[1] + V((0, -0.002, -0.026))]]
    slime = Clay(np.min(runs[0] + runs[1], 0) - 0.03, np.max(runs[0] + runs[1], 0) + 0.03, 0.0016)
    for run, wide in zip(runs, ((0.0090, 0.0052, 0.0062, 0.0072, 0.0060, 0.0036, 0.0078), (0.0080, 0.0046, 0.0040, 0.0062, 0.0050, 0.0074))):
        slime.add(rope([(*q, w) for q, w in zip(run, wide)], 0, 6), 0.004)
    # out of the cup
    slime.add(rope([(*on_eye(t, 14.5 + 0.0066 * (t + 11) ** 2), 0.0060 + 0.0016 * math.cos(t / 7)) for t in range(-52, 32, 6)], 0, 3), 0.006)
    out.append(Piece("Slime", slime, who.water, 220, "Eye", bone="head", thin=True))
    roots = [V(skin_point(head, F + V((x, 0.0, -0.13)) * h, F + V((x * 1.3, -0.35, -0.55)) * h, -0.004, 0.3).tolist()) for x in (-0.022, -0.004, 0.012)]
    beard = Clay(np.min(roots, 0) - 0.05, np.max(roots, 0) + 0.03, 0.0012)
    beard.add(rope(roots, 0.0026, 2))
    for q, (x, y, z) in zip(roots, ((-0.012, -0.020, -0.026), (0.003, -0.030, -0.030), (0.013, -0.016, -0.033))):
        beard.add(rope([(*q, 0.0026), (*(q + V((x * 0.35, y * 0.7, z * 0.45))), 0.0023), (*(q + V((x, y, z))), 0.0013)], 0, 5), 0.001)
    out.append(Piece("ChinHairs", beard, rubber, 80, bone="jaw", thin=True))
    return out, bones


# --------------------------------------------------------------- all together

NECK = [(0, 0.02, 0.80), (0.022, 0.058, 0.92), (0.030, 0.045, 1.03), (0.008, 0.012, 1.13), (0.0, -0.045, 1.205), (0.004, -0.14, 1.235), (0.004, -0.245, 1.175)]
LEGS = 0.34
who = Foggler(path=[(x, y, z + TIN + LEGS - LEG) for x, y, z in NECK], legs=LEGS, lift=TIN, eyes=(0.086, 0.108), lids=(0.95, 0.70), age=0.0, seed=7,
              head=1.20, thick=1.22, belly=0.82, gape=0.9, droop=-0.05, mood=0.4, brows=(0.0, 0.4), drool=0.0, looks=((-0.06, -0.89, 0.435), (0.03, -1, 0.05)),
              hands=((-0.285, -0.085, 0.42 + TIN), (0.275, -0.100, 0.40 + TIN)))
who.swap("Low.L").add(who.lid(".L", -0.80, 0.08, lower=True))
who.swap("Low.R").add(who.lid(".R", -0.56, -0.10, lower=True, thick=0.155))       # the eye in the pipe is swollen
skin = who.clays["skin"]
skin.warts(scatter(skin, 46, 5, lambda p: smoothstep(0.02, 0.09, p[:, 1]) * smoothstep(0.62, 0.75, p[:, 2]), 0.032), (0.004, 0.0115), 3)
who.add(periscope(who, who.at["crown"][2] + 0.55), at_that_age(who), head_strap(who), front_teeth(who.at["mouth"], who.big), short_trousers(who))
who.add(bow_band(who, 0.15), bow_tie(V(who.round_neck(0.15, 0).tolist()) + V((-0.01, -0.060, 0)), "neck1"))
for side, tall, seed in ((".R", True, 3), (".L", False, 9)):
    who.add(stilt(who.at["foot" + side], who.at["hand" + side], who.at["wrist" + side], side, tall, seed))
who.add(leftover(who.at["foot.R"], ".R"))
for side, seed, how in ((".R", 3, 1.0), (".L", 8, 0.55), (".P", 5, 0.8)):
    make_sore(who, side, seed, how)
for piece in who.pieces:
    if piece.name in ("Lid.R", "Low.R"):
        piece._write("flush", np.full(len(piece._points), 0.8))
for name, side, out, tilt, size in (("PlasterA", ".R", (-0.35, -1, 0), 40, (0.044, 0.130)), ("PlasterA2", ".R", (-0.35, -1, 0), -38, (0.040, 0.118)),
                                    ("Scab", ".L", (0.25, -1, 0), 20, (0.062, 0.080))):
    extra = dict(mat=scab, pad=False, thick=0.006, crust=0.007) if name == "Scab" else {}
    who.add(plaster(name, who.clays["leg" + side], who.at["knee" + side], out, tilt, "shin" + side, size, **extra))
who.finish("foggler_bix", more_views={"scope": ((0.5, -1, 0.1), (-0.15, -0.15, float(who.at["crown"][2]) + 0.38), 0.45)})
