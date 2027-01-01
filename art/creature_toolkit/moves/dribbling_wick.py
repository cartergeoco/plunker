"""How Wick moves: melts like all Dribblings, sways like a candle in a draught, and nods to a beat that nobody else hears.
The fan spins all day, and hardly when Wick is sad. One hand never leaves the hip, the fingers of the other one have a life of their own."""
from all_dribblings import *

FINGERS = range(1, 6)                                                             # one too many, and a thumb
BEAT, FAN = 0.5, 2.7                                                              # seconds, and rounds in a second
OUT = {".Brow": 0.023, ".Hip": 0.028, ".Arm": 0.016}                              # metres, see pop_out()


def nod(t, late=0.0):
    """Down on every beat, and slowly up again."""
    p = ((t - late) / BEAT) % 1
    return ease(p, 0, 0.28) * (1 - ease(p, 0.28, 1))


def spinning(seconds, speed):
    """The angle of the fan at t. speed: rounds in a second, at each moment. It always ends with a whole round."""
    far = np.concatenate([[0], np.cumsum([speed(seconds * (i + 0.5) / 600) for i in range(600)])]) * seconds / 600
    whole = 360 * max(1, round(far[-1])) / far[-1]
    return lambda t: whole * float(np.interp(t, np.linspace(0, seconds, 601), far))


def bow(pose, x=0.0, y=0.0, z=0.0, shares=(0.16, 0.26, 0.26, 0.18, 0.14)):
    """Bends the whole candle by so many degrees."""
    for name, k in zip(BODY, shares):
        pose.turn(name, x=x * k, y=y * k, z=z * k)


def squash(pose, by):
    """Below 1 the candle is pressed flat and gets wide, above 1 it is long and thin. The head keeps its size."""
    wide = by ** -0.55
    grow(pose, "body1", wide, by, wide)
    grow(pose, "body4", 1 / wide, 1 / by, 1 / wide)


def fingers(pose, side, curl_, roll=0.0, t=0.0, seconds=1.0, spread=0.0, only=FINGERS):
    """Curls the fingers by degrees. roll: how far they ripple, one after the other, in rounds of so many seconds."""
    for i in only:
        ripple = 0.5 + 0.5 * wave(t, seconds, -0.14 * i)
        pose.bend(f"finger{i}{side}", -curl_ - roll * ripple, side=spread * (i - 2.6) * (-1 if side == ".R" else 1))
        pose.bend(f"tip{i}{side}", -curl_ * 1.15 - roll * 1.3 * ripple)


class Wick(Melting):
    def __init__(self, who):
        super().__init__(who, seed=7, swing=1.5, arms="", hiccup=5.3, lids=78)
        self.wrist = {s: V(who.bones["hand" + s].head) for s in (".R", ".L")}
        self.boils = [n for n in who.bones if n.startswith("boil")]
        self.sad = lambda t: hold(t, 4.1, 4.9, 6.15, 6.35)
        # the shared crawl goes round a point one stride ahead of the origin, not round the origin itself. This is how far, and 0 once that is put right
        self.ahead = self.stride * float(np.mean([crawl((i + 0.5) / 50, 0.26, 0.42) for i in range(50)]))
        self.turns = {"idle": spinning(8, lambda t: FAN * (1 - 0.86 * self.sad(t)) + 1.6 * pulse(t, 6.3, 0.2, 1.0)),
                      "greet": spinning(2.6, lambda t: FAN + 2.2 * hold(t, 0.3, 0.6, 1.4, 2.2)), "hit": spinning(0.9, lambda t: FAN),
                      "trick": spinning(4.6, lambda t: FAN * (1 - ease(t, 1.6, 1.72)) + 3.4 * hold(t, 0.5, 1.0, 1.55, 1.7) + FAN * ease(t, 3.3, 4.5))}

    # ------------------------------------------------------------ his own things

    def things(self, pose, t, seconds, k=1.0):
        """What throbs and dangles by itself. seconds: how long the clip is, so that everything comes round."""
        part = (t / seconds * max(1, round(seconds / 0.95))) % 1
        grow(pose, "gut", 1 + 0.17 * k * (math.exp(-((part - 0.12) / 0.07) ** 2) + 0.7 * math.exp(-((part - 0.36) / 0.08) ** 2)))
        for i, name in enumerate(self.boils):
            grow(pose, name, 1.05 + 0.15 * wave(t, seconds / max(1, round(seconds / (1.5 + 0.33 * i))), 0.31 * i))
        slow = seconds / max(1, round(seconds / 2.4))
        sway(pose, "earring", 2, t, slow, 7 * k, 0.12, "y")
        sway(pose, "earring", 2, t, slow / 2, 3 * k, 0.15, "x")

    def head(self, pose, x=0.0, y=0.0, k=1.0):
        """Comb, fan and nose come along too late. x, y: degrees that the head has just been turned by."""
        pose.turn("comb", x=-0.7 * x * k, y=-0.6 * y * k)
        pose.turn("gooseneck1", x=-0.5 * x * k, y=-0.4 * y * k)
        pose.turn("gooseneck2", x=-1.0 * x * k, y=-0.8 * y * k)
        pose.turn("nose", x=-1.0 * x * k, y=-0.9 * y * k)

    def left(self, pose, by=(0, 0, 0), tilt=(0, 0, 0), follow=1.0, bulge=None, low=0.30):
        """Takes the left wrist so many metres away from where the body carries it, but the fingers do not go through the ground."""
        goal = self.home(pose, ".L") + V(by)
        goal.z = max(goal.z, low)
        noodle(pose, ".L", goal, follow, tilt, bulge)

    def limp(self, t):
        """How the left hand swings at its wrist in idle, in degrees."""
        return V((8 * wave(t, 8 / 3, 0.1), 7 * wave(t, 4, -0.38), 6 * wave(t, 8 / 5)))

    def stop_lids(self, pose):
        """The lids of the large eyes are shut at 58 degrees. Further down, the eye would look out above them."""
        for name in ("lid.R", "lid.L"):
            far = math.degrees(pose.quat[name].angle)
            if far > 58:
                pose.quat[name] = Quaternion().slerp(pose.quat[name], 58 / far)

    def pop_out(self, pose):
        """The three small eyes bulge out of the skin in every clip. At rest the coarse skin of the game model covers them almost completely."""
        for key, far in OUT.items():
            eye = pose.bones["eye" + key]
            way = (V(eye.tail) - V(eye.head)).normalized() * far
            pose.move("eye" + key, *way)
            pose.move("lid" + key, *way)

    def right(self, pose, flap=0.0, away=(0, 0, 0)):
        """The right hand stays on the hip, whatever the body does. flap: how far the elbow is lifted, 1 is a lot."""
        noodle(pose, ".R", carried(pose, "body2", self.wrist[".R"]) + V(away), bulge=(-1, 0.15, -0.35 + 0.9 * flap))
        pose._set_world_turn("hand.R", (stand(pose, "body2") @ pose.rest["body2"].inverted() @ pose.rest["hand.R"]).to_quaternion())

    # ---------------------------------------------------------------- the clips

    def idle(self, pose, t):
        super().idle(pose, t)
        self.mine(pose, t)

    def mine(self, pose, t):
        """What Wick adds to the melting: first the beat, then a dark thought, and then a draught that wakes everything up again."""
        groove, sad, gust = hold(t, 0.15, 0.7, 3.7, 4.2), self.sad(t), 6.25
        shake = lambda late=0.0: ring(t, gust + late, 0.52, 0.42) * (1 - ease(t, 7.4, 7.9))
        self.things(pose, t, 8)
        for i, name in enumerate(BODY):
            pose.turn(name, x=1.5 * sad - 1.5 * shake(0.05 * i), y=-4.4 * shake(0.05 * i))
        for name, far, late in (("body3", 2.0, 0.0), ("body4", 3.4, 0.03), ("body5", 4.6, 0.06), ("face", 3.0, 0.05)):
            pose.turn(name, x=far * nod(t, late) * groove + 1.6 * sad * (name != "body3"), y=1.6 * groove * wave(t, 2 * BEAT, -late * 2))
        pose.turn("jaw", x=2.4 * nod(t, 0.10) * groove + 9 * pulse(t, gust, 0.06, 0.4))
        twitch = max(pulse(t, 5.62), pulse(t, 5.83), pulse(t, 1.62, 0.04, 0.09))
        pose.move("sneer", x=0.006 * twitch, y=-0.006 * twitch, z=0.030 * twitch + 0.020 * hold(t, 2.2, 2.35, 3.0, 3.4))
        for name, sink in (("lid.R", 8), ("lid.L", 11), ("lid.Brow", 20), ("lid.Arm", 12)):
            shut(pose, name, sink * sad - 16 * hold(t, gust, gust + 0.06, gust + 0.28, gust + 0.5) + 24 * twitch * (name == "lid.L"))
        pose.bend("fan", 0, twist=self.turns["idle"](t))
        self.head(pose, 5.0 * nod(t, 0.16) * groove - 9 * sad, -7 * shake(0.10) + 2.5 * wave(t, 8 / 3, -0.3))
        pose.turn("gooseneck2", x=0.5 * wave(t, 0.1))
        sniff = max(pulse(t, 3.45, 0.07, 0.15), pulse(t, 3.72, 0.07, 0.18))
        grow(pose, "nose", 1 + 0.16 * sniff)
        pose.turn("nose", x=-12 * sniff)
        lick = hold(t, 7.0, 7.25, 7.4, 7.8)
        curl(pose, "tongue", 3, 5 * sad - 78 * lick - 7 * nod(t, 0.12) * groove)
        curl(pose, "tongue", 3, 34 * lick + 16 * shake(0.15), "y")

        jerk = pulse(t, 2.38, 0.04, 0.12) + 0.8 * pulse(t, 2.56, 0.04, 0.12)
        self.left(pose, self.dangle(t, 8, ".L") + V((-0.05, 0.0, 0.01)) * shake(0.2) + V((0.01, 0.0, 0.05)) * jerk, self.limp(t) + V((-14 * jerk, 0, 0)))
        fingers(pose, ".L", 4, 20, t, 8 / 5)
        fingers(pose, ".L", 34 * jerk + 26 * nod(t, 0.02) * groove, only=(2, 3))
        pose.bend("thumb.L", -10 * nod(t) * groove - 8 - 6 * wave(t, 8 / 3))
        self.right(pose, 0.4 * nod(t, 0.05) * groove + 0.9 * pulse(t, 7.55, 0.05, 0.16) + 0.15 * wave(t, 4, 0.3))
        for i in FINGERS:                                                         # drums on the hip, not quite together
            tap = nod(t, 0.035 * i) * groove
            pose.bend(f"finger{i}.R", 20 * tap + 5)
            pose.bend(f"tip{i}.R", 12 * tap)

    def rest(self, pose, t, clip):
        """For what plays once: the first moment of idle, in which only the fan goes on. Comes after the melting of the base."""
        self.mine(pose, 0.0)
        pose.quat["fan"] = Quaternion()
        pose.bend("fan", 0, twist=self.turns[clip](t))

    def walk(self, pose, t):                                                      # stride 0.50 m
        """The arm swings like a wet scarf, and the head nods once for every stride."""
        super().walk(pose, t)
        pose.move("puddle", y=self.ahead)                                         # so that he does not slide when idle turns into walk
        T = self.pace
        beat = lambda late=0.0, rounds=1: wave(t, T / rounds, -late)
        self.things(pose, t, T, 1.6)
        pose.move("sneer", z=0.010 + 0.010 * beat(0.3))
        pose.bend("fan", 0, twist=360 * 5 * t / T)
        self.head(pose, 8 * beat(0.10), 6 * beat(0.30))
        for name in ("earring", "drool", "drop"):
            sway(pose, name, 2, t, T, 9, 0.1, "x", shift=0.1)
        self.left(pose, (0.05 + 0.05 * beat(0.35), 0.02 + 0.20 * beat(0.12), 0.05 + 0.05 * beat(0.35, 2)), (22 * beat(0.22), 0, 12 * beat(0.45)))
        fingers(pose, ".L", 10, 22, t, T)
        self.right(pose, 0.45 * beat(0.28))
        fingers(pose, ".R", -4, 8, t, T)

    def talk(self, pose, t):
        """Lazy, from the corner of the mouth, and with the tongue in the way. First a shrug, and then a finger that knows better."""
        super().talk(pose, t)
        word, flap = babble(t), babble((t - 0.07) % 4)
        stress = max(hold(t, m, m + 0.13, m + 0.20, m + 0.45) for m in (0.35, 0.95, 1.9, 2.5, 3.15))
        shrug, point = hold(t, 0.25, 0.62, 1.40, 1.85), hold(t, 2.05, 2.40, 3.15, 3.75)
        self.things(pose, t, 4, 1.5)
        pose.turn("face", x=4 * stress - 4 * shrug, y=4 * shrug)
        pose.move("sneer", y=-0.004, z=0.012 * word + 0.030 * point)
        shut(pose, "lid.R", -14 * shrug - 8 * stress)
        shut(pose, "lid.L", 12 * point)
        pose.bend("fan", 0, twist=360 * 11 * t / 4)
        self.head(pose, 7 * stress + 3 * shrug, 6 * wave(t, 2, -0.25))
        grow(pose, "nose", 1 + 0.07 * word)
        curl(pose, "tongue", 3, -38 * flap + 12 * stress)
        curl(pose, "tongue", 3, 16 * wave(t, 4 / 3, 0.2), "y")
        by = V((0.14, -0.10, 0.27)) * shrug + V((0.06, -0.20, 0.46 - 0.05 * stress)) * point
        self.left(pose, by + self.dangle(t, 4, ".L"), (-46 * shrug, 0, 24 * shrug))
        pose.bend("hand.L", 0, twist=-80 * shrug)
        before = pose.quat["hand.L"]
        pose.aim("hand.L", x=-150 + 16 * stress, y=10, z=8 * wave(t, 0.5))        # the hand stands up in the world, and its finger with it
        pose.quat["hand.L"] = before.slerp(pose.quat["hand.L"], point)
        fingers(pose, ".L", 6 - 18 * shrug, 14, t, 4 / 3, spread=5 * shrug)
        fingers(pose, ".L", 76 * point, only=(2, 3, 4, 5))                         # the first finger points, never the second one
        pose.bend("thumb.L", -8 + 14 * shrug - 30 * point)
        self.right(pose, 0.5 * stress + 0.5 * shrug)
        fingers(pose, ".R", -6, 16, t, 1.0)

    def greet(self, pose, t):
        """No hello. The chin goes up, the arm grows, and the hand makes horns."""
        super().greet(pose, t)
        self.rest(pose, t, "greet")
        up, late, last = hold(t, 0.20, 0.55, 1.80, 2.30), hold(t, 0.32, 0.62, 1.84, 2.36), hold(t, 0.42, 0.72, 1.86, 2.42)
        bang = lambda after=0.0: nod(t, after) * hold(t, 0.72, 0.85, 1.75, 1.95)       # and bangs its head to the beat, three times
        bow(pose, x=-7 * up + 9 * bang(0.02))
        for name in ("body4", "body5", "face"):
            pose.turn(name, x=-3 * late + 5 * bang(0.05))
        pose.move("sneer", y=-0.005 * late, z=0.032 * late)
        curl(pose, "tongue", 3, -58 * last + 34 * bang(0.12))
        curl(pose, "tongue", 3, 20 * wave(t, 2 * BEAT) * last, "y")
        self.head(pose, 16 * bang(0.12) - 9 * late, 5 * wave(t, 2 * BEAT) * last)
        shoulder = V(pose.bones["arm1.L"].head)
        high = shoulder + V((0.36, -0.24, 0.84)) - self.wrist[".L"]
        shake = V((0.05 * wave(t, 2 * BEAT, 0.1), -0.02, -0.11 * bang(0.06))) * last
        self.left(pose, self.dangle(0, 8, ".L") + high * up + V((0.35, -0.22, 0)) * 4 * up * (1 - up) * 0.6 + shake, self.limp(0) + V((-62 * late, 0, 0)))
        pose.bend("hand.L", 0, twist=-45 * late)
        fingers(pose, ".L", 84 * last, only=(2, 3, 5))
        # two horns from everywhere: the little one grows, and both lean outwards
        for name, side, long in (("finger1.L", -16, 1.12), ("finger4.L", 26, 1.75)):
            pose.bend(name, 8 * last, side=side * last)
            grow(pose, name, 1, 1 + (long - 1) * last, 1)
        pose.bend("thumb.L", -50 * last)
        self.right(pose, 0.7 * up + 0.4 * bang())

    def hit(self, pose, t):
        """The arm flies, the tongue flies, the ice cubes jump."""
        super().hit(pose, t)
        self.rest(pose, t, "hit")
        blow, back = ease(t, 0.0, 0.06) * (1 - ease(t, 0.13, 0.62)), 1 - ease(t, 0.62, 0.9)
        wobble = lambda late=0.0: ring(t, 0.12 + late, 0.30, 0.22) * back
        bow(pose, x=-9 * blow + 5 * wobble(), y=8 * blow - 6 * wobble(0.02))
        pose.move("sneer", z=0.03 * blow)
        grow(pose, "eye.L", 1 + 0.14 * blow)
        shut(pose, "lid.L", -24 * hold(t, 0.0, 0.05, 0.35, 0.7))
        curl(pose, "tongue", 3, -120 * hold(t, 0.03, 0.12, 0.2, 0.62) + 34 * wobble(0.1))
        curl(pose, "tongue", 3, 50 * blow, "y")
        for name in ("drool", "drop", "earring"):
            curl(pose, name, 2, -70 * hold(t, 0.02, 0.12, 0.18, 0.55) + 26 * wobble(0.12))
        self.head(pose, 24 * blow - 22 * wobble(0.06), 16 * wobble(0.08))
        grow(pose, "gut", 1 + 0.45 * blow)
        pose.move("cubes", y=-0.022 * hold(t, 0.03, 0.10, 0.18, 0.4), z=0.016 * hold(t, 0.03, 0.10, 0.18, 0.4))
        fling = hold(t, 0.0, 0.10, 0.17, 0.66)
        self.left(pose, self.dangle(0, 8, ".L") + V((0.26, 0.10, 0.38)) * fling + V((0, 0, 0.06)) * wobble(0.1),
                  self.limp(0) + V((-60 * hold(t, 0.04, 0.15, 0.22, 0.75), 0, 0)))
        fingers(pose, ".L", -30 * fling, spread=8 * fling)
        self.right(pose, 1.3 * blow)

    def trick(self, pose, t):
        """Turns the fan up until the wax is frozen stiff, just as the wind has bent it. It shivers, and cracks loose again."""
        Melting.idle(self, pose, 0.0)
        self.rest(pose, t, "trick")
        poke, wind, ice = hold(t, 0.05, 0.42, 0.62, 1.00), hold(t, 0.55, 1.25, 1.62, 1.72), hold(t, 1.62, 1.72, 3.02, 3.06)
        blown, crack = wind + ice, (2.72, 3.04)                                   # first it cracks a finger wide, then all over
        loose, melted = ring(t, crack[1], 0.46, 0.42) * (1 - ease(t, 4.0, 4.5)), hold(t, 3.06, 3.55, 3.85, 4.55)
        jolt, cold = pulse(t, crack[0], 0.03, 0.10), ice * (1 - 0.45 * hold(t, crack[0], crack[0] + 0.05, 2.85, 2.95))
        shiver = lambda seconds, shift=0.0: wave(t, seconds, shift) * cold
        flutter = lambda seconds, shift=0.0: wave(t, seconds, shift) * wind

        bow(pose, x=7 * poke - 23 * blown + 16 * loose + 13 * melted + 1.5 * shiver(0.083),
            y=8 * poke - 15 * blown - 11 * loose + 9 * jolt + 1.8 * shiver(0.071, 0.3))
        squash(pose, 1 + 0.07 * blown - 0.21 * melted + 0.10 * loose)
        pose.turn("face", x=-6 * blown + 1.5 * shiver(0.067), y=-8 * blown + 8 * jolt, z=10 * poke - 9 * blown + 2 * shiver(0.077, 0.2))
        pose.move("face", x=-0.014 * blown, z=0.016 * ice - 0.060 * melted)
        pose.turn("jaw", x=20 * wind + 5 * ice + 6.0 * abs(shiver(0.134)) + 22 * hold(t, 3.0, 3.1, 3.5, 4.3))
        pose.move("sneer", x=-0.010 * wind + 0.004 * flutter(0.11), y=-0.006 * blown, z=0.030 * blown)
        curl(pose, "tongue", 3, -46 * wind - 62 * ice + 10 * flutter(0.13) + 30 * loose)      # everything soft flies away from the wind
        curl(pose, "tongue", 3, 70 * wind + 62 * ice + 18 * flutter(0.16, 0.2), "y")
        for name, far in (("drool", 62), ("drop", 54), ("earring", 50)):
            curl(pose, name, 2, far * blown + 14 * flutter(0.15, 0.1) + 34 * loose, "y")
        stretch(pose, "drool1", 1 + 0.35 * blown)
        pose.turn("nose", x=-6 * wind, y=24 * wind + 20 * ice + 7 * flutter(0.12) + 2 * shiver(0.09) - 22 * loose)
        pose.turn("comb", x=-12 * wind - 10 * ice + 12 * loose + 10 * melted, y=-9 * wind - 7 * ice + 2.5 * flutter(0.14) + 1.6 * shiver(0.071) + 7 * jolt)
        pose.turn("gooseneck1", x=8 * melted, y=2 * flutter(0.10))
        pose.turn("gooseneck2", x=14 * melted + 18 * loose, z=5 * flutter(0.09) + 1.5 * shiver(0.083))
        stare, sleepy = hold(t, 1.62, 1.72, 3.0, 3.1), hold(t, 3.25, 3.6, 3.9, 4.5)
        for name, left, up, squint in ((".R", 22, 6, 0.0), (".L", -26, -4, 0.08), (".Brow", 0, -16, 0.2), (".Hip", 10, 16, 0.3), (".Arm", -20, 10, 0.2)):
            look(pose, "eye" + name, left * stare + 20 * poke + 2.5 * shiver(0.1, 0.4), up * stare + 14 * poke)
            if name == ".Brow":                                                   # the third one is not frozen, and looks for help
                look(pose, "eye.Brow", *keys(t, (1.85, (0, 0)), (1.90, (34, 12)), (2.15, (34, 12)), (2.20, (-34, 14)), (2.45, (-34, 14)), (2.50, (0, 30)),
                                             (2.68, (0, 30)), (2.72, (0, 0))))
            narrow = hold(t, 0.72 + squint, 0.95 + squint, 1.5, 1.62)
            shut(pose, "lid" + name, (42 + 7 * wave(t, 0.1)) * narrow - 22 * stare + 30 * sleepy)

        hub = carried(pose, "gooseneck2", self.who.at["hub"])                     # one finger gives the fan a push, then the arm flies back and freezes
        home = self.home(pose, ".L")
        by = (hub + V((0.16, 0.02, -0.16)) - home) * poke + V((0.34, 0.08, 0.34)) * hold(t, 0.80, 1.30, 3.02,
                                                                                         3.36) + V((0.01, 0, 0.012)) * shiver(0.083) + V((0, 0, 0.09)) * loose
        self.left(pose, by + self.dangle(0, 8, ".L"), self.limp(0) + V((-70 * poke - 50 * blown, 0, -40 * poke)))
        fingers(pose, ".L", 62 * poke, only=(2, 3, 4, 5))
        fingers(pose, ".L", -16 * blown + 30 * jolt, spread=7 * blown)
        fingers(pose, ".L", 30 * hold(t, 2.05, 2.15, 2.5, 2.6) * (0.5 + 0.5 * wave(t, 0.14)), only=(1,))      # and one finger comes free
        self.right(pose, 0.8 * blown - 0.5 * melted + 0.1 * shiver(0.077))
        fingers(pose, ".R", 9 * abs(shiver(0.134)))
        grow(pose, "gut", 1 - 0.22 * ice + 0.25 * loose)
        for name in LOBES:
            grow(pose, name, 1 - 0.07 * ice + 0.16 * melted, 1 - 0.05 * ice + 0.12 * melted, 1 - 0.1 * melted)
        pose.move("cubes", x=0.004 * shiver(0.1), z=0.010 * max(0.0, loose))

    def clips(self):
        def last(pose, t):
            self.stop_lids(pose)
            self.pop_out(pose)
        idle = startled(self.idle, (2.38, "face", 0, 21, -12), (6.25, "face", -16, -12, 0))
        return {"idle": also(Clip(8.0, idle), last), "walk": also(Clip(self.pace, self.walk), last), "talk": also(Clip(4.0, self.talk), last),
                "greet": also(Clip(2.6, self.greet, loop=False), last), "hit": also(Clip(0.9, self.hit, loop=False), last),
                "trick": also(Clip(4.6, self.trick, loop=False), last)}


def clips(who):
    return Wick(who).clips()
