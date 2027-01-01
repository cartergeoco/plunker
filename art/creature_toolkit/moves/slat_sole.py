"""Mr. Sole on the move: the politest man in the Crack, and nothing about it is right. He bows to the side while his eyes stay on the guest,
his six fingers drum without him, the gut turns over, and something is alive under his hat. When he lifts it, his brain lifts its own."""
from all_slats import *

FINGERS = range(1, 6)
THINGS = ("hat", "gut", "monocle", "cord", "case", "brain", "eye4", "lid4", "tiny", "stubA1", "stubA2", "stubB1", "stubB2", "low.R",
          *(f"finger{k}{i}" for k in FINGERS for i in (1, 2)))                        # what the shared movements leave alone


def lie(way):
    """Degrees of a direction in the plane of the board, 0 to the character's left, 90 up."""
    return math.degrees(math.atan2(way.z, way.x))


class Sole(Mover):
    def __init__(self, who):
        super().__init__(who, seed=4, hang=4.0, chatter=12.0, shut={"lid.R": 74.0, "lid.L": 72.0, "lid3": 82.0}, wide=17.0, stride=0.84, round_=1.5,
                         limp=0.9, lean=9.0, arms=1.15, still=THINGS)
        self.blinks["lid.R"] = [1.95, 5.35]                                           # with that eye it is hard work

    # ------------------------------------------------------- what only he has

    def quirks(self, pose, t, seconds, k=1.0, drum=1.0):
        """Gut, fingers, briefcase, monocle and nose. They never ask him."""
        n, slow = seconds / max(1, round(seconds / 2)), seconds / max(1, round(seconds / 4))
        squeeze = wave(t, n) + 0.5 * wave(t, n / 2, 0.2)
        if "gut" in self.bones:
            pose.scale("gut", 1 + 0.05 * squeeze, 1.15 + 0.22 * squeeze, 1 - 0.05 * squeeze)
        self.turn(pose, "case", y=k * 4.5 * wave(t, slow, 0.3), x=k * 3.0 * wave(t, n, 0.1))
        if "cord" in self.bones:
            pose.move("cord", x=0.008 * wave(t, n, 0.4), z=0.006 * wave(t, n, 0.15))
        for name, size, late in (("nose1", 5.0, 0.0), ("nose2", 11.0, -0.13)):
            self.turn(pose, name, y=k * size * wave(t, n, late), x=0.5 * k * size * wave(t, slow, late + 0.3))
        self.drum(pose, t, seconds / max(1, round(seconds / 1.6)), drum)
        self.turn(pose, "lid4", x=70)                                                 # what lives under the hat is asleep

    def drum(self, pose, t, beat, k=1.0):
        """One finger after the other, as on a desk. beat: seconds of a round."""
        for f in FINGERS:
            tap = max(0.0, wave(t, beat, -0.13 * f)) ** 2
            self.turn(pose, f"finger{f}1", x=-k * (4 + 20 * tap), y=k * 3 * wave(t, beat, -0.13 * f + 0.2))
            self.turn(pose, f"finger{f}2", x=-k * (8 + 34 * tap))

    def squint(self, pose, k, name="R"):
        """Shuts the large eye from above and below. The monocle has to give way."""
        self.turn(pose, "lid." + name, x=self.lids.get("lid." + name, 0) * k)
        self.turn(pose, "low." + name, x=-35 * k)
        if "monocle" in self.bones:
            pose.move("monocle", y=-0.016 * k, z=-0.004 * k)
            pose.turn("monocle", y=7 * k, x=-5 * k)

    def look(self, pose, t, seconds, k=1.0):
        super().look(pose, t, seconds, k)
        shut = blink(t, *[m for m in self.blinks["lid.R"] if m < seconds - 0.5])
        self.squint(pose, shut)
        self.turn(pose, "lid.R", x=-self.lids["lid.R"] * shut)                        # the shared look has shut it already

    def hat(self, pose, up=0.0, tilt=0.0, back=0.0):
        """Lifts the bowler by so many metres. Comes after everything that moves the brain."""
        pose.move("hat", x=-0.156 * up + back, z=0.988 * up)
        pose.turn("hat", y=tilt)
        self.feelers(pose, min(1.0, max(0.0, up) / 0.07))

    def feelers(self, pose, k, through=True):
        """They stand up straight when the hat goes up, or they would not get through its holes. k: 0 to 1. through: they still stick in it."""
        above = lambda p: (self.bones["hat"].head + V((-0.156, 0, 0.988)) * 0.165 - p).dot(V((-0.156, 0, 0.988)))
        for name, size in (("feelerA", (1, 1, 0.55, 0.3)), ("feelerB", (1, 1, 0.5))):
            line = [self.bones[f"{name}{i}"] for i in range(1, len(size) + 1)]
            before, root = V((-0.156, 0, 0.988)), line[0].head
            if through and k > 0:
                b = next((b for b in line if above(b.tail) < 0), line[-1])
                hole = b.head.lerp(b.tail, min(1.0, max(0.0, above(b.head) / (above(b.head) - above(b.tail)))))
                goal = pose.world("hat") @ pose.rest["hat"].inverted() @ hole
                before = (pose.world("brain") @ pose.rest["brain"].inverted()).inverted() @ goal - root
            lean = lambda w: (math.degrees(math.atan2(w.x, w.z)), math.degrees(math.atan2(-w.y, w.z)))
            last = lean(before)
            for i, (b, part) in enumerate(zip(line, size), 1):
                own = lean(b.tail - b.head)
                pose.turn(f"{name}{i}", y=-k * part * (own[0] - last[0]), x=-k * part * (own[1] - last[1]))
                last = own

    def leave(self, pose, name, goal, k):
        """Parts a bone from what carries it. goal: a matrix in the world. k: 0 to 1, how far it is on its way there."""
        parent = self.bones[name].parent
        own = (pose.world(parent) @ pose.rest[parent].inverted() @ pose.rest[name]).inverted() @ goal
        pose.loc[name] = pose.loc[name].lerp(own.to_translation(), k)
        pose.quat[name] = pose.quat[name].slerp(own.to_quaternion(), k)

    def swing_arm(self, pose, side, wrist, k, hand=0.0, after=None):
        """Brings a wrist to a place in the world, out to the side and up, in the plane of the board. Elbows bend both ways. k: 0 not at all, 1 is there.
        hand: how the hand lies then, in degrees as in lie(). after: the same as k for what comes after the elbow, if that is late."""
        upper, fore, palm = ("upperarm" + side, "forearm" + side, "hand" + side)
        now = [lie(pose.world(n).to_quaternion() @ V((0, 1, 0))) for n in (upper, fore, palm)]
        a = pose.world(upper).translation
        l1, l2 = ((self.bones[n].tail - self.bones[n].head).length for n in (upper, fore))
        way = V((wrist[0] - a.x, 0, wrist[2] - a.z))
        far = min(max(way.length, abs(l1 - l2) + 0.01), (l1 + l2) * 0.999)
        bend = lambda p, q: math.degrees(math.acos(min(1, max(-1, (p * p + far * far - q * q) / (2 * p * far)))))
        s = -OUT[side]
        goal = [lie(way) - s * bend(l1, l2), lie(way) + s * bend(l2, l1), hand]
        for i in range(3):                                                            # always the long way, outside round
            while s * (goal[i] - now[i]) < -40:
                goal[i] += s * 360
        turned = 0.0
        for name, was, will, share in zip((upper, fore, palm), now, goal, (k, *(2 * (k if after is None else after,)))):
            pose.turn(name, y=turned - share * (will - was))
            turned = share * (will - was)
        depth = wrist[1] - a.y
        pose.turn(upper, x=-k * math.degrees(math.asin(min(0.5, max(-0.5, depth / max(far, 0.1))))) * math.copysign(1, way.z))

    # ---------------------------------------------------------------- the clips

    def idle(self, pose, t):
        super().idle(pose, t)
        self.quirks(pose, t, 8)
        for m in (0.75, 1.0, 1.22, 6.05):                                             # he sniffs at the guest
            sniff = hold(t, m, m + 0.07, m + 0.09, m + 0.20)
            self.turn(pose, "nose1", y=7 * sniff)
            self.turn(pose, "nose2", y=20 * sniff)
        if "gut" in self.bones:                                                       # the gut turns over
            roll = hold(t, 4.55, 4.75, 5.0, 5.9)
            pose.size["gut"] = pose.size["gut"] * (1 + roll * (0.16 + 0.10 * wave(t, 0.23)))
        peep = hold(t, 6.55, 6.68, 7.38, 7.48)                                        # somebody under there wants to see who it is
        self.hat(pose, (0.112 + 0.006 * wave(t, 0.21)) * peep, 5 * peep)
        self.turn(pose, "lid4", x=-62 * hold(t, 6.72, 6.78, 7.30, 7.36))
        self.turn(pose, "eye4", z=30 * hold(t, 6.84, 6.88, 7.04, 7.08) - 26 * hold(t, 7.06, 7.10, 7.28, 7.32))
        for name, grows in (("drip1", 0.9), ("drip4", 0.7)):                          # it gets longer and longer, and then he draws it in
            long = ease(t, 0.3, 5.9) * (1 - ease(t, 6.45, 6.62))
            pose.scale(name, 1 - 0.25 * long, 1 + grows * long, 1 - 0.25 * long)
        pose.turn("jaw", y=5 * hold(t, 6.35, 6.5, 6.6, 6.8))
        sag, clack = ease(t, 2.5, 4.2) * (1 - ease(t, 4.34, 4.39)), jerk(t, 4.36, long=0.2)       # he forgets his mouth, and then remembers it
        pose.turn("jaw", y=-10 * sag)
        pose.turn("head", y=-4 * sag + 5 * clack)
        pose.move("hat", z=0.016 * clack)
        self.squint(pose, 0.3 * clack)

    def walk(self, pose, t):
        """Edge first, like all of them. stride 0.84 m in 1.5 s."""
        super().walk(pose, t)
        whole, part = self.round, t / self.round
        self.quirks(pose, t, whole, 1.6)
        for name, size, late in (("nose1", 7, 0.0), ("nose2", 15, -0.09), ("tie1", 8, -0.05), ("tie2", 12, -0.15), ("case", 11, -0.12)):
            self.turn(pose, name, y=size * wave(t, whole / 2, late))
        pose.turn("upperarm.R", x=-15, y=-9 * wave(t, whole, 0.02))                   # the briefcase goes past the legs, not through them
        hop = dip(part - 0.10) + 0.6 * dip(part - 0.66)                               # the hat comes down later than he does
        pose.move("hat", z=0.016 * hop)
        pose.turn("hat", y=3.5 * wave(t, whole / 2, -0.2))

    def talk(self, pose, t):
        super().talk(pose, t)
        arm = hold(t, 1.85, 2.20, 3.45, 3.90)
        self.quirks(pose, t, 4, drum=1 - arm)
        word = babble(t)
        self.turn(pose, "nose1", y=9 * word)
        self.turn(pose, "nose2", y=16 * babble(t - 0.09) if t > 0.09 else 16 * babble(t + 3.91))
        # he counts on his fingers, and there is one too many
        self.swing_arm(pose, ".L", V((0.57, -0.10, 1.22 + 0.012 * wave(t, 0.5))), arm, 96, hold(t, 1.93, 2.26, 3.40, 3.84))
        fist = hold(t, 1.95, 2.20, 3.40, 3.75)
        for f in FINGERS:
            out = hold(t, 2.12 + 0.2 * f, 2.19 + 0.2 * f, 3.45, 3.80)
            self.turn(pose, f"finger{f}1", x=-48 * fist * (1 - out))
            self.turn(pose, f"finger{f}2", x=-76 * fist * (1 - out))
        for n in self.eyes:
            pose.turn(n, z=24 * hold(t, 3.05, 3.10, 3.42, 3.47), x=6 * hold(t, 3.05, 3.10, 3.42, 3.47))

    def greet(self, pose, t):
        """He turns into a line and back, bows low to the side with a hand on his gut, and never takes his eyes off the guest."""
        seconds = 3.0
        self.rest(pose, t, seconds, 1.4)
        self.flip(pose, t, 0.05, 0.50)
        bow, late = hold(t, 0.80, 1.20, 1.95, 2.65), hold(t, 0.90, 1.32, 1.98, 2.80)
        dips = 0.06 * wave(t - 1.25, 0.35) * hold(t, 1.25, 1.35, 1.7, 1.95)
        for name, size in (("hips", 7), ("spine", 12), ("chest", 15)):
            pose.turn(name, y=-size * bow * (1 + dips))
        pose.move("hips", x=0.05 * bow, z=-0.035 * bow)
        pose.turn("head", y=20 * late - 7 * hold(t, 1.30, 1.45, 1.55, 1.8), x=4 * late, z=8 * late)
        pose.turn("jaw", y=-11 * hold(t, 0.85, 1.05, 2.0, 2.6) - 3 * wave(t, 0.3) * late)
        for n in self.eyes:
            pose.turn(n, z=12 * late, x=-5 * late)
        belly, fling = hold(t, 0.70, 1.15, 2.05, 2.75), hold(t, 0.80, 1.20, 2.00, 2.80)
        pose.turn("upperarm.L", y=-8 * belly, x=-37 * belly)                          # one hand on the gut
        pose.turn("forearm.L", y=80 * belly, z=-9 * belly)
        pose.turn("hand.L", y=12 * belly)
        for f in FINGERS:
            self.turn(pose, f"finger{f}1", y=5 * belly * (3 - f), x=-16 * belly * max(0, wave(t, 0.5, -0.14 * f)))
        pose.turn("upperarm.R", y=46 * fling)                                         # and the case goes up behind him
        pose.turn("forearm.R", y=34 * late)
        self.turn(pose, "case", y=-42 * late + 14 * flutter(t, 1.25, 1.8, 2.2) * (1 - ease(t, 2.5, 2.95)))
        for name, size in (("tie1", 24), ("tie2", 12), ("nose1", 9), ("nose2", 16), ("drip1", 24), ("drip2", 20), ("drip3", 18), ("drip4", 10)):
            self.turn(pose, name, y=size * late + 0.6 * size * flutter(t, 1.2, 1.5, 2.0) * (1 - ease(t, 2.5, 2.95)))
        for name in ("tie1", "tie2"):                                                 # in front of his ribs, not between them
            self.turn(pose, name, x=-16 * hold(t, 0.05, 0.3, 2.3, 2.9))
        self.squint(pose, blink(t, 2.30, shut=0.08, hold=0.1))
        self.stand_or_turn(pose, t, 0.05, 0.78)

    def hit(self, pose, t):
        """Everything that is only hung onto him flies off, and comes back."""
        super().hit(pose, t)
        off = hold(t, 0.0, 0.05, 0.24, 0.58)                                          # the hat stays in the air where his head has just been
        centre = self.bones["hat"].head + V((0, 0, 0.1))
        spin = Quaternion((0, 1, 0), math.radians(-75 * ease(t, 0.0, 0.5))) @ Quaternion((1, 0, 0), math.radians(-28 * off))
        there = Matrix.Translation(centre + V((0.03, -0.05, 0.02 + 0.22 * math.sin(math.pi * min(1, t / 0.55))))) @ spin.to_matrix().to_4x4()
        self.leave(pose, "hat", there @ Matrix.Translation(-centre) @ pose.rest["hat"], off)
        pose.turn("hat", y=9 * flutter(t, 0.58, 4, 6) * (1 - ease(t, 0.8, 0.98)))
        self.feelers(pose, hold(t, 0.0, 0.04, 0.45, 0.62), through=False)
        if "tiny" in self.bones:
            pose.move("tiny", z=0.07 * hold(t, 0.03, 0.14, 0.16, 0.45), y=-0.03 * hold(t, 0.03, 0.14, 0.16, 0.45))
            pose.turn("tiny", y=50 * hold(t, 0.03, 0.14, 0.16, 0.45))
        pose.move("monocle", y=-0.15 * hold(t, 0.02, 0.12, 0.16, 0.50), z=-0.05 * hold(t, 0.05, 0.2, 0.25, 0.5))
        pose.turn("monocle", y=40 * flutter(t, 0.03, 3, 4) * (1 - ease(t, 0.5, 0.8)), x=-30 * hold(t, 0.02, 0.1, 0.2, 0.5))
        pose.move("cord", y=-0.06 * hold(t, 0.04, 0.14, 0.2, 0.55))
        if "gut" in self.bones:
            pose.size["gut"] = pose.size["gut"] * (1 + 0.7 * hold(t, 0.02, 0.1, 0.16, 0.6))
        spread = hold(t, 0.02, 0.1, 0.25, 0.8)
        for f in FINGERS:
            self.turn(pose, f"finger{f}1", y=-9 * (f - 3) * spread, x=20 * spread)
            self.turn(pose, f"finger{f}2", y=-7 * (f - 3) * spread)
        pop = hold(t, 0.0, 0.05, 0.16, 0.30)
        pose.scale("eye.R", 1 + 0.16 * pop)
        for name, size in (("tie1", -60), ("tie2", -45), ("nose1", 20), ("nose2", 45), ("drip1", -50), ("drip2", -40), ("drip3", -45), ("drip4", 30)):
            self.turn(pose, name, y=size * hold(t, 0.02, 0.12, 0.16, 0.7), x=abs(size) * 0.5 * hold(t, 0.02, 0.12, 0.16, 0.7))
        self.turn(pose, "case", y=46 * flutter(t, 0.02, 1.6, 2.6) * (1 - ease(t, 0.7, 0.98)))

    def trick(self, pose, t):
        """He tosses his hat up. It takes its time up there, because his brain wants to lift its own as well."""
        seconds = 5.6
        self.rest(pose, t, seconds, 1.2)
        up, fly = hold(t, 0.95, 1.22, 3.78, 3.92), hold(t, 1.16, 1.50, 3.48, 3.86)
        bow = hold(t, 0.80, 1.20, 3.50, 3.95)
        slam = hold(t, 3.88, 3.95, 3.99, 4.36)
        for name, size in (("hips", 2), ("spine", 4), ("chest", 5), ("head", 5)):
            pose.turn(name, y=-size * bow * (1 - 0.7 * fly))                          # he stands up straight, or the hat would fly to one side
        pose.move("hips", z=-0.020 * bow * (1 - fly) + 0.012 * fly - 0.050 * slam)
        pose.turn("head", y=-4 * slam)
        self.stand(pose)
        self.brain(pose, t)
        arm = hold(t, 0.15, 0.80, 4.65, 5.45)
        pose.turn("flap.L", y=-17 * arm, z=-12 * arm)
        float_ = fly * (0.018 * wave(t, 0.9) + 0.035 * hold(t, 1.5, 2.4, 2.5, 3.5))    # it nearly stands still
        self.hat(pose, 0.215 * up + 0.30 * fly + float_ - 0.012 * hold(t, 0.80, 0.86, 0.90, 0.98) - 0.018 * slam,
                 20 * up * (1 - fly) + fly * 7 * wave(t, 1.1, 0.2), 0.075 * up * (1 - fly))
        for m in (4.25, 4.45):                                                        # he pats it
            pose.move("hat", z=-0.010 * hold(t, m, m + 0.05, m + 0.06, m + 0.12))
        b = self.bones["hat"]
        grip = pose.world("hat") @ pose.rest["hat"].inverted() @ (b.head + V((0.315, -0.055, -0.075)))
        pat = hold(t, 4.06, 4.20, 4.52, 4.65) * (0.5 + 0.5 * wave(t, 0.2, 0.1))
        self.swing_arm(pose, ".L", grip + V((0.10 * fly, 0, 0.05 * pat)), arm, 104 - 14 * fly, hold(t, 0.30, 0.86, 4.56, 5.32))
        grab = hold(t, 0.70, 0.88, 1.14, 1.24) + hold(t, 3.80, 3.90, 3.96, 4.15)
        for f in FINGERS:                                                             # open while the hat is in the air, and they can hardly wait
            self.turn(pose, f"finger{f}1", x=10 * grab - 8 * fly, y=(f - 3) * (3 * grab + 9 * fly))
            self.turn(pose, f"finger{f}2", x=26 * grab - 10 * grab * max(0, wave(t, 0.9, -0.13 * f)) + 24 * fly * max(0, wave(t, 0.7, -0.13 * f)))
        pose.turn("jaw", y=-7 * hold(t, 1.2, 1.5, 3.6, 3.8) - 12 * slam)
        # the eyes go up to the hat, to the guest, and up again when it comes down
        high = hold(t, 0.30, 0.36, 0.95, 1.0) + hold(t, 1.20, 1.26, 1.80, 1.86) + hold(t, 3.40, 3.46, 3.80, 3.86)
        for n in self.eyes:
            if n != "eye4":
                pose.turn(n, x=-26 * high, z=10 * high)
        self.squint(pose, max(slam, blink(t, 2.15, 3.05)))

    def brain(self, pose, t):
        """It swells with pride, looks about, looks at the guest, and is every bit as polite."""
        rise = hold(t, 1.34, 1.62, 3.44, 3.62)
        stretch = 1 + 0.26 * hold(t, 1.32, 1.54, 1.60, 1.82) - 0.16 * hold(t, 1.05, 1.2, 1.25, 1.38)
        big = 1 + 0.55 * rise
        pose.scale("brain", big * stretch ** -0.5, big * stretch, big * stretch ** -0.5)
        for name in ("feelerA1", "feelerB1"):                                         # they stay as they are
            pose.scale(name, 1 / big, 1 / big, 1 / big)
        pose.move("brain", z=0.020 * rise)
        nod = hold(t, 2.62, 2.74, 2.77, 2.93) + hold(t, 2.97, 3.09, 3.12, 3.29)
        pose.turn("brain", x=12 * nod, y=5 * wave(t, 0.8) * rise)
        pose.turn("lid4", x=-70 * hold(t, 1.60, 1.80, 3.45, 3.55) * (1 - blink(t, 2.30)))
        pose.turn("eye4", z=-28 * hold(t, 1.84, 1.88, 2.02, 2.06) + 30 * hold(t, 2.06, 2.10, 2.24, 2.28), x=-4 * rise)
        lift = hold(t, 2.42, 2.66, 3.18, 3.38)
        pose.move("tiny", x=-0.020 * lift, z=0.033 * lift)
        pose.turn("tiny", y=-15 * lift)
        b = self.bones["stubA2"]
        hand = pose.world("tiny") @ pose.rest["tiny"].inverted() @ b.tail
        carried = pose.world("brain").to_quaternion() @ pose.rest["brain"].to_quaternion().inverted()
        pose.reach("stubA1", "stubA2", hand, carried @ pose._bend_side("stubA1", "stubA2"))
        pose.turn("stubB1", y=-60 * hold(t, 2.57, 2.72, 3.17, 3.37) + 18 * wave(t, 0.25) * hold(t, 2.67, 2.77, 3.07, 3.27))


def clips(who):
    he = Sole(who)
    return {**he.clips(), "greet": Clip(3.0, he.greet, False), "trick": Clip(5.6, he.trick, False)}
