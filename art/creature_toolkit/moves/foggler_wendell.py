"""Wendell moves like all Fogglers, only slower. After thirty years on duty he falls asleep standing up, until the bubble in his nose bursts.
The trick: he bends down to look at his own feet, for the first time. The rabbit waves at him with its ear."""
from all_fogglers import *

BUBBLE = 0.85                                   # how large it is at the beginning of every clip
PACE = 4 / 3                                    # seconds for one round of walk
# its raised end. The light mesh of 03:35 has lost the head of the worm and its eyes hang in the air, so it lies flat. 1 after the next build
WORM = 1.0


def keys(t, *points):
    """Goes softly from one value to the next: (second, value), (second, value) ..."""
    for (a, x), (b, y) in zip(points, points[1:]):
        if t <= b:
            return x + (y - x) * ease(t, a, b)
    return points[-1][1]


def boing(t, start, seconds, calm):
    """Springs away from 0 at start, and back, and away again."""
    return math.sin(math.tau * (t - start) / seconds) * math.exp(-calm * (t - start)) if t > start else 0.0


def soles(who):
    """Where his feet touch the ground. The slipper is longer than what is in it."""
    out = {}
    for side, back, ahead in ((".R", 0.05, 0.245), (".L", 0.10, 0.285)):
        b = who.bones["foot" + side]
        way = V((b.tail.x - b.head.x, b.tail.y - b.head.y, 0)).normalized()
        a = V((b.head.x, b.head.y, 0))
        out[side] = (a - way * back, a + way * ahead)
    return out


def tidy(m):
    """Lids never turn further than shut. And what he swallows starts below the tie: any higher, and it would come out between his eyes."""
    return {**m, "lids": tuple(min(1.0, v) for v in m["lids"]), "lump": (m["lump"][0], min(m["lump"][1], 0.80))}


def worm_sits(pose, much=0.28):
    """The worm lives where the neck begins. So it goes with the skin there, much of it with the second bone of the neck, and not with the tie that carries
    it."""
    a, b = (world(pose, n) @ pose.rest[n].inverted() for n in ("neck1", "neck2"))
    spot, up = pose.bones["worm"].head, pose.bones["worm"].parent
    here = world(pose, up) @ pose.rest[up].inverted() @ pose.rest["worm"]
    pose.loc["worm"] = here.inverted() @ (a @ spot).lerp(b @ spot, much)
    pose.quat["worm"] = here.to_quaternion().inverted() @ a.to_quaternion().slerp(b.to_quaternion(), much) @ pose.rest["worm"].to_quaternion()


def own(pose, bubble=BUBBLE, slide=0.0, hop=0.0, tilt=0.0, sniff=0.0, hair=(0.0, 0.0, 0.0), ear=(0.0, 0.0), tip=0.0, worm=(0.0, 0.0), pop=0.0):
    """What only he has. slide, hop: metres that the glasses slip down the nose and fly up, tilt: how crooked they sit. sniff: 1 pulls the snot back in.
    hair: degrees that each hair stands up. ear, tip: the upright ear of the rabbit forward and to the side, and its end. pop: how much the eyes bulge."""
    pose.scale("bubble", bubble)
    pose.move("glasses", y=-0.45 * max(0, slide) - 0.25 * max(0, -slide) - 0.3 * hop - 0.10 * pop, z=hop - slide)     # large eyes push them away
    pose.turn("glasses", x=300 * max(0, slide), y=tilt)
    for name in ("snot1", "drool1"):
        pose.aim(name)                                                           # straight down, however he holds his head
    pose.scale("snot1", 1 + 0.25 * sniff, 1 - 0.78 * sniff, 1 + 0.25 * sniff)
    for k, degrees in enumerate(hair, 1):
        pose.turn(f"hair{k}", y=-degrees)
    pose.turn("bunnya1", x=ear[0], y=ear[1])
    pose.turn("bunnya2", x=tip)
    worm_sits(pose)
    pose.turn("worm", x=worm[0], z=worm[1])
    pose.scale("worm", WORM)
    if pop:
        for side, much in ((".R", 0.8), (".L", 1.0)):
            for name in ("eye", "lid", "low"):
                pose.scale(name + side, 1 + pop * much)


def on_belly(clips):
    """The tie and the badge may swing away from the belly and to the sides, but not into it."""
    def kept_out(clip):
        def fn(pose, t):
            clip.fn(pose, t)
            inward = 0.0
            for name in ("tie1", "tie2", "tie3", "badge"):
                inward = 0.0 if name == "badge" else inward
                r = pose.rest[name].to_quaternion()
                q = r @ pose.quat[name] @ r.inverted()
                way = V((q.x, q.y, q.z)) * (1 if q.w >= 0 else -1)                      # the turn of this joint as an arrow, as long as its angle
                way = way.normalized() * 2 * math.asin(min(1, way.length)) if way.length > 1e-6 else way
                inward += way.x
                if inward > 0:
                    way.x, inward = way.x - inward, 0.0
                pose.quat[name] = r.inverted() @ Quaternion(way.normalized() if way.length > 1e-6 else V((1, 0, 0)), way.length) @ r
        one = Clip(clip.seconds, fn, clip.loop)
        one.moment, one.body = getattr(clip, "moment", None), getattr(clip, "body", None)
        return one
    return {name: kept_out(clip) for name, clip in clips.items()}


# ------------------------------------------------------------------ the trick

def trick_of(body, here):
    """Seconds: 0.35 the neck bends over to the side, 1.3 his face hangs upside down in front of the rabbit, 1.7 it waves with an ear, 2.3 he looks at you,
    3.0 up like a spring, hands over the shorts, 3.4 did anybody see that, 4.2 as if nothing had happened."""
    foot, end, n = body.bones["foot.L"].tail, body.line[-1], body.long
    goal = (V((foot.x + 0.36, foot.y - 0.06, 0.33)) - end) / n                     # where the head hangs, and not in the rabbit

    def trick(pose, t):
        think = hold(t, 0.0, 0.18, 0.28, 0.70)
        down, back = ease(t, 0.35, 1.28), ease(t, 2.94, 3.20)
        low = down * (1 - back)
        way = math.sin(math.pi * down) * (t < 1.28) + math.sin(math.pi * back) * (t > 2.94)             # on the way the head swings out to the side
        foot_, you = hold(t, 1.25, 1.42, 2.25, 2.48), ease(t, 2.25, 2.50) * (1 - back)
        up, ring = hold(t, 3.00, 3.20, 3.85, 4.60), boing(t, 3.20, 0.36, 3.6) * (1 - ease(t, 4.2, 4.6))
        swings = 0.6 * boing(t, 1.25, 0.60, 3.5) * low
        cover = hold(t, 3.06, 3.24, 4.05, 4.60)
        fright = hold(t, 2.30, 2.40, 3.9, 4.35)
        shiver = wave(t, 0.085) * (0.7 * hold(t, 2.40, 2.55, 2.90, 3.00) + hold(t, 3.15, 3.25, 3.5, 4.0))
        guilty = keys(t, (3.38, 0), (3.43, -1), (3.70, -1), (3.75, 1), (4.05, 1), (4.10, 0))   # the eyes go first
        about = keys(t, (3.43, 0), (3.55, -1), (3.72, -1), (3.90, 1), (4.10, 1), (4.55, 0))    # and the head follows
        gulp = ease(t, 4.0, 4.65)
        m = more(here, head=(goal.x * low + 0.20 * way + 0.010 * shiver, goal.y * low - 0.06 * way,
                             goal.z * low + 0.05 * way + 0.030 * swings + 0.19 * up + 0.05 * ring),
                 arch=(0.10 * low, 0.0, 0.34 * low), hips=(-0.035 * low, 0.0, -0.015 * low + 0.022 * up), tilt=(-5.0 * up, -9.0 * low, 0.0), breath=0.9 * up,
                 turn=(7.0 * think - 7.0 * you - 6.0 * up, 163.0 * low + 7.0 * swings + 8.0 * you + 3.0 * shiver,
                       -6.0 * think - 26.0 * foot_ + 4.0 * you + 32.0 * about),
                 eyes=(15.0 * think - 5.0 * foot_ + 2.0 * shiver, -22.0 * foot_ + 15.0 * guilty, 15.0 * think - 5.0 * foot_ - 2.0 * shiver,
                       -24.0 * foot_ + 19.0 * guilty),
                 jaw=6.0 * low + 16.0 * hold(t, 2.36, 2.48, 2.95, 3.05) + 24.0 * hold(t, 3.02, 3.10, 3.40, 3.75) + 3.0 * shiver,
                 lids=(-0.15 * foot_ - 0.55 * fright + blink(t, 1.62, 4.22), -0.25 * foot_ - 0.50 * fright + blink(t, 1.65, 4.30)),
                 lump=(0.34 * hold(t, 4.0, 4.1, 4.60, 4.75), 1.06 - 1.12 * gulp - here["lump"][1]), snake=(0.06 * hold(t, 3.9, 4.2, 4.5, 4.9), 0.0, 0.0),
                 right=(6.0 * low, 46.0 * low + 5.0 * swings, 0.0, 14.0 * low, 0.0, -6.0 * low),
                 left=(4.0 * low, 20.0 * low, 0.0, 22.0 * low, 0.0, 16.0 * low),
                 hands=((-0.126, -0.600, -0.740, cover), (0.126, -0.600, -0.740, cover)),
                 wrists=((20.0 * cover, 0.0, 40.0 * cover), (20.0 * cover, 0.0, -40.0 * cover)),
                 feet=((0.0, 0.03 * cover, 0.0, 0.0, -24.0 * cover), (0.0, -0.03 * cover, 0.0, 0.0, -30.0 * cover)))
        body.strike(pose, **tidy(m))
        stands = [hold(t, 3.08 + 0.05 * k, 3.18 + 0.05 * k, 3.6 + 0.16 * k, 3.82 + 0.16 * k) for k in range(3)]
        waves = hold(t, 1.66, 1.74, 2.14, 2.26)
        own(pose, bubble=keys(t, (0.0, BUBBLE), (0.24, 0.35), (1.3, 0.9), (2.3, 1.25), (2.94, 1.75), (3.0, 0.1), (3.7, 0.1), (5.0, BUBBLE)), sniff=0.25,
            slide=-0.022 * hold(t, 0.8, 1.25, 2.98, 3.03), hop=0.070 * hold(t, 3.10, 3.20, 3.24, 3.44), tilt=10.0 * hold(t, 3.1, 3.2, 4.2, 4.35) - 9.0 * low,
            hair=[62 * stands[0], 48 * stands[1], 74 * stands[2]], ear=(-10.0 * hold(t, 1.2, 1.35, 1.6, 1.7) + 24.0 * waves * wave(t, 0.20), 16.0 * waves),
            tip=26.0 * waves * wave(t, 0.20, -0.2),
            pop=0.16 * hold(t, 2.30, 2.40, 2.9, 3.0) + 0.24 * hold(t, 3.04, 3.14, 3.8, 4.2))
    return trick


# ----------------------------------------------------------------- all clips

def clips(who):
    def naps(t):
        """He nods off. The shared clip wakes him up at 6.35."""
        nap, keep = hold(t, 3.5, 4.6, 6.34, 6.50), hold(t, 5.1, 5.9, 6.34, 6.56)
        taps = hold(t, 0.35, 0.5, 2.0, 2.15) * max(0.0, wave(t, 0.5))
        itch = hold(t, 4.15, 4.6, 5.65, 6.1)
        rub = wave(t, 0.24) * hold(t, 4.6, 4.7, 5.5, 5.6)
        return dict(head=(-0.03 * nap, -0.035 * nap, -0.045 * nap - 0.20 * keep), turn=(11.0 * nap + 5.0 * keep, -8.0 * nap, -20 * keep), jaw=7.0 * nap,
                    lids=(0.66 * nap + 0.35 * keep, 0.47 * nap + 0.55 * keep), feet=((0.0, 0.0, 0.0, -11.0 * taps, 0.0), (0.0,) * 5),
                    hands=((-0.126 + 0.03 * rub, -0.56, -0.47 + 0.06 * rub, itch), (0.0,) * 4), wrists=((0.0, 0.0, 30.0 * itch), (0.0,) * 3))

    def sniffs(t):
        """In the middle of a sentence he has to pull something up."""
        k = hold(t, 3.02, 3.12, 3.36, 3.50)
        return dict(jaw=9.0 * babble(t, 4.0) - (1.0 + 33.0 * babble(t, 4.0)) * 0.9 * k, turn=(-11.0 * k, 0.0, 0.0), head=(0.0, 0.02 * k, 0.03 * k),
                    lids=(0.45 * k, 0.35 * k), breath=0.5 * k)

    # stride 0.40 m in 1.3333 s
    base = foggler_clips(who, seed=4, stride=0.40, pace=PACE, lively=0.9, sad=0.35, drag=".L", lift=(0.055, 0.022), soles=soles(who),
                         extra=dict(idle=naps, talk=sniffs))
    body, still = base["idle"].body, base["idle"].moment(0.0)

    def both(name, things):
        """The shared clip, with his own things on top. What plays once begins exactly like idle."""
        clip = base[name]
        gap = {} if clip.loop else more(times(-1, clip.moment(0.0)), **still)

        def fn(pose, t):
            m = more(clip.moment(t), **gap)
            if name == "walk":                                                   # the rabbit slides along on its belly
                good, (ahead, across, high, toes, out) = m["feet"]
                m["feet"] = good, (ahead, across, high, toes * 0.4, out)
            body.strike(pose, **tidy(m))
            own(pose, **things(t))
        one = Clip(clip.seconds, fn, clip.loop)
        one.moment, one.body = clip.moment, body
        return one

    def idle(t):
        return dict(bubble=keys(t, (0.0, BUBBLE), (0.9, 0.60), (1.2, 0.60), (2.5, 1.05), (3.5, 0.60), (3.9, 0.60), (5.2, 1.70), (6.1, 1.30), (6.31, 2.25),
                                (6.35, 2.3),
                                (6.38, 0.10), (6.9, 0.10), (8.0, BUBBLE)),
                    slide=keys(t, (3.4, 0.0), (6.2, 0.026), (6.38, 0.026), (6.48, 0.0)), hop=0.022 * hold(t, 6.38, 6.46, 6.48, 6.62),
                    hair=(14 * hold(t, 6.38, 6.44, 6.55, 6.8), 9 * hold(t, 6.40, 6.47, 6.6, 6.85), 24 * hold(t, 6.38, 6.44, 6.7, 7.1)),
                    ear=(9 * jerk(t, 2.7, 0.10) + 12 * hold(t, 4.6, 4.72, 5.2, 5.3),
                         22 * hold(t, 4.85, 4.95, 5.35, 5.5) - 16 * hold(t, 5.45, 5.55, 6.3, 6.38)),
                    tip=10 * hold(t, 4.7, 4.9, 5.3, 5.6), worm=(16 * wave(t, 2), 22 * hold(t, 1.0, 1.3, 2.2, 2.5) - 26 * hold(t, 4.2, 4.5, 6.3, 6.5)))

    def walk(t):
        u = t / PACE
        return dict(bubble=0.6 + 0.12 * wave(u, 0.5, 0.1), slide=0.006 + 0.005 * wave(u, 0.5, -0.2), worm=(12 * wave(u, 0.5), 10 * wave(u, 1)),
                    ear=(6 * wave(u, 0.5, 0.1), 0.0))

    def talk(t):
        k = hold(t, 3.02, 3.12, 3.36, 3.50)
        return dict(bubble=keys(t, (0.0, BUBBLE), (1.0, 0.95), (1.9, 0.5), (3.0, 0.8), (3.12, 0.15), (3.5, 0.15), (4.0, BUBBLE)),
                    sniff=keys(t, (0.0, 0.25), (1.6, 0.0), (3.02, 0.0), (3.16, 1.0), (3.36, 0.95), (4.0, 0.25)),
                    slide=0.008 * hold(t, 0.2, 0.9, 3.0, 3.1), hop=0.010 * k, worm=(10 * wave(t, 1), 24 * wave(t, 4)))

    def greet(t):
        """He has no hat, so he lifts his hair."""
        return dict(bubble=keys(t, (0.0, BUBBLE), (0.2, 0.3), (1.2, 0.9), (2.8, BUBBLE)), slide=0.012 * hold(t, 0.8, 1.1, 2.0, 2.5), sniff=0.25,
                    hair=[a * hold(t, 0.92 + late, 1.10 + late, 1.62 + late, 1.74 + late) for a, late in ((58, 0.0), (52, 0.03), (66, 0.06))],
                    ear=(0.0, 16 * hold(t, 1.0, 1.1, 1.5, 1.7)))

    def hit(t):
        far = ease(t, 0.0, 0.07) * (1 - ease(t, 0.16, 0.48))
        return dict(bubble=keys(t, (0.0, BUBBLE), (0.03, 0.08), (0.5, 0.08), (1.0, BUBBLE)), hop=0.055 * far, tilt=20 * far, sniff=0.25,
                    hair=(34 * far, 26 * far, 48 * far), ear=(-24 * far, 10 * far))

    out = {name: both(name, things) for name, things in dict(idle=lambda t: {"sniff": 0.25, **idle(t)}, walk=walk, talk=talk, greet=greet, hit=hit).items()}
    out["trick"] = Clip(5.0, trick_of(body, still), False)
    return on_belly(hang(out, tie=(3, 0.75, 0.30, 15), worm=(0, 0.35, 0.25, 20), badge=(0, 0.6, 0.20, 40), snot=(2, 0.60, 0.42, 38), drool=(2, 0.75, 0.26, 42),
                         lock=(0, 0.25, 0.14, 35), bunnyb=(2, 0.5, 0.16, 50),
                bunnya=(2, 0.32, 0.22, 30), glasses=(0, 0.16, 0.30, 4)))
