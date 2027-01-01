"""How Puff moves. He is a kite: the wind carries him, the rope holds him, and the brick at its other end has a life of its own.
fly() hangs him into the air and lets the rope follow, hang() is what all his movements start from, skin() stretches the sails between arms and legs."""
from creature import *

PULL = V((0.35, 0.0, -1.0))                              # weight and wind: to this side the rope sags
CALM = 0.40                                              # the wind at the seams between the clips, 0 to 1


def beats(seconds, hertz):
    """How long one beat is, if about so many a second have to fit into the clip without a rest."""
    return seconds / max(1, round(seconds * hertz))


def jerk(t, at, long=0.16):
    """A sudden twitch: up to 1 and back within long seconds."""
    return hold(t, at, at + 0.3 * long, at + 0.45 * long, at + long)


def settle(t, at, seconds, hertz, shift=0.0):
    """Something that was hit: swings from second at on, less and less, and is still after so many seconds."""
    if not at < t < at + seconds:
        return 0.0
    return (1 - (t - at) / seconds) ** 2 * math.sin(math.tau * ((t - at) * hertz + shift))


def darts(t, looks):
    """An eye jumps within 0.05 s, and then it stands still. looks: (second, degrees down, degrees to his left), in order."""
    x, z = looks[-1][1:]
    for at, down, left in looks:
        k = ease(t, at, at + 0.05)
        x, z = x + (down - x) * k, z + (left - z) * k
    return {"x": x, "z": z}


def lids(hang, shut):
    """How far a lid is closed: hang as a rule (below 0 is torn open), and 1 where shut is 1."""
    return hang + (1 - hang) * shut


def gust(t):
    """The wind of 8 seconds: it dies, hits him all at once, lets go slowly, and has one more try."""
    t = t % 8
    return CALM - 0.32 * hold(t, 0.7, 2.0, 2.45, 2.65) + 0.60 * hold(t, 2.45, 2.65, 4.2, 6.0) + 0.38 * hold(t, 6.2, 6.4, 6.7, 7.6)


def clips(who):
    b = who.bones
    parts = [b[f"rope{i}"].tail - b[f"rope{i}"].head for i in range(1, 5)]
    knot = b["rope4"].tail.copy()
    chord = knot - b["rope1"].head
    below = (PULL - chord.normalized() * PULL.dot(chord.normalized())).normalized()
    hinge = chord.normalized().cross(below)
    AROUND, UP = math.atan2(chord.y, chord.x), math.asin(chord.z / chord.length)

    def arc(k):
        """The rope, each part turned by k less than the one before it: the turns, and where its end is."""
        spins = [Quaternion(hinge, k * (1.5 - i)) for i in range(4)]
        return spins, sum((q @ p for q, p in zip(spins, parts)), V((0, 0, 0)))
    tight = max((float(k) for k in np.linspace(-0.3, 0.3, 121)), key=lambda k: arc(k)[1].length)
    LONG = arc(tight)[1].length

    def fly(pose, up=0.0, around=0.0, slack=0.0, lean=(0, 0, 0), to=None):
        """up, around: degrees on the rope, away from where he hangs at rest. slack: metres that the rope is not tight. lean: how he turns round his knot.
        to: a place for the knot instead, as far as the rope lets him. The brick has to stand where it stands before."""
        foot = pose.world("rope1").translation
        if to is None:
            a, e = AROUND + math.radians(around), UP + math.radians(up)
            to = foot + V((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * (LONG - slack)
        way = V(to) - foot
        low, high = tight, 1.0
        for _ in range(24):
            k = (low + high) / 2
            low, high = (k, high) if arc(k)[1].length > way.length else (low, k)
        spins, far = arc((low + high) / 2)
        whole = character._frame(way, PULL) @ character._frame(far, below).inverted()
        for i, q in enumerate(spins, 1):
            pose._set_world_turn(f"rope{i}", whole @ q @ pose.rest[f"rope{i}"].to_quaternion())
        x, y, z = (math.radians(v) for v in lean)
        spin = Quaternion((0, 0, 1), z) @ Quaternion((0, 1, 0), y) @ Quaternion((1, 0, 0), x)
        there = Matrix.Translation(foot + whole @ far + spin @ (b["hips"].head - knot)) @ (spin @ pose.rest["hips"].to_quaternion()).to_matrix().to_4x4()
        own = (pose.world("rope4") @ pose.rest["rope4"].inverted() @ pose.rest["hips"]).inverted() @ there
        pose.loc["hips"], pose.quat["hips"] = own.to_translation(), own.to_quaternion()

    def tip(pose, x=0.0, y=0.0, z=0.0, by=(0, 0, 0)):
        """Tips the brick over its lower edges, so that it never sinks into the ground."""
        edge = V((0.145 * np.sign(y), -0.072 * np.sign(x), 0))
        spin, yaw = Quaternion((0, 1, 0), math.radians(y)) @ Quaternion((1, 0, 0), math.radians(x)), Quaternion((0, 0, 1), math.radians(z))
        pose.turn("brick", x, y, z)
        pose.move("brick", *(yaw @ (edge - spin @ edge) + V(by)))

    def skin(pose, side, out=(0, 0, 0), curl=(0, 0, 0)):
        """The middle of a sail hangs between arm and leg, wherever they are. out: how far the wind pushes it, curl: how far its hem flaps."""
        held = [pose.world(n + side) @ pose.rest[n + side].inverted() for n in ("forearm", "shin")]
        one, head = "sail1" + side, b["sail1" + side].head
        spin = held[0].to_quaternion().slerp(held[1].to_quaternion(), 0.5)
        goal = (held[0] @ head + held[1] @ head) / 2 + spin @ V(out)
        pose.loc[one] = (pose.world("spine") @ pose.rest["spine"].inverted() @ pose.rest[one]).inverted() @ goal
        pose._set_world_turn(one, spin @ pose.rest[one].to_quaternion())
        pose.turn(one, *(v * 0.4 for v in curl))
        pose.turn("sail2" + side, *curl)

    def flutter(pose, t, T, wind):
        """Whatever is loose streams to the lee side: the further out, the later and the wider."""
        late, w = lambda s: wind((t - s) % T) - CALM, lambda hertz, shift=0.0: wave(t, beats(T, hertz), shift)
        for i in (1, 2, 3):
            a = (0.55 + 0.9 * max(0, late(0.1 * i) + CALM)) * 1.3 ** i
            pose.turn(f"kite{i}", y=9 * a * w(1.25, -0.15 * i) - 9 * late(0.1 * i), z=8 * a * w(0.875, 0.2 - 0.17 * i))
        a = 0.5 + late(0.1) + CALM
        for i in (1, 2):
            pose.turn(f"scarf{i}", y=10 * i * a * w(2.25, -0.2 * i) - 10 * late(0.1 * i), z=8 * i * a * w(1.75, 0.1 - 0.2 * i))
            pose.turn(f"ear{i}.R", x=5 * i * a * w(1.625, -0.15 * i), y=9 * late(0.08 * i) + 4 * i * a * w(2.125, 0.3 - 0.2 * i))
            pose.turn(f"ear{i}.L", x=6 * i * a * w(1.875, 0.4 - 0.15 * i), y=-10 * late(0.1 * i) + 5 * i * a * w(1.5, 0.1 - 0.2 * i))
        for i in (1, 2, 3):
            pose.turn(f"tongue{i}", y=(4 + 3 * i) * a * w(1.875, -0.14 * i) - 7 * late(0.07 * i), x=4 * i * a * w(1.375, 0.2 - 0.14 * i))
        pose.turn("cheek", z=7 * a * w(3.5), y=5 * a * w(2.75, 0.2) - 8 * late(0.05))
        pose.turn("fur4", y=9 * a * w(1.75, 0.15) - 8 * late(0.08), z=6 * a * w(2.25))
        pose.turn("fur3", y=8 * a * w(1.5, 0.55) - 8 * late(0.1), z=6 * a * w(2.0, 0.3))
        pose.turn("brow.L", y=8 * a * w(2.5, 0.6) - 9 * late(0.06))

    def sails(pose, t, T, wind):
        """Comes last, when arms and legs are where they belong."""
        late, w = lambda s: wind((t - s) % T) - CALM, lambda hertz, shift=0.0: wave(t, beats(T, hertz), shift)
        a = 0.45 + 0.9 * (late(0.1) + CALM)
        skin(pose, ".L", (0.03 * late(0.1), 0.05 * late(0.12) + 0.026 * a * w(1.625), 0.01 * a * w(1.25, 0.2)),
             (11 * a * w(1.625, -0.22), 8 * a * w(1.25, 0.35), 26 * late(0.16) + 17 * a * w(1.625, -0.18)))
        skin(pose, ".R", (0.045 * late(0.06), 0.05 * late(0.08) + 0.016 * a * w(1.875, 0.4), 0.0),
             (8 * a * w(1.875, 0.2), 0, -12 * late(0.1) + 9 * a * w(1.875, 0.2)))

    def hang(pose, t, T, wind, up=0.0, around=0.0, slack=0.0, lean=(0, 0, 0), to=None):
        """He hangs on the rope and is alive."""
        late, w = lambda s: wind((t - s) % T) - CALM, lambda hertz, shift=0.0: wave(t, beats(T, hertz), shift)
        force = late(0.05)
        fly(pose, up - 15 * force + 3.5 * w(0.375, 0.1) + 1.0 * w(1.875), around + 7 * w(0.25) + 2.5 * w(0.625, 0.3),
            slack + 0.035 + 0.11 * max(0, -force) - 0.05 * max(0, force),
            (lean[0] + 6 * w(0.375, 0.55), lean[1] - 24 * late(0.12) + 4 * w(0.5, 0.2) + 1.8 * (force + CALM) * w(4.5), lean[2] + 9 * w(0.25, -0.1)), to)
        breath = 0.5 + 0.5 * w(0.375, 0.3)
        pose.scale("ribs", 1 + 0.11 * breath)
        pose.scale("belly", 1.10 - 0.16 * breath)
        pose.turn("chest", x=-5 * breath, y=-6 * late(0.14))
        pose.turn("head", x=5 * w(0.375, 0.35), y=12 * late(0.16) + 5 * w(0.5, -0.05), z=6 * w(0.25, -0.3))
        pose.turn("jaw", x=-15 + 9 * w(0.375, 0.2) + 20 * late(0.1) + 2.2 * (0.6 + force) * w(6.5), y=3 * w(0.5, 0.4))
        # the windward arm holds on to the air, the other one is a flag
        pose.turn("upperarm.R", y=5 * w(0.5, 0.1) + 22 * late(0.10), z=6 * w(0.375, 0.6) - 26 * late(0.10))
        pose.turn("forearm.R", y=7 * w(0.5, -0.08) + 30 * late(0.18), z=8 * w(0.625, 0.2))
        pose.turn("hand.R", y=9 * w(0.75, -0.2) + 24 * late(0.26), x=10 * w(0.5, 0.5))
        pose.turn("upperarm.L", y=6 * w(0.625, 0.45) + 20 * late(0.12), z=7 * w(0.5, 0.7))
        pose.turn("forearm.L", y=8 * w(0.625, 0.25) + 18 * late(0.20), z=9 * w(0.75, 0.5))
        pose.turn("hand.L", y=(10 + 12 * force) * w(2.25, 0.1) + 20 * late(0.28), z=10 * w(1.5, 0.3))
        # and the legs swim behind
        pose.turn("thigh.R", y=5 * w(0.375, 0.0) - 20 * late(0.14), x=9 * w(0.625, 0.15))
        pose.turn("shin.R", y=5 * w(0.375, -0.15) - 16 * late(0.24), x=-8 + 9 * w(0.625, -0.05))
        pose.turn("foot.R", y=-12 * late(0.32), x=14 * w(0.625, -0.25))
        pose.turn("thigh.L", y=6 * w(0.5, 0.35) - 18 * late(0.16), x=10 * w(0.75, 0.55))
        pose.turn("shin.L", y=6 * w(0.5, 0.2) - 14 * late(0.26), x=-6 + 10 * w(0.75, 0.38))
        pose.turn("foot.L", y=-14 * late(0.34), x=15 * w(0.75, 0.2))
        flutter(pose, t, T, wind)

    def look(pose, big, small, third, shut=(0, 0, 0)):
        """Three eyes, and each has its own opinion. shut: how far their lids are closed, 0 to 1 and below 0 torn open, in the same order."""
        for side, way, down, slant, far in ((".L", big, shut[0], 21, 99), (".R", small, shut[1], -15, 46), (".T", third, shut[2], 21, 86)):
            pose.turn("eye" + side, **way)
            pose.turn("lid" + side, y=slant * max(0, down))
            pose.turn("lid" + side, x=far * down)
        pose.turn("low.R", x=-28 * shut[1])

    def pop(pose, out):
        """The big eye comes out a little further, and its lid with it. out in metres."""
        for name in ("eye.L", "lid.L"):
            pose.move(name, 0.2 * out, -out, 0)

    BIG = ((0.50, 4, -22), (1.15, 13, -8), (1.95, 15, -22), (2.52, -8, 8), (2.95, -4, -26), (3.7, -6, 20), (4.45, 16, -14), (5.4, -14, -6), (6.5, 6, 24),
           (7.2, 0, 0))
    SMALL = ((0.85, 8, 20), (1.30, 20, -20), (2.1, 16, 10), (2.55, -12, -6), (3.3, -4, 24), (4.9, 10, -20), (5.75, -12, 8), (7.0, 4, 18), (7.5, 0, 0))
    THIRD = ((0.3, -14, -18), (1.05, 14, 22), (1.7, 18, -24), (3.05, -14, 4), (4.0, -16, 20), (5.1, 4, -20), (6.1, 12, 16), (6.85, -8, -10), (7.7, 0, 0))

    def rest_eyes(t, T):
        """How the lids hang as a rule: the big one, the small one and the third."""
        w = lambda hertz, shift=0.0: wave(t, beats(T, hertz), shift)
        return 0.06 + 0.05 * w(0.375, 0.2), 0.14 + 0.08 * w(0.25, 0.0), 0.08

    def idle(pose, t):
        """The wind dies and he paddles for his life, then the next gust throws him to the end of the rope, and he loves it."""
        lull = hold(t, 0.9, 1.7, 2.42, 2.58)
        tip(pose, y=8 * hold(t, 2.60, 2.72, 2.76, 3.0) + 3 * settle(t, 3.0, 0.9, 5) + 4 * jerk(t, 6.42, 0.3))
        hang(pose, t, 8, gust, up=-3 * lull, slack=0.15 * lull, lean=(6 * lull, 8 * lull, 0))
        l, r, h = rest_eyes(t, 8)
        big, small, third = darts(t, BIG), darts(t, SMALL), darts(t, THIRD)
        big["z"] += 1.3 * wave(t, beats(8, 7.0))
        look(pose, big, small, third, (lids(l - 0.24 * lull, blink(t, 0.95, 5.1, hold=0.10)), lids(r - 0.55 * lull, blink(t, 0.62, 4.1, 4.5, 6.9)),
                                      lids(h, blink(t, 1.5, 2.9, 3.25, 6.0))))
        pop(pose, 0.016 * max(0, gust(t - 0.06) - CALM) + 0.008 * lull + 0.0015 * wave(t, beats(8, 6.0)))
        for side, shift in ((".R", 0.0), (".L", 0.42)):                                         # a dog that falls into deep water
            pose.turn("thigh" + side, x=(-8 + 34 * wave(t, 0.38, shift)) * lull)
            pose.turn("shin" + side, x=(-22 + 30 * wave(t, 0.38, shift - 0.2)) * lull)
        pose.turn("upperarm.R", y=20 * lull * wave(t, 0.33), z=14 * lull * wave(t, 0.33, 0.25))
        pose.turn("forearm.R", y=30 * lull * wave(t, 0.33, -0.17))
        pose.turn("upperarm.L", y=(22 + 18 * wave(t, 0.36, 0.4)) * lull)
        pose.turn("forearm.L", y=26 * lull * wave(t, 0.36, 0.22))
        pose.turn("head", x=8 * lull)
        pose.turn("hand.R", x=40 * jerk(t, 0.5), z=-30 * jerk(t, 0.62, 0.2))                    # and nerves that fire for no reason
        pose.turn("thigh.L", x=34 * jerk(t, 5.55, 0.2))
        pose.turn("shin.L", x=-46 * jerk(t, 5.6, 0.2))
        pose.turn("head", y=-15 * jerk(t, 7.05, 0.14) - 9 * jerk(t, 7.22, 0.14), z=12 * jerk(t, 7.05, 0.2))
        pose.turn("hand.L", x=-52 * jerk(t, 4.62, 0.13) - 38 * jerk(t, 4.80, 0.13) - 48 * jerk(t, 4.95, 0.15))
        pose.turn("ear1.L", x=34 * jerk(t, 5.92, 0.12) + 26 * jerk(t, 6.06, 0.12))
        pose.turn("cheek", y=-22 * jerk(t, 1.42, 0.12) - 16 * jerk(t, 1.56, 0.12))
        sails(pose, t, 8, gust)

    calm = lambda t: CALM

    def walk(pose, t):                                                   # stride 0.5 m
        """He swims ahead with all four until the rope catches him, and then the brick has to hop after him."""
        T, stride = 1.6, 0.5
        part = (t / T) % 1
        if part >= 0.30:                                                 # it stands, so it moves back evenly, and tips over its front edge before it goes
            tip(pose, x=13 * ease(part, 0.84, 1.0) + 3 * settle(part, 0.30, 0.25, 9), by=(0, stride * (part - 0.65), 0))
        else:
            hop = part / 0.30
            tip(pose, x=13 + 12 * math.sin(math.pi * hop) - 13 * ease(hop, 0.5, 1.0), y=9 * math.sin(math.pi * hop), z=8 * math.sin(math.tau * hop),
                by=(0, 0.35 * stride - 0.70 * stride * ease(hop, 0, 1), 0.11 * math.sin(math.pi * hop)))
        wind = lambda s: CALM + 0.22 * wave(s, T, 0.1)
        caught = ease(part, 0.84, 0.96) if part > 0.5 else 1 - ease(part, 0.0, 0.18)
        pull = wave(t, T, -0.18)
        hang(pose, t, T, wind, lean=(22 + 8 * pull - 20 * caught, -6 + 6 * wave(t, T, 0.3), -14 + 9 * wave(t, T, 0.05)),
             to=knot + V((-0.12, -0.27 - 0.06 * pull + 0.05 * caught, -0.06 + 0.035 * wave(t, T / 2, 0.1))))
        a, c = math.tau * (part + 0.10), math.tau * (part + 0.62)
        pose.turn("upperarm.R", y=34 * math.sin(a), z=38 * math.cos(a))
        pose.turn("forearm.R", y=22 * math.sin(a - 0.7), z=26 * math.cos(a - 0.7))
        pose.turn("hand.R", z=24 * math.cos(a - 1.3))
        pose.turn("upperarm.L", y=-20 * math.sin(c), z=-30 * math.cos(c))
        pose.turn("forearm.L", y=-16 * math.sin(c - 0.8), z=-22 * math.cos(c - 0.8))
        for side, shift in ((".R", 0.0), (".L", 0.43)):
            pose.turn("thigh" + side, x=-12 + 26 * wave(t, T / 2, shift) - 22 * caught)
            pose.turn("shin" + side, x=-14 + 24 * wave(t, T / 2, shift - 0.16))
            pose.turn("foot" + side, x=20 * wave(t, T / 2, shift - 0.3))
        pose.turn("head", x=-16 + 5 * pull + 20 * caught, z=8 * wave(t, T, 0.3))
        pose.turn("jaw", x=14 * caught)
        look(pose, {"x": 4, "z": -6}, {"x": 10 * pull, "z": -10}, {"x": -12, "z": 18 * pull},
             (0.05 - 0.22 * caught, 0.25 + 0.3 * max(0, pull), lids(0.1, blink(t, 0.7))))
        pop(pose, 0.016 * caught)
        sails(pose, t, T, wind)

    def talk(pose, t):
        """Shouts against the wind, and the wind answers."""
        T = 4
        wind = lambda s: CALM + 0.35 * hold(s % T, 2.55, 2.7, 2.9, 3.5)
        word, blown = min(1.0, 1.6 * babble(t, T)), hold(t, 2.55, 2.68, 2.95, 3.3)
        hang(pose, t, T, wind, up=-6, around=-16 + 6 * wave(t, 2, 0.1), lean=(12 + 6 * wave(t, 4 / 3), 4, 6 + 6 * wave(t, 2, 0.2)))
        pose.turn("jaw", x=(-20 + 46 * word) * (1 - blown) + 24 * blown, z=5 * wave(t, 4 / 3) * word)
        pose.turn("head", x=-8 * word + 5 * wave(t, 4 / 3, 0.2) - 16 * blown, y=8 * wave(t, 2, 0.35), z=7 * wave(t, 4 / 3, 0.6))
        pose.scale("cheek", 1 + 0.16 * word + 0.45 * blown)
        pose.turn("upperarm.R", y=24 * wave(t, 2, 0.05) * (1 - blown), z=18 + 16 * wave(t, 4 / 3, 0.3))
        pose.turn("forearm.R", y=30 * wave(t, 2, -0.08) * (1 - blown), z=20 * wave(t, 4 / 3, 0.15))
        pose.turn("hand.R", y=36 * wave(t, 1, 0.0), x=20 * wave(t, 2, 0.4))
        pose.turn("upperarm.L", z=-14 * wave(t, 4 / 3, 0.55))
        pose.turn("brow.L", y=-14 * word)
        big = darts(t, ((0.5, 2, -10), (1.6, -6, 4), (2.6, -20, 20), (3.3, 0, 0)))
        look(pose, big, darts(t, ((0.8, 6, 6), (2.0, -6, -14), (2.65, 10, 24), (3.4, 0, 0))),
             darts(t, ((0.3, -12, 16), (1.2, 8, -20), (2.3, -14, -6), (3.6, 0, 0))),
             (lids(0.05 - 0.10 * word - 0.2 * blown, blink(t, 2.05)), lids(0.16, max(0.9 * blown, blink(t, 0.95))), lids(0.08, blink(t, 1.5, 3.1))))
        pop(pose, 0.004 * word + 0.014 * blown)
        sails(pose, t, T, wind)

    def greet(pose, t):
        """Dives down to whoever comes and waves with all he has. The brick nods too."""
        T = 2.8
        near_, waves = hold(t, 0.15, 0.65, 1.9, 2.7), hold(t, 0.45, 0.65, 1.7, 2.1)
        tip(pose, x=16 * hold(t, 1.0, 1.15, 1.3, 1.45) + 9 * hold(t, 1.5, 1.6, 1.65, 1.8) + 3 * settle(t, 1.45, 0.05, 9))
        wind = lambda s: CALM - 0.2 * hold(s, 0.0, 0.3, 0.4, 0.6)
        hang(pose, t, T, wind, up=-9 * near_ + 6 * jerk(t, 0.02, 0.35), around=-46 * near_,
             lean=(20 * near_, 10 * near_, 16 * near_ + 8 * waves * wave(t, 0.5)))
        shake = waves * wave(t, 0.34)
        pose.turn("upperarm.R", y=-16 * waves + 9 * shake, z=12 * waves)
        pose.turn("forearm.R", y=28 * waves + 32 * waves * wave(t, 0.34, -0.12), z=10 * waves)
        pose.turn("hand.R", y=40 * waves * wave(t, 0.34, -0.3))
        pose.turn("head", x=-10 * near_, y=9 * near_ + 10 * near_ * wave(t, 0.7), z=-14 * near_)
        pose.turn("jaw", x=16 * waves * (0.5 + 0.5 * wave(t, 0.35)))
        for side, shift in ((".R", 0), (".L", 0.4)):
            pose.turn("thigh" + side, x=22 * waves * wave(t, 0.5, shift))
            pose.turn("shin" + side, x=26 * waves * wave(t, 0.5, shift - 0.15))
        l, r, h = rest_eyes(0, 8)
        look(pose, {"x": 6 * near_, "z": -10 * near_}, {"x": 4 * near_, "z": 8 * near_}, {"x": 20 * near_, "z": -6 * near_},
             (lids(l - 0.26 * near_, blink(t, 1.9)), lids(r - 0.45 * near_, blink(t, 0.1, 2.3)), lids(h - 0.2 * near_, blink(t, 0.75, 1.3))))
        pop(pose, 0.010 * near_)
        sails(pose, t, T, wind)

    def hit(pose, t):
        """Knocked back to the end of the rope, where it catches him."""
        T = 1.0
        knock, after = ease(t, 0.0, 0.07) * (1 - ease(t, 0.16, 0.62)), ease(t, 0.04, 0.15) * (1 - ease(t, 0.24, 0.8))
        tip(pose, x=-13 * hold(t, 0.06, 0.13, 0.15, 0.30) + 3 * settle(t, 0.30, 0.5, 6), y=9 * hold(t, 0.06, 0.13, 0.15, 0.30))
        hang(pose, t, T, calm, up=14 * knock - 12 * after, around=34 * knock + 4 * settle(t, 0.5, 0.5, 2),
             slack=0.08 * ease(t, 0.2, 0.35) * (1 - ease(t, 0.4, 0.9)),
             lean=(-52 * knock + 22 * after, 14 * knock, 24 * after))
        pose.turn("head", x=-26 * knock + 30 * after, z=-22 * after)
        pose.turn("jaw", x=24 * knock - 10 * after)
        for name, x, z in (("upperarm.R", 20, 46), ("forearm.R", 10, 40), ("upperarm.L", 44, -24), ("forearm.L", 40, -26)):
            pose.turn(name, x=x * after, z=z * after)
        for name, x in (("thigh.R", -46), ("shin.R", 34), ("thigh.L", -34), ("shin.L", 40), ("foot.R", -20), ("foot.L", 26)):
            pose.turn(name, x=x * after)
        for i in (1, 2, 3):
            pose.turn(f"kite{i}", z=-26 * after, y=14 * knock)
        l, r, h = rest_eyes(0, 8)
        look(pose, {"x": -8 * after, "z": 12 * settle(t, 0.05, 0.9, 7)}, {"x": 0, "z": 0}, {"x": 20 * settle(t, 0.05, 0.9, 5, 0.2), "z": 0},
             (l - 0.35 * after, lids(r, hold(t, 0.0, 0.04, 0.4, 0.6)), lids(h, hold(t, 0.02, 0.06, 0.5, 0.7))))
        pop(pose, 0.030 * after)
        sails(pose, t, T, calm)

    def trick(pose, t):
        """Over the top of his own brick, and there he hangs upside down for a moment, right above its smile. Then his eyes go on without him."""
        T, TOP = 4.8, 98 - math.degrees(UP)
        ready, speed = hold(t, 0.05, 0.45, 0.52, 0.72), hold(t, 0.58, 0.85, 1.30, 1.55) + hold(t, 2.40, 2.60, 2.90, 3.20)
        there, home = ease(t, 0.55, 1.42), ease(t, 2.38, 3.18)
        over, stands = there - home, hold(t, 1.40, 1.55, 2.32, 2.45)                             # stands: upside down, and nothing moves
        beyond = 24 * hold(t, 0.95, 1.22, 1.26, 1.58) - 16 * hold(t, 2.85, 3.14, 3.18, 3.55)
        dizzy, shake = hold(t, 3.08, 3.35, 4.00, 4.22), hold(t, 4.02, 4.10, 4.32, 4.50)
        hello, wobble = hold(t, 1.62, 1.76, 2.20, 2.34), 5 * hold(t, 3.15, 3.3, 3.9, 4.4)
        tip(pose, x=wobble * wave(t, 0.42) - 7 * stands,
            y=9 * ready - 12 * hold(t, 0.9, 1.15, 1.25, 1.5) + 11 * hold(t, 2.8, 3.0, 3.1, 3.4) + wobble * wave(t, 0.42, 0.25))
        hang(pose, t, T, calm, up=-9 * ready + TOP * over + beyond, around=5 * settle(t, 3.18, 0.9, 1.6),
             slack=0.10 * ready - 0.03 * speed + 0.05 * stands * (0.5 - 0.5 * wave(t, 1.6)),
             lean=(8 * ready - 10 * stands + 14 * dizzy * wave(t, 0.9),
                   22 * ready - 180 * (there + home) + 26 * settle(t, 1.42, 0.7, 1.9) + 24 * settle(t, 3.18, 1.1, 1.5),
                   14 * ready + 12 * dizzy * wave(t, 0.9, 0.25)))
        pose.turn("head", x=10 * ready - 12 * speed - 16 * stands + 18 * dizzy * wave(t, 0.75, 0.1),
                  y=-12 * ready + 18 * dizzy * wave(t, 0.75, 0.35) + 9 * hello,
                  z=14 * ready + 30 * shake * wave(t, 0.17))
        pose.turn("jaw", x=-10 * ready + 22 * speed - 8 * stands + 16 * hello + 10 * dizzy - 16 * shake)
        # both arms up and away while he flies, and one of them says hello from up there
        pose.turn("upperarm.R", y=-24 * ready - 16 * speed - 22 * stands, z=22 * ready - 14 * speed)
        pose.turn("forearm.R", y=-30 * ready - 20 * speed - 26 * stands + 16 * dizzy * wave(t, 0.9, 0.1), z=14 * shake * wave(t, 0.17, -0.2))
        pose.turn("hand.R", y=-20 * stands + 20 * dizzy * wave(t, 0.9, -0.05))
        pose.turn("upperarm.L", y=12 * ready + 20 * speed + 26 * stands, z=-18 * ready + 12 * speed)
        pose.turn("forearm.L", y=16 * speed + 20 * stands + 30 * hello * wave(t, 0.29) + 16 * dizzy * wave(t, 0.9, 0.3), z=14 * shake * wave(t, 0.17, 0.3))
        pose.turn("hand.L", y=34 * hello * wave(t, 0.29, -0.18))
        for side, k in ((".R", 1.0), (".L", 0.7)):
            pose.turn("thigh" + side, x=34 * ready * k - 26 * speed + 20 * stands * k + 12 * dizzy * wave(t, 0.9, 0.35 * k),
                      y=(-12 if side == ".R" else 12) * stands)
            pose.turn("shin" + side, x=-54 * ready * k - 18 * speed - 46 * stands * k + 16 * dizzy * wave(t, 0.9, 0.3 * k - 0.15))
        # all that is loose falls down, and down is where his head is
        drop = hold(t, 1.20, 1.60, 2.36, 2.62)
        for i, (kite, lick) in enumerate(((52, 34), (26, 30), (12, 22)), 1):
            pose.turn(f"kite{i}", y=-kite * drop - 8 * speed)
            pose.turn(f"tongue{i}", y=-lick * drop + 6 * drop * wave(t, 0.8, -0.1 * i))
        for i in (1, 2):
            pose.turn(f"scarf{i}", y=-38 * drop)
            pose.turn(f"ear{i}.L", y=-20 * drop)
        spin, (l, r, h) = math.tau * (t - 3.05), rest_eyes(0, 8)
        at_brick, at_you = hold(t, 1.46, 1.52, 1.80, 1.85), hold(t, 1.82, 1.87, 2.36, 2.41)
        look(pose, {"x": 18 * dizzy * math.sin(spin * 1.9) + 16 * ready - 22 * at_brick - 6 * at_you, "z": 18 * dizzy * math.cos(spin * 1.9) - 20 * ready},
             {"x": 20 * dizzy * math.sin(-spin * 2.6) + 16 * ready - 22 * at_brick, "z": 20 * dizzy * math.cos(spin * 2.6) - 16 * ready},
             {"x": 22 * dizzy * math.sin(spin * 3.2 + 1) - 18 * at_brick, "z": 22 * dizzy * math.cos(spin * 3.2 + 1)},
             (lids(l - 0.28 * speed - 0.20 * at_you + 0.20 * dizzy, hold(t, 4.02, 4.08, 4.34, 4.44) + blink(t, 1.84)),
              lids(r - 0.55 * speed + 0.30 * ready - 0.3 * at_you, hold(t, 4.00, 4.06, 4.38, 4.50)),
              lids(h, max(0.85 * speed, hold(t, 4.06, 4.12, 4.46, 4.6)))))
        pop(pose, 0.014 * speed + 0.016 * at_you + 0.012 * dizzy)
        sails(pose, t, T, calm)

    return {"idle": Clip(8, idle), "walk": Clip(1.6, walk), "talk": Clip(4, talk), "greet": Clip(2.8, greet, False), "hit": Clip(1.0, hit, False),
            "trick": Clip(4.8, trick, False)}
