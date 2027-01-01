"""The movements that every Dribbling shares. In moves/dribbling_<name>.py:

    from all_dribblings import *

    def clips(who):
        me = Melting(who, seed=3, arms=".R")                 # the right arm moves, the left one is yours
        base = me.clips()                                    # idle 8 s, walk 1.6 s, talk 4 s, greet 2.6 s, hit 0.9 s, trick 4.4 s

        def eye_in_hand(pose, t):                            # your own things on top, t runs from 0 to the end of the clip
            look(pose, "eye.L", *me.gaze["eye.L"](t))
        return {name: also(clip, eye_in_hand) for name, clip in base.items()}

They are candles: wax creeps down them without an end, the face slips and is pulled up again with a jerk, drops grow long and snap back.
Whatever hangs comes a little later than what carries it. Bones that somebody does not have are left out.
Own clips that play once start with me.rest(pose), add to it, and are back at nothing when they end."""
import random

from creature import *

BODY = [f"body{i}" for i in range(1, 6)]
LOBES = {"lobe1": (1, -1), "lobe2": (1, 1), "lobe3": (-1, 1), "lobe4": (-1, -1)}            # front left, back left, back right, front right


# ------------------------------------------------------------- small clockwork

def also(clip, *layers):
    """The same clip with more layers on top of it."""
    def fn(pose, t):
        clip.fn(pose, t)
        for layer in layers:
            layer(pose, t)
    return Clip(clip.seconds, fn, clip.loop)


def pulse(t, at, up=0.05, down=0.12):
    """A twitch at this second: up to 1 at once, and back."""
    return ease(t, at, at + up) * (1 - ease(t, at + up, at + up + down))


def startled(move, *shocks, still=0.5, lead=1.1):
    """The same movement, but now and then everything on the body stops dead for half a second, and then one part of it goes off without a warning.
    shocks: (second, bone, degrees round x, y and z)."""
    def clip(pose, t):
        u = t
        for at, *_ in shocks:
            if at - still - lead < t < at - still:
                u = at + (t - at + still) * (lead + still) / lead                 # a little faster before, so that the rest stays where it was
            elif at - still <= t <= at:
                u = at
        move(pose, u)
        for at, bone, *way in shocks:
            pose.turn(bone, *(v * (pulse(t, at, 0.04, 0.09) - 0.45 * pulse(t, at + 0.12, 0.04, 0.12)) for v in way))
    return clip


def ring(t, at, seconds=0.30, dies=0.22):
    """What trembles on after a jolt at this second: 0 before it, then swings between -1 and 1 that die away."""
    s = t - at
    return math.sin(math.tau * s / seconds) * math.exp(-s / dies) if s > 0 else 0.0


def keys(t, *stops):
    """From one stop (second, value or values) to the next, softly."""
    (when, now), *rest = stops
    for then, goal in rest:
        if t < then:
            k = ease(t, when, then)
            return now + (goal - now) * k if isinstance(goal, (int, float)) else tuple(a + (b - a) * k for a, b in zip(now, goal))
        when, now = then, goal
    return now


def darts(seed, seconds, count, side=24, up=13, quick=0.05):
    """Where an eye looks: still, then a jump, at odd moments. Gives t -> (degrees to its left, up), that starts and ends straight ahead."""
    rng = random.Random(seed)
    room = seconds - 0.6 - count * 0.28
    moments = [0.2 + 0.28 * i + room * c for i, c in enumerate(sorted(rng.random() for _ in range(count)))]
    spots = [(0.0, 0.0)]
    for _ in moments[:-1]:
        x = rng.uniform(0.35, 1) * side * (1 if spots[-1][0] < 0 or (spots[-1][0] == 0 and rng.random() < 0.5) else -1)
        spots.append((x, rng.uniform(-1, 0.8) * up))
    spots.append((0.0, 0.0))

    def gaze(t):
        now = spots[0]
        for m, a, b in zip(moments, spots, spots[1:]):
            if t % seconds >= m:
                k = min((t % seconds - m) / quick, 1)
                now = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        return now
    return gaze


def crawl(part, start, long):
    """Where something is that lies still on the ground and then goes one whole stride ahead between start and start + long (shares of one round).
    In strides, seen by somebody who moves along evenly: between -0.5 and 0.5."""
    whole = math.floor(part - start)
    return whole + ease(part - start - whole, 0, long) - part + start + long / 2 - 0.5


# ------------------------------------------- pose, but soft: missing bones are left out

def lean(pose, name, x=0.0, y=0.0, z=0.0):
    if name in pose.bones:
        pose.turn(name, x, y, z)


def shift_(pose, name, x=0.0, y=0.0, z=0.0):
    if name in pose.bones:
        pose.move(name, x, y, z)


def grow(pose, name, x, y=None, z=None):
    """pose.scale on top of what the bone has already. y is along the bone."""
    if name in pose.bones:
        old = pose.size.get(name, V((1, 1, 1)))
        pose.scale(name, old.x * x, old.y * (x if y is None else y), old.z * (x if z is None else z))


def stretch(pose, name, k):
    """Makes something k times as long, and thinner for it: drool, drips, tongues."""
    grow(pose, name, k ** -0.5, k, k ** -0.5)


def stand(pose, name):
    """Like pose.world(name), with the sizes of everything that carries it."""
    b = pose.bones[name]
    own = Matrix.Translation(pose.loc[name]) @ pose.quat[name].to_matrix().to_4x4() @ Matrix.Diagonal((*pose.size.get(name, V((1, 1, 1))), 1))
    return (stand(pose, b.parent) @ pose.rest[b.parent].inverted() @ pose.rest[name] if b.parent else pose.rest[name]) @ own


def carried(pose, bone, point):
    """Where a point of the rest pose is now, if this bone carries it."""
    return stand(pose, bone) @ pose.rest[bone].inverted() @ V(point)


def place(pose, name, point):
    """Puts a bone somewhere in the world, whatever carries it."""
    parent = pose.bones[name].parent
    pose.loc[name] = (stand(pose, parent) @ pose.rest[parent].inverted() @ pose.rest[name]).inverted() @ V(point)


def _hinge(b):
    """For an eye or a lid: what is up for it, and the axis that shuts it."""
    way = (V(b.tail) - V(b.head)).normalized()
    side = V((0, 0, 1)).cross(-way)
    side = side.normalized() if side.length > 1e-3 else V((1, 0, 0))
    up = way.cross(side if side.x >= 0 else -side)
    up = up if up.z > 0 or up.y > 0.5 else -up
    return up, up.cross(way)


def look(pose, name, left=0.0, up=0.0):
    """Turns an eye by so many degrees to its left and up, whichever way it looks at rest."""
    if name in pose.bones:
        top, side = _hinge(pose.bones[name])
        r = pose.rest[name].to_quaternion()
        pose.quat[name] = (r.inverted() @ Quaternion(top, math.radians(left)) @ Quaternion(side, math.radians(-up)) @ r) @ pose.quat[name]


def shut(pose, name, degrees):
    """Pulls a lid down by so many degrees, about 80 shuts it."""
    look(pose, name, up=-degrees)


def _frame(way, side):
    y = way.normalized()
    z = (side - y * y.dot(side)).normalized()
    return Matrix((y.cross(z), y, z)).transposed().to_quaternion()


def noodle(pose, side, goal, follow=1.0, tilt=(0, 0, 0), bulge=None):
    """Takes a wrist to a place in the world. The arm is a noodle: it bends evenly, and grows if it is too short.
    follow: 1 the hand goes with the arm, 0 it stands in the world as it does at rest. tilt: degrees on top. bulge: where the elbow goes, a direction."""
    bones = ["arm1" + side, "arm2" + side, "arm3" + side]
    hand = "hand" + side
    rest = [V(pose.bones[n].head) for n in (*bones, hand)]
    start, goal = stand(pose, bones[0]).translation, V(goal)
    before, now = rest[3] - rest[0], goal - start
    if now.length < 0.05:
        now = before * 0.1
    way0, way1 = before.normalized(), now.normalized()
    mid = (rest[1] + rest[2]) / 2 - rest[0]
    out0 = mid - way0 * mid.dot(way0)
    out0 = (out0 if out0.length > 1e-3 else V((-1 if side == ".R" else 1, 0.3, 0))).normalized()
    out1 = V(bulge).normalized() if bulge else out0
    out1 = out1 - way1 * out1.dot(way1)
    out1 = (out1 if out1.length > 0.05 else V((0, 1, 0.2))).normalized()
    across0, across1 = way0.cross(out0).normalized(), way1.cross(out1).normalized()
    out0, out1 = across0.cross(way0), across1.cross(way1)
    parts = [((p - rest[0]).dot(way0) / before.length, (p - rest[0]).dot(out0), (p - rest[0]).dot(across0)) for p in rest]
    points = lambda k: [start + way1 * (s * now.length) + out1 * (o * k) + across1 * (c * k) for s, o, c in parts]
    long = lambda line: sum((b - a).length for a, b in zip(line, line[1:]))
    whole, low, high = long(rest), 0.3, 30.0
    for _ in range(22):
        half = (low + high) / 2
        low, high = (half, high) if long(points(half)) < whole else (low, half)
    line = points(low)
    for n, a, b, c, d in zip(bones, line, line[1:], rest, rest[1:]):
        pose._set_world_turn(n, _frame(b - a, across1) @ _frame(d - c, across0).inverted() @ pose.rest[n].to_quaternion())
        place(pose, n, a)
    pose.quat[hand] = Quaternion()
    along = pose.quat[hand].copy()
    if follow < 1:
        pose.aim(hand)
        pose.quat[hand] = pose.quat[hand].slerp(along, follow)
    pose.turn(hand, *tilt)
    place(pose, hand, goal)


# ------------------------------------------------------------- somebody who melts

class Melting:
    """A Dribbling in motion. seed: when and where eyes jump and muscles twitch. lively: how large everything is. swing: how far the candle sways.
    arms: the sides that the clips move, ".R.L", ".R", ".L" or "". flat_hands: sides whose hand lies on the puddle and stays there.
    waves: the side that greets. stride, pace: metres and seconds of one round of the walk. hang: degrees that the jaw hangs.
    lids: degrees that shut a lid. hiccup: second of it in idle, or None."""

    def __init__(self, who, seed=1, lively=1.0, swing=1.0, arms=".R.L", flat_hands="", waves=None, stride=0.50, pace=1.6, hang=9.0, lids=80.0, hiccup=5.2):
        bones = who.bones
        self.who, self.seed, self.lively, self.swing, self.stride, self.pace = who, seed, lively, swing, stride, pace
        self.hang, self.lid, self.hiccup, self.flat_hands = hang, lids, hiccup, flat_hands
        self.sides = [s for s in (".R", ".L") if s in arms and "hand" + s in bones]
        free = [s for s in self.sides if s not in flat_hands]
        self.waves = waves or (free or self.sides or [""])[0]
        self.tall = bones["body5"].tail.z
        self.steps = [(bones[n].tail - bones[n].head).length for n in BODY]
        self.size = (bones["face"].tail - bones["face"].head).length / 0.207                # 1 for a face of 0.9 m
        rng = random.Random(seed)
        self.odd = [rng.uniform(-0.4, 0.4) for _ in range(20)]                               # so that no two of them twitch at the same second
        self.wrist = {s: V(bones["hand" + s].head) for s in self.sides}
        self.length = {s: sum((bones[n + s].tail - bones[n + s].head).length for n in ("arm1", "arm2", "arm3")) for s in self.sides}
        near_ = lambda p: min(LOBES, key=lambda n: (V(bones[n].tail).xy - p.xy).length)
        self.lies_on = {s: near_(self.wrist[s]) for s in self.sides}
        self.eyes = [n for n in bones if n.startswith("eye") and bones[n].radius < 0.2]
        self.gaze = {n: darts(seed * 11 + i, 8, 6 + i % 3) for i, n in enumerate(self.eyes)}
        self.glance = {n: darts(seed * 11 + 50 + i, 4, 3 + i % 2, 15, 9) for i, n in enumerate(self.eyes)}
        self.lids = [n for n in bones if n.startswith("lid")]
        groups = lambda *names: sorted({n.rstrip("0123456789") for n in bones if n.startswith(names) and n[-1].isdigit()})
        self.chains = {g: sum(f"{g}{i}" in bones for i in range(1, 20)) for g in groups("tongue", "stalk", "feeler")}
        wet = [n for n in bones if n.startswith(("drool", "drop"))]
        self.wet = [n for n in wet if bones[n].parent not in wet]
        self.wet_ends = [n for n in wet if bones[n].parent in wet]

    def clips(self):
        return {"idle": Clip(8.0, self.idle), "walk": Clip(self.pace, self.walk), "talk": Clip(4.0, self.talk), "greet": Clip(2.6, self.greet, loop=False),
                "hit": Clip(0.9, self.hit, loop=False), "trick": Clip(4.4, self.face_off, loop=False)}

    # ----------------------------------------------------- layers of the candle
    # Each gives a table: thickness, sinking, and degrees round x, y, z, for body1 to body5. Add them up and give the sum to candle().

    def creep(self, t, seconds, k=1.0):
        """Wax runs down him: a thick wave from the crown to the puddle, and everything above it sinks."""
        every = seconds / max(1, round(seconds / 4))
        out = np.zeros((5, 5))
        for i in range(5):
            w = wave(t, every, 0.25 - 0.14 * (4 - i))
            out[0, i] = 0.085 * k * max(0.0, w) ** 1.5
            out[1, i] = 0.011 * k * self.tall * (wave(t, every, 0.10 - 0.14 * (4 - i)) + 0.3)
        return out

    def breath(self, t, seconds, k=1.0, every=2.67):
        every = seconds / max(1, round(seconds / every))
        b = (0.5 - 0.5 * math.cos(math.tau * t / every)) ** 1.4
        out = np.zeros((5, 5))
        out[0] = np.array((0.01, 0.06, 0.085, 0.045, 0.0)) * b * k
        out[1] = np.array((0.0, -0.016, -0.014, -0.008, 0.0)) * self.tall * b * k
        out[2] = np.array((0, 0.5, -1.0, -1.6, -1.0)) * b * k
        return out

    def sway(self, t, seconds, k=1.0):
        """Two slow swings that do not fit together, the crown last."""
        k *= self.swing
        a, b = seconds / max(1, round(seconds / 4)), seconds / max(1, round(seconds / 2.67))
        out = np.zeros((5, 5))
        for i in range(5):
            out[3, i] = k * (1.9 + 0.35 * i) * wave(t, a, -0.055 * i) + 0.8 * k * wave(t, b, 0.2 - 0.06 * i)
            out[2, i] = k * (1.0 + 0.30 * i) * wave(t, b, 0.37 - 0.055 * i)
            out[4, i] = 1.6 * k * wave(t, a, 0.15 - 0.05 * i)
        return out

    def candle(self, pose, table):
        """Puts the sum of the layers onto the five bones."""
        last = 1.0
        for name, fat, sink, x, y, z in zip(BODY, *table):
            pose.turn(name, x, y, z)
            pose.move(name, z=-sink)
            grow(pose, name, (1 + fat) / last, 1, (1 + fat) / last)
            last = 1 + fat

    def puddle(self, pose, t, seconds, k=1.0):
        """Its edge creeps out and is pulled back, each corner at another time."""
        every = seconds / max(1, round(seconds / 4))
        for i, (name, (x, y)) in enumerate(LOBES.items()):
            far = 0.030 * k * wave(t, every, 0.27 * i) + 0.012 * k * wave(t, every / 2, 0.4 * i)
            shift_(pose, name, x * far, y * far)
            grow(pose, name, 1, 1, 1 + 0.10 * k * wave(t, every, 0.27 * i + 0.3))

    # ------------------------------------------------------- layers of the face

    def face(self, pose, slip=0.0, jaw=None, nod=0.0, tilt=0.0, shake=0.0, chew=0.0, out=0.0):
        """slip: metres that it has slid down. jaw: degrees that the mouth is open. chew: degrees that the jaw goes sideways.
        out: metres away from the body."""
        if "face" in pose.bones:
            pose.loc["face"] = pose.loc["face"] + V((0, -slip * self.size, 0))
            pose.move("face", y=-out)
            pose.turn("face", nod, tilt, shake)
        lean(pose, "jaw", x=self.hang if jaw is None else jaw, z=chew)

    def slips(self, t, *times):
        """(start, jerk, metres): from start on the face slides down, faster and faster, and at jerk it is pulled up again and trembles on."""
        out = 0.0
        for start, jerk, far in times:
            out += far * (min(max((t - start) / (jerk - start), 0), 1) ** 1.7 * (1 - ease(t, jerk, jerk + 0.10)) - 0.38 * ring(t, jerk + 0.07, 0.26, 0.16))
        return out

    def tremble(self, t, seconds, k=1.0):
        """A jaw that cannot hold itself: degrees."""
        fast = seconds / max(1, round(seconds * 4.6))
        return k * 1.5 * wave(t, fast) * (0.55 + 0.45 * wave(t, seconds / max(1, round(seconds / 2)), 0.3)) + 1.8 * k * wave(t, seconds
                                                                                                                             / max(1, round(seconds / 4)), 0.1)

    def see(self, pose, t, gaze=None, k=1.0):
        """Every eye on its own."""
        for n in self.eyes:
            left, up = (gaze or self.gaze)[n](t)
            look(pose, n, left * k, up * k)

    def blinks(self, pose, t, seconds, every=2.9):
        """No two lids at the same time. Some shut twice."""
        for i, n in enumerate(self.lids):
            count = max(1, round(seconds / (every + 0.45 * i)))
            at = [0.35 + 0.37 * i % 1.1 + (seconds - 1.0) * (j + 0.45 + 0.5 * self.odd[(i * 3 + j) % 20]) / count for j in range(count)]
            if i % 2 == 0:
                at.append(at[0] + 0.26)
            shut(pose, n, self.lid * blink(t, *[min(max(a, 0.05), seconds - 0.3) for a in at]))

    def loose(self, pose, t, seconds, k=1.0):
        """Whatever hangs on him by name: tongue1.., stalkA1.., feeler1.. wander, drool and drop grow long and snap back."""
        for i, (name, count) in enumerate(self.chains.items()):
            every = seconds / max(1, round(seconds / (2.1 + 0.55 * (i % 3))))
            sway(pose, name, count, t, every, 6.5 * k, late=0.11, axis="x", shift=0.31 * i)
            sway(pose, name, count, t, every * (2 if seconds / every > 1.5 and round(seconds / every) % 2 == 0 else 1), 8.0 * k, late=0.12, axis="z",
                 shift=0.2 + 0.23 * i)
        for i, name in enumerate(self.wet):
            every = seconds / max(1, round(seconds / (1.7 + 0.43 * (i % 4))))
            part = (t / every + 0.37 * i) % 1
            stretch(pose, name, 0.92 + 0.62 * k * part ** 1.8 * (1 - ease(part, 0.90, 0.97)) + 0.14 * k * ring(part, 0.0, 0.10, 0.07))
            lean(pose, name, x=3 * k * wave(t, every, 0.2 + 0.37 * i), y=4 * k * wave(t, every, 0.37 * i))
        for i, name in enumerate(self.wet_ends):
            lean(pose, name, x=6 * k * wave(t, seconds / max(1, round(seconds / 2.1)), 0.29 * i),
                 y=7 * k * wave(t, seconds / max(1, round(seconds / 2.6)), 0.4 + 0.31 * i))

    # ------------------------------------------------------- layers of the arms

    def home(self, pose, side):
        """Where a wrist is when nothing pulls at it: it lies on the puddle, or hangs from the body."""
        if side in self.flat_hands:
            return carried(pose, self.lies_on[side], self.wrist[side])
        return carried(pose, pose.bones["arm1" + side].parent, self.wrist[side])

    def arm(self, pose, side, by=(0, 0, 0), tilt=(0, 0, 0), follow=None, bulge=None):
        """Takes a wrist so many metres away from home."""
        if side in self.sides:
            noodle(pose, side, self.home(pose, side) + V(by), (0.0 if side in self.flat_hands else 1.0) if follow is None else follow, tilt, bulge)

    def dangle(self, t, seconds, side, k=1.0):
        """How a hanging wrist wanders, later than the body. Metres."""
        a, b, late = seconds / max(1, round(seconds / 4)), seconds / max(1, round(seconds / 2.67)), 0.0 if side == ".R" else 0.31
        if side in self.flat_hands:
            return V((0.012 * k * wave(t, a, late), 0.014 * k * wave(t, b, late), 0.0))
        k *= self.swing ** 0.5
        return V((0.040 * k * wave(t, a, -0.30 + late), 0.045 * k * wave(t, b, 0.05 + late), 0.016 * k * wave(t, b, 0.3 + late)))

    def rest(self, pose):
        """What everything starts from and comes back to."""
        self.idle(pose, 0.0)

    # --------------------------------------------------------------- the clips

    def idle(self, pose, t):
        o, k = self.odd, self.lively
        half, shoulder, finger = 2.15 + o[0], 3.85 + o[1], 6.75 + 0.5 * o[2]
        hic = self.hiccup
        table = self.creep(t, 8, k) + self.breath(t, 8, k) + self.sway(t, 8, k)
        table[4] += np.array((0, 2.0, 3.5, 2.0, 0)) * (pulse(t, shoulder, 0.05, 0.11) - 0.6 * pulse(t, shoulder + 0.22, 0.05, 0.14))
        jolt = 0.0
        if hic is not None:
            for i in range(5):
                table[0, i] += 0.15 * hold(t, hic - 0.62 + 0.10 * i, hic - 0.50 + 0.10 * i, hic - 0.46 + 0.10 * i, hic - 0.28 + 0.10 * i)    # a lump climbs up
            jolt = pulse(t, hic, 0.05, 0.16) + 0.45 * pulse(t, hic + 0.34, 0.05, 0.14)
            table[1] -= np.array((0.010, 0.016, 0.014, 0.008, 0)) * self.tall * (jolt + 0.4 * ring(t, hic + 0.18, 0.24, 0.16))
            table[2, 2:] -= 2.2 * jolt
        self.candle(pose, table)
        self.puddle(pose, t, 8, k)
        twitch = pulse(t, half, 0.05, 0.10) + 0.8 * pulse(t, half + 0.24, 0.05, 0.10)
        slip = self.slips(t, (0.15, 3.05 + o[3] * 0.5, 0.040 * k), (3.7, 7.25 + 0.3 * o[4], 0.060 * k))
        self.face(pose, slip, self.hang + self.tremble(t, 8, k) + 17 * jolt + 6 * twitch + 60 * slip, nod=1.2 * k * wave(t, 2.67, 0.1),
                  tilt=1.5 * k * wave(t, 8, 0.02) + 45 * slip, chew=7 * twitch + 1.5 * wave(t, 4, 0.2))
        self.see(pose, t)
        self.blinks(pose, t, 8)
        shut(pose, "lid.R", 42 * twitch)
        self.loose(pose, t, 8, k)
        for i, s in enumerate(self.sides):
            there = self.dangle(t, 8, s, k)
            if i == 0:
                there += V((0.02, 0.0, 0.055)) * (pulse(t, shoulder, 0.05, 0.11) + 0.5 * pulse(t, shoulder + 0.22, 0.05, 0.14))
            jerk = pulse(t, finger + 0.9 * i * o[5], 0.04, 0.09) + 0.7 * pulse(t, finger + 0.9 * i * o[5] + 0.17, 0.04, 0.09)
            self.arm(pose, s, there, (-24 * jerk + 4 * k * wave(t, 4, 0.4 * i), 5 * k * wave(t, 2.67, 0.3 * i), 0))

    def walk(self, pose, t):
        """The puddle crawls ahead like a slug, the left half first. The body stays behind, swings over, and the face does not get along."""
        # stride 0.50 m in 1.6 s, unless somebody asks for another one
        p, k, far = t / self.pace, self.lively, self.stride
        mine = crawl(p, 0.26, 0.42)
        pose.move("puddle", y=-far * mine)
        for name, start, long, (x, y) in (("lobe1", 0.00, 0.34, LOBES["lobe1"]), ("lobe4", 0.11, 0.34, LOBES["lobe4"]),
                                          ("lobe3", 0.52, 0.30, LOBES["lobe3"]), ("lobe2", 0.63, 0.30, LOBES["lobe2"])):
            part = (p - start) % 1
            up = math.sin(math.pi * min(part / long, 1)) ** 2
            shift_(pose, name, x * 0.03 * up, -far * (crawl(p, start, long) - mine), 0.030 * up)
            grow(pose, name, 1, 1, 1 + 0.5 * up)
        round_ = lambda shift: 0.5 + 0.5 * math.cos(math.tau * (p - shift))
        table = np.zeros((5, 5))
        for i in range(5):
            behind = crawl(p, 0.30 + 0.055 * i, 0.42) - crawl(p, 0.245 + 0.055 * i, 0.42)
            table[2, i] = k * (0.50 * math.degrees(far * behind / self.steps[i]) * min(1, self.tall / 1.2) + 1.0 * wave(t, self.pace, -0.62 - 0.05 * i))
            table[3, i] = k * self.swing * (1.0 + 0.5 * i) * wave(t, self.pace, 0.12 - 0.06 * i)
            table[4, i] = 2.2 * k * wave(t, self.pace, 0.05 - 0.05 * i)
            table[0, i] = 0.10 * k * round_(0.80 - 0.05 * i) - 0.02 * k
            table[1, i] = self.tall * 0.020 * k * (round_(0.80 - 0.04 * i) - 0.35)
        self.candle(pose, table)
        land = (p - 0.74) % 1 * self.pace
        slip = 0.055 * k * (ease(land, 0, 0.10) * (1 - ease(land, 0.30, 0.95)) - 0.15 * ring(land, 0.12, 0.25, 0.12))
        self.face(pose, slip, self.hang + 5 + 12 * k * round_(0.86) + self.tremble(t, self.pace, 0.5),
                  nod=2 * k * round_(0.88) - 3 * k * round_(0.45) - 0.35 * table[2, :3].sum(),
                  tilt=3 * k * wave(t, self.pace, 0.1), chew=3 * wave(t, self.pace, 0.3))
        for i, n in enumerate(self.eyes):
            look(pose, n, 9 * wave(t, self.pace, 0.37 * i), 10 * round_(0.95 - 0.03 * i) - 5)
        for i, n in enumerate(self.lids):
            shut(pose, n, 26 * round_(0.84 + 0.05 * i))
        shut(pose, "lid.R", self.lid * 0.6 * blink(t, self.pace * 0.72))
        self.loose(pose, t, self.pace, 1.2 * k)
        for i, s in enumerate(self.sides):
            sign = -1 if s == ".R" else 1
            if s in self.flat_hands:
                start = 0.90 if i == 0 else 0.40
                part = (p - start) % 1
                up = math.sin(math.pi * min(part / 0.30, 1))
                noodle(pose, s, self.wrist[s] + V((sign * 0.05 * up, -far * crawl(p, start, 0.30), 0.16 * up)), 0.0, (-28 * up * ease(part, 0, 0.1), 0, 0))
            else:
                late = -0.02 - 0.10 * i
                self.arm(pose, s, (sign * (0.05 + 0.07 * round_(0.50 + late)), 0.16 * k * wave(t, self.pace, 0.03 + late), 0.06 * round_(0.50 + late)),
                         (18 * k * wave(t, self.pace, -0.12 + late), 0, sign * 8 * wave(t, self.pace, 0.2 + late)))

    def talk(self, pose, t):
        k, open_ = self.lively, babble(t, 4)
        beat = [hold(t, a, a + 0.22, b, b + 0.35) for a, b in ((0.35, 1.05), (1.45, 1.75), (2.35, 3.25))]
        table = self.creep(t, 4, 0.8 * k) + self.breath(t, 4, 0.7 * k) + self.sway(t, 4, 0.9 * k)
        table[2] += np.array((0.5, 1.2, 1.8, 2.0, 1.2)) * k * (beat[0] - 0.8 * beat[1] + 1.3 * beat[2])
        table[4] += np.array((0.5, 1.2, 1.5, 1.5, 1.0)) * k * (1.4 * beat[0] - 1.8 * beat[2])
        table[1] += 0.006 * self.tall * (open_ - 0.3)
        self.candle(pose, table)
        self.puddle(pose, t, 4, k)
        slip = self.slips(t, (0.1, 1.95 + 0.3 * self.odd[3], 0.045 * k), (2.3, 3.55, 0.035 * k))
        self.face(pose, slip, 3 + 21 * open_ + self.tremble(t, 4, 0.4), nod=3.5 * k * (beat[0] + beat[2]) - 5 * k * beat[1] - 3 * open_,
                  tilt=5 * k * (beat[1] - beat[2]) + 40 * slip, shake=5 * k * (beat[0] - beat[2]), chew=4 * wave(t, 4 / 7) * open_)
        self.see(pose, t, self.glance)
        self.blinks(pose, t, 4, 1.9)
        self.loose(pose, t, 4, 1.3 * k)
        for i, s in enumerate(self.sides):
            sign, up = -1 if s == ".R" else 1, (beat[0] + 0.55 * beat[1]) if i == 0 else beat[2]
            size = self.length[s] / 0.7
            chop = up * 0.035 * wave(t, 0.5, 0.25 * i)
            by = V((sign * 0.05 * up, -0.20 * up, 0.30 * up + chop)) if s not in self.flat_hands else V((sign * 0.04 * up, -0.02 * up,
                                                                                                         0.17 * up + 1.3 * abs(chop)))
            self.arm(pose, s, by * size * k + self.dangle(t, 4, s, k), (-38 * up + 9 * up * wave(t, 0.5, 0.25 * i - 0.15), 0, sign * 14 * up))

    def greet(self, pose, t):
        """One arm grows as long as the whole Dribbling and waves. It falls back like something wet."""
        s = self.waves
        sign, k = -1 if s == ".R" else 1, self.lively
        up = ease(t, 0.18, 0.62) * (1 - ease(t, 1.82, 2.12))
        on = hold(t, 0.55, 0.70, 1.70, 1.95)
        duck = pulse(t, 0.02, 0.14, 0.22)
        slap = ring(t, 2.10, 0.28, 0.12) * (1 - ease(t, 2.35, 2.58))
        swing = on * math.sin(math.tau * 2.15 * (t - 0.62))
        later = on * math.sin(math.tau * 2.15 * (t - 0.62) - 0.9)
        table = self.creep(0, 8, k) + self.breath(0, 8, k) + self.sway(0, 8, k)
        table[1] += np.array((1, 1, 1, 0.7, 0.3)) * self.tall * (0.020 * duck - 0.016 * up + 0.010 * slap)
        table[0] += np.array((1, 1, 0.8, 0.5, 0.2)) * (0.07 * duck - 0.05 * up)
        table[3] += np.array((0.6, 1, 1.2, 1.2, 1)) * k * (sign * (-2.6 * up + 2.0 * duck) + 1.2 * swing)
        table[2] += np.array((0.5, 1, 1, 0.8, 0.5)) * k * (2.0 * duck + 1.0 * up)
        self.candle(pose, table)
        self.puddle(pose, 0, 8, k)
        grin = hold(t, 0.35, 0.6, 1.9, 2.4)
        self.face(pose, self.slips(t, (0.7, 2.10, 0.035)) * (1 - ease(t, 2.3, 2.58)), self.hang + self.tremble(0, 8, k) + 13 * grin + 3 * grin * wave(t, 0.33),
                  nod=-4 * k * grin + 1.2 * k * wave(0, 2.67, 0.1), tilt=sign * 6 * k * grin + 1.5 * k * wave(0, 8, 0.02) + 2 * later,
                  chew=1.5 * wave(0, 4, 0.2) + 4 * grin)
        self.see(pose, 0)
        for i, n in enumerate(self.eyes[2:]):
            look(pose, n, 16 * grin * wave(t, 1.1, 0.3 * i), 8 * grin)
        shut(pose, "lid.L" if s == ".R" else "lid.R", self.lid * blink(t, 1.15, hold=0.16))
        shut(pose, "lid.R" if s == ".R" else "lid.L", -10 * grin)
        self.loose(pose, 0, 8, k)
        for name, count in self.chains.items():
            curl(pose, name, count, 10 * later, "y")
        for side in self.sides:
            size = self.length[side]
            if side == s:
                high = V((sign * 0.46, -0.24, 1.04)) * size + V(pose.bones["arm1" + s].head) - self.wrist[s]
                over = V((sign * 0.30, -0.34, 0)) * size * 4 * up * (1 - up)
                by = high * up + over + V((0.20 * size * swing, 0, -0.04 * abs(swing))) + self.dangle(0, 8, side, k) + V((0, -0.05, -0.05)) * slap
                self.arm(pose, side, by, (-14 * up, 30 * later, 0), follow=max(up, 0.0 if side in self.flat_hands else 1.0))
            else:
                self.arm(pose, side, self.dangle(0, 8, side, k) + V((-sign * 0.07, 0.03, 0.05)) * (up + 0.3 * later), (0, -sign * 12 * up, 0))

    def hit(self, pose, t):
        """Somebody steps on a candle. The face comes up later than the rest."""
        k = self.lively
        down = ease(t, 0, 0.07) * (1 - ease(t, 0.13, 0.42))
        back = (1 - ease(t, 0.62, 0.88)) * (0 if t <= 0 else 1)
        after = ring(t, 0.30, 0.30, 0.15) * back
        table = self.creep(0, 8, k) + self.breath(0, 8, k) + self.sway(0, 8, k)
        table[1] += np.array((1.3, 1.2, 1.0, 0.7, 0.4)) * self.tall * (0.062 * down - 0.022 * after)
        table[0] += np.array((1.2, 1.0, 0.8, 0.6, 0.3)) * (0.26 * down - 0.07 * after)
        table[2] += np.array((0.6, 1, 1, 1.2, 1.4)) * (-7.0 * down + 3.0 * after)
        table[3] += np.array((0.5, 1, 1.2, 1.2, 1)) * (4.5 * down - 2.5 * after)
        table[4] += np.array((0, 1, 1.5, 1.5, 1)) * 4 * pulse(t, 0.02, 0.06, 0.25)
        self.candle(pose, table)
        self.puddle(pose, 0, 8, k)
        for i, (name, (x, y)) in enumerate(LOBES.items()):
            far = 0.085 * ease(t, 0.01 * i, 0.09 + 0.01 * i) * (1 - ease(t, 0.16, 0.60)) - 0.02 * after
            shift_(pose, name, x * far, y * far, 0.02 * down)
        slip = 0.105 * ease(t, 0.03, 0.16) * (1 - ease(t, 0.42, 0.56)) - 0.022 * ring(t, 0.54, 0.22, 0.10) * back
        gape = ease(t, 0, 0.06) * (1 - ease(t, 0.30, 0.75))
        self.face(pose, slip, self.hang + self.tremble(0, 8, k) + 24 * gape, nod=-9 * down + 1.2 * k * wave(0, 2.67, 0.1),
                  tilt=12 * down - 5 * after + 1.5 * k * wave(0, 8, 0.02),
                  chew=1.5 * wave(0, 4, 0.2) - 9 * gape, out=0.03 * down)
        self.see(pose, 0)
        for i, n in enumerate(self.eyes):
            pop = ease(t, 0.01 * i, 0.06 + 0.01 * i) * (1 - ease(t, 0.25 + 0.03 * i, 0.55 + 0.03 * i))
            look(pose, n, (-1) ** i * 26 * pop, (18 - 9 * i) % 30 * pop - 10 * pop)
            grow(pose, n, 1 + 0.17 * pop)
        for i, n in enumerate(self.lids):
            shut(pose, n, -24 * down + self.lid * 0.9 * hold(t, 0.26 + 0.05 * i, 0.34 + 0.05 * i, 0.44 + 0.07 * i, 0.64 + 0.07 * i))
        self.loose(pose, 0, 8, k)
        for name, count in self.chains.items():
            curl(pose, name, count, -46 * ease(t, 0.03, 0.14) * (1 - ease(t, 0.2, 0.6)) + 22 * after)
        for i, s in enumerate(self.sides):
            sign = -1 if s == ".R" else 1
            fly = ease(t, 0.03 + 0.02 * i, 0.15 + 0.02 * i) * (1 - ease(t, 0.24, 0.62 + 0.05 * i))
            self.arm(pose, s, self.dangle(0, 8, s, k) + V((sign * 0.24, -0.06 - 0.10 * i, 0.34 - 0.10 * i)) * fly * self.length[s] / 0.7
                     + V((0, 0, 0.03)) * after,
                     (-45 * fly, sign * 20 * fly, 0), follow=1.0 if s not in self.flat_hands else 0.4 * fly)

    def face_off(self, pose, t):
        """The whole face slides down to the puddle. Both hands push it up again, the first time it slides back."""
        k, low = self.lively, 0.30 * self.tall / self.size
        slid = keys(t, (0.15, 0), (0.55, 0.06), (0.75, 0.06), (1.45, 1.0), (1.95, 1.0), (2.30, 0.46), (2.48, 0.46), (2.72, 0.80), (2.85, 0.80), (3.15, -0.05),
                    (3.35, 0.0))
        slid += (0.04 * ring(t, 1.45, 0.22, 0.14) - 0.05 * ring(t, 3.20, 0.24, 0.16)) * (1 - ease(t, 3.9, 4.3))
        panic = hold(t, 0.95, 1.2, 1.55, 1.9)
        push = hold(t, 1.50, 1.90, 3.22, 3.75)
        heave = hold(t, 1.95, 2.25, 2.35, 2.65) + 1.3 * hold(t, 2.82, 3.10, 3.20, 3.5)
        table = self.creep(0, 8, k) + self.breath(0, 8, k) + self.sway(0, 8, k)
        table[2] += np.array((0.6, 1, 1.2, 1.4, 1.2)) * (3.4 * max(slid, 0) - 2.4 * heave)
        table[3] += np.array((0.6, 1, 1.2, 1.2, 1)) * 1.6 * panic * wave(t, 0.34)
        table[1] += np.array((1, 1, 1, 0.7, 0.3)) * self.tall * (0.020 * hold(t, 1.7, 1.95, 2.0, 2.2) + 0.022 * hold(t, 2.55, 2.80, 2.84, 3.05)
                                                                 - 0.020 * heave)
        table[0] += np.array((1, 1, 0.8, 0.5, 0.2)) * 0.05 * (hold(t, 1.7, 1.95, 2.0, 2.2) + hold(t, 2.55, 2.80, 2.84, 3.05) - heave)
        self.candle(pose, table)
        self.puddle(pose, 0, 8, k)
        self.face(pose, low * slid, self.hang + self.tremble(0, 8, k) + 15 * panic - 7 * push + 5 * heave, nod=1.2 * k * wave(0, 2.67, 0.1) - 7 * max(slid, 0),
                  tilt=1.5 * k * wave(0, 8, 0.02) + 11 * slid * (1 - 0.5 * push) - 5 * heave, chew=1.5 * wave(0, 4, 0.2) + 6 * panic * wave(t, 0.3),
                  out=0.20 * low * max(slid, 0))
        self.see(pose, 0)
        for i, n in enumerate(self.eyes):
            wild = hold(t, 0.6, 0.66, 3.3, 3.36)
            x, y = keys(t % 0.62, (0.0, (0.7, 0.3)), (0.04, (-1, 0.6)), (0.30, (-1, 0.6)), (0.34, (0.7, 0.3)))
            look(pose, n, 20 * wild * (x if i % 2 else -0.6 * x) * (1 - push), 20 * wild * y * (0.4 + 0.6 * push) + 10 * push)
        for i, n in enumerate(self.lids):
            shut(pose, n, -20 * hold(t, 0.5, 0.56, 1.9, 2.0) * (1 - 0.5 * (i % 2)) + self.lid * 0.75 * min(1, heave) + self.lid * blink(t, 3.52 + 0.14 * i))
        self.loose(pose, 0, 8, k)
        for i, s in enumerate(self.sides):
            sign = -1 if s == ".R" else 1
            cheek = carried(pose, "face", V(pose.bones["jaw"].head) + V((sign * 0.25 * self.size, -0.07 * self.size,
                                                                         0.02 * self.size))) if "jaw" in pose.bones else self.home(pose, s)
            at_home = self.home(pose, s) + self.dangle(0, 8, s, k) + V((sign * 0.16, -0.10,
                                                                        0.22 + 0.06 * wave(t, 0.30, 0.3 * i))) * panic * self.length[s] / 0.7
            go = hold(t, 1.50 + 0.08 * i, 1.88 + 0.06 * i, 3.24, 3.72 + 0.08 * i)
            way = V((sign * 0.14, -0.18, 0.02)) * 4 * go * (1 - go)
            noodle(pose, s, at_home.lerp(cheek, go) + way, max(go, 0.0 if s in self.flat_hands else 1.0),
                   (-50 * go - 30 * panic, sign * -20 * go, sign * -25 * go))


def dribbling_clips(who, **habits):
    """All six clips with one call, see Melting for the habits."""
    return Melting(who, **habits).clips()
