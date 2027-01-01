"""Dame Platessa, the voice of the Crack: an opera singer, as broad as the stage and as thick as a plank. A Slat, and long past her best.
The eyes on her peacock's fan are real ones and watch the audience. Her curls have suckers, her boa is alive, and her corset has burst over a gut that glows.
Her face is held up by a cord at the back of her head, and there one more eye sleeps (.B, only the movements open it).
She stands towards -Y, her face looks to her right (-X). 2 m tall with the fan."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
import slats
from slats import *

kit.reset()

# ------------------------------------------------------------------- colours

plume = hide("Plume", "#5f2a66", light="#a8608f", dark="#230a2e", flush="#e0503a", stripes="#d8a94a", belly="#c65a72", rough=0.30, dab=24, contrast=1.5)
curls = hide("Curls", "#5a2a6e", light="#a968a8", dark="#1d0930", flush="#c8406a", belly="#eaa79a", rough=0.20, dab=26, contrast=1.5, spots="#2c0f45",
             spot_size=0.022)
gills = hide("Boa", "#d98a86", light="#f7cdb6", dark="#6e1f3a", flush="#b02848", belly="#2a0a18", rough=0.30, dab=34, contrast=1.4)
satin = hide("Gown", "#7c1c48", light="#b8446e", dark="#2c0822", flush="#3a1420", belly="#9a9440", stripes="#c99a3c", tips="#a83456", rough=0.42, dab=22,
             contrast=1.6)
silk = hide("Gloves", "#4d2159", light="#8f5296", dark="#1b0826", flush="#2a0c38", stripes="#c0142c", rough=0.38, dab=26, contrast=1.6)
cord = fabric("Cord", "#cdb694", light="#efe2c4", dark="#6b4a3a", rough=0.8, dab=40, weave=0, contrast=1.5)
ink = flesh("Ink", "#1c1020", light="#43304a", dark="#0a050c", flush="#1c1020", rough=0.3, dab=60)
slime = flesh("Drool", "#cfe3bd", light="#f8fff0", dark="#7fa88c", flush="#e8c8c0", rough=0.05, dab=20, contrast=0.6, pores=0.0)
meat = flesh("Meat", "#b02f50", light="#e8808a", dark="#4e0d2a", flush="#7a1638", rough=0.14, dab=40, contrast=1.4, spots="#6d1236", spot_size=0.016)
bone_ = flesh("Needles", "#dccb8c", light="#fbf1c8", dark="#7a5a2c", flush="#a0562e", rough=0.22, dab=60, pores=0.0001)
gut_light = kit.glow("Gut", "#ff7e1e", 0.9)
guts = hide("Guts", "#d0573c", light="#ffb488", dark="#5a1420", flush="#8a1a48", rough=0.10, dab=40, contrast=1.5, pores=0.0002)

# ------------------------------------------------------ drawing in the plane

full = lambda x, z, value: np.full(np.broadcast(x, z).shape, value, "f4")
unit = lambda degrees: np.array((math.cos(math.radians(degrees)), math.sin(math.radians(degrees))))


def sheet(low, high, flat, middle, thick, rounding=0.004):
    """Something flat: flat(x, z) says how far a point lies outside its outline, middle(x, z) at which y it is, thick(x, z) how thick."""
    return np.array(low, "f4"), np.array(high, "f4"), lambda x, y, z: slats._thicken(flat(x, z), np.abs(y - middle(x, z)) - thick(x, z) / 2, rounding)


def stripe(line):
    """For points (x, z): how far from a line, and where along it (0..1)."""
    pts = np.array(line, "f4")
    steps = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    start, whole = np.concatenate(([0], np.cumsum(steps))), steps.sum()

    def fn(x, z):
        best = None
        for k, ((ax, az), (bx, bz)) in enumerate(zip(pts, pts[1:])):
            ex, ez = bx - ax, bz - az
            t = np.clip(((x - ax) * ex + (z - az) * ez) / max(float(ex * ex + ez * ez), 1e-12), 0, 1)
            d, s = np.sqrt((x - ax - ex * t) ** 2 + (z - az - ez * t) ** 2), (start[k] + steps[k] * t) / whole
            best = (d, s) if best is None else tuple(np.where(d < best[0], new, old) for new, old in zip((d, s), best))
        return best
    return fn


def across(slit, z):
    """Where the middle of a slit is at a height, and half its width."""
    return tuple(float(np.interp(-z, [-q[1] for q in slit], [q[j] for q in slit])) for j in (0, 2))


def lacing(clay, slit, rows, spot, lift, out, thick=0.0044):
    """A cord that goes crosswise over a slit, through eyelets at the heights rows. spot(x, z, lift): a point that far over the skin."""
    holes = []
    for i, z in enumerate(rows):
        x, half = across(slit, z)
        holes.append([(x + s * (half + out), z + 0.008 * s * (-1) ** i) for s in (-1, 1)])
    for (a, b), (c, d) in zip(holes, holes[1:]):
        for q, r in ((a, d), (b, c)):
            clay.add(rope([spot(*q, lift), spot((q[0] + r[0]) / 2, (q[1] + r[1]) / 2, lift + 0.016), spot(*r, lift)], thick, 4), 0.002)
    return holes


def bow(clay, x, z, spot, lift, sizes=(1.3, 0.85)):
    """One large loop and one small one, and two ends."""
    for s, k in zip((-1, 1), sizes):
        clay.add(rope([spot(x, z, lift), spot(x + s * 0.050 * k, z + 0.030 * k, lift + 0.006), spot(x + s * 0.062 * k, z - 0.004, lift + 0.006),
                       spot(x, z, lift + 0.002)], 0.0050, 5), 0.002)
        clay.add(rope([spot(x, z, lift), spot(x + s * 0.020 * k, z - 0.045 * k, lift + 0.002), spot(x + s * 0.036 * k, z - 0.085 * k, lift - 0.004)],
                      0.0046, 5), 0.002)
    clay.add(ball(spot(x, z, lift + 0.003), (0.0105, 0.0085, 0.0095)), 0.003)


# --------------------------------------------------------------------- body

# In metres, from the feet round the back to the face: a hump behind, a waist like a wrist, a jaw that juts out further than the nose
FIGURE = [(-0.03, 0.27), (0.10, 0.275), (0.185, 0.32), (0.285, 0.395), (0.345, 0.465), (0.315, 0.545), (0.190, 0.600), (0.095, 0.650), (0.115, 0.715),
          (0.230, 0.770), (0.345, 0.840), (0.400, 0.940), (0.385, 1.05), (0.355, 1.17), (0.315, 1.33), (0.235, 1.465), (0.10, 1.542), (-0.05, 1.55),
          (-0.175, 1.51), (-0.250, 1.43), (-0.268, 1.34), (-0.262, 1.26), (-0.270, 1.18), (-0.280, 1.11), (-0.290, 1.05), (-0.330, 0.965), (-0.390, 0.925),
          (-0.370, 0.870), (-0.275, 0.845), (-0.255, 0.815), (-0.325, 0.780), (-0.330, 0.730), (-0.210, 0.690), (-0.095, 0.640), (-0.115, 0.570),
          (-0.200, 0.48), (-0.215, 0.40), (-0.165, 0.325), (-0.11, 0.28)]
THIRD = (0.155, 0.940, 0.043)                                                    # the eye that has wandered down to her throat (x, z, radius)

# her face is held up by a cord at the back of her head
SEAM = [(0.235, 1.440, 0.004), (0.215, 1.350, 0.019), (0.165, 1.235, 0.026), (0.120, 1.110, 0.024), (0.095, 0.990, 0.017), (0.110, 0.905, 0.003)]
# and so is her waist (x, z, half the width)
CORSET = [(0.000, 0.800, 0.046), (0.000, 0.715, 0.040), (0.005, 0.650, 0.034), (0.035, 0.585, 0.032), (0.065, 0.515, 0.026), (0.085, 0.440, 0.004)]
TIGHT, TIED = np.linspace(1.405, 0.935, 7), np.linspace(0.745, 0.470, 6)         # the heights of the eyelets


def rear(x, z, lift=0.0, her=None):
    """A point on her back."""
    her = her or who
    return x, float(her.middle(x, z) + her._half(her.rim(np.float32(x), np.float32(z))[0])) + lift, z


def nap(her):
    """Where the eye in the back of her head is, and its radius. It is asleep, most of the time."""
    c, r = her.eyes[".R"]
    return V((c.x + 0.006, c.y + 0.046, c.z - 0.006)), r * 0.86


def behind(clay, her):
    """The side that nobody is supposed to see: a sleeping eye with its veins, a seam that is pulled tight, and rolls of fat in her laces."""
    lay = lambda line, lift=0.0: [skin_point([clay], (x, float(her.middle(x, z)), z), (x, float(her.middle(x, z)) + 1, z), lift, 0.3) for x, z in line]
    rng = np.random.default_rng(12)
    (c, r), net = her.eyes[".R"], []
    clay.add(ball((c.x, c.y + r * 0.30, c.z), (r * 1.20, r * 0.68, r * 1.20)), 0.03).cut(half_space((0, 0.123, 0), (0, -1, 0)), 0.025)
    clay.cut(both(ball(c, r * 0.98), half_space(c + V((0, r * 0.66, 0)), (0, 1, 0))), 0.003)
    clay.add(sheet((-0.20, 0.0, 0.88), (0.24, 0.07, 1.14), lambda x, z: np.maximum(slats._stroke(her.gap, x, z) - 0.03, -0.14 - x),
                   # the throat must not show
                   lambda x, z: her.middle(x, z) + 0.026, lambda x, z: full(x, z, 0.022)), 0.003)

    def vein(x, z, way, long, thick, forks):
        """Wanders and forks."""
        line = [(x, z)]
        for k in range(7):
            way += rng.normal(0, 15)
            x, z = x + math.cos(math.radians(way)) * long / 7, z + math.sin(math.radians(way)) * long / 7
            hole = x < -0.06 and slats._stroke(her.gap, x, z) < 0.030                # behind the open mouth there is no skin
            if (hole or her.rim(np.float32(x), np.float32(z))[0] > -0.012 or slats._stroke(SEAM, x, z) < 0.030 or z < 0.86
                    or math.hypot(x - c.x, z - c.z) < r * 1.05):
                break
            line.append((x, z))
            if forks and k in (1, 3, 5):
                vein(x, z, way + (-1) ** k * rng.uniform(28, 55), long * 0.6, thick * 0.74, forks - 1)
        if len(line) > 2:
            line = lay(line, -0.0015)
            clay.add(rope(line, thick, 2), 0.007)
            net.append(line)
    for way in (-178, -150, -124, -100, -74, -48):
        a = math.radians(way)
        vein(c.x + math.cos(a) * r * 1.12, c.z + math.sin(a) * r * 1.12, way, 0.30, 0.0074, 2)
    for x, z, way in ((0.335, 1.230, 205), (0.365, 1.080, 165), (0.370, 0.960, 150), (0.250, 1.470, 300)):
        vein(x, z, way, 0.20, 0.0066, 1)
    b, q = nap(her)
    for high, low, fat in ((1.00, 0.74, 0.10), (1.16, 0.98, 0.09)):              # bags below that eye too
        bag = [(b.x + math.cos(a) * q * high, b.y + q * (0.58 + 0.06 * math.sin(a)),
                b.z + math.sin(a) * q * low - 0.06 * q) for a in np.linspace(math.pi + 0.05, math.tau - 0.05, 11)]
        clay.add(rope([(*p, q * fat * (0.6 + 0.7 * math.sin(math.pi * i / 10))) for i, p in enumerate(bag)], 0, 3), 0.014)
    clay.cut(both(ball(b, q * 1.01), half_space(b + V((0, -q * 0.15, 0)), (0, -1, 0))), 0.003)
    for s in (-1, 1):                                                            # the rolled edges of the seam
        clay.add(rope([(*rear(x + s * (w + 0.010), z, 0.001, her), 0.006 + w * 0.34) for x, z, w in curve(SEAM, 3)], 0, 1), 0.016)
    clay.cut(sheet((0.02, 0.0, 0.86), (0.30, 0.16, 1.48), lambda x, z: slats._stroke(SEAM, x, z), lambda x, z: her.middle(x, z) + 0.057,
                   lambda x, z: full(x, z, 0.052)), 0.005)
    folds = []
    for i, z in enumerate(TIGHT):                                                # the skin is pulled towards each eyelet
        x, w = across(SEAM, z)
        folds += [[(x + s * (w + 0.018 + far), z + 0.010 * math.sin(i * 2.3 + s) * far / 0.05 + up * far * 0.35)
                   for far in (0, 0.028, 0.055, 0.080 + 0.015 * math.sin(i * 1.7))]
                  for s in (-1, 1) for up in (-1, 1)]
    folds = [lay(line) for line in folds]
    clay.carve(folds, 0.0040, 0.012)
    her.crease_lines += folds
    for z in (TIED[1:] + TIED[:-1]) / 2:
        x, w = across(CORSET, z)
        clay.add(ball(rear(x, z, 0.001, her), (w * 1.06, 0.032, 0.0245)), 0.004)
    for dx, long in ((-0.62, 0.09), (-0.15, 0.17), (0.22, 0.10), (0.66, 0.14)):  # mascara here too
        her.crease_lines.append(lay([(c.x + dx * r + 0.006 * math.sin(k * 1.9 + dx * 9), c.z - r * 0.78 - long * k / 5) for k in range(6)]))
    bruise, flush, back = her._bruise, her._flush, her._pale
    sore = lambda x, z: np.maximum(1 - smoothstep(0.002, 0.036, slats._stroke(SEAM, x, z)),
                                   0.75 * smoothstep(0.02, -0.01, slats._stroke(CORSET, x, z)) * (z < 0.76))
    # eyeshadow
    smear = lambda x, z: 0.75 * smoothstep(1.42, 1.02, np.hypot((x - b.x) * 0.92, z - b.z - 0.16 * q) / q + 0.18 * noise(x, x * 0, z, 11, 92))
    patchy = lambda x, z: 0.55 * smoothstep(0.10, 0.55, noise(x, x * 0, z, 6.0, 91))
    her._bruise = lambda p: np.maximum.reduce([bruise(p), along(net, 0.0105)(p), back(p) * patchy(p[:, 0], p[:, 2]), back(p) * smear(p[:, 0], p[:, 2])])
    her._flush = lambda p: np.maximum(flush(p), back(p) * sore(p[:, 0], p[:, 2]))


def figure(clay, her):
    """What the years have done to her board: warts, veins, and mascara that ran."""
    skin = lambda x, z, lift=0.0: (x, float(her.surface(x, z)) - lift, z)
    behind(clay, her)
    x, z, r = THIRD
    clay.add(ball(skin(x, z, -0.010), (r * 1.45, r * 0.75, r * 1.40)), 0.03).cut(ball(skin(x, z, 0.05 * r), r * 1.03), 0.003)
    for line in [[(0.11, 1.44), (0.15, 1.37), (0.17, 1.29), (0.24, 1.23), (0.27, 1.16)], [(0.15, 1.37), (0.22, 1.35), (0.28, 1.28)],
                 [(-0.21, 1.42), (-0.235, 1.34), (-0.205, 1.28), (-0.225, 1.23)],
                 [(0.00, 1.17), (0.07, 1.15), (0.13, 1.17), (0.20, 1.12), (0.26, 1.11)],
                 [(-0.10, 0.895), (-0.02, 0.90), (0.06, 0.885), (0.15, 0.91), (0.24, 0.89)]]:
        clay.add(rope([skin(*p) for p in curve(line, 4)], 0.0046, 1), 0.007)
    clear = lambda p: np.min([np.hypot(p[:, 0] - c.x, p[:, 2] - c.z) / r for c, r in her.eyes.values()], axis=0) > 1.35
    ahead = lambda p: (p[:, 1] < her.middle(p[:, 0], p[:, 2]) - 0.022) * clear(p) * (p[:, 2] > 0.85) * (p[:, 2] < 1.47)
    clay.warts(scatter(clay, 34, 7, lambda p: ahead(p) * (0.15 + 0.85 * (p[:, 2] < 1.20)), 0.032), (0.004, 0.0135), 2)
    for c, r in her.eyes.values():
        for dx, long in ((-0.55, 0.09), (-0.10, 0.17), (0.35, 0.12), (0.72, 0.06)):
            her.crease_lines.append([skin(c.x + dx * r + 0.006 * math.sin(k * 1.9 + dx * 9), c.z - r * 0.9 - long * k / 5) for k in range(6)])


who = Slat(width=0.75, height=1.28, legs=0.27, outline=FIGURE, eyes=(0.132, 0.058), eye_at=((-0.060, 0.868), (-0.285, 0.742)), lids=(0.26, -0.12),
           faces=4800,
           look=((-0.25, -1, 0.04), (-0.05, -1, -0.30)), mouth=1.0, smile=0.25, mouth_long=0.60, mouth_up=0.612, lips=(0.025, 0.038), lip_tone="#b5122c",
           teeth=0, shadow="#7046a0", fin=lambda a: 0.0, arms=False, bend=1.0, seed=4, shape=figure, neck=((-0.26, 0.83), (0.40, 0.93)))
board = lambda x, z: who.middle(np.clip(x, -0.42, 0.42), np.clip(z, 0.2, 1.5))   # the middle of the plate, also beyond its rim
y_of = lambda x, z: float(board(np.float32(x), np.float32(z)))
who.face = ((-0.02, -0.05, 1.22), 1.0)
who.bones["head"] = Bone((0.05, y_of(0.05, 0.875), 0.875), (0.05, y_of(0.05, 1.45), 1.45), "chest", 0.3, (0, -1, 0))


def skin_y(x, z):
    """How far ahead her front is at x, z, and nearly the middle of the plate where there is none."""
    return min(float(who.surface(x, z)), y_of(x, z)) if float(who.rim(np.float32(x), np.float32(z))[0]) < 0.01 else y_of(x, z) - 0.034


def tuft(root, tip, wide, thick=0.010, bend=0.0):
    """A flat feather from root to tip (x, y, z), widest in the middle, bent to one side."""
    a, b = np.array(root, "f4"), np.array(tip, "f4")
    long = float(np.linalg.norm(b - a))
    way = (b - a) / long
    side = np.cross(way, (0, 1, 0))
    side /= np.linalg.norm(side)
    out = np.cross(side, way)

    def distance(x, y, z):
        px, py, pz = x - a[0], y - a[1], z - a[2]
        s = (px * way[0] + py * way[1] + pz * way[2]) / long
        c = np.clip(s, 0, 1)
        t = px * side[0] + py * side[1] + pz * side[2] - bend * long * (c * c - c)
        n = px * out[0] + py * out[1] + pz * out[2]
        edge = np.maximum(np.abs(t) - wide * (0.35 + 1.25 * np.sqrt(c)) * (1 - c ** 2.2) * 0.9, np.abs(n) - thick * (0.9 - 0.5 * c))
        return np.maximum(edge * 0.8, np.maximum(-s, s - 1) * long)
    grow = wide * 1.3 + abs(bend) * long * 0.3
    return np.minimum(a, b) - grow, np.maximum(a, b) + grow, distance


def orb(name, c, r, look, parent, iris="#e9b02e", faces=140, pupil=9.0, sore=19):
    """A bloodshot eyeball without its back, and its bone. sore: from how many degrees off the middle it is red."""
    c, way = V(c), V(look).normalized()
    clay = sculpt.Clay(c - V((r, r, r)) * 1.1, c + V((r, r, r)) * 1.1, r / 26)
    ahead = V((0, 1 if way.y > 0 else -1, 0))
    clay.add(ball(c, r)).cut(half_space(c - ahead * r * 0.62, ahead), r * 0.2)

    def angle(p):
        q = p - np.array(c, "f4")
        return np.degrees(np.arccos(np.clip(q @ np.array(way, "f4") / np.maximum(np.linalg.norm(q, axis=1), 1e-6), -1, 1)))
    piece = Piece("Eye" + name, clay, eyeball("EyeMat" + name, "#efe2b0", iris, "#b3182e"), faces, "Eye",
                  {"iris": lambda p: 1 - smoothstep(17.5, 20, angle(p)), "pupil": lambda p: 1 - smoothstep(pupil, pupil + 2, angle(p)),
                   "back": lambda p: smoothstep(sore, sore + 30, angle(p))}, bone="eye" + name)
    return [piece], {"eye" + name: Bone(c, c + way * r, parent, r)}


# ------------------------------------------------------ the fan that looks back

FROM, CURL = np.array((0.060, 1.30)), 15.0
RAYS = [(-40, 0.43, 0.036), (-17, 0.63, 0.052), (8, 0.52, 0.036), (31, 0.73, 0.060), (55, 0.57, 0.041), (77, 0.75, 0.055), (101, 0.56, 0.037),
        (127, 0.55, 0.050)]
GAZE = [(-0.5, -1, -0.5), (-0.3, -1, 0.1), (0.5, -1, 0.2), (-0.15, -1, -0.25), (0.6, -1, -0.4), (-0.4, -1, -0.1), (0.1, -1, 0.6), (-0.7, -1, 0.1)]
ANGLES, LONG = np.array([q[0] for q in RAYS], "f4"), np.array([q[1] for q in RAYS], "f4")


def ray(angle, r):
    """The point on a ray, r metres from where they all start. They bend backwards a little."""
    return FROM + unit(angle - CURL * (r / 0.6) ** 2) * r


def fan_at(x, z):
    """Distance from the start, direction, place between the rays (0, 1, 2 ...) and how far the skin reaches there."""
    dx, dz = x - FROM[0], z - FROM[1]
    r = np.sqrt(dx * dx + dz * dz)
    a = np.degrees(np.arctan2(dz, dx)) + CURL * (r / 0.6) ** 2
    place = np.interp(a, ANGLES, np.arange(len(RAYS)))
    return r, a, place, np.interp(a, ANGLES, LONG) * 0.91 - 0.085 * np.sin(np.pi * place) ** 2 + 0.014 * np.sin(a * 0.9) * np.sin(a * 0.37)


# (x, z, half width, half height)
HOLES = [(0.33, 1.68, 0.030, 0.045), (0.145, 1.725, 0.020, 0.032), (0.42, 1.38, 0.030, 0.020), (-0.14, 1.66, 0.016, 0.026)]


def fan_flat(x, z):
    r, a, _, edge = fan_at(x, z)
    d = np.maximum(np.maximum(r - edge, 0.12 - r), np.maximum(ANGLES[0] - a, a - ANGLES[-1]) * r * 0.0175)
    for hx, hz, w, h in HOLES:
        d = np.maximum(d, (1 - np.sqrt(((x - hx) / w) ** 2 + ((z - hz) / h) ** 2)) * min(w, h))
    return d


def fan_middle(x, z):
    r, _, place, _ = fan_at(x, z)
    return board(x, z) + 0.008 - 0.016 * np.cos(2 * np.pi * place) * smoothstep(0.16, 0.48, r) + 0.020 * np.sin(place * 1.4) * smoothstep(0.28, 0.65, r)


fan = Clay((-0.60, -0.15, 0.80), (0.92, 0.19, 2.16), 0.0043)
fan.add(sheet((-0.58, -0.12, 0.82), (0.90, 0.16, 2.14), fan_flat, fan_middle, lambda x, z: full(x, z, 0.014)))
SPIES, veins = [], []
for k, (a, long, size) in enumerate(RAYS):
    line = [(*ray(a + 2.5 * math.sin(r * 21 + k), r), r) for r in np.linspace(0.16, long, 9)]
    # knobbly, like fingers
    line = [(x, float(fan_middle(np.float32(x), np.float32(z))) - 0.004, z, 0.0165 - 0.003 * r / long + 0.0020 * (i % 2))
            for i, (x, z, r) in enumerate(line)]
    fan.add(rope(line, 0, 2), 0.010)
    x, y, z, _ = line[-1]
    SPIES.append((V((x, y - size * 0.15, z)), size))
    fan.add(ball((x, y - size * 0.05, z), (size * 1.24, size * 1.10, size * 1.24)), 0.030)
    for i, side in ((2, -1), (3, 1), (4, -1), (5, 1), (6, -1)):                  # veins branch off into the skin
        at, far = np.array(line[i][:3:2]), 0.075 + 0.02 * math.sin(k * 3 + i)
        branch = [at, at + unit(a + side * 32) * far * 0.5, at + unit(a + side * 20) * far]
        veins.append([(q[0], float(fan_middle(np.float32(q[0]), np.float32(q[1]))) - 0.007, q[1]) for q in curve(branch, 3)])
for c, r in SPIES:                                                               # sockets with a heavy upper rim
    fan.cut(both(half_space(c + V((0, -r * 0.42, 0)), (0, 1, 0.30)), ball(c, r * 1.32)), 0.004).cut(ball(c, r * 1.02), 0)
fan.uneven(16, 0.0025, 3)


def fan_mask(kind):
    def fn(p):
        r, _, place, edge = fan_at(p[:, 0], p[:, 2])
        eye_ = np.min([np.linalg.norm(p - np.array(c, "f4"), axis=1) / s for c, s in SPIES], axis=0)
        if kind == "ray":
            return (1 - smoothstep(0.04, 0.09, np.abs(place - np.round(place)))) * (eye_ > 1.5)
        if kind == "hem":
            return smoothstep(edge - 0.07, edge - 0.01, r) * (eye_ > 1.5) + (1 - smoothstep(1.02, 1.20, eye_)) * 0.9
        return smoothstep(1.55, 1.25, eye_)
    return fn


def fan_weights(p):
    """Five groups of feathers that tremble one after the other."""
    r, _, place, _ = fan_at(p[:, 0], p[:, 2])
    place, out = place * 4 / (len(RAYS) - 1), smoothstep(0.26, 0.42, r)
    return {"head": 1 - out, **{f"fan{k + 1}": np.clip(1 - np.abs(place - k), 0, 1) * out for k in range(5)}}


for k in range(5):
    a = float(np.interp(k * (len(RAYS) - 1) / 4, np.arange(len(RAYS)), ANGLES))
    (x, z), (x1, z1) = ray(a, 0.30), ray(a, 0.62)
    who.bones[f"fan{k + 1}"] = Bone((x, y_of(x, z), z), (x1, y_of(x1, z1), z1), "head", 0.12, (0, -1, 0))
who.add(Piece("Fan", fan, plume, 2500, "Skin", {"stripes": fan_mask("ray"), "flush": fan_mask("hem"), "belly": fan_mask("socket"),
                                                "line": lambda p: along(veins, 0.006)(p) * 0.9}, weights=fan_weights, thin=True))
for k, ((c, r), look) in enumerate(zip(SPIES, GAZE)):
    who.add(orb(f".spy{k + 1}", c, r, look, f"fan{round(k * 4 / (len(RAYS) - 1)) + 1}", ("#3fb8a8", "#e9b02e", "#c8502e")[k % 3], 90, (8, 13, 10)[k % 3]))

# ------------------------------------------------------- curls with suckers

def tentacle(name, line, lift, faces, joints, seed):
    """line: (x, z, half its width) from the root to the curled tip. lift: how far ahead of the middle of the board."""
    pts = [(x, y_of(x, z) - lift, z, r) for x, z, r in line]
    path = curve(pts, 6)
    clay = Clay(path[:, :3].min(0) - 0.065, path[:, :3].max(0) + 0.065, 0.0030)
    clay.add(rope(pts, 0, 6))
    spots, done = [], 0.0
    for i in range(3, len(path) - 5):
        way = path[i + 1, :3] - path[i - 1, :3]
        done += float(np.linalg.norm(way)) / 2
        if done < path[i, 3] * 0.95:
            continue
        done, r = 0.0, float(path[i, 3])
        side = np.cross(way / np.linalg.norm(way), (0, 1, 0))
        q = path[i, :3] + (side * (0.62 if len(spots) % 2 else 0.05) + np.array((0, -0.80, 0))) * r
        clay.add(ball(q, r * 0.30), r * 0.08).cut(ball(q + np.array((0, -r * 0.24, 0)), r * 0.17), r * 0.05)
        spots.append((tuple(q), r * 0.46))
    clay.folds(34, 0.0030, seed, (1, 1, 1))
    n = len(path) - 1
    who.bones.update(chain(name, [tuple(path[round(n * (0.18 + 0.82 * j / joints)), :3]) for j in range(joints + 1)], "head", 0.05))
    who.add(Piece(name.capitalize(), clay, curls, faces, "Skin",
                  {"belly": near(*spots), "flush": lambda p, tip=path[-1, :3]: smoothstep(0.16, 0.02, np.linalg.norm(p - tip, axis=1)) * 0.8,
                   "spots": lambda p: np.ones(len(p))},
                  only=["head"] + [f"{name}{j + 1}" for j in range(joints)], thin=True))


tentacle("forelock", [(0.10, 1.545, 0.048), (-0.06, 1.600, 0.050), (-0.22, 1.600, 0.046), (-0.345, 1.520, 0.038), (-0.400, 1.400, 0.029),
                      (-0.385, 1.285, 0.021), (-0.435, 1.225, 0.014), (-0.480, 1.260, 0.010), (-0.455, 1.295, 0.006)], 0.016, 500, 4, 1)
tentacle("braid", [(-0.02, 1.560, 0.044), (0.140, 1.590, 0.050), (0.290, 1.500, 0.047), (0.375, 1.350, 0.041), (0.385, 1.200, 0.033),
                   (0.450, 1.080, 0.025), (0.540, 1.060, 0.017), (0.570, 1.125, 0.011), (0.530, 1.145, 0.006)], 0.010, 500, 4, 2)
tentacle("lock", [(0.04, 1.535, 0.036), (0.170, 1.480, 0.038), (0.265, 1.370, 0.034), (0.262, 1.245, 0.027), (0.195, 1.165, 0.019), (0.125, 1.185, 0.012),
                  (0.140, 1.225, 0.006)], 0.064, 420, 3, 3)
tentacle("feeler", [(-0.10, 1.580, 0.032), (-0.185, 1.690, 0.026), (-0.300, 1.735, 0.020), (-0.385, 1.690, 0.013), (-0.365, 1.635, 0.009),
                    (-0.325, 1.655, 0.005)], 0.020, 330, 3, 4)

# ---------------------------------------------------------------------- gown

neck = lambda x: 0.735 + 0.030 * np.cos(np.clip(np.abs(x + 0.03) - 0.15, -0.15, 0.15) / 0.15 * np.pi)
TAIL = curve([(-0.155, 0.42), (-0.180, 0.31), (-0.270, 0.205), (-0.400, 0.130), (-0.560, 0.045), (-0.440, 0.018), (-0.330, 0.050), (-0.20, 0.100),
              (-0.03, 0.200), (0.13, 0.125), (0.26, 0.052), (0.41, 0.020), (0.58, 0.016), (0.800, 0.060), (0.620, 0.130), (0.440, 0.205),
              (0.290, 0.315), (0.255, 0.42)], 4, True)[:-1]
TEARS = [[(-0.47, -0.01, 0.014), (-0.44, 0.060, 0.004), (-0.43, 0.085, 0.001)], [(-0.30, 0.02, 0.016), (-0.275, 0.11, 0.004), (-0.28, 0.14, 0.001)],
         [(0.20, 0.05, 0.020), (0.205, 0.15, 0.007), (0.19, 0.21, 0.001)],
         [(0.37, -0.01, 0.018), (0.345, 0.09, 0.005), (0.35, 0.12, 0.001)], [(0.52, -0.01, 0.022), (0.47, 0.065, 0.006), (0.46, 0.10, 0.001)],
         [(0.68, 0.0, 0.016), (0.62, 0.06, 0.002)]]
# (x, z, half its width)
SLIT = [(-0.030, 0.800, 0.066), (-0.020, 0.700, 0.056), (0.000, 0.610, 0.050), (0.020, 0.530, 0.040), (0.030, 0.455, 0.004)]
KNEE = np.array((0.02, 0.52))
torn = lambda x, z: np.min([slats._stroke(line, x, z) for line in TEARS], axis=0)
tail_flat = lambda x, z: slats._around(TAIL, x, z)[0] + 0.010 * np.sin(x * 61 + 2 * np.sin(x * 23)) * smoothstep(0.20, 0.08, z)


def pleat(x, z):
    """Folds that run out from the knee like the rays of a tail fin."""
    a = np.arctan2(x - KNEE[0], KNEE[1] - z)
    return np.cos(a * 17 + 0.9 * np.sin(a * 3)), np.sqrt((x - KNEE[0]) ** 2 + (z - KNEE[1]) ** 2)


def tail_thick(x, z):
    fold, far = pleat(x, z)
    return 0.114 + 0.026 * smoothstep(0.16, 0.36, far) + fold * 0.020 * smoothstep(0.12, 0.45, far)


gown = Clay((-0.62, -0.17, -0.005), (0.88, 0.17, 0.82), 0.0045)
gx, _, gz = gown.grid()
gown.d = np.maximum(who.solid(gown, 0.018), np.maximum(gz - neck(gx), 0.36 - gz)).astype("f4")
gown.add(sheet((-0.60, -0.15, 0.0), (0.86, 0.15, 0.46), tail_flat, board, tail_thick, 0.012), 0.040)
gown.cut(sheet((-0.60, -0.16, -0.05), (0.80, 0.16, 0.26), torn, board, lambda x, z: full(x, z, 0.4)), 0.003)
gown.cut(sheet((-0.13, -0.17, 0.43), (0.10, 0.0, 0.84), lambda x, z: slats._stroke(SLIT, x, z), lambda x, z: board(x, z) - 0.120,
               lambda x, z: full(x, z, 0.158)), 0.006)
gown.cut(sheet((-0.08, 0.0, 0.42), (0.13, 0.17, 0.85), lambda x, z: slats._stroke(CORSET, x, z), lambda x, z: board(x, z) + 0.109,
               lambda x, z: full(x, z, 0.158)), 0.005)
solid_gown = gown.copy()
hollow = gown.blank()
hollow.add(sheet((-0.60, -0.15, -0.1), (0.86, 0.15, 0.34), lambda x, z: np.maximum(tail_flat(x, np.maximum(z, 0.17)) + 0.014, z - 0.32), board,
                 lambda x, z: tail_thick(x, z) - 0.026, 0.010))
gown.without(hollow, 0, 0.003)
gown.folds(10, 0.011, 11, (1, 1, 0.55), where=lambda x, y, z: smoothstep(0.42, 0.55, z))


def scales(x, z, size=0.036):
    """Sequins like fish scales: how high each one stands out (1 at its lower edge), and a number of its own."""
    v, u = z / (size * 0.62), x / size
    row = np.floor(v)

    def arc(r):
        f = u + 0.5 * (r % 2)
        return r + 0.62 * (1 - np.sqrt(np.clip(1 - (2 * (f - np.floor(f)) - 1) ** 2, 0, 1))), np.floor(f)
    (a, n), (b, m) = arc(row), arc(row - 1)
    mine = v >= a
    number = np.where(mine, row * 31 + n * 7, (row - 1) * 31 + m * 7)
    return np.clip(np.where(mine, 1 - (v - a), 1 - (v - b)), 0, 1), (np.sin(number * 12.9898) * 43758.5) % 1


bald = lambda x, z: smoothstep(0.05, 0.30, noise(x, z * 0, z, 8, 77))           # where the sequins have fallen off
sequins = lambda x, z: smoothstep(0.33, 0.40, z) * (1 - bald(x, z))
gown_fine = gown.copy()
gown_fine.d = (gown_fine.d - (scales(gx, gz)[0] - 0.5) * 0.0046 * sequins(gx, gz)).astype("f4")


def gown_gold(p):
    x, y, z = p.T
    fold, far = pleat(x, z)
    outer = tail_thick(x, z) / 2 - np.abs(y - board(x, z))
    hem = (1 - smoothstep(0.015, 0.021, -tail_flat(x, z))) * (1 - smoothstep(0.014, 0.022, outer)) * (z < 0.28)
    return np.maximum.reduce([hem, smoothstep(0.93, 0.98, fold) * smoothstep(0.20, 0.28, far) * (z < 0.34) * 0.8])


# (x, z, radius)
SPLASH = [(0.185, 0.505, 0.052), (-0.150, 0.455, 0.040), (0.300, 0.440, 0.030), (0.110, 0.385, 0.030), (-0.060, 0.395, 0.034), (-0.300, 0.150, 0.045),
          (0.400, 0.135, 0.055)]
RUNS = [[(-0.100, 0.740, 0.011), (-0.092, 0.660, 0.008), (-0.100, 0.590, 0.007), (-0.130, 0.480, 0.012)],
        [(0.165, 0.480, 0.016), (0.160, 0.400, 0.009), (0.172, 0.330, 0.006), (0.168, 0.285, 0.010)],
        [(0.215, 0.480, 0.013), (0.222, 0.420, 0.007), (0.218, 0.390, 0.009)], [(0.075, 0.740, 0.012), (0.080, 0.680, 0.008), (0.085, 0.615, 0.010)],
        [(0.303, 0.430, 0.012), (0.300, 0.350, 0.007), (0.312, 0.300, 0.009)]]


def stains(x, z):
    """What fell out of the mouth over the years: pale inside, with a dark rim, as it dries."""
    rough = noise(x, z * 0, z, 32, 5) * 0.14 + noise(x, z * 0, z, 13, 6) * 0.24
    d = np.minimum(np.min([np.hypot(x - a, z - b) / r for a, b, r in SPLASH], axis=0),
                   np.min([1 + slats._stroke(line, x, z) / 0.011 for line in RUNS], axis=0)) + rough
    return (1 - smoothstep(0.86, 1.0, d)) * 0.62, np.exp(-((d - 0.97) / 0.11) ** 2)


who.bones["hem.R"] = Bone((-0.10, y_of(-0.10, 0.34), 0.34), (-0.48, y_of(-0.48, 0.07), 0.07), "hips", 0.16, (0, -1, 0))
who.bones["hem.L"] = Bone((0.14, y_of(0.14, 0.34), 0.34), (0.66, y_of(0.66, 0.07), 0.07), "hips", 0.16, (0, -1, 0))


def gown_weights(p):
    x, z = p[:, 0], p[:, 2]
    low, left = 1 - smoothstep(0.18, 0.38, z), smoothstep(-0.05, 0.09, x)
    return {**{k: w * (1 - low) for k, w in who.drape(p).items()}, "hem.R": low * (1 - left), "hem.L": low * left}


who.add(Piece("Gown", gown, satin, 2800, "Cloth", {
    "stripes": gown_gold, "belly": lambda p: stains(p[:, 0], p[:, 2])[0], "wet": lambda p: stains(p[:, 0], p[:, 2])[0],
    "line": lambda p: np.maximum((1 - smoothstep(0.02, 0.16, scales(p[:, 0], p[:, 2])[0])) * sequins(p[:, 0], p[:, 2]) * 0.8,
                                 stains(p[:, 0], p[:, 2])[1] * 0.75),
    "flush": lambda p: smoothstep(0.16, 0.0, p[:, 2] + 0.10 * noise(p[:, 0], p[:, 2] * 0, p[:, 2], 9, 21)) + 0.5 * bald(p[:, 0], p[:, 2]),
    "tips": lambda p: smoothstep(0.1, 0.9, pleat(p[:, 0], p[:, 2])[0]) * smoothstep(0.40, 0.33, p[:, 2]) * 0.7}, fine=gown_fine, weights=gown_weights,
              thin=True))

# what comes out of it: a gut that glows, held back by a cord
front = lambda x, z, lift: (x, float(who.surface(x, z)) - lift, z)
coils = []
for i, z in enumerate(np.linspace(0.715, 0.485, 7)):
    x, half = across(SLIT, z)
    coils += [(x + s * (half - 0.010), z - 0.006 * s * (-1) ** i) for s in ((-1, 1) if i % 2 else (1, -1))]
gut = Clay((-0.14, y_of(0, 0.6) - 0.16, 0.42), (0.12, y_of(0, 0.6) + 0.02, 0.78), 0.0026)
gut.add(rope([(*front(x, z, 0.008 + 0.006 * math.sin(i * 2.1)), 0.0148 + 0.003 * math.sin(i * 1.7)) for i, (x, z) in enumerate(coils)], 0, 5))
gut.uneven(38, 0.006, 8)
glow = gut.blank()
glow.add(sheet((-0.13, y_of(0, 0.6) - 0.15, 0.43), (0.11, y_of(0, 0.6) + 0.01, 0.775),
               lambda x, z: np.maximum(slats._stroke(SLIT, x, z) + 0.003, z - 0.735),
               lambda x, z: who.surface(x, z) - 0.004, lambda x, z: full(x, z, 0.014)))
who.bones["gut"] = Bone((0.0, y_of(0, 0.60) - 0.05, 0.60), (0.0, y_of(0, 0.60) - 0.05, 0.68), "spine", 0.06, (0, -1, 0))


def throbs(p):
    """The middle of the gut moves against its laces, and takes them along."""
    most = 0.85 * np.exp(-((p[:, 2] - 0.60) / 0.085) ** 2 - ((p[:, 0] - 0.005) / 0.075) ** 2)
    return {**{k: w * (1 - most) for k, w in who.drape(p).items()}, "gut": most}


who.add(Piece("Gut", gut, guts, 340, "Skin", weights=throbs), Piece("GutLight", glow, gut_light, 70, "Glow", weights=throbs, thin=True))
net = gut.blank()
path = curve(coils, 5)
for i in range(2, len(path) - 2, 3):                                             # dark veins over the coils
    x, z = path[i]
    net.add(rope([front(x - 0.014, z + 0.016, 0.018), front(x + 0.002, z + 0.002, 0.0285), front(x + 0.012, z - 0.017, 0.017)], 0.0028, 3), 0.002)
net.add(rope([front(x, z, 0.026 + 0.006 * math.sin(i * 0.42)) for i, (x, z) in enumerate(path)], 0.0026, 1), 0.002)
who.add(Piece("GutVeins", net, meat, 280, "Skin", weights=throbs, thin=True))
lace = gut.blank()
(a, _) = lacing(lace, SLIT, np.linspace(0.720, 0.480, 6), front, 0.014, 0.012)[-1]
lace.add(rope([front(*a, 0.016), front(0.0, 0.455, 0.022), front(-0.02, 0.432, 0.020)], 0.0042, 4), 0.002)
who.add(Piece("Laces", lace, cord, 360, "Cloth", weights=throbs, thin=True))
back_lace = Clay((-0.10, y_of(0.03, 0.6) + 0.01, 0.31), (0.22, y_of(0.03, 0.6) + 0.15, 0.80), 0.0026)
lacing(back_lace, CORSET, TIED, rear, 0.017, 0.013, 0.0050)
bow(back_lace, 0.085, 0.452, rear, 0.030)
face_lace = Clay((0.02, 0.0, 0.84), (0.31, 0.16, 1.49), 0.0026)
lacing(face_lace, SEAM, TIGHT, rear, 0.007, 0.013, 0.0046)
bow(face_lace, 0.115, 0.915, rear, 0.014, (0.75, 1.0))
who.add(Piece("LacesBack", back_lace, cord, 420, "Cloth", weights=who.drape, thin=True),
        Piece("LacesFace", face_lace, cord, 400, "Cloth", weights=who.drape, thin=True))

# -------------------------------------------------- the boa, which is alive

rng = np.random.default_rng(5)
SWAG = [(-0.300, 0.805), (-0.22, 0.768), (-0.12, 0.748), (0.0, 0.746), (0.12, 0.762), (0.22, 0.790), (0.335, 0.830)]
TAIL_END = [(-0.300, 0.805), (-0.395, 0.775), (-0.455, 0.700), (-0.450, 0.600), (-0.405, 0.510), (-0.420, 0.415), (-0.500, 0.345)]
boa = Clay((-0.66, -0.21, 0.24), (0.50, 0.21, 0.94), 0.0040)


def fronds(line, y_at, ahead=-1, step=0.0115, size=0.088, spread=58):
    """Flat gills in layers, to both sides of a line (x, z). ahead: -1 for those in front."""
    path = curve(line, 10)
    gaps = np.linalg.norm(np.diff(path, axis=0), axis=1)
    for s in np.arange(0, gaps.sum(), step):
        k = min(int(np.searchsorted(np.cumsum(gaps), s)), len(gaps) - 1)
        p, way, y = path[k], (path[k + 1] - path[k]) / gaps[k], y_at(*path[k])
        for side in (-1, 1):
            a = math.radians(side * (spread + rng.normal(0, 22)))
            d = np.array((way[0] * math.cos(a) - way[1] * math.sin(a), way[0] * math.sin(a) + way[1] * math.cos(a)))
            long, deep = size * rng.uniform(0.45, 1.45), ahead * rng.uniform(0.006, 0.030)
            boa.add(tuft((p[0], y + deep * 0.6, p[1]), (p[0] + d[0] * long, y + deep + ahead * 0.006, p[1] + d[1] * long), 0.006 + long * 0.085, 0.0075,
                         rng.uniform(-1.3, 1.3)), 0.002)


nape = lambda x, z: 2 * y_of(x, z) - skin_y(x, z)
hang = lambda x, z: y_of(x, z) - 0.050                                            # the end falls down in front of the arm
for args in ((SWAG, skin_y), (SWAG, nape, 1, 0.017), (TAIL_END, lambda x, z: hang(x, z) + 0.012, -1, 0.0125, 0.078),
             (TAIL_END, lambda x, z: hang(x, z) + 0.022, 1, 0.019, 0.070)):
    fronds(*args)
for line, y_at, r in ((SWAG, skin_y, 0.020), (SWAG, nape, 0.014), (TAIL_END, hang, 0.022)):                  # the worm itself
    boa.add(rope([(x, y_at(x, z), z, r + 0.0022 * (i % 2)) for i, (x, z) in enumerate(curve(line, 5))], 0, 1), 0.005)
for x, z in (SWAG[0], SWAG[-1]):                                                                              # round the edge of the board
    boa.add(limb((x, skin_y(x, z) - 0.004, z), 0.024, (x, nape(x, z) + 0.004, z), 0.022), 0.01)
body_line, end_line = stripe(curve(SWAG, 4)), stripe(curve(TAIL_END, 4))


COILS = [(-0.290, "flap.R"), (-0.145, "chest"), (0.0, "chest"), (0.155, "chest"), (0.315, "flap.L")]


def boa_weights(p):
    """The swag crawls over the board, the long end hangs from it."""
    (d0, _), (d, s) = body_line(p[:, 0], p[:, 2]), end_line(p[:, 0], p[:, 2])
    mine = (d < d0) * smoothstep(0.0, 0.16, s)
    at = np.interp(p[:, 0], [x for x, _ in COILS], range(5))
    return {**{f"coil{k + 1}": (1 - mine) * np.clip(1 - np.abs(at - k), 0, 1) for k in range(5)},
            **{f"boa{k + 1}": mine * np.clip(1 - np.abs(np.clip(s * 4 - 0.5, 0, 3) - k), 0, 1) for k in range(4)}}


for k, (x, parent) in enumerate(COILS):
    z = float(np.interp(x, [q[0] for q in SWAG], [q[1] for q in SWAG]))
    who.bones[f"coil{k + 1}"] = Bone((x, y_of(x, z), z), (x + 0.10, y_of(x, z), z), parent, 0.08, (0, -1, 0))


path = curve(TAIL_END, 4)
who.bones.update(chain("boa", [(x, hang(x, z), z) for x, z in (path[round(i * (len(path) - 1) / 4)] for i in range(5))], "coil1", 0.08))
who.add(Piece("Boa", boa, gills, 2450, "Skin",
              {"flush": lambda p: smoothstep(0.045, 0.0, np.minimum(body_line(p[:, 0], p[:, 2])[0], end_line(p[:, 0], p[:, 2])[0]))},
              weights=boa_weights, thin=True))
hx, hz = TAIL_END[-1]
hy = hang(hx, hz)
worm = Clay((hx - 0.21, hy - 0.10, hz - 0.14), (hx + 0.08, hy + 0.09, hz + 0.13), 0.0026)
worm.add(limb((hx + 0.02, hy, hz + 0.012), 0.030, (hx - 0.060, hy - 0.004, hz - 0.002), 0.048)).add(
    ball((hx - 0.115, hy - 0.004, hz - 0.022), (0.060, 0.040, 0.043)), 0.03)
maw = [(hx - 0.185, hy - 0.026, hz - 0.040), (hx - 0.130, hy - 0.052, hz - 0.042), (hx - 0.066, hy - 0.048, hz - 0.030)]
worm.cut(rope(maw, 0.0115, 4), 0.006)
worm.cut(ball((hx - 0.076, hy - 0.036, hz + 0.020), 0.0275), 0.003)
worm.folds(34, 0.004, 4)
who.add(Piece("BoaHead", worm, gills, 380, "Skin", {"belly": along([maw], 0.015), "flush": near(((hx - 0.16, hy, hz - 0.02), 0.07))}, bone="boa4",
              thin=True),
        orb(".worm", (hx - 0.076, hy - 0.036, hz + 0.020), 0.027, (-0.5, -1, 0.5), "boa4", "#c8e04a", 100, 10))

# --------------------------------------------------------- eyes and lashes

for side, look, pupil in ((".R", (-0.25, -1, 0.04), 8.0), (".L", (-0.05, -1, -0.30), 11.0)):
    c, r = who.eyes[side]
    who.swap("Eye" + side, orb(side, c, r, look, "head", faces=360, pupil=pupil, sore=21)[0][0])
x, z, r = THIRD
third = V((x, float(who.surface(x, z)) - 0.05 * r, z))
who.add(orb(".W", third, r, (-0.40, -1, -0.12), "head", "#3fb8a8", 130, 12),
        lid(".W", third, r, who.lid_skin, 0.30, tilt=(0.3, -0.15), thick=0.13, faces=210))


def rake(side, c, r, open_, lean, tines, long, seed, ahead=-1):
    """False lashes like a rake, on the edge of a lid. ahead: 1 for an eye that looks backwards."""
    rng = np.random.default_rng(seed)
    down = V((lean, 0.12 * ahead, -1)).normalized()
    out = r * 1.13 * math.cos(math.asin(open_))

    def edge(a):
        x, y = math.sin(a) * out, ahead * math.cos(a) * out
        return V((c.x + x, c.y + y, c.z + r * open_ - (down.x * x + down.y * y) / down.z + r * 0.02))
    clay = Clay(c - V((r + long * 1.5, r + long, r + long)) * 1.1, c + V((r + long * 1.3, r, r + long * 1.6)) * 1.1, 0.0019)
    clay.add(rope([edge(a) for a in np.linspace(-1.42, 1.42, 18)], r * 0.05, 2))
    for around, way, far in tines:
        a, w, far = math.radians(around + rng.normal(0, 3)), math.radians(way + rng.normal(0, 5)), long * far
        d = V((math.cos(w), ahead * (0.50 * math.cos(a) ** 2 + 0.10), math.sin(w))).normalized()
        clay.add(rope([(*(edge(a) + d * far * (t - 0.06) + V((0, 0, far * 0.40 * t * t))), 0.0100 * (1 - 0.74 * t) * min(1, r * 14))
                       for t in (0, 0.33, 0.66, 1)], 0, 4), 0.003)
    return Piece("Lashes" + side, clay, ink, 190, "Cloth", bone="lid" + side, thin=True)


who.add(rake(".R", *who.eyes[".R"], 0.26, -0.16, [(-84, 168, 1.35), (-60, 152, 1.15), (-34, 128, 0.9), (20, 82, 0.55), (52, 40, 0.9), (74, 12, 1.05)],
             0.125, 1),
        rake(".L", *who.eyes[".L"], -0.12, 0.10, [(-80, 186, 1.25), (-44, 164, 1.0), (4, 110, 0.6), (64, 20, 1.1)], 0.088, 2),
        rake(".W", third, r, 0.30, 0.3, [(-60, 150, 0.9), (-10, 100, 0.7), (40, 50, 0.9), (76, 10, 1.1)], 0.050, 3))

# and the one in the back of her head, shut, in full make-up
c, r = nap(who)
who.add(orb(".B", c, r, (0.05, 1, -0.10), "head", "#3fb8a8", 180, 13),
        lid(".B", c, r, who.lid_skin, -0.74, tilt=(0.14, 0.12), thick=0.085, faces=300, look=(0, 1, 0)),
        rake(".B", c, r, -0.74, 0.14, [(-80, 204, 1.25), (-54, 228, 1.1), (-26, 250, 0.9), (2, 272, 0.8), (30, 292, 0.95), (56, 314, 1.15),
                                       (80, 336, 1.35)], 0.105, 4, 1))

# ------------------------------------------------------- needles, tongue, drool

GAP = who.gap


def in_mouth(i, up):
    """The i-th place along the open mouth (0 in front of the rim, 14 its corner), up from -1 at the lower lip to 1 at the upper."""
    x, z, w = (float(np.interp(i, range(len(GAP)), GAP[:, k])) for k in range(3))
    return x, z + up * w


inside_y = lambda x, z: float(who.surface(max(x, who.mouth_edge[0] + 0.02), z))
for name, count, up, bone, tall in (("Teeth", 11, -1, "gum.low", 0.066), ("TeethUp", 12, 1, "gum.up", 0.060), ("TeethBack", 9, 1, "gum.back", 0.046)):
    roots = []
    for n in range(count):
        x, z = in_mouth(1.2 + n * 10.6 / count + rng.uniform(-0.3, 0.3), up)
        roots.append((x, inside_y(x, z) + (0.012 if name != "TeethBack" else 0.036), z + 0.010 * up))
    row = teeth_row(roots, tall, 0.0078, 20 + count, 0.62, down=up > 0, voxel=0.0015,
                    pointed=0.16).add(rope([(x, y + 0.003, z + 0.004 * up) for x, y, z in roots], 0.008, 2), 0.004)
    x, y, z = np.mean(roots, 0)
    # of their own, so that they can rattle
    who.bones[bone] = Bone((x, y, z), (x + 0.08, y, z), "head" if up > 0 else "jaw", 0.05, (0, -1, 0))
    who.add(Piece(name, row, bone_, 360 if count > 9 else 240, "Skin",
                  {"flush": lambda p, g=up: smoothstep(0.020, 0.0, np.abs(p[:, 2] - np.interp(p[:, 0], GAP[:, 0], GAP[:, 1] + g * GAP[:, 2])))},
                  bone=bone, thin=True))

LICK = [(*in_mouth(10, -0.25), 0.030, 0.012), (*in_mouth(7, -0.40), 0.020, 0.026), (*in_mouth(4.6, -0.35), 0.0, 0.029), (-0.225, 0.945, -0.040, 0.027),
        (-0.245, 0.865, -0.062, 0.026),
        # (x, z, ahead of the skin, radius)
        (-0.235, 0.765, -0.078, 0.024), (-0.190, 0.670, -0.074, 0.021), (-0.150, 0.590, -0.066, 0.017), (-0.185, 0.530, -0.066, 0.012),
        (-0.225, 0.555, -0.066, 0.007)]
lick = [(x, inside_y(x, z) + lift - (0.0 if i < 3 else 0.012), z, r) for i, (x, z, lift, r) in enumerate(LICK)]
path = curve(lick, 5)
tongue = Clay(path[:, :3].min(0) - 0.04, path[:, :3].max(0) + 0.04, 0.0027)
tongue.add(rope(lick, 0, 5))
tongue.cut(rope([(x, y - r * 1.02, z) for x, y, z, r in path[8:-6]], 0.0032, 1), 0.012)
tongue.warts(scatter(tongue, 46, 9, lambda p: (p[:, 2] > 0.58) * 1.0, 0.016), (0.0025, 0.0050), 3)
who.bones.update(chain("tongue", [tuple(path[round(i * (len(path) - 1) / 4), :3]) for i in range(5)], "jaw", 0.04))
who.add(Piece("Tongue", tongue, meat, 600, "Skin", {"wet": lambda p: np.ones(len(p)), "spots": lambda p: np.ones(len(p))},
              only=["jaw", "tongue1", "tongue2", "tongue3", "tongue4"], thin=True))

lip_y = lambda x, z: inside_y(x, z) - 0.006
spit = Clay((-0.46, -0.20, 0.66), (0.20, 0.10, 1.16), 0.0024)
film = [in_mouth(i, -1.02) for i in np.linspace(1.5, 12, 14)]
spit.add(rope([(x, lip_y(x, z), z) for x, z in film], 0.0036, 2))
# strings from lip to lip
for i, j, thick in ((2.4, 2.9, 0.0060), (5.3, 4.9, 0.0045), (8.0, 8.4, 0.0055), (10.4, 10.2, 0.0035)):
    (x, z), (x1, z1) = in_mouth(i, 1.05), in_mouth(j, -1.05)
    spit.add(rope([(x, lip_y(x, z), z, thick * 1.5), (x * 0.7 + x1 * 0.3, lip_y(x, z) - 0.002, z * 0.62 + z1 * 0.38, thick * 0.42),
                   (x1, lip_y(x1, z1), z1, thick * 1.7)], 0, 5), 0.004)
drips = []
# and some that drips
for i, long in ((2.0, 0.16), (6.4, 0.10), (9.2, 0.055)):
    x, z = in_mouth(i, -1.0)
    y = inside_y(x, z) - 0.050
    spit.add(rope([(x, lip_y(x, z), z, 0.006), (x, y, z - 0.030, 0.0075), (x + 0.002, y, z - 0.045 - long * 0.5, 0.0036),
                   (x, y, z - 0.045 - long, 0.0040)], 0, 4), 0.005)
    spit.add(ball((x, y, z - 0.050 - long), (0.0085, 0.0085, 0.0125)), 0.008)
    drips.append((x, z - 0.020))
    who.bones[f"drip{len(drips)}"] = Bone((x, y, z - 0.020), (x, y, z - 0.050 - long), "jaw", 0.02, (0, -1, 0))


def sticky(p):
    """Slime holds on to both lips and stretches in between."""
    low, high = (np.interp(p[:, 0], GAP[:, 0], GAP[:, 1] + s * GAP[:, 2]) for s in (-1, 1))
    up = np.clip((p[:, 2] - low) / (high - low), 0, 1)
    falls = {f"drip{k + 1}": smoothstep(z, z - 0.035, p[:, 2]) * (np.abs(p[:, 0] - x) < 0.022) for k, (x, z) in enumerate(drips)}
    rest = 1 - np.sum(list(falls.values()), axis=0)
    return {"head": up * rest, "jaw": (1 - up) * rest, **falls}


who.add(Piece("Drool", spit, slime, 380, "Skin", weights=sticky, thin=True))

mole = Clay((-0.02, -0.22, 1.10), (0.12, 0.05, 1.26), 0.0015)                    # the beauty spot, with three hairs
spot = V(who.front(0.052, 1.165))
mole.add(ball(spot, (0.0170, 0.0125, 0.0155)))
for dx, dz in ((-0.016, 0.030), (0.006, 0.038), (0.024, 0.022)):
    mole.add(rope([(*spot, 0.0026), (*(spot + V((dx * 0.6, -0.022, dz * 0.4))), 0.0021), (*(spot + V((dx * 1.4, -0.026, dz))), 0.0010)], 0, 4), 0.002)
who.add(Piece("BeautySpot", mole, ink, 120, "Skin", bone="head", thin=True))

# ----------------------------------------------- arms that are much too long

ARMS = {  # shoulder, elbow, wrist (x, z), where the hand points, how far each finger bends per joint, fingers' length
    ".R": ((-0.290, 0.760), (-0.600, 0.640), (-0.700, 1.010), 112, (-16, -7, 30, 4, 12), 0.215),
    ".L": ((0.350, 0.860), (0.655, 0.690), (0.640, 1.000), -38, (-4, -14, -20, -26, -34), 0.205)}


def glove_weights(side, limb_, fingers):
    """Each finger has two bones, and holds only what is nearer to it than to the line of the arm."""
    lines, bare_arm = [stripe(line) for line in fingers], stripe(limb_)
    joints = [math.dist(line[0], line[1]) / sum(math.dist(p, q) for p, q in zip(line, line[1:])) for line in fingers]

    def fn(p):
        arm, names = character.share(p, who.bones, [n + side for n in ("upperarm", "forearm", "hand")])
        gaps, along_ = (np.array(v) for v in zip(*(line(p[:, 0], p[:, 2]) for line in lines)))
        best = np.where(gaps.min(0) - 0.0115 < bare_arm(p[:, 0], p[:, 2])[0] - 0.024, gaps.argmin(0), -1)
        held, out = np.zeros(len(p), "f4"), {}
        for n, joint in enumerate(joints):
            mine = (best == n) * smoothstep(0.01, 0.14, along_[n])
            tip = smoothstep(joint - 0.07, joint + 0.07, along_[n])
            out[f"finger{n + 1}{side}"], out[f"claw{n + 1}{side}"] = mine * (1 - tip), mine * tip
            held = held + mine
        return {**{name: arm[:, k] * (1 - held) for k, name in enumerate(names)}, **out}
    return fn


for side, (a, b, c, way, bends, long) in ARMS.items():
    s, y = (-1 if side == ".R" else 1), y_of(*a)
    a, b, c = (np.array(q) for q in (a, b, c))
    low, high = np.min([a, b, c], 0) - 0.30, np.max([a, b, c], 0) + 0.34
    block_ = ((low[0], y - 0.075, low[1]), (high[0], y + 0.075, high[1]), 0.0031)
    bare = Clay(*block_)
    bare.add(flat_rope([(*a, 0.040), (*(a * 0.62 + b * 0.38), 0.028), (*(a * 0.52 + b * 0.48), 0.022)], y, 0.021))
    who.add(Piece("Arm" + side, bare, who.skin, 230, "Skin",
                  {"stripes": lambda p, q=a: smoothstep(0.5, 0.9, np.sin(np.hypot(p[:, 0] - q[0], p[:, 2] - q[1]) * 90)), "belly": who._pale},
                  only=["flap" + side, "upperarm" + side]))
    glove = Clay(*block_)
    start, mid = a * 0.60 + b * 0.40, (b + c) / 2
    glove.add(flat_rope([(*start, 0.036), (*(a * 0.25 + b * 0.75), 0.029), (*b, 0.033), (*(b * 0.75 + c * 0.25), 0.027), (*mid, 0.023),
                         (*(b * 0.2 + c * 0.8), 0.0185), (*c, 0.0175)], y, 0.0235))
    glove.add(ball((b[0] - s * -0.012, y, b[1] - 0.012), (0.034, 0.026, 0.032)), 0.02)                               # a bony elbow
    away = (b - a) / np.linalg.norm(b - a)
    glove.add(flat_rope([(*(start - away * 0.004), 0.045), (*(start + away * 0.018), 0.043)], y, 0.034), 0.004)
    glove.folds(26, 0.0062, 9, (0.9, 0.5, 1.3), where=lambda x, y, z, q=c: smoothstep(0.03, 0.10, np.sqrt((x - q[0]) ** 2 + (z - q[1]) ** 2)))
    palm = c + unit(way) * 0.050
    glove.add(flat_rope([(*c, 0.018), (*palm, 0.035)], y, 0.019, 1), 0.015)
    claws, fingers, wide = [], [], unit(way + 90)
    for n, (bend, off, turn_, share_) in enumerate(zip(bends, (0.030, 0.016, 0.000, -0.016, -0.028), (34, 15, 1, -14, -40), (0.72, 1.0, 1.08, 0.96, 0.66))):
        p, at_, finger = palm + wide * off + unit(way) * 0.010, way + turn_, []
        finger.append((*p, 0.0125))
        for part, r in ((0.42, 0.0100), (0.34, 0.0090), (0.24, 0.0062)):
            p = p + unit(at_) * long * share_ * part
            finger.append((*p, r))
            at_ += bend
        depth = y - 0.010 + 0.005 * n
        glove.add(flat_rope(finger, depth, 0.0105, 4), 0.006)
        for q in finger[1:3]:                                                      # knuckles
            glove.add(ball((q[0], depth, q[1]), (0.0142, 0.0135, 0.0142)), 0.006)
        tip = p + unit(at_) * 0.052
        glove.add(limb((p[0], depth, p[1]), 0.0066, (tip[0], depth - 0.004, tip[1]), 0.0012), 0.001)
        claws.append(((p[0], depth, p[1]), (tip[0], depth - 0.004, tip[1])))
        fingers.append([q[:2] for q in finger] + [tuple(tip)])
    up = (0, -1, 0)
    p3 = lambda q: (float(q[0]), y, float(q[1]))
    who.bones.update({"upperarm" + side: Bone(p3(a), p3(b), "flap" + side, 0.06, up), "forearm" + side: Bone(p3(b), p3(c), "upperarm" + side, 0.05, up),
                      "hand" + side: Bone(p3(c), p3(palm), "forearm" + side, 0.05, up, soft=0.02)})
    for n, line in enumerate(fingers, 1):
        who.bones.update({f"finger{n}{side}": Bone(p3(line[0]), p3(line[1]), "hand" + side, 0.02, up),
                          f"claw{n}{side}": Bone(p3(line[1]), p3(line[-1]), f"finger{n}{side}", 0.02, up)})
    who.add(Piece("Glove" + side, glove, silk, 900, "Cloth", {"stripes": lambda p, q=claws: along(q, 0.013)(p)},
                  weights=glove_weights(side, [a, b, c, palm], fingers), thin=True))

# ------------------------------------------------- one shoe, the other is lost

ankle = who.joints["leg.R"][1]
shoe = who.clays["leg.R"].copy().swell(0.007)
rim = [(ankle.x + dx, z) for dx, z in ((0.11, 0.088), (0.040, 0.074), (-0.015, 0.046), (-0.065, 0.058), (-0.100, 0.100), (-0.110, 0.60), (0.11, 0.60))]
shoe.cut(plate(rim, ankle.y, 0.4), 0.005).cut(half_space((0, 0, -0.002), (0, 0, 1)), 0.002)
for side in (".R", ".L"):                                                        # as long as the foot is, or the hips would hold her toes
    foot = who.bones["foot" + side]
    foot.tail = foot.head + V((-0.205, 0, -0.045))
who.add(Piece("Shoe.R", shoe, satin, 260, "Cloth", {"stripes": lambda p, f=stripe(rim[:5]): 1 - smoothstep(0.009, 0.012, f(p[:, 0], p[:, 2])[0])},
              bone="foot.R", thin=True))

# ------------------------------------------------------------------- finish

who.bury(solid_gown, depth=0.006)
who.backdrop = "#6d6a86"
who.finish("slat_platessa", more_views={"chest": ((-0.25, -1, 0.1), (-0.1, 0, 0.68), 0.85), "nape": ((0.10, 1, 0.12), (0.05, 0, 1.18), 0.85),
                                        "laces": ((0.15, 1, 0.10), (0.05, 0, 0.56), 0.80)})
