"""How all Fogglers move. Each clip says where the head is and how long the neck is at that moment, and the neck finds its way there like an eel.

    from all_fogglers import *

    def clips(who):
        out = foggler_clips(who, seed=3, stride=0.42)
        out["trick"] = Clip(4.0, my_trick, loop=False)         # fn(pose, t), may begin with out["idle"].fn(pose, 0), or see foggler_clips
        return hang(out, tie=(3, 0.9), worm=(1, 0.4))          # what hangs swings by itself, late, and comes to rest: bones and seconds for one swing

A moment of a clip is a dictionary, see REST. Body.strike(pose, **moment) sets all shared bones from it. Lengths are in necks: 1 is as long as the neck."""
import time

from creature import *

ARM = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)            # forward, out, turned in, elbow, wrist, fingers: degrees, each on top of how the arm hangs
REST = dict(
    hips=(0.0, 0.0, 0.0), tilt=(0.0, 0.0, 0.0),         # metres (to its left, back, up) and degrees (bows, leans to its left, turns to its left)
    breath=0.0, jiggle=(0.0, 0.0), swell=0.0,           # 0 to 1; the belly: degrees up and down, left and right; how full it is, 0 to 1
    head=(0.0, 0.0, 0.0), turn=(0.0, 0.0, 0.0),         # where the head is, in necks, and how it is turned, like tilt
    snake=(0.0, 0.0, 0.0), arch=(0.0, 0.0, 0.0),        # how far the neck winds sideways, ahead, and where in the wave it is (0 to 1); one bow: left, back, up
    lump=(0.0, 1.2), lids=(0.0, 0.0), jaw=0.0,          # what was swallowed: how thick, where (1 at the chin, 0 at the belly); 1 is shut, below 0 wide open
    eyes=(0.0, 0.0, 0.0, 0.0),                          # right eye down, to its left, left eye down, to its left
    right=ARM, left=ARM,                                # how the arms swing
    hands=((0.0,) * 4, (0.0,) * 4),                     # or where the wrists are, seen from the shoulder, in arms (to its left, back, up), and how much, 0 to 1
    wrists=((0.0,) * 3, (0.0,) * 3),                    # the hands turned on top of that, like tilt
    feet=((0.0,) * 5, (0.0,) * 5))                      # how far ahead, to its left, up; toes down, toes out


def more(moment, **extra):
    """A moment with something on top."""
    def plus(a, b):
        return tuple(plus(x, y) for x, y in zip(a, b)) if isinstance(b, tuple) else a + b
    return {**moment, **{k: plus(moment.get(k, REST[k]), v) for k, v in extra.items()}}


def times(k, moment):
    """So much of a moment."""
    def much(v):
        return tuple(much(x) for x in v) if isinstance(v, tuple) else v * k
    return {n: much(v) for n, v in moment.items()}


def world(pose, name, known=None):
    """pose.world(), but it also knows the sizes of what carries a bone."""
    if known is not None and name in known:
        return known[name]
    b = pose.bones[name]
    own = Matrix.Translation(pose.loc[name]) @ pose.quat[name].to_matrix().to_4x4() @ Matrix.Diagonal((*pose.size.get(name, V((1, 1, 1))), 1))
    m = (world(pose, b.parent, known) @ pose.rest[b.parent].inverted() if b.parent else Matrix()) @ pose.rest[name] @ own
    if known is not None:
        known[name] = m
    return m


def spin(x=0.0, y=0.0, z=0.0):
    return Quaternion((0, 0, 1), math.radians(z)) @ Quaternion((0, 1, 0), math.radians(y)) @ Quaternion((1, 0, 0), math.radians(x))


def jerk(t, at, long=0.16):
    """A sudden twitch: there at once, over it, gone."""
    u = (t - at) / long
    return math.sin(u * math.tau * 1.25) * math.exp(-2.2 * u) * 1.5 if 0 < u < 3 else 0.0


def darts(seed, seconds, wide=16.0, calm=1.0):
    """Where an eye looks: it jumps within 0.05 s, then it stands still, at odd moments. Returns f(t) -> (down, to its left) in degrees."""
    rng, t, jumps = np.random.default_rng(seed), 0.35, []
    while t < seconds - 0.45:
        jumps.append((t, rng.normal(0, wide * 0.38), rng.normal(0, wide * 0.62)))
        t += float(rng.choice((0.12, 0.3, 0.55, 1.0, 1.6))) * calm * rng.uniform(0.8, 1.25)
    jumps.append((seconds - 0.30, 0.0, 0.0))

    def look(t):
        x = z = 0.0
        for at, nx, nz in jumps:
            k = ease(t, at, at + 0.05)
            x, z = x + (max(-wide, min(wide, nx)) - x) * k, z + (max(-wide * 1.5, min(wide * 1.5, nz)) - z) * k
        return x, z
    return look


class Body:
    """The shared bones of one Foggler. shut: how many degrees the right and the left upper lid turn until the eye is closed.
    soles: {side: (heel, toe)}, points on the ground round which each foot rolls. stiff: bones of the neck that bend less."""

    def __init__(self, who, shut=None, soles=None, arms=True):
        b = self.bones = who.bones
        self.names = [f"neck{i}" for i in range(1, 9)]
        self.line = [V(b[n].head) for n in self.names] + [V(b["neck8"].tail)]
        gaps = [0.0] + [(q - p).length for p, q in zip(self.line, self.line[1:])]
        far = np.cumsum(gaps)
        self.long, self.u = float(far[-1]), [float(f / far[-1]) for f in far]
        self.shut = shut or tuple(self._gap(who, side) for side in (".R", ".L"))
        self.arms = arms
        self.ankle = {s: V(b["foot" + s].head) for s in (".R", ".L")}
        self.soles = soles or {}
        for s in (".R", ".L"):
            a, toe = self.ankle[s], V(b["foot" + s].tail)
            way = V((toe.x - a.x, toe.y - a.y, 0))
            self.soles.setdefault(s, (V((a.x, a.y, 0)) - way * 0.25, V((a.x, a.y, 0)) + way * 0.75))

    def _gap(self, who, side):
        """Degrees between the edges of the two lids of an eye, seen from its middle."""
        c, up, low = self.bones["eye" + side].head, who.at.get("lid" + side), who.at.get("low" + side)
        height = lambda p: math.degrees(math.asin(max(-1, min(1, (p.z - c.z) / (p - c).length))))
        return height(V(up)) - height(V(low)) if up and low else 70.0

    def strike(self, pose, **moment):
        m = {**REST, **moment}
        pose.move("hips", *m["hips"])
        pose.turn("hips", *m["tilt"])
        b = m["breath"]
        self._legs(pose, m["feet"])
        pose.move("belly", y=-0.020 * b, z=0.006 * b)
        pose.turn("belly", x=m["jiggle"][0] - 2.0 * b, z=m["jiggle"][1])
        pose.scale("belly", 1 + 0.055 * b + 0.16 * m["swell"])
        self._neck(pose, m)
        for side, arm, late in ((".R", m["right"], 1.0), (".L", m["left"], 0.8)):
            s = -1 if side == ".R" else 1
            forward, out, inward, elbow, wrist, fingers = arm
            pose.move("upperarm" + side, z=0.011 * b * late)
            pose.turn("upperarm" + side, x=-forward, y=-s * out - s * 1.5 * b, z=-s * inward)
            pose.turn("forearm" + side, x=-elbow)
            pose.turn("hand" + side, x=-wrist)
            pose.bend("fingers" + side, -fingers)
            self._hand(pose, side, m["hands"][side == ".L"], m["wrists"][side == ".L"])
        x1, z1, x2, z2 = m["eyes"]
        for side, x, z, lid, deg in ((".R", x1, z1, m["lids"][0], self.shut[0]), (".L", x2, z2, m["lids"][1], self.shut[1])):
            lid = min(1.0, lid)
            pose.turn("eye" + side, x=x, z=z)
            pose.turn("lid" + side, x=deg * 0.82 * lid + max(-12, 0.45 * x) * (1 - max(0, min(1, lid))))
            pose.turn("low" + side, x=-deg * 0.24 * max(0, lid) + 0.2 * x * (1 - max(0, min(1, lid))))
        pose.turn("jaw", x=m["jaw"])

    def _hand(self, pose, side, goal, wrist):
        *there, much = goal
        if much > 0:
            upper, fore = "upperarm" + side, "forearm" + side
            long = (self.bones[fore].head - self.bones[upper].head).length + (self.bones[fore].tail - self.bones[fore].head).length
            hang = pose.quat[upper].copy(), pose.quat[fore].copy()
            pose.reach(upper, fore, pose.world(upper).translation + V(there) * long, V((-0.8 if side == ".R" else 0.8, 0.35, -0.6)))
            for name, before in zip((upper, fore), hang):
                pose.quat[name] = before.slerp(pose.quat[name], min(1, much))
        if any(wrist):
            pose._set_world_turn("hand" + side, spin(*wrist) @ pose.world("hand" + side).to_quaternion())

    def _legs(self, pose, feet):
        """feet: for the right and the left one how far it is ahead, to its left and up, in metres, how far its toes point down and out, in degrees."""
        for side, (ahead, across, up, down, out) in zip((".R", ".L"), feet):
            s, ankle, (heel, toe) = -1 if side == ".R" else 1, self.ankle[side], self.soles[side]
            pivot = toe if down > 0 else heel
            goal = pivot + V((across, -ahead, up)) + spin(x=down, z=s * out) @ (ankle - pivot)
            knee = pose._bend_side("thigh" + side, "shin" + side) + V((0, -0.35 * min(1, up / 0.05), 0))
            pose.reach("thigh" + side, "shin" + side, goal, knee)
            pose.aim("foot" + side, x=down, z=s * out)

    def _neck(self, pose, m):
        """Lays the eight bones along a line from the shoulders, which go with the hips, to the head, which goes its own way."""
        base = world(pose, "hips") @ pose.rest["hips"].inverted()
        n, end = self.long, self.line[-1]
        turned = spin(*m["turn"])
        part = Quaternion().slerp(turned, 0.75)
        head = end + V(m["head"]) * n
        side, ahead, phase = m["snake"]
        line, winds = [], []
        for q, u in zip(self.line, self.u):
            w = smoothstep(0.02, 0.92, np.array(u)).item()
            low = base @ q
            high = head + part @ (q - end)
            p = low * (1 - w) + high * w
            p.z = low.z * (1 - u) + (q.z + m["head"][2] * n + (high.z - q.z - m["head"][2] * n) * w) * u
            bow = math.sin(math.pi * u) ** 0.8 if 0 < u < 1 else 0.0
            line.append(p)
            winds.append((V((side * math.sin(math.tau * (phase - 0.9 * u)), ahead * math.sin(math.tau * (phase + 0.22 - 0.9 * u)), 0)) * bow
                          + V(m["arch"]) * math.sin(math.pi * u)) * n)
        # A neck has a length. If the head comes nearer, it has to wind more.
        laid = lambda k: [p + w * k for p, w in zip(line, winds)]
        long = lambda points: sum((q - p).length for p, q in zip(points, points[1:]))
        k = 1.0
        if long(laid(1)) < 0.93 * n:
            low_k, high_k = 1.0, 16.0
            for _ in range(14):
                k = (low_k + high_k) / 2
                low_k, high_k = (k, high_k) if long(laid(k)) < 0.93 * n else (low_k, k)
        spots = laid(k)
        size, where = m["lump"]
        before = 1.0
        for i, name in enumerate(self.names):
            a, b = spots[i], spots[i + 1]
            rest = self.line[i + 1] - self.line[i]
            way = rest.rotation_difference(b - a)
            big = 1 + size * math.exp(-(((self.u[i] + self.u[i + 1]) / 2 - where) / 0.10) ** 2) + (0.035 * m["breath"] if i == 0 else 0)
            here = base @ pose.rest[name]
            start = (a + b) / 2 - way @ rest * 0.5 * big
            pose.loc[name] = here.inverted() @ start
            pose.quat[name] = here.to_quaternion().inverted() @ way @ pose.rest[name].to_quaternion()
            pose.scale(name, big / before)
            base = world(pose, name) @ pose.rest[name].inverted() if i == 0 else base @ pose.rest[name] @ Matrix.LocRotScale(
                pose.loc[name], pose.quat[name], V((big / before,) * 3)) @ pose.rest[name].inverted()
            before = big
        here = base @ pose.rest["head"]
        pose.loc["head"] = here.inverted() @ spots[-1]
        pose.quat["head"] = here.to_quaternion().inverted() @ turned @ pose.rest["head"].to_quaternion()
        pose.scale("head", 1 / before)


def foggler_clips(who, seed=1, stride=0.42, pace=1.2, lively=1.0, shut=None, soles=None, sad=0.0, drag=".L", hold_right=ARM, hold_left=ARM, lift=(0.060, 0.030),
                  extra=None):
    """All six clips. stride: metres in one round of walk. pace: its seconds. lively: how much everything moves. sad: how deep the head hangs, 0 to 1.
    drag: the bad leg. hold_right, hold_left: how the arms are held all the time. The rest as in Body.
    extra: {"talk": f} with f(t) -> a moment that comes on top of mine. Each clip has .moment, t -> the whole moment, and .body, whose strike() sets the bones:
        here, body = out["idle"].moment(0.0), out["idle"].body
        out["trick"] = Clip(4.0, lambda pose, t: body.strike(pose, **more(here, jaw=20 * hold(t, 1, 1.2, 2, 3))), loop=False)"""
    body = Body(who, shut, soles)
    right_eye, left_eye = darts(seed * 7 + 1, 8.0), darts(seed * 7 + 2, 8.0, 19)
    talk_right, talk_left = darts(seed * 7 + 3, 4.0, 8), darts(seed * 7 + 4, 4.0, 10)
    rng = np.random.default_rng(seed + 50)
    odd = rng.uniform(-0.12, 0.12, 12)
    k = lively
    held = dict(right=hold_right, left=hold_left, head=(0.0, 0.0, -0.07 * sad), turn=(8.0 * sad, 0.0, 0.0), lids=(0.12 * sad, 0.12 * sad))

    def breathes(t, seconds):
        """In fast, out slowly, with a rest."""
        u = (t / seconds) % 1
        return ease(u, 0.0, 0.34) * (1 - ease(u, 0.42, 0.95))

    def idle_at(t):
        b = breathes(t, 8 / 3)
        m = more({**REST, "breath": b}, **held)
        sulk = hold(t, 3.3 + odd[0], 3.9 + odd[0], 5.1, 5.9)                          # he remembers something sad, and sinks
        start = hold(t, 6.35, 6.45, 6.9, 7.7)                                         # and then there was a noise
        gulp = ease(t, 1.55, 3.35)
        m = more(m, hips=(0.016 * k * wave(t, 8), 0.0, -0.005 + 0.005 * b - 0.010 * sulk), tilt=(0.0, 2.2 * k * wave(t, 8, 0.02), 1.5 * wave(t, 8, 0.3)),
                 head=(-0.055 * k * wave(t, 8, -0.06) + 0.02 * jerk(t, 4.75, 0.14), 0.02 * wave(t, 4, 0.1), 0.022 * b - 0.20 * sulk + 0.10 * start),
                 snake=(0.050 * k + 0.055 * sulk - 0.03 * start, 0.030 * k, t / 4),
                 turn=(5.0 * sulk - 9.0 * start + 1.5 * wave(t, 8 / 3, 0.1) - 9 * hold(t, 1.25, 1.5, 1.7, 2.1),
                       4.0 * wave(t, 8, 0.15) + 9 * jerk(t, 4.75, 0.14),
                       13 * hold(t, 0.5, 0.85, 2.3, 2.75) - 20 * hold(t, 3.2, 3.9, 4.9, 5.5) + 24 * start))
        m = more(m, lump=(0.34 * hold(t, 1.50, 1.7, 3.1, 3.5), 0.0), swell=0.55 * hold(t, 3.15, 3.4, 3.5, 4.1),
                 jaw=3.5 + 2.2 * wave(t, 8 / 3, 0.2) + 1.3 * wave(t, 8 / 72) * (0.35 + 0.65 * hold(t, 4.0, 4.3, 5.2, 5.6)) + 9 * start - 5 * hold(t, 1.3,
                         1.45, 1.6, 1.9))
        m["lump"] = (m["lump"][0], 1.06 - 1.12 * gulp)
        r, l = right_eye(t), left_eye(t)
        shut_r, shut_l = blink(t, 1.05, 3.05, 6.05, shut=0.06), blink(t, 1.08, 3.62, 3.86, 6.11, shut=0.09)
        m = more(m, eyes=(r[0], r[1], l[0], l[1]), lids=(max(shut_r, 0.35 * sulk) - 0.35 * start, max(shut_l, 0.55 * sulk) - 0.30 * start))
        m = more(m, right=(2.5 * wave(t, 8 / 3, 0.35), 2.0 * b + 7 * jerk(t, 2.62, 0.13), 0.0, 4 * wave(t, 4, 0.1) + 12 * start, 5 * wave(t, 4, 0.3),
                           6 + 6 * wave(t, 2, 0.1) + 30 * jerk(t, 5.35, 0.11) + 24 * hold(t, 5.3, 5.36, 5.4, 5.6)),
                 left=(3.0 * wave(t, 4, 0.55), 1.5 * b, 0.0, 5 * wave(t, 8 / 3, 0.6) + 6 * start, 6 * wave(t, 8 / 3, 0.8), 10 + 9 * wave(t, 8 / 5, 0.4)))
        return m

    def with_extra(key, at):
        return (lambda t: more(at(t), **extra[key](t))) if extra and key in extra else at

    here = with_extra("idle", idle_at)(0.0)

    def step(u, far, up, lazy):
        """One foot: on the ground it moves back evenly, in the air it swings ahead. Returns what Body wants for a foot."""
        on, half = 0.62, stride * 0.62 / 2
        if u < on:
            v = u / on
            down = -14 * (1 - ease(v, 0.0, 0.16)) * (1 - lazy) + 26 * ease(v, 0.72, 1.0)
            return (half * (1 - 2 * v), 0.0, 0.0, down, far)
        v = (u - on) / (1 - on)
        down = 26 * (1 - ease(v, 0.0, 0.55)) + 16 * math.sin(math.pi * min(1, v * 1.4)) * lazy - 14 * ease(v, 0.55, 1.0) * (1 - lazy)
        return (-half + 2 * half * ease(v, 0.0, 0.96), 0.0, up * math.sin(math.pi * v ** 0.8), down, far + 8 * lazy * math.sin(math.pi * v))

    def walk_at(t):
        """It waddles: one good leg, one that is dragged along. The head stays where it is in the world, and then it catches up."""
        u = (t / pace) % 1
        bad = drag == ".L"
        good_foot, bad_foot = step(u, 0.0, max(lift), 0.0), step((u + 0.46) % 1, 7.0, min(lift), 1.0)
        feet = (good_foot, bad_foot) if bad else (bad_foot, good_foot)
        s = 1 if bad else -1                                                          # he falls onto the bad side
        fall = hold((u + 0.5) % 1, 0.28, 0.50, 0.62, 0.95)
        m = more({**REST, "breath": 0.35 + 0.35 * wave(t, pace, 0.1)}, **held)
        v = (u - 0.10) % 1                                                            # 1 ahead, 0 behind: back evenly with the ground, ahead at once
        peck = (1 - v / 0.72 if v < 0.72 else ease(v, 0.72, 1.0)) * min(0.72 * stride / body.long, 0.34)
        m = more(m, hips=(0.022 * s * wave(u, 1, -0.28), 0.0, -0.030 - 0.012 * wave(u, 0.5, 0.05) - 0.022 * fall),
                 tilt=(4.0 + 2.0 * wave(u, 0.5, 0.2), 6.5 * s * wave(u, 1, -0.24), -5.0 * s * wave(u, 1, 0.02)),
                 jiggle=(7.0 * wave(u, 0.5, -0.12), 5.0 * s * wave(u, 1, -0.1)),
                 head=(0.045 * s * wave(u, 1, -0.45), 0.06 - peck, -0.035 - 0.035 * fall + 0.018 * wave(u, 0.5, -0.1)),
                 snake=(0.045, 0.030, u), turn=(3.0 + 7.0 * wave(u, 1, -0.40), 6.0 * s * wave(u, 1, -0.55), 4.0 * s * wave(u, 1, -0.1)),
                 jaw=5.0 + 5.0 * wave(u, 0.5, -0.30), lids=(0.05 + 0.06 * wave(u, 1, 0.2), 0.10),
                 eyes=(2.0, 5.0 * wave(u, 1, 0.3), 3.0, -4.0 * wave(u, 1, 0.1)),
                 right=(-17 * wave(u, 1, 0.16), 5 + 3 * wave(u, 0.5, 0.1), 0.0, 9 + 9 * wave(u, 1, 0.02), 8 * wave(u, 1, -0.1), 8.0),
                 left=(11 * wave(u, 1, 0.20), 8 - 4 * wave(u, 1, 0.1), 0.0, 20 + 5 * wave(u, 1, 0.1), 10 * wave(u, 1, 0.0), 18.0))
        m["feet"] = feet
        return m

    def talk_at(t):
        b = breathes(t, 2.0)
        n = 4.0
        m = more({**REST, "breath": 0.7 * b}, **held)
        say = babble(t, n)
        point, shrug = hold(t, 0.25, 0.6, 1.35, 1.8), hold(t, 2.0, 2.3, 2.95, 3.5)
        r, l = talk_right(t), talk_left(t)
        beat = 0.5 + 0.5 * wave(t, n / 7, 0.1)
        m = more(m, hips=(0.012 * wave(t, n), 0.0, -0.006 * say), tilt=(1.5 + 2.0 * point, 2.0 * wave(t, n, 0.1), 3.0 * wave(t, n / 2, 0.2)),
                 head=(0.05 * k * wave(t, n, 0.45), -0.10 * point + 0.03 * shrug, 0.03 * beat - 0.05 * point - 0.06 * shrug),
                 snake=(0.035 * k, 0.030, t / n * 2),
                 turn=(4.0 * point + 7.0 * (beat - 0.5) - 4.0 * say, 9.0 * shrug + 4.0 * wave(t, n / 3, 0.2), 10.0 * wave(t, n, 0.2) - 6.0 * shrug),
                 jaw=2.0 + 24.0 * say, lids=(blink(t, 0.72, 2.9) + 0.10 * shrug - 0.16 * point, blink(t, 0.76, 2.05, 2.96) + 0.22 * shrug - 0.10 * point),
                 eyes=(r[0], r[1], l[0], l[1]),
                 right=(52 * point + 6 * wave(t, n / 7) * point + 3 * wave(t, n / 2), 10 * point + 26 * shrug, 0.0, 46 * point + 30 * shrug,
                        -18 * point + 10 * wave(t, n / 7, 0.2) * point - 25 * shrug,
                        34 * point + 6 * wave(t, n / 4)),
                 left=(4 * wave(t, n / 2, 0.3) + 14 * shrug, 22 * shrug + 4 * b, 0.0, 12 + 34 * shrug + 8 * wave(t, n / 4, 0.1), -20 * shrug,
                       14 + 8 * wave(t, n / 3)))
        return m

    def greet_at(t):
        """Ah! Up goes the neck. Then he bends down to you with a crooked head and waves a limp hand."""
        up, near_ = hold(t, 0.06, 0.24, 0.50, 0.95), hold(t, 0.62, 1.05, 2.0, 2.7)
        arm = hold(t, 0.55, 0.95, 1.85, 2.4)
        wag = wave(t, 0.34) * hold(t, 0.85, 1.0, 1.75, 2.0)
        m = more(here, hips=(0.0, -0.01 * near_, 0.020 * up - 0.02 * near_), tilt=(-3.0 * up + 6.0 * near_, 4.0 * near_, 0.0), breath=0.9 * up,
                 head=(-0.04 * near_, 0.05 * up - 0.24 * near_, 0.17 * up - 0.13 * near_), snake=(0.05 * near_ - 0.03 * up, 0.02 * near_, 0.15 * near_),
                 turn=(-10.0 * up + 4.0 * near_, 17.0 * near_ + 3 * wag, -7.0 * near_), jaw=16.0 * up + 9.0 * near_ + 6 * abs(wave(t, 0.5)) * near_,
                 lids=(-0.55 * up + 0.05 * near_ + blink(t, 1.3), -0.40 * up - 0.15 * near_ + blink(t, 1.34)),
                 eyes=(4.0 * near_, 3.0 * near_, 6.0 * near_, -4.0 * near_),
                 right=(0.0, 0.0, 0.0, 0.0, 0.0, 14 * up - 10 * arm), hands=((-0.56 - 0.10 * wag, -0.34, 0.50, arm), (0.0,) * 4),
                 wrists=((0.0, -30.0 * wave(t, 0.34, -0.12) * hold(t, 0.85, 1.0, 1.75, 2.0), 0.0), (0.0,) * 3),
                 left=(-8 * up + 10 * near_, 12 * up, 0.0, 14 * up, 0.0, 20 * up))
        return m

    def hit_at(t):
        """The head is thrown back, the neck folds up, and it takes a while until all of it is out again."""
        far = ease(t, 0.0, 0.07) * (1 - ease(t, 0.14, 0.50))
        deep = ease(t, 0.06, 0.20) * (1 - ease(t, 0.34, 0.92))
        shake = math.sin(t * 46) * math.exp(-5.5 * t) * ease(t, 0.0, 0.05) * (1 - ease(t, 0.7, 0.95))
        m = more(here, hips=(0.0, 0.035 * far, -0.045 * deep), tilt=(-9.0 * far + 5 * deep, 5.0 * shake, 9.0 * far), jiggle=(14.0 * shake, 9.0 * shake),
                 head=(0.07 * far + 0.05 * shake, 0.24 * far, -0.02 * far - 0.34 * deep), snake=(0.10 * deep + 0.03 * shake, 0.07 * deep, 0.45 * deep),
                 turn=(-26.0 * far + 12.0 * deep, 12.0 * far + 9.0 * shake, 20.0 * far - 9.0 * deep), jaw=22.0 * far + 6.0 * deep,
                 lids=(1.0 * hold(t, 0.0, 0.05, 0.30, 0.55) - 0.2 * hold(t, 0.4, 0.6, 0.7, 0.9), 1.0 * hold(t, 0.0, 0.05, 0.42, 0.75)),
                 eyes=(0.0, 20.0 * shake, 0.0, -24.0 * shake),
                 right=(44 * far - 14 * deep, 40 * far + 12 * deep, 0.0, 50 * far + 20 * deep, 30 * far, -6 * far + 30 * deep),
                 left=(20 * far + 10 * deep, 52 * far + 4 * deep, 0.0, 26 * far + 34 * deep, -30 * far, -8 * far + 26 * deep),
                 feet=((-0.02 * far, 0.0, 0.0, 0.0, 0.0), (0.03 * far, 0.0, 0.03 * far, -12.0 * far, 0.0)))
        return m

    def trick_at(t):
        """Like the periscope of a submarine: the neck sinks into the fog, comes up again far too long, and looks round."""
        sink, up = hold(t, 0.1, 0.9, 1.25, 1.42), hold(t, 1.25, 1.5, 3.1, 3.8)
        ring = math.sin((t - 1.5) * 21) * math.exp(-3.5 * (t - 1.5)) * (t > 1.5) * 0.9
        about = 62 * hold(t, 1.75, 1.95, 2.2, 2.4) - 70 * hold(t, 2.25, 2.5, 2.85, 3.15)
        m = more(here, hips=(0.0, 0.0, -0.050 * sink + 0.018 * up), head=(0.0, 0.03 * sink, -0.42 * sink + 0.26 * up + 0.035 * ring), breath=1.0 * sink,
                 snake=(0.13 * sink - 0.045 * up, 0.08 * sink, 0.3 * sink), turn=(6.0 * sink - 5.0 * up, 5.0 * ring, about), jaw=6.0 * sink + 10.0 * up,
                 lids=(0.35 * sink - 0.5 * up + blink(t, 2.33), 0.5 * sink - 0.4 * up + blink(t, 2.36)),
                 eyes=(-6.0 * sink, about * 0.25, -9.0 * sink, about * 0.35),
                 right=(6 * sink, 14 * sink + 5 * up, 0.0, 20 * sink, 0.0, 10 * sink), left=(4 * sink, 20 * sink, 0.0, 30 * sink, 0.0, 24 * sink))
        return m

    def clip(key, seconds, at, loop=True):
        moment = with_extra(key, at)
        one = Clip(seconds, lambda pose, t: body.strike(pose, **moment(t)), loop)
        one.moment, one.body = moment, body
        return one
    return {"idle": clip("idle", 8, idle_at), "walk": clip("walk", pace, walk_at), "talk": clip("talk", 4, talk_at),
            "greet": clip("greet", 2.8, greet_at, False), "hit": clip("hit", 1.0, hit_at, False), "trick": clip("trick", 4.0, trick_at, False)}


def look_at_foot(out, side=".L", seconds=4.8, beside=0.40, high=0.30, extra=None):
    """A trick for long necks: the head comes down in a big bow and hangs upside down beside one foot. It looks at the foot, then at you, and goes up again.
    beside, high: metres from the foot and from the ground. extra(t): a moment on top."""
    here, body = out["idle"].moment(0.0), out["idle"].body
    foot, end, n = body.bones["foot" + side].tail, body.line[-1], body.long
    s = 1 if side == ".L" else -1
    goal = (V((foot.x + s * beside, foot.y - 0.02, high)) - end) / n

    def at(t):
        think = hold(t, 0.0, 0.2, 0.3, 0.75)
        down, up = ease(t, 0.35, 1.35), ease(t, 3.35, 4.15)
        low = down * (1 - up)
        way = math.sin(math.pi * down) * (t < 1.35) + math.sin(math.pi * up) * (t > 3.35)         # on the way the head swings out to the side
        foot_, you = hold(t, 1.35, 1.5, 2.2, 2.35), hold(t, 2.25, 2.45, 3.2, 3.4)
        bob = math.exp(-3.5 * max(0, t - 4.0)) * math.sin(13 * max(0, t - 4.0)) + 0.6 * math.exp(-4 * max(0, t - 1.3)) * math.sin(11 * max(0, t - 1.3)) * low
        m = more(here, head=(goal.x * low + s * 0.20 * way, goal.y * low - 0.06 * way, goal.z * low + 0.05 * way + 0.035 * bob),
                 arch=(s * 0.10 * low, 0.0, 0.34 * low), hips=(-s * 0.035 * low, 0.0, -0.015 * low), tilt=(0.0, -s * 9.0 * low, 0.0),
                 turn=(7 * think - 6 * you, s * (163 * low + 7 * bob + 9 * you), -s * 6 * think - s * 24 * foot_ + s * 5 * you),
                 eyes=(14 * think - 4 * foot_, -s * 24 * foot_, 14 * think - 4 * foot_, -s * 24 * foot_), jaw=5.0 * low + 12 * hold(t, 2.5, 2.65, 3.0, 3.2),
                 lids=(-0.25 * foot_ + 0.25 * you + blink(t, 2.72), -0.35 * foot_ + blink(t, 2.76, 3.3)),
                 right=(6 * low, 46 * low + 4 * bob, 0.0, 14 * low, 0.0, -4 * low), left=(4 * low, 20 * low, 0.0, 22 * low, 0.0, 16 * low))
        return more(m, **extra(t)) if extra else m
    one = Clip(seconds, lambda pose, t: body.strike(pose, **at(t)), loop=False)
    one.moment, one.body = at, body
    return one


# --------------------------------------------------------------- what hangs

def hang(clips, **loose):
    """Lets bones swing by themselves. name=(count, seconds): name1, name2 ... (or just name) swing once in so many seconds. A third number is how fast
    they calm down (0.18 is lively, 0.5 lazy), a fourth how far they may go in degrees. What the clip does to them already stays, this comes on top."""
    swings = {}
    for name, (count, seconds, *rest) in loose.items():
        name = name.replace("__", ".")
        for n in [name] if not count else [f"{name}{i}" for i in range(1, count + 1)]:
            swings[n] = (math.tau / seconds, rest[0] if rest else 0.18, math.radians(rest[1] if len(rest) > 1 else 55))
    idle = clips["idle"]
    tables = {}

    def work_out(key, pose0):
        began = time.time()
        clip, bones, rest = clips[key], pose0.bones, pose0.rest
        mine = [n for n in bones if n in swings]
        count = max(2, round(clip.seconds * 30))
        gap = clip.seconds / count
        before = []                                                                   # what plays before the first picture that counts
        if clip.loop:
            before = [(clip, i * gap) for _ in range(max(1, math.ceil(4.0 / clip.seconds))) for i in range(count)]
        else:
            before = [(idle, idle.seconds - 3.0 + i / 30) for i in range(90)]
        state, out = {}, []
        for number, (which, t) in enumerate(before + [(clip, i * gap) for i in range(count + 1)]):
            pose, known, row = Pose(bones, rest), {}, {}
            which.fn(pose, t)
            for n in mine:
                bone = bones[n]
                here = world(pose, bone.parent, known) @ rest[bone.parent].inverted() @ rest[n]
                root = here @ pose.loc[n]
                turned = here.to_quaternion() @ pose.quat[n]
                long = (bone.tail - bone.head).length
                goal = turned @ V((0, 1, 0))
                tip, speed, last_root, last_goal = state.get(n, (root + goal * long, V((0, 0, 0)), root, goal))
                fast, calm, most = swings[n]
                for part in range(1, 5):
                    f, dt = part / 4, 1 / 120
                    r, g = last_root.lerp(root, f), last_goal.lerp(goal, f).normalized()
                    speed = (speed + (r + g * long - tip) * fast * fast * dt) * math.exp(-2 * calm * fast * dt)
                    tip = tip + speed * dt
                    way = (tip - r).normalized()
                    angle = way.angle(g, 0.0)
                    if angle > most:
                        way = (g.rotation_difference(way).slerp(Quaternion(), 1 - most / angle) @ g).normalized()
                    fixed = r + way * long
                    speed, tip = speed - way * speed.dot(way) * 0.9, fixed
                state[n] = (tip, speed, root, goal)
                bend = goal.rotation_difference((tip - root).normalized())
                pose.quat[n] = here.to_quaternion().inverted() @ bend @ turned
                row[n] = pose.quat[n].copy()
            if number >= len(before):
                out.append(row)
        if clip.loop:
            out[-1] = out[0]
        log(f"  {key}: what hangs took {time.time() - began:.1f}s")
        return out

    def wrapped(key):
        clip = clips[key]

        def fn(pose, t):
            if key not in tables:
                tables[key] = work_out(key, pose)
            clip.fn(pose, t)
            rows = tables[key]
            at = min(max(t / clip.seconds, 0), 1) * (len(rows) - 1)
            i = min(int(at), len(rows) - 2)
            for n in rows[0]:
                q = rows[i][n].slerp(rows[i + 1][n], at - i)
                if not clip.loop:
                    if "idle" not in tables:
                        tables["idle"] = work_out("idle", pose)
                    still = tables["idle"][0][n]
                    q = q.slerp(still, max(1 - ease(t, 0, 0.12), ease(t, clip.seconds - 0.5, clip.seconds)))
                pose.quat[n] = q
        one = Clip(clip.seconds, fn, clip.loop)
        one.moment, one.body = getattr(clip, "moment", None), getattr(clip, "body", None)
        return one
    return {key: wrapped(key) for key in clips}
