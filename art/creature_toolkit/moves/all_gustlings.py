"""How Gustlings move: in a storm that never stops and always comes from their right (-X). Everything loose on them flutters to the lee side.

    from all_gustlings import *

    def clips(who):
        storm = Storm(who, seed=2, arms=(0.2, 1.0))                  # arms: how freely the right and the left one move, 0 for one that holds something

        def things(pose, t, seconds, wind):                          # what only this one has. Runs in every clip by itself
            storm.flap(pose, "scarf", 8, t, seconds, 8, wind=wind)
        storm.things = things
        out = storm.clips()                                          # all six, ready to use

        def trick(pose, t):
            storm.start(pose, t, 4.0)                                # as idle begins, while the wind goes on
            storm.nod(pose, z=30 * hold(t, 0.5, 0.7, 2.0, 2.4))      # your own on top
            storm.plant(pose)                                        # last of all: the feet stay on the ground
        out["trick"] = Clip(4.0, trick, loop=False)
        return out

Signs: y=+ tips to the lee side (and lets down what flies to the lee side), x=+ bows ahead and opens a jaw, z=+ turns to the lee side."""
from creature import *


def beat(seconds, every):
    """About so many seconds, but in such a way that a clip that loops ends where it began."""
    return seconds / max(1, round(seconds / every))


def spike(t, at, length=0.16):
    """A sudden twitch: there in a quarter of its time, gone in the rest."""
    return ease(t, at, at + length * 0.25) * (1 - ease(t, at + length * 0.35, at + length))


def ringing(t, start, seconds=0.28, fade=0.5):
    """What goes on swinging after a blow: 0 before it, then to and fro and weaker."""
    return 0.0 if t <= start else math.sin(math.tau * (t - start) / seconds) * math.exp(-(t - start) / fade) * ease(t, start, start + 0.04)


def dart(t, looks):
    """Where an eye looks, as degrees up and to the lee side. looks: (second, up, to the lee side). It jumps within 0.05 s and then stays."""
    x = z = 0.0
    for when, up, side in looks:
        k = ease(t, when, when + 0.05)
        x, z = x + (up - x) * k, z + (side - z) * k
    return x, z


def halted(t, moments, still=0.5, catch=0.7):
    """The time of a body that stands dead still for a moment before each of these seconds and makes up for it afterwards. Then a twitch is a shock."""
    for at in moments:
        if at - still < t < at:
            return at - still
        if at <= t < at + catch:
            return at - still + (t - at) * (still + catch) / catch
    return t


class Storm:
    """One of them in the wind.
    seed: another one blinks and looks about at other moments. arms: how freely the right and the left arm move. jaw: how far it hangs, in degrees.
    lean: how hard they lean into the wind. wander: how far the eyes dart. flies: its feet are not on the ground.
    edges: {"lid.R": (height of its edge in degrees, its slant)} for lids that are not those of the shared body."""

    def __init__(self, who, seed=1, arms=(0.6, 1.0), jaw=9.0, lean=1.0, wander=17, flies=False, edges=None):
        b = self.bones = who.bones
        self.who, self.seed, self.arms, self.jaw, self.lean, self.flies = who, seed, {".R": arms[0], ".L": arms[1]}, jaw, lean, flies
        self.s = (b["head"].tail - b["hips"].head).length / 0.78                      # 1 for one of 1.4 m
        self.edges = {**(who.at.get("edges") or {}), **(edges or {})}
        self.things = lambda pose, t, seconds, wind: None
        self.halts = ()                                                               # seconds of idle before which the body stands dead still
        self.legs = [] if flies else [side for side in (".R", ".L") if "thigh" + side in b]
        self.ankle = {side: b["foot" + side].head for side in self.legs}
        self.pole = {side: self._aside("thigh" + side, "shin" + side) for side in self.legs}
        self.elbow = {side: self._aside("upperarm" + side, "forearm" + side) for side in (".R", ".L") if "upperarm" + side in b}
        self.leg = (b["shin.L"].tail - b["thigh.L"].head).length if self.legs else 0.5
        self.lift = 45.0                                                               # how far the arm on the lee side has to go up to wave
        if "upperarm.L" in b:
            arm = b["hand.L"].head - b["upperarm.L"].head
            self.lift = min(max(38 - math.degrees(math.atan2(arm.z, abs(arm.x))), 20), 80)
        rng = np.random.default_rng(seed + 50)
        self.looks, self.blinks = {}, {}
        for k, eye_ in enumerate([n for n in b if n.startswith("eye")]):
            when, looks = float(rng.uniform(0.5, 1.3)) + 0.2 * k, []
            while when < 7.0:
                looks.append((when, float(rng.uniform(-0.6, 0.6)) * wander, float(rng.choice((-1, 1)) * rng.uniform(0.45, 1.0)) * wander))
                when += float(rng.uniform(0.5, 1.7))
            self.looks[eye_] = [*looks, (7.45 + 0.1 * (k % 3), 0.0, 0.0)]
            self.blinks[eye_[3:]] = sorted(float(v) for v in rng.uniform((0.5, 4.2), (3.6, 7.2)))

    def _aside(self, upper, lower):
        """To which side a knee or an elbow points."""
        a, joint, c = self.bones[upper].head, self.bones[lower].head, self.bones[lower].tail
        way = (c - a).normalized()
        return (joint - a) - way * way.dot(joint - a)

    # the weather

    def gust(self, t, seconds):
        """How hard it blows right now, 0 to 1."""
        a = 0.13 * self.seed
        long, short, puff = wave(t, beat(seconds, 8), a - 0.2), wave(t, beat(seconds, 2.7), 2.1 * a), wave(t, beat(seconds, 1.1), 3.3 * a)
        return min(max(0.52 + 0.30 * long + 0.20 * short + 0.10 * puff, 0), 1)

    def flap(self, pose, name, count, t, seconds, degrees=8.0, side="", wind=1.0, late=0.13, every=0.42, droop=16.0, shift=0.0):
        """Something that flies to the lee side: bones name1, name2 ... (+ side), or one bone if count is 0. Each of them comes later and swings further
        than the one before. In a lull it sinks, and without any wind (wind=0) it hangs down."""
        for i in range(max(count, 1)):
            bone = f"{name}{i + 1 if count else ''}{side}"
            if bone not in self.bones:
                return
            g = self.gust(t, seconds) * wind
            far, fast = degrees * 1.2 ** i * (0.30 + 0.85 * g) * min(1.0, 0.15 + wind), beat(seconds, every)
            flutter = far * wave(t, fast, shift - late * i) + 0.45 * far * wave(t, beat(seconds, every * 0.37), 2.3 * shift - late * 1.7 * i)
            sink = droop * (0.55 - g) * (0.6 if i else 1.0) + (1 - wind) * (62.0 if i == 0 else 20.0 / i)
            pose.turn(bone, y=flutter + sink, z=0.55 * far * wave(t, beat(seconds, every * 1.6), shift + 0.3 - late * i))

    def weather(self, pose, t, seconds, wind=1.0):
        """All that flutters on everybody: fur, ears, lips, tongue, slime, brows. wind: 1 as always, 0 for a calm, 1.5 for the gust of the year."""
        flap = lambda name, count, degrees, **more: self.flap(pose, name, count, t, seconds, degrees, wind=wind, **more)
        for i in range(1, 5):
            flap(f"fur{i}", 0, 9 + i, shift=0.21 * i, every=0.50)
        flap("ear", 2, 11, side=".R", shift=0.1)
        flap("ear", 2, 13, side=".L", shift=0.55, every=0.38)
        flap("cheek", 0, 7, shift=0.4, every=0.27, droop=8)
        flap("tongue", 3, 7, shift=0.7, every=0.55, droop=10)
        flap("snot", 2, 9, shift=0.15, every=0.47, droop=22)
        flap("drool", 2, 9, shift=0.8, every=0.62, droop=24)
        flap("brow", 0, 8, side=".R", shift=0.3, every=0.35)
        flap("brow", 0, 9, side=".L", shift=0.9, every=0.41)
        if "tear" in self.bones:                                                       # it grows at the corner of the eye until the wind takes it
            p = (t / beat(seconds, 2.7) + 0.35) % 1
            big, off = 0.25 + 1.0 * ease(p, 0.0, 0.70), ease(p, 0.76, 0.98)
            pose.scale("tear", big * (1 - 0.9 * off), (big + 0.5 * off) * (1 - 0.8 * ease(p, 0.90, 1.0)), big * (1 - 0.9 * off))
            pose.move("tear", x=0.30 * self.s * off * wind, z=-0.06 * self.s * off * (1 - wind))
        self.things(pose, t, seconds, wind)

    # eyes

    def shut(self, pose, side, amount=1.0):
        """Closes an eye, side ".R", ".L" or "3", so that upper and lower lid meet."""
        up, low = self.edges.get("lid" + side), self.edges.get("low" + side)
        if not up or "lid" + side not in self.bones:
            return
        floor = low[0] if low and "low" + side in self.bones else -58.0
        meet = floor + 0.30 * (up[0] - floor)
        for bone, edge, over in (("lid" + side, up, 7), ("low" + side, low, -7)):
            if edge and bone in self.bones:
                pose.turn(bone, y=edge[1] * amount)
                pose.turn(bone, x=(edge[0] - meet + over) * amount)

    def wide(self, pose, side, degrees):
        """Tears an eye open: the upper lid goes up, the lower one down."""
        for bone, way in (("lid" + side, -1), ("low" + side, 0.6)):
            if bone in self.bones:
                pose.turn(bone, x=way * degrees)

    def eyes(self, pose, t, seconds, amount=1.0):
        """They dart, each on its own. The big one trembles in a gust, and nobody blinks together with anybody."""
        for name, looks in self.looks.items():
            up, lee = dart(t, [q for q in looks[:-1] if q[0] < seconds - 0.5] + [(min(looks[-1][0], seconds - 0.4), 0.0, 0.0)])
            jitter = 1.5 * self.gust(t, seconds) * (name == "eye.L")
            pose.turn(name, x=-up * amount + jitter * wave(t, beat(seconds, 0.137)), z=lee * amount + jitter * wave(t, beat(seconds, 0.171)))
        for side, moments in self.blinks.items():
            self.shut(pose, side, blink(t, *[m for m in moments if m < seconds - 0.35]))
            if "lid" + side in self.bones and side != "3":
                pose.turn("lid" + side, x=(3.5 if side == ".L" else -3.5) * self.gust(t, seconds) * wave(t, beat(seconds, 0.31)))

    # the body

    def plant(self, pose, steps=None):
        """The feet stay where they are, whatever the hips do. steps: {".L": (x, y, z, degrees)} moves one, and lets its toes hang by so many degrees."""
        for side in self.legs:
            x, y, z, toes = (steps or {}).get(side, (0, 0, 0, 0))
            tilt, toe = math.radians(toes), self.ankle[side].y - self.bones["foot" + side].tail.y                 # no toe cap and no heel goes into the ground
            z = max(z, toe * (1.3 * math.sin(tilt) if tilt > 0 else -0.6 * math.sin(tilt)) + self.ankle[side].z * (math.cos(tilt) - 1))
            pose.reach("thigh" + side, "shin" + side, self.ankle[side] + V((x, y, z)), self.pole[side])
            pose.aim("foot" + side, x=toes)

    def nod(self, pose, **turns):
        """Turns the head, and the neck of those who have one."""
        if "neck" in self.bones:
            pose.turn("neck", **{axis: 0.45 * v for axis, v in turns.items()})
            turns = {axis: 0.55 * v for axis, v in turns.items()}
        pose.turn("head", **turns)

    def grip(self, pose, side, bone):
        """The hand stays on something that another bone carries, such as a cap on a head. Call it when everything else is in place."""
        there = pose.world(bone) @ pose.rest[bone].inverted()
        pose.reach("upperarm" + side, "forearm" + side, there @ self.bones["hand" + side].head, self.elbow[side])
        pose._set_world_turn("hand" + side, there.to_quaternion() @ pose.rest["hand" + side].to_quaternion())

    def breathe(self, pose, x, how=1.0):
        """x: -1 empty, 1 full. Ribs and belly swell, and the shoulders go up with them."""
        big = 1 + 0.065 * how * x
        pose.scale("spine", big)
        pose.scale("chest", 1 / big)
        pose.move("chest", z=0.010 * self.s * how * x)
        pose.turn("chest", x=-3.0 * how * x)
        self.nod(pose, x=3.4 * how * x)
        for side, out in ((".R", 1), (".L", -1)):
            if "upperarm" + side in self.bones:
                pose.turn("upperarm" + side, y=(4.0 if out > 0 else -5.5) * how * x * max(self.arms[side], 0.25))

    def stand(self, pose, t, seconds=8.0):
        """They lean into the wind, give way a little when it comes, and nearly fall over when it lets go."""
        s, g, later = self.s, self.gust(t, seconds), self.gust(t - 0.45, seconds)
        pushed = g - later                                                             # they notice every gust too late
        pose.move("hips", x=(0.030 + 0.16 * pushed) * s, y=0.012 * s * wave(t, beat(seconds, 4), 0.1), z=-(0.016 + 0.030 * abs(pushed) + 0.014 * later) * s)
        pose.turn("hips", y=3.0 * pushed * 4, z=2.5 * wave(t, beat(seconds, 8), 0.3))
        pose.turn("spine", y=self.lean * (-9.0 * (later - 0.5) + 14 * pushed), x=3.0 + 4.0 * later)
        pose.turn("chest", y=self.lean * (-4.0 * (later - 0.5) + 8 * pushed), z=2.0 * wave(t, beat(seconds, 8), 0.55))
        self.nod(pose, y=7.0 * (later - 0.5) + 10 * pushed + 2.5 * wave(t, beat(seconds, 4), 0.6), z=5.0 * wave(t, beat(seconds, 8), 0.35), x=-3.0 * later)
        self.breathe(pose, wave(t, beat(seconds, 4), 0.02))
        pose.turn("jaw", x=self.jaw * (0.55 + 0.45 * g) + 1.6 * g * wave(t, beat(seconds, 0.155)), z=3.0 * (g - 0.5))
        free = self.arms
        for side, way in ((".R", 1), (".L", -1)):
            if "upperarm" + side in self.bones and not self.flies:
                k = free[side]
                pose.turn("upperarm" + side, y=(6.0 if way > 0 else -10.0) * (g - 0.5) * k, x=4.0 * k * wave(t, beat(seconds, 4), 0.3 + 0.2 * way))
                pose.turn("forearm" + side, y=-9.0 * k * (self.gust(t - 0.15, seconds) - 0.5), z=5.0 * k * wave(t, beat(seconds, 2.7), 0.2 * way))
                pose.turn("hand" + side, y=7.0 * k * wave(t, beat(seconds, 0.62), 0.3 * way) * g, x=6.0 * k * wave(t, beat(seconds, 1.3), 0.2))
        self.plant(pose)

    def start(self, pose, t, seconds, wind=1.0, eyes=0.0):
        """For clips that play once: as idle begins, but the wind goes on. Then add your own, and call plant() at the end."""
        self.stand(pose, 0.0)
        self.weather(pose, t, seconds, wind)
        if eyes:
            self.eyes(pose, t, seconds, eyes)

    # the six clips

    def idle(self, pose, t):
        self.stand(pose, halted(t, self.halts))
        self.weather(pose, t, 8.0)
        self.eyes(pose, halted(t, self.halts, catch=0.3), 8.0)
        k = spike(t, 2.35, 0.17) + 0.7 * spike(t, 2.58, 0.13)                           # twitches: a shoulder, half the face, the neck, a hand
        if "upperarm.R" in self.bones:
            pose.turn("upperarm.R", y=11 * k * max(self.arms[".R"], 0.3), x=-6 * k)
            pose.turn("hand.L", x=26 * spike(t, 3.62, 0.15) * max(self.arms[".L"], 0.3), z=18 * spike(t, 3.80, 0.12) * max(self.arms[".L"], 0.3))
        pose.turn("chest", y=3.5 * k)
        k = spike(t, 4.78, 0.20)
        pose.turn("cheek", y=-24 * k, z=-16 * k)
        pose.turn("jaw", z=9 * k, x=-5 * k)
        for bone, degrees in (("low.L", -17), ("brow.L", -26), ("lid.L", 15)):
            if bone in self.bones:
                pose.turn(bone, **{"y" if bone[0] == "b" else "x": degrees * k})
        k = spike(t, 6.32, 0.20) - 0.5 * spike(t, 6.55, 0.22)
        self.nod(pose, y=-13 * k, z=15 * k, x=-5 * k)
        self.plant(pose)

    # one round of walk() covers stride() metres
    WALK, CONTACT = 1.5, {".R": 0.68, ".L": 0.58}

    def stride(self):
        return round(1.12 * self.leg, 2)

    def _step(self, side, p):
        """Where a foot is at p (0..1) of a round, which begins when it comes down. On the ground it moves back evenly."""
        on, far, s = self.CONTACT[side], self.stride(), self.s
        heavy = side == ".R"                                                           # the one on the windy side drags, the other one is thrown ahead
        if p < on:
            k = p / on
            return 0.0, far * (p - on / 2), 0.055 * s * ease(k, 0.80, 1.0), 30 * ease(k, 0.80, 1.0) - 14 * (1 - ease(k, 0.0, 0.12)) * (not heavy)
        w = (p - on) / (1 - on)
        m, a, b = far * (1 - on), far * on / 2, -far * on / 2
        y = (2 * w ** 3 - 3 * w * w + 1) * a + (w ** 3 - 2 * w * w + w) * m + (3 * w * w - 2 * w ** 3) * b + (w ** 3 - w * w) * m
        up = math.sin(math.pi * w) ** 0.8
        lift = 0.055 * s * (1 - ease(w, 0.0, 0.7)) + (0.020 * s if heavy else 0.30 * self.leg) * up
        if heavy:
            return 0.02 * s * up, y, lift, 30 * (1 - ease(w, 0.45, 0.95)) + 8 * up
        return 0.10 * s * up, y, lift, 30 * (1 - ease(w, 0.1, 0.5)) - 14 * ease(w, 0.5, 1.0)

    def walk(self, pose, t):
        """Against the wind: one leg drags, the other one is thrown ahead, and in between the storm takes half a step back."""
        T, s, p = self.WALK, self.s, t / self.WALK
        self.weather(pose, t, T, 1.15)
        back = ease(p, 0.40, 0.58) * (1 - ease(p, 0.62, 1.0))                            # the gust, just when only the dragging leg holds them
        side = wave(p, 1, 0.30)                                                        # 1: all the weight on the left one
        pose.move("hips", x=(0.045 * side + 0.050 * back) * s, y=0.075 * back * s, z=-(0.050 + 0.026 * wave(p, 0.5, 0.05)) * self.leg - 0.02 * s * back)
        pose.turn("hips", y=6 * side - 2, z=10 * wave(p, 1, 0.02), x=4)
        pose.turn("spine", x=9 - 9 * back, y=-7 * self.lean - 5 * side + 10 * back, z=-7 * wave(p, 1, 0.0))
        pose.turn("chest", x=6 - 7 * back + 3 * wave(p, 0.5, 0.1), y=-4 * side + 6 * back, z=-9 * wave(p, 1, -0.03))
        self.nod(pose, x=-11 + 5 * wave(p, 0.5, -0.06) - 6 * back, y=5 * self.lean + 7 * wave(p, 1, 0.15) + 8 * back, z=6 * wave(p, 1, -0.10))
        pose.turn("jaw", x=self.jaw * 0.7 + 7 * (0.5 + 0.5 * wave(p, 0.5, -0.16)), z=3 * side)
        for side_, way in ((".R", 1), (".L", -1)):
            if "upperarm" + side_ in self.bones and not self.flies:
                k, swing = self.arms[side_], wave(p, 1, 0.27 if way > 0 else 0.77)
                pose.turn("upperarm" + side_, x=(14 if way > 0 else 27) * swing * k, y=(-9 if way < 0 else 4) * back * k)
                pose.turn("forearm" + side_, x=(10 if way > 0 else 22) * wave(p, 1, 0.15 if way > 0 else 0.65) * k - 12 * k, y=-20 * back * k * (way < 0))
                pose.turn("hand" + side_, x=16 * wave(p, 1, 0.05 if way > 0 else 0.55) * k, z=8 * wave(p, 0.5) * k)
        for name in self.looks:
            pose.turn(name, x=3 * wave(p, 0.5, 0.2), z=(9 if name == "eye.R" else -4) * wave(p, 1, 0.4))
        self.shut(pose, ".R", 0.55 * back)
        self.plant(pose, {side_: self._step(side_, (p + (0.0 if side_ == ".L" else 0.47)) % 1) for side_ in self.legs})

    def talk(self, pose, t):
        """Shouting, because nobody hears anything here. The hand on the lee side helps."""
        self.stand(pose, t, 4.0)
        self.weather(pose, t, 4.0, 1.0)
        self.eyes(pose, t, 4.0, 0.7)
        mouth, soon = babble(t), babble(t + 0.07)
        pose.turn("jaw", x=23 * mouth - 4, z=6 * wave(t, 4 / 3) * mouth)
        pose.turn("cheek", y=-13 * soon, z=8 * mouth)
        self.nod(pose, x=-7 * soon + 4 * wave(t, 2), y=8 * wave(t, 4, 0.1) + 4 * wave(t, 1.0, 0.2), z=9 * wave(t, 2, 0.35))
        pose.turn("chest", x=3 * mouth, z=5 * wave(t, 2, 0.28))
        for bone, degrees in (("drool1", -16), ("drool2", -22), ("tongue2", -10), ("tongue3", -16)):
            if bone in self.bones:
                pose.turn(bone, y=degrees * (babble(t - 0.06) - 0.35))
        for bone, degrees in (("brow.R", 12), ("brow.L", -16)):
            if bone in self.bones:
                pose.turn(bone, y=degrees * max(0.0, wave(t, 2, 0.1 if degrees > 0 else 0.45)))
        if "upperarm.L" in self.bones and not self.flies:
            k, up = self.arms[".L"], 0.5 + 0.5 * wave(t, 2, -0.1)
            pose.turn("upperarm.L", y=-(12 + 16 * up) * k * math.sin(math.pi * min(1, t * 2, (4 - t) * 2) / 2), x=-10 * up * k)
            pose.turn("forearm.L", y=-26 * up * k, z=16 * wave(t, 4 / 3, 0.1) * k)
            pose.turn("hand.L", y=-18 * wave(t, 1, 0.1) * k, z=20 * wave(t, 4 / 3, -0.05) * k)
            pose.turn("upperarm.R", x=-8 * self.arms[".R"] * max(0.0, wave(t, 4, 0.6)))
        self.plant(pose)

    def greet(self, pose, t):
        """Ducks, throws the arm on the lee side up and waves. The wind takes the arm, and nearly the rest as well."""
        s = self.s
        self.start(pose, t, 2.6)
        down, up, blown = hold(t, 0.0, 0.22, 0.24, 0.42), hold(t, 0.26, 0.46, 1.95, 2.50), hold(t, 1.28, 1.52, 1.62, 2.20)
        flail = math.sin(math.tau * (t - 0.45) / 0.32) * hold(t, 0.42, 0.55, 1.20, 1.40)
        pose.move("hips", z=(-0.055 * down + 0.020 * up) * s, x=(0.09 * blown - 0.02 * up) * s)
        pose.turn("hips", y=7 * blown)
        pose.turn("spine", x=12 * down - 7 * up, y=-5 * up + 20 * blown)
        pose.turn("chest", x=6 * down - 4 * up, y=-4 * up + 9 * blown, z=-6 * up)
        self.nod(pose, x=10 * down - 9 * up, y=-9 * up - 10 * blown + 3 * flail, z=-8 * up)
        pose.turn("jaw", x=-6 * down + 20 * hold(t, 0.34, 0.50, 1.10, 1.50) + 16 * hold(t, 1.34, 1.46, 1.70, 2.20))
        if "upperarm.L" in self.bones and not self.flies:
            k = max(self.arms[".L"], 0.25)
            pose.turn("upperarm.L", y=(18 * down - self.lift * up + 34 * blown) * k, x=(-26 * up + 40 * blown) * k)
            shake = lambda late: 26 * math.sin(math.tau * (t - 0.45 - late) / 0.32) * hold(t, 0.37 + late, 0.50 + late, 1.15 + late, 1.35 + late)
            pose.turn("forearm.L", x=-16 * up * k, y=(-10 * up + shake(0.05) + 30 * blown) * k)
            pose.turn("hand.L", y=(shake(0.11) + 30 * blown) * k)
            pose.turn("upperarm.R", y=-22 * blown * max(self.arms[".R"], 0.2), x=-16 * blown * max(self.arms[".R"], 0.2))
        for side in (".R", ".L"):
            self.wide(pose, side, 12 * hold(t, 0.30, 0.42, 1.1, 1.3) + 16 * hold(t, 1.30, 1.40, 1.75, 2.1))
        self.shut(pose, ".R", blink(t, 0.08, 2.15))
        self.shut(pose, ".L", blink(t, 0.12))
        self.shut(pose, "3", blink(t, 0.75, 1.9))
        lifted = hold(t, 1.34, 1.56, 1.66, 1.96)                                        # only the left foot is left on the ground
        self.plant(pose, {".R": (0.05 * s * lifted, -0.02 * s * lifted, 0.10 * s * lifted, 26 * lifted)})

    def hit(self, pose, t):
        """Quick and big, and a long time to get everything back to where it was."""
        s = self.s
        self.start(pose, t, 0.95)
        k, after = ease(t, 0.0, 0.055) * (1 - ease(t, 0.12, 0.90)), ringing(t, 0.07, 0.30, 0.20) * (1 - ease(t, 0.6, 0.95))
        soft = ease(t, 0.03, 0.14) * (1 - ease(t, 0.20, 0.95))                           # what is loose comes later
        pose.move("hips", y=0.11 * s * k, z=-0.07 * s * k, x=0.05 * s * k)
        pose.turn("spine", x=-17 * k, y=8 * k)
        pose.turn("chest", x=-13 * k + 4 * after, z=12 * k)
        self.nod(pose, x=-30 * k + 12 * after, y=17 * k, z=20 * k + 8 * after)
        pose.turn("jaw", x=27 * k + 7 * after, z=-12 * k)
        pose.turn("cheek", y=-30 * soft, z=26 * k)
        for i, bone in enumerate(("ear1.R", "ear1.L", "fur4", "fur3", "fur2", "tongue2", "tongue3", "snot1", "drool1")):
            if bone in self.bones:
                pose.turn(bone, y=-26 * soft * (1 if i % 2 else 0.7) + 9 * ringing(t, 0.10 + 0.01 * i, 0.26, 0.18) * (1 - ease(t, 0.6, 0.95)), z=-24 * soft)
        if "upperarm.L" in self.bones and not self.flies:
            for side, way in ((".R", 1), (".L", -1)):
                free = max(self.arms[side], 0.2)
                pose.turn("upperarm" + side, x=(-40 if way > 0 else -26) * k * free, y=way * (20 if way > 0 else 38) * k * free)
                pose.turn("forearm" + side, x=-28 * soft * free, y=-16 * soft * free)
                pose.turn("hand" + side, x=30 * soft * free)
        if "eye.L" in self.bones:
            big = 1 + 0.13 * ease(t, 0.03, 0.08) * (1 - ease(t, 0.16, 0.50))             # the big one nearly pops out
            pose.scale("eye.L", big)
            pose.move("eye.L", y=-0.10 * (big - 1) * s)
            self.wide(pose, ".L", 14 * k)
        self.shut(pose, ".R", hold(t, 0.0, 0.05, 0.38, 0.55))
        self.shut(pose, "3", hold(t, 0.02, 0.07, 0.50, 0.70))
        self.plant(pose, {".L": (0.02 * s * k, -0.04 * s * k, 0.05 * s * k, -18 * k)})

    def trick(self, pose, t):
        """The wind stops. They lean against it, so they tip over and hang there on one leg, until it comes back."""
        s = self.s
        calm = hold(t, 0.35, 0.60, 2.55, 2.70)
        self.start(pose, t, 4.0, 1 - calm + 0.8 * hold(t, 2.62, 2.72, 3.1, 3.8))
        tip, back = ease(t, 0.50, 1.15) * (1 - ease(t, 2.60, 2.84)), hold(t, 2.66, 2.86, 2.96, 3.75)
        wobble = math.sin(math.tau * (t - 1.1) / 0.62) * hold(t, 1.0, 1.3, 2.3, 2.6)
        pose.move("hips", x=(-0.17 * tip + 0.03 * wobble + 0.11 * back) * s, z=-0.055 * s * tip)
        pose.turn("hips", y=-11 * tip + 3 * wobble + 7 * back)
        pose.turn("spine", y=-16 * tip + 5 * wobble + 17 * back, x=-6 * tip)
        pose.turn("chest", y=-9 * tip - 4 * wobble + 9 * back)
        self.nod(pose, y=24 * tip + 6 * wobble - 8 * back, x=-7 * tip, z=10 * hold(t, 1.5, 1.6, 1.9, 2.0) - 14 * hold(t, 2.0, 2.1, 2.5, 2.6))
        pose.turn("jaw", x=15 * tip + 14 * back)
        if "upperarm.L" in self.bones and not self.flies:
            turn_ = math.tau * (t - 0.6) / 0.42
            for side, way in ((".R", 1), (".L", -1)):
                free = max(self.arms[side], 0.15)
                out = (way * 42 + 20 * math.sin(turn_ + way)) * tip - 30 * back * (way < 0)
                pose.turn("upperarm" + side, x=26 * math.cos(turn_ + way) * tip * free, y=out * free)
                pose.turn("forearm" + side, x=-20 * tip * free, y=14 * math.sin(turn_ + way - 0.9) * tip * free)
        for side in (".R", ".L", "3"):
            self.wide(pose, side, 13 * hold(t, 0.62, 0.70, 2.4, 2.6))
            self.shut(pose, side, blink(t, {".R": 1.52, ".L": 1.74, "3": 1.25}[side]) + hold(t, 2.66, 2.72, 2.9, 3.05) * (side != ".L"))
        for name in self.looks:
            pose.turn(name, z=-16 * hold(t, 0.70, 0.75, 1.55, 1.60) + 18 * hold(t, 1.98, 2.03, 2.5, 2.55), x=9 * hold(t, 1.2, 1.25, 1.9, 1.95))
        hop = back * (1 - ease(t, 3.0, 3.4))
        self.plant(pose, {".L": (0.05 * s * tip, 0.03 * s * tip, 0.20 * s * tip, 22 * tip), ".R": (0.07 * s * hop, 0, 0.07 * s * hop, 12 * hop)})

    def clips(self):
        if self.legs:
            log(f"One round of walk covers {self.stride()} m in {self.WALK} s.")
        return {"idle": Clip(8.0, self.idle), "walk": Clip(self.WALK, self.walk), "talk": Clip(4.0, self.talk), "greet": Clip(2.6, self.greet, loop=False),
                "hit": Clip(0.95, self.hit, loop=False), "trick": Clip(4.0, self.trick, loop=False)}
