"""The movements that every Gob and its lodger share. In moves/gob_<name>.py:

    from all_gobs import *

    def clips(who):
        gob = Household(who, seed=2, arms=0)              # arms=0: the lodger's arms are yours, because it holds something
        base = gob.clips()                                # idle 8 s, walk 1.8 s, talk 4 s, greet 2.6 s, hit 0.9 s, trick 4 s

        def knitting(pose, t):                            # your own things on top, t runs from 0 to the end of the clip
            pose.turn("lodger_arm2.R", x=12 * wave(t, 0.5))
        return {name: also(clip, knitting) for name, clip in base.items()}

Whatever hangs follows what carries it a little later. Bones that somebody does not have are left out.
Own clips that play once start with gob.rest(pose), add to it, and end with gob.stand(pose) if they move the hips."""
import random

from creature import *

LEGS = ("backleg.R", "frontleg.R", "backleg.L", "frontleg.L")
SACK = ((-0.22, -0.43, 0.0), (0.05, -0.45, 0.0), (0.22, -0.42, 0.0), (0.31, -0.33, 0.03), (-0.32, -0.32, 0.025), (-0.04, -0.22, 0.02))     # its lowest points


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


def ring(t, at, seconds=0.30, dies=0.22):
    """What trembles on after a jolt at this second: 0 before it, then swings between -1 and 1 that die away."""
    s = t - at
    return math.sin(math.tau * s / seconds) * math.exp(-s / dies) if s > 0 else 0.0


def darts(seed, seconds, count, side=26, up=15, quick=0.05):
    """Where an eye looks: still, then a jump, at odd moments. Gives a function t -> (to its left, up) in degrees, that starts and ends straight ahead."""
    rng = random.Random(seed)
    room = seconds - 0.7 - count * 0.30
    moments = [0.25 + 0.30 * i + room * c for i, c in enumerate(sorted(rng.random() for _ in range(count)))]
    spots = [(0.0, 0.0)]
    for _ in moments[:-1]:
        x = rng.uniform(0.35, 1) * side * (1 if spots[-1][0] < 0 or (spots[-1][0] == 0 and rng.random() < 0.5) else -1)
        spots.append((x, rng.uniform(-1, 0.7) * up))
    spots.append((0.0, 0.0))

    def look(t):
        t %= seconds
        now = spots[0]
        for m, a, b in zip(moments, spots, spots[1:]):
            k = min(max((t - m) / quick, 0), 1)
            if t >= m:
                now = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        return now
    return look


def lean(pose, name, x=0.0, y=0.0, z=0.0, facing=0.0):
    """pose.turn for somebody who looks facing degrees to the left: x nods, y tilts, z shakes, all in its own axes. Leaves out bones that are missing."""
    if name in pose.bones:
        pose.turn(name, z=-facing)
        pose.turn(name, x, y, z)
        pose.turn(name, z=facing)


def shift_(pose, name, x=0.0, y=0.0, z=0.0, facing=0.0):
    if name in pose.bones:
        pose.move(name, *(Matrix.Rotation(math.radians(facing), 3, "Z") @ V((x, y, z))))


def grow(pose, name, x, y=None, z=None):
    """pose.scale on top of what the bone has already."""
    if name in pose.bones:
        old = pose.size.get(name, V((1, 1, 1)))
        pose.scale(name, old.x * x, old.y * (x if y is None else y), old.z * (x if z is None else z))


def carried(pose, bone, point):
    """Where a point of the rest pose is now, if this bone carries it."""
    return pose.world(bone) @ pose.rest[bone].inverted() @ V(point)


def swollen(pose, bone, point):
    """As carried(), but it also knows what has been blown up."""
    while bone:
        size, at = pose.size.get(bone, V((1, 1, 1))), pose.rest[bone].inverted() @ V(point)
        point = pose.rest[bone] @ (pose.quat[bone].to_matrix() @ V((at.x * size.x, at.y * size.y, at.z * size.z)) + V(pose.loc[bone]))
        bone = pose.bones[bone].parent
    return point


def on_the_floor(pose, _=0.0):
    """The sack under the chin gives way where the floor is: it gets flatter and wider instead of hanging through it. The last layer of every clip."""
    deep = lambda: -min(swollen(pose, "throat2", p).z for p in SACK)
    if deep() > 0:
        high = pose.world("throat1").translation.z
        k = max(0.6, high / (high + deep()))
        grow(pose, "throat1", k ** -0.35, k, k ** -0.35)
        pose.move("throat1", z=max(0.0, deep()))


# ------------------------------------------------------------- the two of them

class Household:
    """A Gob and its lodger. seed: when and where eyes jump and muscles twitch. arms: 0 leaves the lodger's arms alone, 1 moves them, also in between.
    body: how far the lodger's trunk and head move. beat: seconds from beat to beat if the house is a club, 0.5 or 1, everything bobs to it.
    calm: how large the Gob's own movements are. sneer: how far the upper lip curls. sits: whether the lodger sits, found out by itself.
    pace: seconds of one round of walk. posture: {bone: ((degrees), (metres))}, how this one holds itself all the time.
    waves: the hand it greets with, ".L" or ".R", or "" if only the lodger does."""

    STRIDE = 0.55                                                                           # metres in one round of walk
    # lifted when, for how long: he limps
    STEPS = {"backleg.R": (0.00, 0.27), "frontleg.R": (0.21, 0.22), "backleg.L": (0.50, 0.21), "frontleg.L": (0.74, 0.22)}

    def __init__(self, who, seed=1, arms=1.0, body=1.0, beat=0.0, calm=1.0, sneer=1.0, sits=None, pace=1.8, posture=None, waves=".L"):
        self.posture, self.waves = posture or {}, waves
        self.who, self.seed, self.arms, self.body, self.beat, self.calm, self.curl, self.pace = who, seed, arms, body, beat, calm, sneer, pace
        bones = who.bones
        rng = random.Random(seed)
        self.odd = [rng.uniform(-0.35, 0.35) for _ in range(12)]                            # so that no two of them twitch at the same second
        self.small = sorted(n for n in bones if n.startswith("eyeX"))
        self.feelers = sorted((n[:-1] for n in bones if n.startswith("feeler") and n.endswith("_1")), key=lambda n: bones[n + "1"].head.x)
        self.spit = sorted((n[:-1] for n in bones if n.startswith("spit") and n.endswith("_1")), key=lambda n: bones[n + "1"].head.x)
        length = lambda n: sum((bones[n + k].tail - bones[n + k].head).length for k in "12" if n + k in bones)
        self.longest = max(self.spit, key=length) if self.spit else ""
        way = bones["lodger_jaw"].tail - bones["lodger_jaw"].head if "lodger_jaw" in bones else V((0, -1, 0))
        self.facing = math.degrees(math.atan2(way.x, -way.y))
        thigh = bones["lodger_leg1.R"].tail - bones["lodger_leg1.R"].head if "lodger_leg1.R" in bones else V((0, 0, -1))
        self.sits = abs(thigh.z) < 0.5 * thigh.length if sits is None else sits
        self.gaze = {n: darts(seed * 7 + i, 8, 6 + i % 3, 24, 13) for i, n in enumerate(["eye.R", "eye.L", *self.small])}
        self.gaze.update({"lodger_eye" + s: darts(seed * 7 + 31 + i, 8, 8, 24, 14) for i, s in enumerate((".R", ".L"))})
        self.mind = darts(seed * 7 + 51, 8, 5, 34, 14, 0.13)                                # where the lodger turns its head
        self.bumps = {"idle": [3.5 + self.odd[7]], "walk": sorted((p + a) % 1 * pace for p, a in self.STEPS.values()), "talk": [], "greet": [0.1, 2.35],
                      "hit": [0.03],
                      # seconds at which the whole house jolts, for what swings on afterwards
                      "trick": [0.85, 1.75, 2.45]}

    def clips(self):
        return {"idle": Clip(8.0, self.idle), "walk": Clip(self.pace, self.walk), "talk": Clip(4.0, self.talk), "greet": Clip(2.6, self.greet, loop=False),
                "hit": Clip(0.9, self.hit, loop=False), "trick": Clip(4.0, self.hiccups, loop=False)}

    def rest(self, pose):
        """What everything starts from and comes back to."""
        self.idle(pose, 0.0)

    # --------------------------------------------------------- layers of the Gob

    def stand(self, pose, moved=None, tips=None):
        """Puts the four feet back where they belong, whatever the hips do. moved: {leg: (x, y, z)} lifts one, tips: {leg: (x, y, z)} turns its foot.
        The posture comes in here as well, once, because the legs have to know of it."""
        if not getattr(pose, "posed", False):
            pose.posed = True
            for bone, (turned, moved_) in self.posture.items():
                pose.turn(bone, *turned)
                pose.move(bone, *moved_)
        for leg in LEGS:
            lower, foot = leg[:-2] + "2" + leg[-2:], leg.replace("leg", "foot")
            hip, knee, ankle = self.who.bones[leg].head, self.who.bones[leg].tail, self.who.bones[lower].tail
            pose.reach(leg, lower, ankle + V((moved or {}).get(leg, (0, 0, 0))), knee - (hip + ankle) / 2)
            pose.aim(foot, *(tips or {}).get(leg, (0, 0, 0)))

    def breathe(self, pose, b):
        """b from 0, all out, to about 1, full: the sack at the throat fills, and the whole heap rises."""
        pose.move("hips", z=0.048 * b)
        pose.turn("hips", x=-1.6 * b)
        pose.turn("head", x=-4.2 * b)
        grow(pose, "throat1", 1 + 0.34 * b, 1 + 0.10 * b, 1 + 0.60 * b)
        for side, late in ((".R", 1.0), (".L", 0.6)):
            grow(pose, "cheek" + side, 1 + 0.22 * b * late)

    def look(self, pose, eye, x, up, shut=0.0):
        """Turns an eye. Its lid goes along a little, and shuts: 1 is all the way."""
        cover = eye.replace("eye", "lid")
        facing = self.facing if eye.startswith("lodger") else 0.0
        lean(pose, eye, -up, 0, x, facing)
        if cover in pose.bones:
            edge = self.who.bones[cover].tail - self.who.bones[cover].head
            open_ = math.degrees(math.atan2(edge.z, math.hypot(edge.x, edge.y)))
            way = math.degrees(math.atan2(edge.x, -edge.y))
            lean(pose, cover, max(-0.45 * up, min(0.0, -open_ * 0.5)) * (1 - shut) + (open_ + 64) * shut, facing=way)

    def eyes(self, pose, t, much=1.0, shut=None):
        """All of them look about on their own, and none blinks with another one. shut: {eye: 0 to 1} on top of that."""
        o = self.odd
        lids = {"eye.R": blink(t, 1.9 + o[0], 5.3 + o[1]), "eye.L": blink(t, 3.05 + o[2], shut=0.10, hold=0.10),
                "lodger_eye.R": blink(t, 1.2, 4.1 + o[3], 6.9),
                "lodger_eye.L": blink(t, 1.26, 4.3 + o[3], 6.5), **{n: blink(t, 2.3 + o[4] + 0.16 * i, 6.1 + o[5] - 0.21 * i)
                                                                    for i, n in enumerate(self.small)}}
        for eye, gaze in self.gaze.items():
            if eye in pose.bones:
                x, up = gaze(t)
                self.look(pose, eye, x * much, up * much, max(lids.get(eye, 0), (shut or {}).get(eye, 0)))

    def dangle(self, pose, swing, much=1.0):
        """Feelers, spit and the lamp follow. swing: seconds ago -> (forwards, sideways) in degrees."""
        for i, n in enumerate(self.feelers + self.spit):
            soft = (0.9 if n in self.feelers else 1.15) * much
            for k, part in enumerate("12"):
                if n + part in pose.bones:
                    ahead, aside = swing(0.05 + 0.017 * ((i * 5) % 7) + 0.09 * k)
                    pose.turn(n + part, x=-ahead * soft * (1 + 0.7 * k), y=-aside * soft * (1 + 0.7 * k))
        ahead, aside = swing(0.12)
        pose.turn("uvula", x=-ahead * 0.9 * much, y=-aside * 0.9 * much)

    def taste(self, pose, t, seconds, degrees=34):
        """The feelers on the chin curl up one after the other, as if they licked the air."""
        for i, n in enumerate(self.feelers):
            up = max(0.0, wave(t, seconds, -0.115 * i)) ** 2 * degrees
            for k, part in enumerate("12"):
                if n + part in pose.bones:
                    pose.turn(n + part, x=-up * (0.7 + 0.9 * k), y=up * 0.35 * (1 if i % 2 else -1))

    def drip(self, pose, t, start, stop, long_=0.55):
        """The longest string of spit gets longer and longer, and snaps back."""
        if self.longest:
            k = ease(t, start, stop) ** 1.6 * (1 - ease(t, stop, stop + 0.07)) + 0.25 * ring(t, stop + 0.06, 0.26, 0.20)
            grow(pose, self.longest + "1", 1 - 0.22 * k, 1 + long_ * k, 1 - 0.22 * k)

    def drum(self, pose, t, start, side=".R", rounds=2, lift=30):
        """Bored fingers on the ground."""
        for i in range(1, 7):
            if f"finger{i}{side}" in pose.bones:
                pose.bend(f"finger{i}{side}", lift * sum(pulse(t, start + 0.075 * i + 0.56 * n, 0.07, 0.09) for n in range(rounds)))

    def sneer(self, pose, side, k):
        """Lifts one half of the upper lip off the teeth."""
        shift_(pose, "sneer" + side, 0, 0.012 * k * self.curl, 0.050 * k * self.curl)
        lean(pose, "sneer" + side, -16 * k * self.curl)

    # ------------------------------------------------------ layers of the lodger

    def plant(self, pose):
        """Feet of somebody who stands stay on the tongue."""
        if self.sits or "lodger_leg1.R" not in pose.bones:
            return
        for side in (".R", ".L"):
            upper, lower = "lodger_leg1" + side, "lodger_leg2" + side
            hip, knee, ankle = self.who.bones[upper].head, self.who.bones[upper].tail, self.who.bones[lower].tail
            tongue = pose.world("tongue").to_3x3() @ pose.rest["tongue"].to_3x3().inverted()
            pose.reach(upper, lower, carried(pose, "tongue", ankle), tongue @ (knee - (hip + ankle) / 2))

    def lodger(self, pose, x=0.0, y=0.0, z=0.0, down=0.0, aside=0.0, ahead=0.0, head=(0.0, 0.0, 0.0), ears=0.0, jaw=0.0,
               arms=((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)), bend=(0.0, 0.0)):
        """Its trunk nods x, tilts y and turns z degrees, sinks by down metres; head: the same three on top; ears: how far they fly up;
        arms: (right, left), each (forwards, outwards, inwards round itself), bend: the elbows."""
        if "lodger_hips" not in pose.bones:
            return
        f, b = self.facing, self.body
        shift_(pose, "lodger_hips", aside * b, -ahead * b, -down * b, f)
        lean(pose, "lodger_hips", x * 0.4 * b, y * 0.5 * b, z * 0.3 * b, f)
        lean(pose, "lodger_chest", x * 0.6 * b, y * 0.5 * b, z * 0.7 * b, f)
        lean(pose, "lodger_head", *(h * b for h in head), f)
        lean(pose, "lodger_jaw", jaw, 0, 0, f)
        for s, side in ((-1, ".R"), (1, ".L")):
            fly = ears * (1.0 if s < 0 else 0.8)
            lean(pose, "lodger_ear1" + side, head[2] * 0.35 * s, -s * fly * 0.55 - head[1] * 0.6, 0, f)
            lean(pose, "lodger_ear2" + side, head[2] * 0.5 * s, -s * fly * 0.75 - head[1] * 0.5, 0, f)
            (fore, out, turn), elbow = arms[0 if s < 0 else 1], bend[0 if s < 0 else 1]
            if self.arms:
                lean(pose, "lodger_arm1" + side, -fore * self.arms, -s * out * self.arms, 0, f)
                lean(pose, "lodger_arm2" + side, -elbow * self.arms, 0, s * turn * self.arms, f)
        self.plant(pose)

    # ---------------------------------------------------------------- the clips

    def bob(self, t):
        """1 on every beat, sinking to 0 before the next one. Nothing without a beat."""
        return (0.5 + 0.5 * math.cos(math.tau * t / self.beat)) ** 2 if self.beat else 0.0

    def idle(self, pose, t):
        o, c, w = self.odd, self.calm, t % 8
        deep = 0.75 if w < 4 else 1.05                                                     # every second breath is a sigh
        b = deep * ease(w % 4, 0.1, 1.45) * (1 - ease(w % 4, 1.75, 3.85)) + 0.05 * wave(t, 8 / 53) * ease(w % 4, 1.8, 2.3) * (1 - ease(w % 4, 3.0, 3.8))
        lip, jolt, half = 1.2 + o[6], 3.5 + o[7], 6.5 + o[8]                                # three twitches: the lip, a shoulder, half the face
        tug = max(pulse(w, lip), pulse(w, lip + 0.19), 0.8 * pulse(w, lip + 0.33))
        kick, after = pulse(w, jolt, 0.06, 0.16), ring(w, jolt + 0.05, 0.27, 0.25)
        tic = max(pulse(w, half + 0.17 * n, 0.04, 0.10) * (1 - 0.15 * n) for n in range(3))
        bob = self.bob(t)
        self.breathe(pose, b * c)
        pose.move("hips", x=0.030 * wave(t, 8, 0.1) * c + 0.016 * kick, z=-0.016 * bob)
        pose.turn("hips", y=2.8 * wave(t, 8, 0.05) * c + 3.6 * kick - 1.2 * after, z=2.0 * wave(t, 8, 0.3) * c)
        tremble = wave(t, 8 / 59) * max(0.0, wave(t, 8, 0.12)) ** 2
        pose.turn("jaw", x=2.8 + 2.4 * wave(t, 8 / 3, 0.4) * c + 0.9 * tremble + 2.0 * bob + 1.5 * after, y=1.2 * wave(t, 8, 0.6))
        pose.turn("tongue", x=1.4 * wave(t, 4, 0.2), y=1.8 * wave(t, 8 / 3, 0.35))
        pose.turn("throat1", y=3.5 * wave(t, 8 / 3, 0.15) + 5 * after)
        swallow = [hold(w, 7.05 + late, 7.2 + late, 7.25 + late, 7.5 + late) for late in (0.0, 0.17)]
        grow(pose, "throat1", 1 + 0.20 * swallow[0], 1, 1 + 0.24 * swallow[0])
        grow(pose, "throat2", 1 + 0.26 * swallow[1] - 0.10 * swallow[0], 1, 1 + 0.30 * swallow[1] - 0.10 * swallow[0])
        pose.turn("head", x=2.5 * swallow[0])
        self.sneer(pose, ".R", tug)
        self.sneer(pose, ".L", tic)
        shift_(pose, "cheek.L", 0.030 * tic, 0, 0.020 * tic)
        lean(pose, "cheek.R", 0, 4 * wave(t, 4, 0.3) + 7 * after)
        crane = hold(w, 4.55, 5.0, 5.9, 6.25)                                              # the eye on the stalk bends down to see what goes on in there
        pose.turn("stalk", x=5 * wave(t, 4, 0.1) + 17 * crane, y=7 * wave(t, 8, 0.3) * c + 9 * after, z=5 * wave(t, 8 / 3, 0.2) - 7 * crane)
        pose.turn("bump.L", x=3 * wave(t, 4, -0.05) + 8 * crane, y=5 * wave(t, 8, 0.2) + 6 * ring(w, jolt + 0.12, 0.27, 0.25))
        pose.turn("bump.R", x=-3 * b, y=2 * wave(t, 8 / 3, 0.6))
        self.eyes(pose, w, 1.0, {"eye.L": 0.55 * tic, "eye.R": 0.9 * tug})
        pose.turn("eye.L", x=16 * crane)
        self.dangle(pose, lambda ago: (2.5 * wave(t - ago, 4) + 2.0 * wave(t - ago, 8 / 5, 0.3) + 9 * ring(w - ago, jolt, 0.5, 0.5),
                                       4.5 * wave(t - ago, 8 / 3, 0.1) + 12 * ring(w - ago, jolt, 0.5, 0.5)))
        self.taste(pose, t, 4)
        self.drip(pose, w, 0.9, 5.6)
        self.drum(pose, w, 1.95)
        lift = {"frontleg.L": (0, 0, 0.045 * kick)}
        self.stand(pose, lift, {"frontleg.L": (12 * kick, 0, 0)})
        side, up = self.mind(w)
        before, _ = self.mind(w - 0.16)
        puff = 0.5 - 0.5 * math.cos(math.tau * t / 1.6)
        duck = hold(w, jolt + 0.10, jolt + 0.17, jolt + 0.5, jolt + 1.2)                    # the house jolts, and somebody ducks
        itch = hold(w, 5.0, 5.2, 6.1, 6.4)
        fingers = itch * wave(t, 8 / 48)
        self.lodger(pose, x=-2.5 * puff + 10 * duck, y=6 * wave(t, 4, 0.6) - 2.8 * wave(t, 8, 0.05), z=before * 0.35, down=0.010 * duck + 0.006 * bob,
                    aside=0.016 * wave(t, 4, 0.55),
                    head=(-up * 0.8 + 12 * duck + 4 * bob, -side * 0.22, side * 0.75),
                    ears=abs(side - before) * 0.9 + 26 * ring(w, jolt + 0.15, 0.35, 0.25) + 7 * bob,
                    jaw=3 + 3 * wave(t, 8 / 7) * max(0.0, wave(t, 8, 0.5)) + 5 * duck,
                    arms=((10 * duck + 3 * wave(t, 4, 0.2), 20 * duck, 0), (18 * itch + 7 * fingers, 24 * duck + 4 * wave(t, 4, 0.5), 0)),
                    bend=(25 * duck, 38 * itch + 14 * fingers))

    def walk(self, pose, t):                                                                # stride 0.55 m
        T = self.pace
        high = {"backleg.R": 0.045, "frontleg.R": 0.15, "backleg.L": 0.12, "frontleg.L": 0.11}   # the right one behind drags its toes
        moved, tips, thumps = {}, {}, 0.0
        for leg in LEGS:
            start, lift = self.STEPS[leg]
            u = (t / T - start) % 1
            far = self.STRIDE * (1 - lift)                                                  # on the ground all feet go back at the same speed
            if u < lift:
                k = u / lift
                go = far / 2 - far * ease(k, 0.05, 0.95)
                moved[leg] = (0.035 * math.sin(math.pi * k) * (-1 if leg.endswith(".R") else 1), go, high[leg] * math.sin(math.pi * min(k * 1.06, 1)) ** 0.8)
                sole = self.who.bones[leg.replace("leg", "foot")]
                # the heel goes up, the toes stay on the floor
                peel = math.degrees(math.asin(min(moved[leg][2] / (1.15 * (sole.tail - sole.head).length), 1)))
                tips[leg] = (min(38 * math.sin(math.pi * min(k * 1.5, 1)), peel) - 22 * math.sin(math.pi * max(k * 2 - 1, 0)), 0, 0)
            else:
                moved[leg] = (0, -far / 2 + far * (u - lift) / (1 - lift), 0)
            thumps += sum(ring(t + n * T, (start + lift) * T, 0.26, 0.13) for n in range(3)) * (1.0 if leg.startswith("front") else 0.5)
        roll = lambda ago: -wave(t - ago, T, 0.02)                                          # leans over the legs that stand
        surge = lambda ago: wave(t - ago, T / 2, 0.05)
        pose.move("hips", x=0.030 * roll(0), y=0.030 * surge(0.1), z=-0.030 + 0.020 * surge(0) - 0.022 * thumps)
        pose.turn("hips", x=2.0 * surge(0.1) + 1.2 * thumps, y=5.5 * roll(0), z=4.5 * wave(t, T, 0.27))
        pose.turn("head", x=-3 + 3.2 * surge(0.22) + 1.2 * thumps, y=-2.5 * roll(0.15))
        pose.turn("jaw", x=4.5 - 3.4 * surge(0.30) - 2.2 * thumps, y=1.5 * roll(0.3))
        pose.turn("tongue", x=2.5 * surge(0.35), y=-3 * roll(0.25))
        grow(pose, "throat1", 1 + 0.06 * surge(0.1), 1, 1 + 0.12 * surge(0.15))
        pose.turn("throat1", x=7 * surge(0.25), y=-9 * roll(0.22) + 3 * thumps)
        for side, s in ((".R", -1), (".L", 1)):
            shift_(pose, "cheek" + side, 0.018 * s * surge(0.2 + 0.05 * s), 0, 0.022 * surge(0.32 + 0.06 * s))
            lean(pose, "cheek" + side, 0, -8 * roll(0.26 + 0.03 * s))
        pose.turn("stalk", x=9 * surge(0.28) + 4 * thumps, y=-13 * roll(0.24), z=4 * roll(0.4))
        pose.turn("bump.L", x=7 * surge(0.36), y=-9 * roll(0.34))
        pose.turn("bump.R", x=4 * surge(0.2), y=-3 * roll(0.2))
        for i, eye in enumerate(n for n in self.gaze if n in pose.bones and not n.startswith("lodger")):
            self.look(pose, eye, 9 * wave(t, T, 0.13 * i), -4 + 6 * wave(t, T, 0.3 + 0.17 * i),
                      0.9 * pulse(t, 0.3 * T + 0.19 * i, 0.06, 0.16) if i != 1 else 0)
        self.dangle(pose, lambda ago: (13 * surge(ago), -15 * roll(ago)))
        self.stand(pose, moved, tips)
        out = 40 + 16 * wave(t, T, 0.2)
        for side in (".R", ".L"):
            if "lodger_eye" + side in pose.bones:
                self.look(pose, "lodger_eye" + side, 16 * roll(0.5), -6, 0)
        self.lodger(pose, x=6 * surge(0.35), y=13 * roll(0.30), z=8 * wave(t, T, 0.1), down=0.010 + 0.008 * surge(0.3), aside=-0.020 * roll(0.25),
                    head=(-5 * surge(0.45), -12 * roll(0.42), -6 * wave(t, T, 0.05)), ears=16 * surge(0.5) + 10, jaw=7 + 4 * surge(0.4),
                    arms=((14 * surge(0.4), out, 0), (-10 * surge(0.3), out * 0.8 + 10 * roll(0.3), 0)), bend=(22 + 16 * roll(0.4), 30 - 18 * roll(0.5)))

    def talk(self, pose, t):
        """The lodger talks, and the house has to open and shut with every word."""
        says = lambda ago=0.0: babble((t - ago) % 4, 4)
        word, late, later = says(), says(0.10), says(0.22)
        b = 0.5 + 0.5 * wave(t, 4, -0.25)
        nag = ease(wave(t, 4, 0.1), -0.25, 0.45)                                            # the finger comes up and wags, then the other hand complains
        beat = wave(t, 0.5)
        self.breathe(pose, 0.35 * b + 0.25 * later)
        pose.move("hips", x=0.018 * wave(t, 4, 0.2), z=0.012 * late - 0.012 * self.bob(t))
        pose.turn("hips", x=-1.4 * late, y=2.4 * wave(t, 4, 0.1), z=2.5 * wave(t, 4, 0.4))
        pose.turn("head", x=-4.5 * word + 1.0 * later, y=1.8 * wave(t, 2, 0.1))
        pose.turn("jaw", x=1.0 + 8.5 * word, y=1.6 * wave(t, 4 / 3, 0.2))
        pose.turn("tongue", x=-4 * late, y=2 * wave(t, 4 / 3))
        pose.turn("throat1", x=-5 * later, y=4 * wave(t, 4 / 3, 0.4))
        self.sneer(pose, ".R", 0.75 * max(0.0, wave(t, 4 / 3, 0.15)) * word)
        self.sneer(pose, ".L", 0.55 * max(0.0, wave(t, 1.0, 0.45)) * late)
        for side, s in ((".R", -1), (".L", 1)):
            shift_(pose, "cheek" + side, 0.022 * s * (0.5 - late), 0, 0)
        pose.turn("stalk", x=6 * later + 5 * wave(t, 2, 0.1), y=8 * wave(t, 4, 0.35), z=7 * wave(t, 4, 0.15))
        pose.turn("bump.L", x=5 * says(0.3), y=5 * wave(t, 4, 0.25))
        pose.turn("bump.R", x=-4 * word)
        self.eyes(pose, t * 2 % 8, 0.8, {"eye.R": 0.25 + 0.2 * late})
        self.dangle(pose, lambda ago: (16 * (says(ago) - says(ago + 0.14)) + 3 * wave(t - ago, 2), 5 * wave(t - ago, 4 / 3) + 4 * wave(t - ago, 2, 0.3)))
        self.stand(pose)
        quick = babble((t + 0.35) % 4, 2)
        self.lodger(pose, x=5 * quick - 3 * nag, y=5 * wave(t, 4 / 3, 0.2), z=12 * wave(t, 4, 0.05), down=0.006 * quick, aside=0.010 * wave(t, 2, 0.1),
                    head=(-9 * quick + 4, 6 * wave(t, 1.0, 0.3), 14 * wave(t, 4, 0.0) + 5 * wave(t, 4 / 3)), ears=22 * quick, jaw=17 * quick,
                    arms=((105 * nag + 10 * beat * nag, 24 * nag + 14 * quick, 0), (20 * quick + 52 * (1 - nag), 22 * quick + 20 * (1 - nag), 0)),
                    bend=(30 * nag + 26 * beat * nag, 40 * (1 - nag) * (1 + 0.5 * beat) + 20 * quick))

    def greet(self, pose, t):
        """One hand goes up beside the head, far too many fingers wave, and the whole heap tips over to the other side. Inside somebody waves as well."""
        k = hold(t, 0.15, 0.65, 1.85, 2.4)
        dip = pulse(t, 0.05, 0.16, 0.30)
        wag = [wave(t - 0.55 - ago, 0.42) * hold(t - ago, 0.55, 0.75, 1.65, 1.95) for ago in (0, 0.06, 0.12)]
        land = ring(t, 2.32, 0.24, 0.12) * (1 - ease(t, 2.45, 2.6))
        self.rest(pose)
        s, much = -1 if self.waves == ".R" else 1, 1.0 if self.waves else 0.3
        pose.move("hips", x=s * much * (-0.075 * k - 0.010 * wag[1]), z=much * (-0.045 * dip + 0.045 * k - 0.015 * land))
        pose.turn("hips", x=-4 * k + 2 * dip, y=s * much * (-8.5 * k - 1.3 * wag[1]), z=-5 * s * much * k)
        pose.turn("head", x=-7 * k + 4 * dip, y=3 * k)
        pose.turn("jaw", x=5 * k + 3 * wag[1] * k - 2 * land)
        pose.turn("stalk", x=-12 * k, y=-10 * k - 8 * wag[2], z=10 * k)
        pose.turn("bump.L", y=-8 * wag[2], x=-6 * k)
        self.sneer(pose, ".L", 0.9 * k)
        grow(pose, "throat1", 1 + 0.12 * k, 1, 1 + 0.2 * k)
        for eye, (x, up) in {"eye.R": (14, -4), "eye.L": (4, 2), **{n: (10, 6) for n in self.small}}.items():
            if eye in pose.bones:
                self.look(pose, eye, x * k, up * k, 0.95 * pulse(t, 1.0, 0.07, 0.14) if eye == "eye.R" else 0)
        self.dangle(pose, lambda ago: (10 * ring(t - ago, 0.25, 0.6, 0.4) * (1 - ease(t, 2.0, 2.5)),
                                       (12 * hold(t - ago, 0.15, 0.65, 1.85, 2.3) + 5 * wave(t - ago - 0.55, 0.42)) * k))
        arm = {"frontleg" + self.waves: (s * (0.27 * k + 0.070 * wag[0]), 0.01 * k, 0.88 * k + 0.02 * wag[0])} if self.waves else {}
        self.stand(pose, arm, {leg: (-84 * k, s * (24 * k + 26 * wag[1]), 0) for leg in arm})
        for i in range(1, 7):
            if self.waves and f"finger{i}{self.waves}" in pose.bones:
                pose.bend(f"finger{i}{self.waves}", 14 * k - 24 * wave(t - 0.045 * i, 0.42) * hold(t, 0.55, 0.8, 1.7, 2.0))
        h = hold(t, 0.5, 0.8, 1.9, 2.3)
        wiggle = wave(t, 0.3) * hold(t, 0.75, 0.9, 1.7, 1.95)
        self.lodger(pose, x=-6 * h, y=9 * k, z=0, down=0.008 * dip, head=(-8 * h, -6 * k + 5 * wiggle, 6 * h), ears=18 * h + 12 * abs(wiggle), jaw=12 * h,
                    arms=((8 * h, 34 * h, 0), (30 * h, 128 * h + 14 * wiggle, 0)), bend=(0, 18 * h + 24 * wiggle))

    def hit(self, pose, t):
        """The whole sofa is pushed together, every eye shuts, spit flies, and the lodger hits the ceiling."""
        k = ease(t, 0.0, 0.07) * (1 - ease(t, 0.16, 0.72))
        over = ring(t, 0.13, 0.34, 0.17) * (1 - ease(t, 0.7, 0.88))
        toss = ease(t, 0.04, 0.20) * (1 - ease(t, 0.20, 0.42))
        self.rest(pose)
        pose.move("hips", x=0.020 * k, y=0.120 * k - 0.020 * over, z=-0.075 * k + 0.035 * over)
        pose.turn("hips", x=-9 * k + 3 * over, y=5 * k - 3 * over, z=7 * k)
        pose.turn("head", x=15 * k - 6 * over, y=-4 * k)
        pose.turn("jaw", x=-6 * k + 9 * over)
        pose.turn("tongue", x=-5 * k)
        grow(pose, "throat1", 1 + 0.28 * k - 0.12 * over, 1, 1 + 0.30 * k - 0.15 * over)
        for side, s in ((".R", -1), (".L", 1)):
            shift_(pose, "cheek" + side, 0.055 * s * (k - 0.5 * over), -0.02 * k, 0.01 * k)
            self.sneer(pose, side, 0.9 * k)
        pose.turn("stalk", x=-26 * k + 20 * over, y=-10 * k + 10 * over, z=12 * k)
        pose.turn("bump.L", x=-16 * ease(t, 0.02, 0.1) * (1 - ease(t, 0.25, 0.7)) + 16 * over, y=8 * over)
        grow(pose, "bump.L", 1 + 0.16 * k)                                                  # the big one nearly pops out
        pose.turn("bump.R", x=8 * k)
        shut = ease(t, 0.0, 0.06) * (1 - ease(t, 0.34, 0.66))
        for i, eye in enumerate(n for n in self.gaze if n in pose.bones):
            self.look(pose, eye, 0, 0, shut if eye != "eye.L" else 0.0)
        pose.turn("eye.L", x=-22 * k, z=26 * k)
        self.dangle(pose, lambda ago: (62 * ease(t - ago * 0.5, 0.0, 0.10) * (1 - ease(t - ago, 0.12, 0.62))
                                       + 14 * ring(t - ago, 0.2, 0.3, 0.15) * (1 - ease(t, 0.7, 0.88)), 12 * over))
        self.stand(pose, {"frontleg.R": (-0.02 * k, 0.03 * k, 0.05 * k), "frontleg.L": (0.03 * k, -0.02 * k, 0.085 * k)},
                   {"frontleg.L": (-26 * k, 0, 0), "frontleg.R": (-14 * k, 0, 0)})
        for side in (".R", ".L"):
            for i in range(1, 7):
                if f"finger{i}{side}" in pose.bones:
                    pose.bend(f"finger{i}{side}", 34 * k)
        self.lodger(pose, x=-14 * toss, y=-16 * toss + 6 * over, down=-0.120 * toss + 0.018 * pulse(t, 0.42, 0.05, 0.2), head=(18 * toss, 10 * toss, 0),
                    ears=70 * toss + 18 * over, jaw=24 * k,
                    arms=((40 * toss, 95 * toss, 0), (20 * toss, 110 * toss, 0)), bend=(20 * toss, 10 * toss))
        if not self.sits and "lodger_leg1.R" in pose.bones:                                 # in the air the legs hang
            for s, side in ((-1, ".R"), (1, ".L")):
                for part in ("lodger_leg1", "lodger_leg2"):
                    pose.quat[part + side] = Quaternion().slerp(pose.quat[part + side], 1 - toss)
                lean(pose, "lodger_leg1" + side, -28 * toss, -s * 14 * toss, 0, self.facing)

    def hop(self, pose, t, at, high=0.10, chair=()):
        """Everything on the tongue is thrown up at this second and comes down again 0.36 s later. Gives back how high the lodger is, 0 to 1."""
        s = (t - at) / 0.36
        up = max(0.0, 4 * s * (1 - s)) if 0 < s < 1 else 0.0
        for n in chair:
            shift_(pose, n, 0, 0, high * 0.7 * up)
        return up

    def hiccups(self, pose, t, moments=(0.85, 1.75, 2.45), chair=()):
        """Somebody swallowed wrong: the throat works, the cheeks fill, and HIC. The lodger flies every time. chair: bones on the tongue that hop as well."""
        self.rest(pose)
        out, calm = 1 - ease(t, 3.3, 3.95), self.calm
        gulp = sum(hold(t, m - 0.42, m - 0.20, m - 0.05, m + 0.02) for m in moments)
        hic = sum(pulse(t, m, 0.05, 0.28) for m in moments)
        shake = sum(ring(t, m + 0.03, 0.22, 0.14) for m in moments) * out
        fly = [self.hop(pose, t, m + 0.02, 0.10 + 0.05 * i, chair) * (1 + 0.45 * i) for i, m in enumerate(moments)]
        air = sum(fly)
        # arms and ears go up with it, and sink a little later
        flail = sum((1 + 0.45 * i) * hold(t, m, m + 0.14, m + 0.26, m + 0.52) for i, m in enumerate(moments))
        cross = hold(t, 2.95, 3.15, 3.45, 3.9)                                              # and shakes its fist at the ceiling
        pose.move("hips", y=0.02 * gulp, z=-0.035 * gulp + 0.085 * hic * calm - 0.02 * shake)
        pose.turn("hips", x=3.0 * gulp - 5.0 * hic, y=1.5 * shake)
        pose.turn("head", x=7.5 * gulp - 10 * hic + 2 * shake)
        pose.turn("jaw", x=-4.5 * gulp + 8 * hic - 3 * shake)
        pose.turn("tongue", x=3 * gulp - 7 * hic)
        grow(pose, "throat1", 1 + 0.30 * gulp - 0.10 * hic, 1, 1 + 0.38 * gulp - 0.12 * hic)
        pose.turn("throat2", x=-9 * gulp + 14 * shake)
        for side, s in ((".R", -1), (".L", 1)):
            shift_(pose, "cheek" + side, s * (0.060 * gulp - 0.02 * shake), -0.02 * gulp, 0.01 * gulp)
            self.sneer(pose, side, 0.8 * hic)
        pose.turn("stalk", x=8 * gulp - 18 * hic + 12 * shake, y=9 * shake)
        pose.turn("bump.L", x=-9 * hic + 14 * shake)
        for i, eye in enumerate(n for n in self.gaze if n in pose.bones and not n.startswith("lodger")):
            self.look(pose, eye, 0, (-16 * gulp + 10 * hic) * out, 0.97 * hic if i != 1 else 0.35 * gulp)
        self.dangle(pose, lambda ago: (sum(34 * pulse(t - ago, m, 0.08, 0.3) + 12 * ring(t - ago, m + 0.15, 0.4, 0.2) for m in moments) * out, 8 * shake))
        self.stand(pose)
        fist = cross * wave(t, 0.24)
        self.lodger(pose, x=-10 * flail + 6 * gulp - 8 * cross, y=9 * (fly[1] if len(fly) > 1 else 0) - 12 * fly[0], down=-0.10 * air + 0.012 * gulp,
                    head=(10 * flail + 6 * gulp - 26 * cross, 0, 0),
                    ears=55 * flail + 20 * shake, jaw=16 * air + 15 * cross * (0.5 + 0.5 * wave(t, 0.3)),
                    arms=((25 * flail, 80 * flail + 24 * cross, 0), (12 * flail + 120 * cross + 10 * fist, 88 * flail + 46 * cross, 0)),
                    bend=(18 * flail, 24 * cross + 34 * fist))
