"""How Gloopert moves: he melts like all Dribblings, and on top of it he is a salesman who looks at his customers with the eye in his hand.
The hand carries it about like a lamp, his own eye has a mind of its own, and the free hand waves people nearer, one finger after the other."""
from all_dribblings import *


def jumps(t, *stops):
    """For eyes: they stay where they are, and get to the next place within 0.05 s. stops: (second, (degrees to his left, degrees up))."""
    out = stops[0][1]
    for when, goal in stops[1:]:
        k = ease(t, when, when + 0.05)
        out = tuple(x + (y - x) * k for x, y in zip(out, goal))
    return out


def drift(t, seconds, shift=0.0):
    """wave(), but nothing at the beginning, so that idle starts like the clips that play once."""
    return wave(t, seconds, shift) - wave(0, seconds, shift)


def twitches(t, *moments, up=0.05, down=0.12):
    return max(pulse(t, m, up, down) for m in moments)


def bow(pose, x=0.0, y=0.0, z=0.0, shares=(0.14, 0.18, 0.22, 0.24, 0.22)):
    """Bends the whole candle by so many degrees, most of it further up."""
    for i, k in enumerate(shares, 1):
        pose.turn(f"body{i}", x=x * k, y=y * k, z=z * k)


def arm(pose, side, by=(0, 0, 0), tilt=(0, 0, 0), shoulder=(0, 0, 0), follow=0.0):
    """Takes a wrist so many metres away from its place and tilts the hand. Where the arm is too short, it grows.
    follow: 0 the hand stays where it is, whatever the body does, 1 it goes along."""
    first, second, third, hand = bones = [n + side for n in ("arm1", "arm2", "arm3", "hand")]
    for n in bones:
        pose.quat[n], pose.loc[n] = Quaternion(), V((0, 0, 0))
    pose.turn(first, *shoulder)
    rest = pose.bones[hand].head
    goal = rest + V(by) + (carried(pose, pose.bones[first].parent, rest) - rest) * follow
    start = stand(pose, second).translation
    way, most = goal - start, 0.97 * sum((pose.bones[n].tail - pose.bones[n].head).length for n in (second, third))
    gap = way.normalized() * max(0.0, way.length - most) / 3
    place(pose, second, start + gap)
    pose.reach(second, third, goal - gap * 2, (-0.2 if side == ".R" else 0.1, 0.25, -1))
    place(pose, third, stand(pose, third).translation + gap)
    place(pose, hand, goal)
    pose.aim(hand, *tilt)


def fingers(pose, t, curled, speed=1.0, roll=0.0, spread=0.0):
    """Curls the fingers of the free hand by degrees. roll: how much they drum, one after the other, in rounds of speed seconds."""
    for n in ["thumb.R"] + [f"{part}{i}.R" for part in ("finger", "tip") for i in range(1, 5)]:
        pose.quat[n] = Quaternion()
    for i in range(1, 5):
        beat = roll * (0.5 + 0.5 * wave(t, speed, -0.13 * i))
        pose.bend(f"finger{i}.R", -curled - 30 * beat, side=4 * spread * (i - 2.5))
        pose.bend(f"tip{i}.R", -1.1 * curled - 42 * beat)
    pose.bend("thumb.R", -0.5 * curled - 14 * roll * (0.5 + 0.5 * wave(t, speed, -0.05)))


class Gloopert(Melting):
    """What all Dribblings do, with a salesman on top."""

    def __init__(self, who):
        super().__init__(who, seed=7, arms="", waves=".R")
        self.at, self.socket = V(who.bones["held"].head), V(who.bones["socket"].head)           # the eye in his hand, and where it came from

    # ------------------------------------------------------------ his own things

    def things(self, pose, t, seconds, k=1.0):
        """Brain, blisters, bucket, tie: whatever hangs on him or throbs in him."""
        part = (t / seconds * max(1, round(seconds / 0.9))) % 1
        pose.scale("brain", 1 + 0.10 * (math.exp(-((part - 0.10) / 0.07) ** 2) + 0.7 * math.exp(-((part - 0.34) / 0.08) ** 2)))
        for i in range(1, 7):
            pose.scale(f"boil{i}", 1.06 + 0.16 * wave(t, seconds / max(1, round(seconds / (1.7 + 0.37 * i))), 0.29 * i))
        slow = seconds / max(1, round(seconds / 2.7))
        pose.turn("bucket", x=2.0 * k * wave(t, slow, 0.1), y=2.6 * k * wave(t, slow, -0.14))
        pose.turn("handle", x=7 * k * wave(t, slow / 2, 0.2))
        for i, name in enumerate(("tie1", "tie2")):
            pose.turn(name, x=k * (3 + 4 * i) * wave(t, slow, -0.1 - 0.12 * i), y=k * (3 + 5 * i) * wave(t, slow, 0.2 - 0.12 * i))

    def sleeves(self, pose):
        """Their ends lie on the puddle. Where it goes too far away, they are pulled along, and never quite straight."""
        for name, lobe in (("sleeveR", "lobe4"), ("sleeveL", "lobe1")):
            upper, lower = pose.bones[name + "1"], pose.bones[name + "2"]
            start, most = stand(pose, name + "1").translation, (upper.tail - upper.head).length + (lower.tail - lower.head).length
            way = carried(pose, lobe, lower.tail) - start
            far = way.length / most
            far = far if far < 0.85 else 0.85 + 0.13 * (1 - math.exp((0.85 - far) / 0.13))
            pose.reach(name + "1", name + "2", start + way.normalized() * far * most, (0, 0.2, 1))

    def hand(self, pose, by, gaze, tilt=(0, 0, 0), shoulder=(0, 0, 0), swing=(0, 0, 0), at=None, shut_=0.0):
        """The hand with the eye: by metres away from its place. gaze: degrees to his left and up, whatever the hand does.
        swing: metres for the middle of the nerve. shut_: degrees for its lid. at: a function that says where the eye is when it is not in the hand,
        it gets the place where the hand would hold it."""
        arm(pose, ".L", by, tilt, shoulder, follow=0.25)
        if at:
            place(pose, "held", at(stand(pose, "held").translation))
        pose.quat["lid.L"] = Quaternion()
        pose.aim("eye.L", x=-gaze[1], z=gaze[0])
        pose.turn("lid.L", x=shut_ - 0.6 * gaze[1])
        pull = (carried(pose, "face", self.socket) - self.socket + stand(pose, "held").translation - self.at) / 2
        place(pose, "nerve", pose.bones["nerve"].head + pull + V(swing))

    def own_eye(self, pose, gaze, shut_=0.0, limp=0.0):
        """The eye in his face. limp: how much the lid over the empty socket tries to blink as well."""
        pose.quat["eye.R"], pose.quat["lid.R"] = Quaternion(), Quaternion()
        look(pose, "eye.R", *gaze)
        shut(pose, "lid.R", shut_)
        pose.move("socket", z=-0.040 * limp)

    def mouth(self, pose, right=(0, 0), left=(0, 0)):
        """Pulls the corners of the mouth outwards and up, in metres."""
        pose.move("corner.R", x=-right[0], z=right[1])
        pose.move("corner.L", x=left[0], z=left[1])

    # --------------------------------------------------------------- the clips

    def idle(self, pose, t):
        """The eye looks round for customers, finds one, and the hand says: nearer. Then it looks at its own face, which hiccups, and gets a fright."""
        super().idle(pose, t)
        self.things(pose, t, 8)
        by = keys(t, (1.15, (0, 0, 0)), (1.45, (0.07, 0.02, 0.03)), (2.70, (0.08, 0.02, 0.02)), (3.00, (-0.02, -0.08, 0.10)), (4.15, (-0.03, -0.09, 0.08)),
                  (4.50, (-0.15, -0.06, -0.06)), (5.20, (-0.16, -0.05, -0.02)), (5.32, (0.06, -0.01, 0.07)), (6.30, (0.03, -0.04, 0.04)), (7.50, (0, 0, 0)))
        gaze = jumps(t, (0.0, (0, 0)), (1.05, (38, 0)), (1.75, (52, 6)), (2.25, (30, -8)),                     # round about
                     (2.72, (-4, -24)), (3.45, (-14, -30)), (3.90, (2, -20)),                                  # down at the customer
                     (4.28, (-76, -14)), (4.72, (-72, -2)), (5.02, (-66, 12)), (5.27, (-58, 20)),              # at his own face
                     (5.62, (6, -8)), (6.10, (-12, 0)), (6.60, (8, 4)), (7.25, (0, 0)))
        tilt = keys(t, (1.20, (0, 0, 0)), (1.50, (0, 6, 22)), (2.70, (0, 6, 20)), (3.05, (-16, 0, 0)), (4.15, (-14, 0, 0)),
                    (4.50, (0, -6, -42)), (5.20, (0, -6, -40)), (5.34, (-12, 8, -14)), (6.40, (-4, 0, 2)), (7.50, (0, 0, 0)))
        self.hand(pose, V(by) + V((0.008 * drift(t, 4), 0.006 * drift(t, 8 / 3), 0.010 * drift(t, 2, 0.2))), gaze, tilt,
                  swing=(0.010 * drift(t, 2, 0.1), 0.006 * drift(t, 8 / 3), 0.012 * drift(t, 2, 0.35) + 0.05 * ring(t, 5.25, 0.4, 0.4)),
                  shut_=80 * blink(t, 2.45, 5.85, 6.05) - 26 * hold(t, 5.22, 5.27, 5.5, 5.8))
        half = twitches(t, 3.55, 3.78, 6.30)                                                     # the corner of his mouth, and the lid above it
        gaze = jumps(t, (0.0, (0, 0)), (0.62, (-14, -4)), (1.35, (10, 6)), (2.10, (0, 0)), (3.30, (16, -6)), (4.55, (40, 4)), (5.95, (0, 0)),
                     (7.10, (-12, -8)), (7.60, (0, 0)))
        self.own_eye(pose, gaze, 80 * blink(t, 0.95, 4.90, 6.90, 7.16) + 30 * half, blink(t, 1.02, 4.97, 6.97, shut=0.08, hold=0.10))
        self.mouth(pose, (0.018 * half, 0.026 * half))
        near_ = hold(t, 2.9, 3.1, 4.0, 4.4)                                                      # "come closer"
        arm(pose, ".R", (0.02 * drift(t, 8) + 0.02 * near_, 0.015 * drift(t, 4, 0.3) - 0.08 * near_, 0.02 * drift(t, 8, 0.2) + 0.10 * near_),
            (-10 * near_, 0, 6 * drift(t, 8)), follow=0.8)
        fingers(pose, t, 12 + 6 * drift(t, 8, 0.3), 0.5, 1.2 * near_ + 0.45 * hold(t, 6.2, 6.5, 7.3, 7.8))
        self.sleeves(pose)

    def walk(self, pose, t):
        """The eye goes ahead like a lantern and hardly moves, and everything below it slops about."""
        # stride 0.50 m
        super().walk(pose, t)
        whole = self.pace
        self.things(pose, t, whole, 2.0)
        self.hand(pose, (-0.05 + 0.010 * wave(t, whole, 0.2), -0.13 + 0.015 * wave(t, whole, 0.5), 0.03 + 0.012 * wave(t, whole / 2, 0.1)),
                  (4 * wave(t, whole, 0.3), -6 + 2 * wave(t, whole, 0.1)), (-4 + 3 * wave(t, whole, 0.1), 3 * wave(t, whole, 0.35), 0),
                  swing=(0.03 * wave(t, whole, 0.1), 0.02 * wave(t, whole, 0.3), 0.025 * wave(t, whole / 2)))
        arm(pose, ".R", (-0.02 + 0.05 * wave(t, whole, 0.1), 0.10 + 0.17 * wave(t, whole, 0.32), 0.03 + 0.05 * wave(t, whole, 0.07)),
            (10 * wave(t, whole, 0.25), 8 * wave(t, whole, 0.4), -10 + 12 * wave(t, whole, 0.3)), follow=0.6)
        fingers(pose, t, 18 + 12 * wave(t, whole, 0.1), whole, 0.5)
        self.own_eye(pose, (8 * wave(t, whole, 0.1), -5 * wave(t, whole / 2, 0.3)), 80 * blink(t, 0.68 * whole) + 12 + 12 * wave(t, whole, 0.6))
        self.mouth(pose, (0.0, 0.010 * wave(t, whole / 2, 0.2)), (0.0, 0.012 * wave(t, whole / 2, 0.45)))
        self.sleeves(pose)

    def talk(self, pose, t):
        """This much, he says! Then he makes sure that nobody listens, rubs his fingers, and holds the eye under the nose of the customer."""
        super().talk(pose, t)
        self.things(pose, t, 4, 1.3)
        word, much, sly, near_ = babble(t), hold(t, 0.20, 0.45, 1.05, 1.35), hold(t, 1.35, 1.55, 2.15, 2.35), hold(t, 2.35, 2.65, 3.30, 3.80)
        beat = twitches(t, 0.45, 0.85, 2.62, 2.98, 3.30, up=0.08, down=0.20)                     # the words that count
        bow(pose, x=5 * beat - 5 * much + 9 * near_, y=-9 * much + 5 * sly - 3 * near_, z=6 * much - 9 * sly + 4 * near_)
        gaze = jumps(t, (0.0, (0, 0)), (0.42, (-10, -8)), (0.95, (0, 4)), (1.42, (64, 0)), (1.84, (-52, 4)), (2.30, (0, 0)), (2.75, (-12, -16)),
                     (3.10, (4, 8)),
                     (3.65, (0, 0)))
        over = V((0, 4, 26)) * hold(t, 1.38, 1.5, 1.8, 1.92) + V((0, -4, -28)) * hold(t, 1.8, 1.92, 2.2, 2.35)   # over the one shoulder, over the other
        self.hand(pose, V((0.07, 0.00, 0.11)) * much + V((0.02, 0.02, -0.10)) * sly + V((-0.20, -0.34, 0.00)) * near_ + V((0, -0.05, -0.05)) * beat, gaze,
                  V((-6, 0, -6)) * much + over + V((-12, 0, -6)) * near_, swing=(0, 0.02 * beat, 0.03 * beat),
                  shut_=80 * blink(t, 1.20, 3.50) + 30 * sly - 20 * near_)
        gaze = jumps(t, (0.0, (0, 0)), (0.50, (12, -4)), (1.10, (0, 0)), (1.46, (-32, 0)), (1.90, (34, -2)), (2.36, (0, 0)), (2.80, (10, 6)), (3.70, (0, 0)))
        self.own_eye(pose, gaze, 80 * blink(t, 0.62, 2.48, 3.15) + 34 * sly - 14 * beat, blink(t, 0.70, 2.55, shut=0.08, hold=0.10))
        self.mouth(pose, (0.020 * word, 0.022 * beat + 0.006 * word + 0.02 * sly), (0.012 * word, 0.022 * word * wave(t, 4 / 3) - 0.01 * sly))
        arm(pose, ".R", V((-0.17, -0.02, 0.38)) * much + V((0.16, -0.12, 0.10)) * sly + V((0.05, -0.20, 0.24)) * near_ + V((0, -0.02, 0.06)) * beat
            + V((0.02 * wave(t, 4, 0.1), 0.02 * wave(t, 2), 0)), (-14 * much - 20 * sly - 16 * near_, 14 * much, -16 * much + 20 * sly), follow=0.7)
        fingers(pose, t, 5 - 14 * much + 34 * sly + 6 * near_, 0.25 if 1.2 < t < 2.36 else 0.4, 0.5 * sly + near_, 2.4 * much)
        self.sleeves(pose)

    def still(self, pose, t, seconds):
        """The first moment of idle, in which only bucket, tie and brain go on. The clips that play once begin and end with it."""
        self.rest(pose)
        quiet = hold(t, 0.0, 0.3, seconds - 0.4, seconds)
        pose.turn("bucket", x=3 * quiet * wave(t, 1.3), y=2 * quiet * wave(t, 1.3, 0.3))
        pose.turn("handle", x=10 * quiet * wave(t, 1.3, -0.2))
        for i, name in enumerate(("tie1", "tie2")):
            pose.turn(name, x=5 * (i + 1) * quiet * wave(t, 1.3, -0.15 * i))
        part = (t / 0.65) % 1
        grow(pose, "brain", 1 + 0.10 * quiet * (math.exp(-((part - 0.15) / 0.08) ** 2) + 0.7 * math.exp(-((part - 0.45) / 0.09) ** 2)))

    def greet(self, pose, t):
        """The eye swoops at the customer and looks them over, and the fingers say: nearer, nearer. At the end a wink, with the wrong eye first."""
        self.still(pose, t, 2.8)
        back, close = hold(t, 0.0, 0.22, 0.26, 0.5), hold(t, 0.28, 0.58, 1.95, 2.6)
        bow(pose, x=-10 * back + 16 * close + 2.5 * ring(t, 0.55, 0.45, 0.28), y=7 * back - 9 * close, z=6 * close)
        scan = keys(t, (0.45, (0, 0, 0)), (0.75, (-0.02, 0, -0.24)), (0.95, (-0.02, 0, -0.24)), (1.35, (0.05, 0, 0.14)), (1.95, (0.02, 0.02, 0.10)),
                    (2.45, (0, 0, 0)))
        self.hand(pose, V((0.06, 0.10, 0.12)) * back + V((-0.24, -0.44, 0.02)) * close + V((0, 0.05, 0.03)) * ring(t, 0.55, 0.42, 0.25) + V(scan),
                  jumps(t, (0.0, (0, 0)), (0.20, (-10, 6)), (0.55, (-14, -30)), (0.98, (-18, -8)), (1.22, (-14, 14)), (1.50, (-12, 0)), (2.10, (0, 0))),
                  V((-10, 0, 0)) * back + V((-14, -4, -12)) * close, swing=V((0, -0.03, 0.05)) * close,
                  shut_=24 * back - 30 * close + 100 * blink(t, 1.70, hold=0.14))
        nearer = hold(t, 0.55, 0.85, 1.9, 2.35)
        arm(pose, ".R", V((0.02, -0.24, 0.30)) * nearer + V((-0.08, 0.05, 0.06)) * back, (-26 * nearer, 0, 16 * nearer), follow=0.8)
        fingers(pose, t, 12 + 14 * nearer, 0.44, 1.5 * nearer)
        pose.turn("jaw", x=13 * hold(t, 0.35, 0.6, 1.0, 1.3) + 4 * nearer * wave(t, 0.33))
        self.mouth(pose, V((0.022, 0.034)) * hold(t, 0.9, 1.15, 2.1, 2.6), V((0.016, 0.026)) * hold(t, 1.0, 1.25, 2.1, 2.6))
        self.own_eye(pose, (6 * close, 4 * close), 80 * blink(t, 1.30, 1.56) - 12 * close, blink(t, 1.38, shut=0.08, hold=0.10))
        self.sleeves(pose)

    def hit(self, pose, t):
        """The blow squashes him like the others, and the eye jumps out of the hand and lands in it again."""
        super().hit(pose, t)
        self.things(pose, 0, 8)
        blow, calm = ease(t, 0.0, 0.06) * (1 - ease(t, 0.14, 0.8)), 1 - ease(t, 0.6, 0.9)
        hop = math.sin(math.pi * min(1.0, max(0.0, (t - 0.05) / 0.48)))
        by = V((0.05, 0.10, -0.10)) * blow
        self.hand(pose, by, (30 * ring(t, 0.05, 0.14, 0.2) * calm, 50 * hop * wave(t, 0.3)), (22 * blow, 10 * blow, 0), swing=V((0, 0, 0.16)) * hop,
                  at=lambda there: there + V((-0.03, -0.05, 0.27)) * hop, shut_=-26 * hop)
        pose.scale("cup.L", 1 + 0.35 * hop, 1, 1 + 0.35 * hop)
        arm(pose, ".R", V((-0.14, 0.10, 0.20)) * blow, (-30 * blow, -20 * blow, -20 * blow), follow=0.8)
        fingers(pose, t, 12 - 34 * blow, spread=3 * blow)
        self.own_eye(pose, (-20 * blow, 14 * blow), 80 * hold(t, 0.0, 0.05, 0.22, 0.45))
        pose.turn("bucket", x=-16 * blow + 10 * ring(t, 0.16, 0.3, 0.22) * calm)
        pose.turn("tie1", x=-30 * blow + 16 * ring(t, 0.2, 0.34, 0.2) * calm)
        grow(pose, "brain", 1 + 0.28 * blow)
        self.sleeves(pose)

    def trick(self, pose, t):
        """He offers the eye. It slips, it falls down to the puddle, he catches it just before it gets there, and grins as if he had meant to."""
        self.still(pose, t, 4.6)
        slips, falls, caught = 0.60, 0.86, 1.29                                                  # seconds
        offer, show = hold(t, 0.05, 0.50, 0.95, 1.25), hold(t, 2.40, 2.78, 3.70, 4.45)
        down = ease(t, falls + 0.07, caught) * (1 - ease(t, 1.95, 2.55))
        low = V((-0.069, -0.201, -0.851))                                                        # from the rest pose to where he catches it
        ahead, proud = V((-0.06, -0.17, 0.03)), V((0.02, -0.14, 0.16))
        by = ahead * offer * (1 - down) + low * down + proud * show + V((0, 0, -0.05)) * ring(t, caught, 0.4, 0.17)
        by += V((0.006, 0, 0.008)) * wave(t, 0.11) * hold(t, 1.4, 1.5, 1.8, 2.0)                 # his hand shakes
        shock, flail = hold(t, 0.62, 0.72, 1.7, 2.2), hold(t, 0.72, 0.95, 1.3, 1.9)
        yank = hold(t, 1.10, caught, caught + 0.05, 1.9) + 0.4 * ring(t, caught, 0.4, 0.25) * (1 - ease(t, 2.3, 2.7))      # the nerve pulls at his face
        chuckle = hold(t, 2.85, 3.0, 3.6, 3.9) * wave(t, 0.23)
        bow(pose, x=6 * offer + 15 * down - 5 * show + 2.0 * chuckle, y=12 * down - 7 * show, z=8 * down - 4 * show)
        pose.move("face", x=0.030 * yank, y=-0.015 * yank, z=-0.055 * yank)
        pose.turn("face", y=5 * yank - 5 * show)
        part = min(1.0, max(0.0, (t - falls) / (caught - falls)))
        way = low - ahead
        fall = self.at + ahead + V((way.x * part, way.y * part, way.z * part * part))
        loose = ease(t, falls - 0.06, falls + 0.10) * (1 - ease(t, caught - 0.06, caught))
        dizzy = hold(t, caught + 0.1, caught + 0.25, 2.3, 2.7)
        gaze = jumps(t, (0.0, (0, 0)), (slips, (0, -34)), (0.80, (16, -48)), (caught, (0, 20)), (2.70, (0, 0)))
        spin = 520 * part if t < caught else 0.0
        self.hand(pose, by, (gaze[0] + 30 * dizzy * wave(t, 0.42), gaze[1] - spin + 24 * dizzy * wave(t, 0.42, 0.25)),
                  V((-8, 0, 0)) * offer + V((58, 14, 0)) * ease(t, slips, 0.88) * (1 - ease(t, 0.95, 1.2)) + V((-10, 0, -8)) * show, (0, 52 * down, 0),
                  swing=V((0, -0.04, -0.03)) * offer + V((0, -0.05, 0.12)) * hold(t, 0.95, 1.2, 1.4, 2.2), at=lambda there: there.lerp(fall, loose),
                  shut_=-34 * hold(t, slips, 0.68, caught, caught + 0.05) + 85 * hold(t, caught, caught + 0.05, caught + 0.12, caught + 0.35)
                  + 30 * dizzy * (0.5 + 0.5 * wave(t, 0.3)) + 20 * show)
        open_ = 1 + 0.40 * hold(t, 0.55, 0.8, caught - 0.07, caught + 0.04)
        pose.scale("cup.L", open_, 1, open_)
        gaze = jumps(t, (0.0, (0, 0)), (0.66, (30, -18)), (0.92, (34, -30)), (1.10, (32, -42)), (2.05, (30, -20)), (2.45, (0, 0)), (3.05, (20, 8)),
                     (3.45, (0, 0)))
        self.own_eye(pose, gaze, -22 * shock + 36 * show + 80 * blink(t, 1.75) + 46 * blink(t, 3.2, hold=0.12), shock)
        pose.turn("jaw", x=24 * shock - 5 * show + 4 * chuckle + 5 * hold(t, 0.1, 0.4, 0.5, 0.6))
        self.mouth(pose, V((0.018, 0.022)) * offer - V((0.0, 0.020)) * shock + V((0.034, 0.046)) * show,
                   V((0.014, 0.018)) * offer - V((0.0, 0.016)) * shock + V((0.028, 0.036)) * show)
        arm(pose, ".R", V((-0.10, 0.06, 0.34)) * flail + V((-0.16, -0.06, 0.24)) * show + V((0.02, 0.0, 0.03)) * flail * wave(t, 0.2),
            (-40 * flail - 14 * show, -10 * flail + 14 * show, -20 * show), follow=0.8)
        fingers(pose, t, 12 - 26 * flail - 14 * show, 0.5, 0.5 * hold(t, 2.9, 3.1, 3.6, 4.1), 3.0 * flail + 2.6 * show)
        self.sleeves(pose)

    def clips(self):
        return {**super().clips(), "idle": Clip(8.0, startled(self.idle, (2.45, "face", -4, -22, 15), (self.hiccup, "face", -15, 9, 0))),
                "greet": Clip(2.8, self.greet, loop=False), "trick": Clip(4.6, self.trick, loop=False)}


def clips(who):
    return Gloopert(who).clips()
