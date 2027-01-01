"""Bertha is patient, and her lodger is not. Mrs. Crumb knits without a pause, whatever the house does, and when there is
something to say, the fourth hand says it with a needle. What hangs and grows in that mouth comes along, late: curtains,
flowers with teeth, washing, the knitting, the ends of the scarf."""
from all_gobs import *

KNOCKS = (1.20, 1.42, 1.64, 2.42, 2.55, 2.68, 2.81, 2.94, 3.07)                               # somebody wants to get out: politely first, then not

# where the knitting lies on the chin, and what moves it there
CHIN = (((0.20, -0.572, 0.28), (("throat1", 0.90), ("jaw", 0.10))), ((0.20, -0.604, 0.22), (("throat1", 0.72), ("throat2", 0.18), ("jaw", 0.10))),
        ((0.20, -0.598, 0.16), (("throat1", 0.53), ("throat2", 0.40), ("jaw", 0.07))), ((0.20, -0.590, 0.09), (("throat1", 0.25), ("throat2", 0.75))))

FLOOR = {"throat1": (("throat2", (0.157, -0.391, 0.0)), ("throat2", (-0.10, -0.42, 0.005))),                                      # their lowest points
         "knot.R": (("knot.R", (-0.226, -0.656, 0.066)),), "knot.L": (("knot.L", (0.04, -0.658, 0.023)),)}


def swollen(pose, bone, point):
    """As carried(), but it also knows what has been blown up."""
    while bone:
        size, at = pose.size.get(bone, V((1, 1, 1))), pose.rest[bone].inverted() @ V(point)
        point = pose.rest[bone] @ (pose.quat[bone].to_matrix() @ V((at.x * size.x, at.y * size.y, at.z * size.z)) + V(pose.loc[bone]))
        bone = pose.bones[bone].parent
    return point


class Bertha(Household):
    """Moves like every Gob, bats her lashes, and can shut her door."""

    def clips(self):
        made = {**super().clips(), "trick": Clip(5.0, self.trick, loop=False)}
        return {name: also(clip, self.lay) for name, clip in made.items()}

    # ------------------------------------------------------------- what hangs and grows

    def drift(self, t):
        """How far things that hang swing while nothing happens: (ahead, to its left) in degrees. The same as what the spit does."""
        after = ring(t % 8, self.bumps["idle"][0], 0.5, 0.5)
        return 2.5 * wave(t, 4) + 2.0 * wave(t, 8 / 5, 0.3) + 9 * after, 4.5 * wave(t, 8 / 3, 0.1) + 12 * after

    def loose(self, pose, swing):
        """swing: seconds ago -> (ahead, to its left) in degrees, how the house threw everything then. What is soft follows later and further."""
        def follow(name, late, soft, most, up=-1):
            """up: 1 for what stands, -1 for what hangs."""
            if name in pose.bones:
                ahead, aside = (most * math.tanh(a * soft / most) for a in swing(late))
                pose.turn(name, x=up * ahead, y=up * aside)
        for side, late in ((".R", 0.04), (".L", 0.10)):
            follow("curtain1" + side, late, 0.55, 20)
            follow("curtain2" + side, late + 0.13, 1.5, 48)
            follow("knot" + side, late + 0.06, 1.1, 24)
        for i in (1, 2, 3):
            follow(f"sock{i}", 0.05 + 0.045 * i, 1.5 + 0.3 * i, 70)
        for i in range(1, 7):
            follow(f"daisy{i}", 0.03 + 0.028 * ((i * 5) % 7), 1.0 + 0.16 * (i % 3), 34, 1)
        follow("trough", 0.02, 0.35, 9)
        follow("bun", 0.10, 0.75, 17, 1)
        for i, late in ((1, 0.05), (2, 0.09)):                                                # the balls of hair roll to and fro
            if f"ball{i}" in pose.bones:
                ahead, aside = (30 * math.tanh(a * 1.6 / 30) for a in swing(late))
                pose.turn(f"ball{i}", x=ahead, y=aside)
                pose.move(f"ball{i}", x=0.0008 * aside, y=-0.0008 * ahead)
        ahead, aside = swing(0.09)
        pose.turn("knit3", x=-9 * math.tanh(max(ahead, 0.15 * ahead) * 0.5 / 9), y=-7 * math.tanh(aside * 0.5 / 7))
        ahead, aside = swing(0.24)
        pose.turn("knit4", x=-14 * math.tanh(max(ahead, 0.15 * ahead) * 0.7 / 14), y=-9 * math.tanh(aside * 0.7 / 9))

    def lay(self, pose, _):
        """The knitting hangs straight down, lies on the chin, however far that is blown up, and its end is dragged over the floor."""
        for bone, lowest in FLOOR.items():                                                    # the chin rests on the floor, it does not hang through it
            pose.move(bone, z=max(0.0, -min(swollen(pose, low, V(point)).z for low, point in lowest)))
        over, lip = self.who.bones["knit2"].tail, V((0.20, -0.512, 0.34))
        pose.move("knit2", *(carried(pose, "jaw", over + V((0, -0.016, 0.010))) - carried(pose, "knit2", over)))             # on the lip, not on the tongue
        pose.move("knit3", y=min(0.0, 0.5 * (swollen(pose, "throat1", lip) - carried(pose, "jaw", lip)).y) - 0.006)
        chin = [sum((swollen(pose, bone, point) * k for bone, k in parts), V((0, 0, 0))) for point, parts in CHIN]
        fall = (pose.world("jaw").to_3x3() @ pose.rest["jaw"].to_3x3().inverted()) @ V((0, 0, -1))
        back = math.degrees(math.atan2(-fall.y, -fall.z))                                     # how far what it hangs on throws it ahead
        for bone, below in (("knit3", chin[:3]), ("knit4", chin[2:])):
            pose.turn(bone, x=back)
            top, tip = swollen(pose, bone, self.who.bones[bone].head), swollen(pose, bone, self.who.bones[bone].tail)
            ahead = lambda p: math.degrees(math.atan2(top.y - p.y, max(top.z - p.z, 0.10)))
            back = 2 * math.log1p(math.exp(min((max(map(ahead, below)) - ahead(tip)) / 2, 40)))
            pose.turn(bone, x=-back)
        way = swollen(pose, "knit4", self.who.bones["knit4"].tail) - self.who.bones["knit4"].tail
        shift_(pose, "knit5", 0.8 * way.x, 0.8 * way.y)

    def garden(self, pose, t, seconds):
        """Each flower sways by itself, those with teeth snap at whatever flies past, those with eyes look after it.
        All are still at the start and the end."""
        for i in range(1, 7):
            snap = sum(pulse(t, seconds * ((i * 0.37 + n * 0.31) % 1), 0.05, 0.20) for n in range(2 if seconds > 3 else 1)) if i in (1, 3, 4) else 0.0
            own = math.sin(math.pi * t / seconds) ** 2
            pose.turn(f"daisy{i}", x=(8 * wave(t, seconds / max(1, round(seconds / 2.7)), i * 0.19)) * own + 30 * snap,
                      y=10 * wave(t, seconds / max(1, round(seconds / 4)), i * 0.37) * own)
        for i, shift in ((2, 0.0), (5, 0.58)):
            u = (t / seconds + shift) % 1
            x, z = 0.0, 0.0
            for at, down, left in ((0.06, 12, 24), (0.30, -8, -20), (0.42, 5, 12), (0.52, 0, 0), (0.60, -12, 18), (0.80, 0, 0)):
                k = min(max((u - at) * seconds / 0.05, 0), 1)
                x, z = x + (down - x) * k, z + (left - z) * k
            pose.turn(f"eyeDaisy{i}", x=x, z=z)
        grow(pose, "grubs", 1 + 0.16 * math.sin(math.pi * t / seconds) ** 2 * wave(t, seconds / max(1, round(seconds / 1.3))))     # in and out of their holes

    # ------------------------------------------------------------------- Mrs. Crumb

    def hand(self, pose, name, x=0.0, y=0.0, z=0.0):
        lean(pose, "lodger_" + name, x, y, z, self.facing)

    def stitch(self, t, beat):
        """What her four hands do at this second. The upper ones cross the needles, the lower ones pull the wool after every second stitch."""
        a, b, c, d = wave(t, beat), wave(t, beat, 0.27), wave(t, beat * 2, 0.1), wave(t, beat * 2, 0.6)
        pull, tug = max(0.0, c) ** 2, max(0.0, -c) ** 2
        return {"arm1.R": (6 * a, -5 * b, 0), "arm2.R": (19 * a, 0, 14 * b), "arm1.L": (-5 * a, 4 * c, 0), "arm2.L": (-17 * a, 0, 12 * wave(t, beat, 0.4)),
                "arm3.R": (-9 * pull, 12 * pull, 0), "arm4.R": (18 * pull + 5 * b, 0, -15 * pull), "arm3.L": (8 * d, -9 * tug, 0),
                "arm4.L": (-15 * tug, 0, 11 * wave(t, beat * 2, 0.7)),
                "head": (2.5 * b, 0, 2 * c)}

    def knit(self, pose, t, beat=0.5, much=1.0, right=0.0, left=0.0, once=False):
        """right, left: 1 takes this one of the lower hands out of it, because it has something else to do.
        once: on top of rest(), for clips that play once."""
        first = self.stitch(0.0, 0.5) if once else {}
        busy = {"arm3.R": right, "arm4.R": right, "arm3.L": left, "arm4.L": left}
        for name, now in self.stitch(t, beat).items():
            k = much * (1 - busy.get(name, 0))
            self.hand(pose, name, *(k * n - f for n, f in zip(now, first.get(name, (0, 0, 0)))))

    def put(self, pose, side, k, goal, elbow=None):
        """One of the lower hands goes to a point of the world, k: 0 to 1 of the way. elbow: where that points, in her own axes."""
        if k <= 0:
            return
        upper, lower = "lodger_arm3" + side, "lodger_arm4" + side
        shoulder, joint, end = pose.world(upper).translation, pose.world(lower).translation, carried(pose, lower, self.who.bones[lower].tail)
        pole = (joint - (shoulder + end) / 2).normalized()
        if elbow:
            pole = pole.lerp(self.own(*elbow), k)
        pose.reach(upper, lower, end.lerp(goal, k), pole)

    def own(self, x, y, z):
        """A way along Mrs. Crumb's own axes: to her left, back, up."""
        return Matrix.Rotation(math.radians(self.facing), 3, "Z") @ V((x, y, z))

    def point(self, pose, k, wag=0.0, far=0.0):
        """One hand leaves the knitting and holds its needle up like a finger.
        wag: -1 to her right, 1 to her left. far: 0 to 1, how far it is stretched out ahead."""
        neck = pose.world("lodger_head").translation
        self.put(pose, ".R", k, neck + self.own(-0.165 + 0.050 * wag, -0.090 - 0.075 * far, 0.135 - 0.018 * abs(wag) - 0.02 * far), (-0.7, 0.3, -0.6))

    def slip(self, pose, k):
        """Her glasses slide down her nose, 1 is as far as they go."""
        shift_(pose, "glasses", 0.002 * k, -0.007 * k, -0.019 * k, self.facing)
        lean(pose, "glasses", 9 * k, -7 * k, 0, self.facing)

    # ------------------------------------------------------------------- Bertha

    def gape(self, pose, s):
        """How far the door is shut: 0 as in idle, 1 lip on lip, below 0 wider than ever. The tongue stays level, so that nobody is thrown off a chair."""
        pose.turn("head", x=17 * s)
        pose.turn("jaw", x=-19 * s)
        pose.turn("tongue", x=17 * max(0.0, s))

    def bat(self, pose, t, *moments):
        """The lashes, one eye a little after the other."""
        for eye, late in (("eye.R", 0.0), ("eye.L", 0.045)):
            self.look(pose, eye, 0, 0, blink(t - late, *moments, shut=0.05, hold=0.03))

    # ------------------------------------------------------------------- the clips

    def idle(self, pose, t):
        super().idle(pose, t)
        w = t % 8
        self.loose(pose, lambda ago: self.drift(t - ago))
        self.garden(pose, w, 8)
        self.bat(pose, w, 3.82, 4.04, 4.26)                                                  # the house has jolted, and she is so sorry
        up = hold(w, 5.05, 5.25, 6.05, 6.35)                                                  # the big eye looks in, and she tells it where to look
        jab = pulse(w, 5.42, 0.06, 0.12) + pulse(w, 5.70, 0.05, 0.16)
        push = hold(w, 7.02, 7.22, 7.34, 7.56)
        self.knit(pose, t, right=up, left=push)
        pose.turn("lodger_head", x=-16 * up - 5 * jab + 7 * hold(w, 3.4, 3.5, 4.4, 4.9), z=8 * up)
        self.point(pose, up, 0.3 * wave(w, 0.4), jab)
        jolt = self.bumps["idle"][0]
        self.slip(pose, (0.25 * ease(w, 0.8, 3.2) + 0.75 * ease(w, jolt + 0.03, jolt + 0.14)) * (1 - ease(w, 7.20, 7.34)))
        if "glasses" in pose.bones:                                                           # and she pushes them up again
            self.put(pose, ".L", push, pose.world("glasses").translation + self.own(0.030, -0.020, -0.022))
        grow(pose, "grubs", 1 - 0.28 * hold(w, jolt, jolt + 0.06, jolt + 0.9, jolt + 1.7))
        flinch = pulse(w, 5.46, 0.05, 0.14) * 0.5 + pulse(w, 5.74, 0.05, 0.50)
        pose.turn("stalk", x=-26 * flinch, y=-7 * flinch)
        pose.turn("bump.L", x=-12 * flinch)

    def walk(self, pose, t):                                                                 # stride 0.55 m in 2.0 s
        super().walk(pose, t)
        T = self.pace
        self.loose(pose, lambda ago: (13 * wave(t - ago, T / 2, 0.05), 15 * wave(t - ago, T, 0.02)))
        self.garden(pose, t, T)
        self.knit(pose, t, T / 4, 0.8)

    def talk(self, pose, t):
        """Mrs. Crumb does the talking. After a while Bertha has something to add: one word, and everybody has to hold on."""
        super().talk(pose, t)
        says = lambda ago: babble((t - ago) % 4, 4)
        word, low = hold(t, 2.35, 2.62, 2.95, 3.30), hold(t, 2.45, 2.75, 3.05, 3.50)
        nag = ease(wave(t, 4, 0.1), -0.25, 0.45)
        pose.turn("head", x=-12 * word, y=2.5 * word)
        pose.turn("jaw", x=4 * word, z=4 * word)
        pose.turn("stalk", x=-9 * low, y=6 * low)
        self.look(pose, "eye.L", 0, 0, 0.6 * word)
        self.loose(pose, lambda ago: (16 * (says(ago) - says(ago + 0.14)) + 3 * wave(t - ago, 2)
                                      + 30 * (ring(t - ago, 2.5, 0.6, 0.3) + 0.6 * ring(t - ago, 3.2, 0.5, 0.2)) * (1 - ease(t, 3.6, 3.95)),
                                      5 * wave(t - ago, 4 / 3) + 4 * wave(t - ago, 2, 0.3)))
        self.garden(pose, t, 4)
        self.knit(pose, t, 0.5, 0.8, right=nag)
        self.point(pose, nag, wave(t, 0.5), 0.5 * max(0.0, wave(t, 1.0, 0.2)))

    def greet(self, pose, t):
        """Like everybody's, and then she bats her lashes at you, the curtains open, and a needle waves from inside."""
        super().greet(pose, t)
        k, out = hold(t, 0.15, 0.65, 1.85, 2.4), 1 - ease(t, 2.1, 2.5)
        h = hold(t, 0.45, 0.75, 1.9, 2.3)
        self.loose(pose, lambda ago: (10 * ring(t - ago, 0.25, 0.6, 0.4) * out,
                                      11 * hold(t - ago, 0.15, 0.65, 1.85, 2.3) + 6 * wave(t - ago - 0.55, 0.42) * k * out))
        self.garden(pose, t, 2.6)
        self.bat(pose, t, 1.34, 1.54, 1.74)
        pose.turn("curtain1.R", y=15 * hold(t, 0.35, 0.7, 1.8, 2.4))
        pose.turn("curtain1.L", y=-12 * hold(t, 0.45, 0.9, 1.95, 2.5))
        self.knit(pose, t, 2.6 / 6, right=h, once=True)
        self.point(pose, h, 1.3 * wave(t, 0.34))

    def hit(self, pose, t):
        """Four arms, six flowers and the washing go up into the air."""
        super().hit(pose, t)
        out = 1 - ease(t, 0.62, 0.86)
        over = ring(t, 0.13, 0.34, 0.17) * out
        self.loose(pose, lambda ago: (60 * ease(t - ago * 0.5, 0.0, 0.10) * (1 - ease(t - ago, 0.12, 0.60)) + 26 * ring(t - ago, 0.2, 0.3, 0.16) * out,
                                      16 * over))
        self.garden(pose, t, 0.9)
        up, high = ease(t, 0.03, 0.14) * (1 - ease(t, 0.22, 0.60)), pulse(t, 0.02, 0.11, 0.24)
        self.slip(pose, -1.6 * up)
        grow(pose, "grubs", 1 + 0.5 * up)
        for name, hop in (("doormat", 0.030), ("ball1", 0.055), ("ball2", 0.075)):
            shift_(pose, name, 0, 0, hop * high)
        lean(pose, "doormat", -14 * high, 6 * high)
        self.knit(pose, t, 0.45, once=True)
        for name, x, y in (("arm1.R", -52, 26), ("arm2.R", -34, 0), ("arm1.L", -66, -18), ("arm2.L", -24, 0), ("arm3.R", -14, 52), ("arm4.R", -60, -30),
                           ("arm3.L", -22, -40), ("arm4.L", -74, 24)):
            self.hand(pose, name, x * up, y * up)

    def trick(self, pose, t):
        """She has had enough, and shuts the door. Somebody knocks."""
        self.rest(pose)
        knock, late = (min(1.0, sum(pulse(t - ago, m, 0.035, 0.11) for m in KNOCKS)) for ago in (0.0, 0.05))
        hard, out = 0.6 + 0.4 * ease(t, 2.0, 2.4), 1 - ease(t, 4.3, 4.9)
        shut = ease(t, 0.34, 0.42) * (1 - ease(t, 3.24, 3.35))
        wide = 0.28 * hold(t, 0.05, 0.27, 0.32, 0.40) + 0.34 * hold(t, 3.28, 3.44, 3.95, 4.6)
        slam, free = ring(t, 0.41, 0.24, 0.15), ring(t, 3.34, 0.30, 0.25) * out
        chew = shut * hold(t, 0.55, 0.7, 1.05, 1.15) * wave(t, 0.36)
        angry = hold(t, 2.36, 2.46, 3.10, 3.24)
        self.gape(pose, 1.05 * shut * (1 - 0.20 * hard * knock) - wide)
        pose.turn("jaw", z=5 * chew)
        pose.move("tongue", z=-0.05 * shut)
        pose.turn("head", x=1.5 * late, y=1.5 * shut + 2.5 * hard * knock * shut, z=-3 * chew)
        pose.move("hips", x=-0.012 * hard * late, z=-0.040 * shut + 0.012 * late - 0.018 * slam + 0.030 * wide)
        pose.turn("hips", x=2 * shut - 3 * wide, y=-1.8 * hard * late)
        shift_(pose, "cheek.L", 0.095 * hard * knock * shut, -0.050 * hard * knock * shut, 0.02 * knock)
        shift_(pose, "cheek.R", -0.030 * shut * max(0.0, chew), 0, 0)
        shift_(pose, "sneer.L", 0, -0.045 * hard * late * shut, 0.015 * late * shut)
        shift_(pose, "sneer.R", 0, 0, -0.012 * shut)
        pose.move("knit3", y=-0.05 * shut, z=0.01 * shut)                                      # the knitting comes out between the lips, like a second tongue
        for side in (".R", ".L"):                                                             # the curtains bunch up, or they would hang through the floor
            grow(pose, "curtain2" + side, 1 + 0.25 * shut, 1 - 0.55 * shut)
        grow(pose, "throat1", 1 + 0.22 * shut - 0.15 * wide, 1, 1 + 0.26 * shut - 0.15 * wide)
        # first she looks down at what talks in there, then into the air, as if nothing was, then at the cheek, and at last she rolls her eyes
        stare, away, hear = hold(t, 0.06, 0.16, 0.56, 0.66), hold(t, 0.70, 0.78, 1.24, 1.29), hold(t, 1.30, 1.35, 1.85, 1.90)
        dunno, roll = hold(t, 1.98, 2.03, 2.34, 2.39), hold(t, 3.50, 3.70, 4.30, 4.6)
        pose.turn("stalk", x=19 * stare - 12 * away + 7 * hear + 9 * angry * late - 8 * roll + 10 * slam + 9 * free,
                  y=-13 * away + 15 * hear + 7 * angry + 6 * slam, z=-14 * away + 10 * hear)
        pose.turn("bump.L", x=9 * stare - 6 * away + 10 * hard * late + 8 * slam, y=8 * hear)
        pose.turn("bump.R", x=6 * stare - 5 * away + 3 * late)
        bored = blink(t, 2.10, shut=0.09, hold=0.05)
        self.look(pose, "eye.R", 14 * stare - 20 * away + 27 * hear + 20 * roll * wave(t, 0.8, -0.2), -19 * stare + 19 * away - 8 * hear + 17 * roll,
                  max(0.30 * stare, bored, 0.85 * angry, 0.25 * roll))
        self.look(pose, "eye.L", -12 * stare - 16 * away + 10 * hear + 24 * roll * wave(t, 0.8), -22 * stare + 17 * away - 20 * hear - 6 * dunno + 20 * roll,
                  max(0.35 * stare, 0.9 * bored, 0.5 * angry * late, 0.2 * roll))
        for i, n in enumerate(self.small):
            self.look(pose, n, 18 * hear - 14 * away, 10 * away - 8 * stare, max(0.9 * angry, blink(t, 0.5 + 0.14 * i, 2.0 + 0.1 * i)))
        self.drum(pose, t, 0.72, ".R", 1)
        for i in range(1, 7):
            if f"finger{i}.L" in pose.bones:
                pose.bend(f"finger{i}.L", 26 * angry + 20 * slam * out)
        throw = lambda ago: (sum(-9 * hard * ring(t - ago, m, 0.26, 0.10) for m in KNOCKS) - 30 * ring(t - ago, 0.40, 0.42, 0.22)
                             + 46 * ring(t - ago, 3.30, 0.5, 0.28) * out,
                             8 * ring(t - ago, 0.42, 0.5, 0.2) + sum(6 * hard * ring(t - ago, m, 0.3, 0.1) for m in KNOCKS)
                             + 9 * ring(t - ago, 3.36, 0.5, 0.3) * out)
        self.dangle(pose, throw)
        self.loose(pose, throw)
        self.garden(pose, t, 5)
        self.stand(pose)
        duck, scold = hold(t, 0.28, 0.40, 3.24, 3.36), hold(t, 3.34, 3.52, 4.40, 4.80)
        fast = scold * wave(t, 0.26)
        self.lodger(pose, x=24 * duck - 9 * scold, down=0.045 * duck - 0.018 * scold,
                    head=(12 * duck - 13 * scold + 5 * fast, 7 * scold * wave(t, 0.52), 9 * scold), jaw=8 * scold + 20 * scold * max(0.0, wave(t, 0.21)))
        self.knit(pose, t, 0.5, right=max(shut, scold), left=shut, once=True)
        self.point(pose, scold, 1.2 * wave(t, 0.26), 0.8 * max(0.0, wave(t, 0.52, 0.2)))
        self.slip(pose, ease(t, 0.36, 0.44) * (1 - ease(t, 4.35, 4.75)))


def clips(who):
    return Bertha(who, seed=2, arms=0, pace=2.0).clips()
