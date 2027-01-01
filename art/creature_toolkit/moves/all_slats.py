"""How all Slats move: six clips for the joints of the shared body, and for every eye, lid, feeler and string that somebody has hung onto it.

    from all_slats import *


    def clips(who):
        out = slat_clips(who, seed=4, stride=0.8, shut={"lid.R": 95})       # what these do: see Mover
        out["trick"] = Clip(4, trick, loop=False)
        return out

They are as flat as paper, and every movement is about that: a page that curls while it breathes and turns in every draught, that walks
edge first like a doll cut out of paper, and flaps like a flag when somebody hits it.

Directions for pose.turn(): y tilts in the plane of the board (below 0 to the side of the nose, which is also how the jaw opens),
z turns the page (above 0 the nose comes to the front), x bends it (above 0 the top comes to the front).
"""
from creature import *

BODY = ("root", "hips", "spine", "chest", "head", "jaw", "flap.R", "flap.L")
OUT = {".R": 1, ".L": -1}                                      # turn an arm this way round y, and it goes up and away from the body


def darts(seconds, seed, wide=20.0, high=11.0):
    """A gaze that never rests: gives (to the side, down) in degrees at t seconds. It jumps within 0.05 s, then it stays, at odd moments."""
    rng = np.random.default_rng(seed)
    stops, at = [], float(rng.uniform(0.15, 0.9))
    while at < seconds - 0.35:
        stops.append((at, float(rng.uniform(-wide, wide)), float(rng.uniform(-high, high))))
        at += float(rng.choice((0.13, 0.3, 0.7, 1.3))) * float(rng.uniform(0.8, 1.5))
    stops.append((seconds - 0.10, 0.0, 0.0))

    def gaze(t):
        side = down = 0.0
        for when, a, b in stops:
            k = ease(t, when, when + 0.05)
            side, down = side + (a - side) * k, down + (b - down) * k
        return side, down
    return gaze


def jerk(t, *moments, long=0.16):
    """A twitch: there and back again within so many seconds."""
    return max([0.0] + [hold(t, m, m + 0.3 * long, m + 0.4 * long, m + long) for m in moments])


def flutter(t, start, beats, fades, late=0.0):
    """Swings that die away. beats: how many in a second. fades: 3 is slow, 8 is soon over."""
    s = t - start - late
    return math.sin(math.tau * beats * s) * math.exp(-s * fades) if s > 0 else 0.0


def dip(part):
    """1 just after a foot has come down, 0 for most of the round. part: of a round, 0 to 1."""
    return (0.5 + 0.5 * math.cos(math.tau * (part - 0.10))) ** 3


class Mover:
    """One Slat on the move.
    seed: every one of them twitches at other moments. breath: how deep. hang: degrees the jaw hangs open. chatter: how far it opens in a talk.
    shut: degrees that close a lid, one number or {"lid.R": 95}. wide: how far the eyes look about.
    stride: metres of one round of steps. round_: seconds of it. edge: how far the board turns away to walk, 90 is edge first. limp: 0 to 1.
    lean: degrees it leans ahead when it walks. arms: how far they swing. waves: which arm greets, and how far upper arm and forearm go up.
    wild: how much everything swings that hangs on it. still: bones that the movements leave alone."""

    def __init__(self, who, seed=0, breath=1.0, hang=5.0, chatter=13.0, shut=70.0, wide=20.0, stride=0.5, round_=1.3, edge=82.0, limp=0.6, lean=6.0,
                 arms=1.0, waves=(".L", 62.0, 48.0), wild=1.0, still=()):
        self.bones, self.breath, self.hang, self.chatter, self.wild, self.arms, self.waves = who.bones, breath, hang, chatter, wild, arms, waves
        self.stride, self.round, self.edge, self.limp, self.lean = stride, round_, edge, limp, lean
        self.eyes = [n for n in self.bones if n.startswith("eye") and n not in still]
        self.lids = {n: shut.get(n, 70.0) if isinstance(shut, dict) else shut for n in self.bones if n.startswith("lid") and n not in still}
        self.gazes = {(n, s): darts(s, seed * 31 + 7 * i + s, wide) for i, n in enumerate(self.eyes) for s in (4, 8)}
        rng = np.random.default_rng(seed + 900)
        self.blinks = {n: [(k + rng.uniform(0.1, 0.9)) * 2.6 for k in range(3)] for n in self.lids}
        self.sides = [s for s in (".R", ".L") if "upperarm" + s in self.bones]
        self.loose = self._loose(still)
        self.seed = seed

    def _loose(self, still):
        """Everything else, as chains: names one after the other, and whether they hang down."""
        joints = [a + s for a in ("upperarm", "forearm", "hand", "thigh", "shin", "foot") for s in (".R", ".L")]
        free = [n for n in self.bones if n not in BODY and n not in joints and not n.startswith(("eye", "lid")) and n not in still]
        stem = lambda n: n.rstrip("0123456789")
        chains = []
        for name in free:
            parent = self.bones[name].parent
            if parent in free and stem(parent) == stem(name):
                continue
            chain_ = [name]
            while True:
                more = [n for n in free if self.bones[n].parent == chain_[-1] and stem(n) == stem(name)]
                if not more:
                    break
                chain_.append(more[0])
            first, last = self.bones[chain_[0]], self.bones[chain_[-1]]
            chains.append((chain_, last.tail.z < first.head.z))
        return chains

    def clips(self):
        return {"idle": Clip(8, self.idle), "walk": Clip(self.round, self.walk), "talk": Clip(4, self.talk), "greet": Clip(2.6, self.greet, False),
                "hit": Clip(1.0, self.hit, False), "trick": Clip(4, self.trick, False)}

    # ------------------------------------------------------------ small things

    def turn(self, pose, name, **degrees):
        if name in self.bones:
            pose.turn(name, **degrees)

    def things(self, pose, t, seconds, k=1.0):
        """Feelers, strings, tongues and drops: each in its own time, and each joint a little later than the one before."""
        for j, (names, hangs) in enumerate(self.loose):
            rounds = max(1, round(seconds / (1.6, 2.7, 2.0, 1.3)[(j + self.seed) % 4]))
            size = self.wild * k * (3.5 if hangs else 6.0)
            for i, name in enumerate(names):
                late, grows = 0.17 * j - 0.11 * i, 1 + 0.35 * i
                pose.turn(name, y=size * grows * wave(t, seconds / rounds, late), x=0.7 * size * grows * wave(t, seconds / (rounds + 1), late + 0.3))

    def look(self, pose, t, seconds, k=1.0):
        """Every eye looks somewhere else, and every lid blinks when it likes."""
        for n in self.eyes:
            side, down = self.gazes[n, seconds](t)
            pose.turn(n, z=side * k, x=down * k)
            self.turn(pose, n.replace("eye", "lid", 1), x=max(-14.0, 0.7 * down * k))
        for n, angle in self.lids.items():
            pose.turn(n, x=angle * blink(t, *[m for m in self.blinks[n] if m < seconds - 0.5]))

    def breathe(self, pose, t, k=1.0):
        """4 seconds. The board widens, both edges curl, and a slow wave runs up through the page."""
        b = self.breath * k
        air, late, later = wave(t, 4), wave(t, 4, -0.08), wave(t, 4, -0.19)
        pose.move("chest", z=0.014 * b * air)
        pose.move("flap.R", x=-0.028 * b * late, z=0.010 * b * late)
        pose.move("flap.L", x=0.020 * b * later, z=0.018 * b * later)
        pose.turn("flap.R", z=b * (3 + 13 * late))
        pose.turn("flap.L", z=-b * (5 + 16 * later))
        for name, size, shift in (("spine", 2.5, 0.0), ("chest", -4.0, -0.12), ("head", 4.5, -0.24)):
            pose.turn(name, x=b * size * wave(t, 4, shift))

    def dangle(self, pose, t, k=1.0):
        """4 seconds. The arms never hang still."""
        for side, shift in ((".R", 0.10), (".L", 0.43)):
            if side in self.sides:
                for name, size, late in (("upperarm", 3.0, 0.0), ("forearm", 5.0, -0.10), ("hand", 9.0, -0.21)):
                    pose.turn(name + side, y=k * size * wave(t, 4, shift + late), x=k * 0.8 * size * wave(t, 2, shift + late + 0.2))

    def gape(self, pose, t, seconds, more=0.0):
        """The jaw hangs and trembles."""
        shiver = 1.1 * wave(t, seconds / round(seconds * 7.25)) * (0.5 + 0.5 * wave(t, seconds / round(seconds / 4 * 2), 0.3))
        pose.turn("jaw", y=-(self.hang + 1.6 * wave(t, 4, -0.15) + shiver + more))

    # -------------------------------------------------------------------- legs

    def foot(self, pose, side, ankle, tip=0.0, yaw=0.0):
        """Puts a foot where it belongs, whatever the body does: the ankle at a place in the world, the toes up by tip degrees.
        A leg with a knee bends. A stiff one slides up behind the board instead, as the leg of a paper doll does."""
        thigh, shin = "thigh" + side, "shin" + side
        if thigh not in self.bones:
            return
        b, parent = self.bones[thigh], self.bones[thigh].parent
        carried = pose.world(parent).to_quaternion() @ pose.rest[parent].to_quaternion().inverted()
        ankle = V(ankle)
        if shin in self.bones:
            pose.reach(thigh, shin, ankle, carried @ pose._bend_side(thigh, shin))
        else:
            hip, was = pose.world(thigh).translation, carried @ (b.tail - b.head)
            way = (ankle - hip).normalized()
            pose._set_world_turn(thigh, was.rotation_difference(way) @ carried @ pose.rest[thigh].to_quaternion())
            pose.loc[thigh] = pose.loc[thigh] + (carried @ pose.rest[thigh].to_quaternion()).inverted() @ (ankle - hip - way * was.length)
        pose.aim("foot" + side, y=tip, z=yaw)

    def stand(self, pose):
        """Both feet stay where they are."""
        for side in (".R", ".L"):
            if "foot" + side in self.bones:
                self.foot(pose, side, self.bones["foot" + side].head)

    def step(self, pose, side, part, down=0.62, lift=0.09):
        """One foot of a round of steps, part 0 to 1: it lands in front, goes back evenly with the ground, and swings to the front again."""
        rest, hips = self.bones["foot" + side].head, self.bones["hips"].head
        other = self.bones["foot" + (".L" if side == ".R" else ".R")].head
        middle = hips.y + 0.65 * rest.x + 0.35 * other.x - hips.x - 0.25 * (rest.x - other.x)
        toes = (self.bones["foot" + side].tail - rest).length
        part %= 1
        if part < down:
            ahead, up, out = self.stride * (down / 2 - part), 0.0, 0.0
            tip = 14 * (1 - ease(part, 0, 0.10)) - 26 * ease(part, down * 0.72, down)
        else:
            s = (part - down) / (1 - down)
            ahead, up, out = self.stride * down * (ease(s, 0, 1) - 0.5), lift * math.sin(math.pi * s ** 0.8), math.sin(math.pi * s)
            tip = -26 * (1 - ease(s, 0, 0.5)) + 14 * ease(s, 0.5, 1)
        up += math.sin(math.radians(max(0.0, -tip))) * toes * 0.8
        across = (1 if side == ".R" else -1) * (0.020 + 0.045 * out)
        self.foot(pose, side, (hips.x + across, middle - ahead, rest.z + up), tip, 90)

    # ---------------------------------------------------------------- the clips

    def idle(self, pose, t):
        """8 seconds. It breathes, gapes, twitches, and once a draught turns it like a page."""
        self.breathe(pose, t, 1 + 0.25 * wave(t, 8))
        self.dangle(pose, t)
        self.gape(pose, t, 8, 7 * jerk(t, 6.55, long=0.3))
        self.look(pose, t, 8)
        self.things(pose, t, 8)
        slow = wave(t, 8)
        pose.move("hips", x=0.026 * slow, z=-0.008 + 0.008 * wave(t, 8, 0.25))
        pose.turn("hips", y=2.2 * slow)
        pose.turn("chest", y=-4.0 * wave(t, 8, -0.06))
        cock = 15 * hold(t, 0.95, 1.05, 2.35, 2.9) - 11 * hold(t, 4.75, 4.84, 6.1, 7.2)          # the head snaps to one side, as a bird's does, and stays
        pose.turn("head", y=3.5 * wave(t, 8, -0.14) + cock, z=0.5 * cock)
        page = hold(t, 2.9, 3.5, 3.7, 4.3)                     # the draught
        for name, share in (("hips", 0.2), ("spine", 0.3), ("chest", 0.35), ("head", 0.25)):
            pose.turn(name, z=42 * share * page)
        for late, name, size in ((0.0, "flap.L", 30), (0.07, "flap.R", -20), (0.12, "head", 5)):
            pose.turn(name, z=size * flutter(t, 3.9, 2.6, 2.6, late) * (1 - ease(t, 6.0, 7.5)))
        pose.turn("head", y=-9 * jerk(t, 1.62, 1.84), z=10 * jerk(t, 1.62))           # twitches: the head, a shoulder with its fingers, half the face
        for side in self.sides:
            at = {".R": 5.05, ".L": 5.62}[side]
            pose.turn("upperarm" + side, y=OUT[side] * 11 * jerk(t, at, long=0.2))
            pose.turn("hand" + side, y=-OUT[side] * 28 * jerk(t, at + 0.05, at + 0.24, long=0.18))
        self.turn(pose, "lid.L", x=0.6 * self.lids.get("lid.L", 0) * jerk(t, 6.5, 6.72, long=0.2))
        self.stand(pose)

    def walk(self, pose, t):
        """One round of two steps, edge first. The left foot comes late and drags."""
        whole, part = self.round, t / self.round
        beat = lambda shift=0.0, times=1: wave(t, whole / times, shift)
        late = 0.5 + 0.06 * self.limp
        heavy = dip(part) + (1 - 0.5 * self.limp) * dip(part - late)
        pose.move("hips", z=-0.018 - 0.030 * heavy)
        pose.turn("hips", y=-self.lean * 0.4 - 2.5 * beat(0.1), x=4.5 * beat(0.04))
        pose.turn("spine", y=-self.lean * 0.3 + 2.0 * beat(0.02, 2), x=-3.0 * beat(-0.05))
        pose.turn("chest", y=-self.lean * 0.3 - 3.5 * beat(-0.06, 2), x=-4.0 * beat(-0.10), z=5 * beat(-0.1))
        pose.move("head", x=-0.022 * beat(-0.1, 2))
        pose.turn("head", y=self.lean * 0.5 + 6.0 * beat(-0.12, 2), x=5.0 * beat(-0.18), z=-0.30 * self.edge + 6 * beat(-0.2))
        pose.turn("flap.R", z=4 + 9 * beat(-0.15, 2))
        pose.turn("flap.L", z=-6 - 17 * beat(-0.28, 2) - 7 * beat(-0.1, 3))
        for side in self.sides:
            k = self.arms * (1 if side == ".R" else -1.2)
            pose.turn("upperarm" + side, y=k * 20 * beat(0.02), x=4 * beat(0.1, 2))
            pose.turn("forearm" + side, y=k * 16 * beat(-0.08) - 6 * self.arms)
            pose.turn("hand" + side, y=k * 24 * beat(-0.20), x=10 * beat(-0.25, 2))
        pose.turn("jaw", y=-self.hang - 7 * dip(part - 0.06) - 4 * dip(part - late - 0.06))
        self.things(pose, t, whole, 1.5)
        for n in self.eyes:
            pose.turn(n, x=7 * beat(0.1 * len(n), 2), z=-10 + 5 * beat(0.2 * len(n)))
        pose.turn("hips", z=self.edge)
        self.steps(pose, t)

    def steps(self, pose, t):
        """Both feet of walk. Call it once more after anything of your own that moves the hips, or the feet go along with them."""
        part, late = t / self.round, 0.5 + 0.06 * self.limp
        self.step(pose, ".R", part, 0.62, 0.10)
        self.step(pose, ".L", part - late, 0.66, 0.10 - 0.05 * self.limp)

    def talk(self, pose, t):
        """4 seconds of chatter, with a hand for every half of it."""
        self.breathe(pose, t, 0.9)
        self.dangle(pose, t, 1.2)
        word = babble(t)
        self.gape(pose, t, 4, self.chatter * word)
        self.look(pose, t, 4, 0.8)
        self.things(pose, t, 4, 1.35)
        pose.move("hips", x=0.012 * wave(t, 4), z=-0.006 + 0.006 * wave(t, 4, 0.25))
        pose.turn("hips", z=9 * wave(t, 4, 0.0))
        pose.turn("chest", y=-3.5 * wave(t, 2, 0.08), z=6 * wave(t, 4, -0.08))
        pose.turn("head", y=5 * wave(t, 2, -0.02) - 5 * word, x=-4 * word, z=8 * wave(t, 4, -0.16))
        for side, a, b in ((".R", 0.25, 1.75), (".L", 1.95, 3.75)):
            if side in self.sides:
                up = self.arms * hold(t, a, a + 0.35, b - 0.5, b) * OUT[side]
                beat = wave(t, 4 / 11, 0.1)
                pose.turn("upperarm" + side, y=up * 24, x=abs(up) * 10)
                pose.turn("forearm" + side, y=up * (34 + 7 * beat))
                pose.turn("hand" + side, y=-up * (20 - 16 * wave(t, 4 / 11, -0.1)))
        self.stand(pose)

    def flip(self, pose, t, start, back, far=84.0):
        """Turns edge-on at start, so that there is only a line left, and comes back with a snap."""
        gone = ease(t, start, start + 0.28) * (1 - ease(t, back, back + 0.26))
        pose.turn("hips", z=far * gone)
        pose.move("hips", z=0.035 * (hold(t, start, start + 0.12, start + 0.14, start + 0.3) + hold(t, back, back + 0.12, back + 0.14, back + 0.3)))
        for name, size, late in (("spine", -9, 0.0), ("chest", -16, 0.03), ("head", -20, 0.07), ("flap.R", -26, 0.05), ("flap.L", 34, 0.09)):
            pose.turn(name, z=size * flutter(t, back + 0.20, 2.4, 3.6, late))
        return gone

    def rest(self, pose, t, seconds, k=1.0):
        """What a clip that plays once begins and ends with: the first moment of idle, with feelers and strings that go on moving."""
        self.idle(pose, 0.0)
        self.things(pose, t, seconds, k * min(1.0, 4 * ease(t, 0, seconds / 2) * (1 - ease(t, seconds / 2, seconds))))

    def greet(self, pose, t):
        """It vanishes, opens like a door, and waves with a bow to the side of its nose."""
        self.rest(pose, t, 2.6, 1.6)
        self.flip(pose, t, 0.05, 0.52)
        bow, side = hold(t, 0.85, 1.20, 1.75, 2.35), self.waves[0]
        pose.turn("spine", y=-7 * bow, x=5 * bow)
        pose.turn("chest", y=-9 * bow, x=7 * bow)
        pose.turn("head", y=-8 * hold(t, 0.95, 1.30, 1.70, 2.40) + 5 * wave(t - 1.2, 0.5) * bow, x=6 * bow)
        pose.turn("jaw", y=-15 * hold(t, 0.70, 0.85, 1.9, 2.3) - 5 * bow * wave(t, 0.28))
        if side in self.sides:
            up = hold(t, 0.62, 1.00, 1.95, 2.50) * OUT[side]
            swing = wave(t - 0.9, 0.42) * hold(t, 0.90, 1.05, 1.9, 2.2)
            pose.turn("upperarm" + side, y=self.waves[1] * up)
            pose.turn("forearm" + side, y=self.waves[2] * up + 16 * swing)
            pose.turn("hand" + side, y=12 * up + 30 * wave(t - 1.0, 0.42) * abs(up))
        for n in self.eyes:
            pose.turn(n, z=-14 * hold(t, 0.1, 0.16, 0.5, 0.56), x=-6 * bow)
        self.stand_or_turn(pose, t, 0.05, 0.80)

    def stand_or_turn(self, pose, t, start, stop):
        """Feet that turn with the body from start to stop, and stand on the ground before and after that."""
        if not start < t < stop:
            self.stand(pose)

    def hit(self, pose, t):
        """A flag in a gust: it folds over backwards, flaps, and hangs there for a moment before it is a board again."""
        calm = 1 - ease(t, 0.7, 0.98)
        self.rest(pose, t, 1.0, 3.0)
        blow = ease(t, 0.0, 0.07) * (1 - ease(t, 0.12, 0.62))
        pose.move("hips", y=0.07 * blow, x=0.05 * blow, z=-0.03 * blow)
        for name, bend, tilt, flaps, late in (("spine", -15, 5, 7, 0.0), ("chest", -22, 7, 10, 0.03), ("head", -26, 12, 15, 0.07)):
            s = max(0.0, t - late)
            now = ease(s, 0.0, 0.07) * (1 - ease(s, 0.12, 0.66))
            pose.turn(name, x=bend * now + flaps * flutter(t, 0.16, 5.0, 4.5, late) * calm, y=tilt * now)
        for name, size, late in (("flap.R", -48, 0.02), ("flap.L", 58, 0.05)):
            s = max(0.0, t - late)
            now = ease(s, 0.0, 0.07) * (1 - ease(s, 0.12, 0.55))
            pose.turn(name, z=size * (now - 0.75 * flutter(t, 0.14, 5.0, 3.6, late) * calm))
        pose.turn("jaw", y=-20 * hold(t, 0.0, 0.08, 0.30, 0.85))
        for side in self.sides:
            out, late = OUT[side], 0.03 if side == ".R" else 0.0
            up = hold(t, late, 0.10 + late, 0.16 + late, 0.75 + late)
            pose.turn("upperarm" + side, y=out * 34 * up, x=26 * up)
            pose.turn("forearm" + side, y=out * 28 * hold(t, 0.04, 0.16, 0.22, 0.85), x=20 * up)
            pose.turn("hand" + side, y=out * 40 * flutter(t, 0.08, 3.2, 4.0) * calm)
        for n, angle in self.lids.items():
            pose.turn(n, x=-16 * hold(t, 0.0, 0.04, 0.2, 0.3) + angle * hold(t, 0.30, 0.36, 0.46, 0.60))
        for i, n in enumerate(self.eyes):
            pose.turn(n, z=24 * (-1) ** i * flutter(t, 0.04, 6.0, 4.5) * calm, x=16 * flutter(t, 0.06, 4.0, 4.5) * calm)
        self.stand(pose)

    def trick(self, pose, t):
        """Turns edge-on, so that nobody can see it. Waits. Peeps round its own edge. Is gone again, and comes back as if nothing had been."""
        quiet = hold(t, 0.55, 0.9, 2.7, 3.0)
        self.idle(pose, 0.0)
        self.things(pose, t, 4, 1.2 * min(1.0, 4 * ease(t, 0, 0.5) * (1 - ease(t, 3.4, 4.0))) * (1 - 0.93 * quiet))
        gone = self.flip(pose, t, 0.55, 2.95, 90)
        peep = hold(t, 1.55, 1.85, 2.25, 2.36)
        pose.turn("head", z=-46 * peep, y=-7 * peep)
        pose.turn("chest", z=-14 * peep)
        side = -22 * hold(t, 0.10, 0.15, 0.28, 0.33) + 22 * hold(t, 0.36, 0.41, 0.55, 0.62)
        for i, n in enumerate(self.eyes):
            pose.turn(n, z=side + peep * 20 * wave(t, 0.42, 0.25 * i))
        for side_ in self.sides:                               # arms close to the body, or they would give it away
            pose.turn("upperarm" + side_, y=-OUT[side_] * 14 * gone)
            pose.turn("forearm" + side_, y=-OUT[side_] * 8 * gone)
            pose.turn("hand" + side_, y=OUT[side_] * 30 * hold(t, 3.25, 3.4, 3.5, 3.9))
        pose.turn("jaw", y=self.hang * quiet - 14 * hold(t, 3.2, 3.35, 3.5, 3.9))
        self.stand_or_turn(pose, t, 0.55, 3.25)


def slat_clips(who, **habits):
    """All six clips for somebody: {name: Clip}. habits: see Mover."""
    return Mover(who, **habits).clips()
