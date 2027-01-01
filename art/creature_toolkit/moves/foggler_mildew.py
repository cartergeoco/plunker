"""How Auntie Mildew moves. What she swallows goes the long way: gulp1 to gulp12 swell one after the other, down the throat, through the pearls and
once round the whole knot. The knot throbs with her pulse, her curlers rattle, and the worm in the one over her right eye has a mind of its own."""
from all_fogglers import *

# On top of what all Fogglers have: how tight the knot is, how far the eyes come out (right, left), how high the curlers hop,
# the worm (1 is hidden; how far its lower and its upper half bow and lean), where its eye looks, and how much longer the drool is.
REST.update(tight=0.0, bulge=(0.0, 0.0), hop=0.0, worm=(0.0,) * 5, peep=(0.0, 0.0), drool=0.0)
SECONDS, PACE = 8.0, 4 / 3                         # of idle, and of one round of walk: whole pictures, 30 a second


def ring(t, start, seconds, calm=4.0):
    """What was knocked at start swings and comes to rest."""
    return math.sin(math.tau * (t - start) / seconds) * math.exp(-calm * (t - start)) if t > start else 0.0


def pulse(t, seconds=1.0):
    """Two beats, and a rest."""
    u = (t / seconds) % 1
    return math.exp(-((u - 0.15) / 0.07) ** 2) + 0.6 * math.exp(-((u - 0.42) / 0.08) ** 2)


def dribble(t):
    """The string of drool grows, until she notices and sucks it in."""
    u = ((t - 1.50) / SECONDS) % 1
    return -0.75 + 1.25 * u * (1 - ease(u, 0.972, 1.0))


def worm(t, nods, leans, bow, lean, hidden=0.0, late=0.10):
    """It nods and leans, each once in so many seconds, and its upper half comes later."""
    return (hidden, bow * wave(t, nods), lean * wave(t, leans, 0.2), 1.4 * bow * wave(t, nods, -late), 1.5 * lean * wave(t, leans, 0.2 - late))


def clips(who):
    nosy = darts(5, SECONDS, 26)
    knot, loops = V(who.at["knot"]), {i: V(who.bones[f"gulp{i}"].head) for i in range(6, 11)}

    def idle(t):
        """She looks down at the knot. What was it? And for a moment she nearly has it."""
        asks, aha = hold(t, 3.5, 3.9, 4.9, 5.3), hold(t, 6.36, 6.44, 6.9, 7.7)
        shaky = 0.4 + 0.6 * hold(t, 3.8, 4.4, 5.6, 6.2)
        return dict(turn=(0.8 * wave(t, 8 / 37, 0.2) * shaky, -5 * asks, 1.5 * wave(t, 8 / 43) * shaky), eyes=(15 * asks, -14 * asks, 19 * asks, -16 * asks),
                    jaw=3.0, lids=(-0.08 * asks, -0.34 * asks), lump=(0.16 * hold(t, 1.5, 1.7, 3.1, 3.5), 0.0),
                    tight=0.10 * pulse(t) - 0.05 + 0.55 * hold(t, 1.95, 2.2, 2.6, 2.9), drool=dribble(t), bulge=(0.35 * aha, 0.6 * aha),
                    worm=worm(t, 8 / 3, 4, 9, 15, aha), peep=nosy(t))

    def walk(t):
        """All of her goes from one side to the other, and the head has its own opinion."""
        return dict(tilt=(3.0, -4.5 * wave(t, PACE, -0.24), 0.0), hips=(-0.018 * wave(t, PACE, -0.28), 0.0, 0.0),
                    head=(-0.05 * wave(t, PACE, -0.52), -0.03, 0.0),
                    turn=(0.0, -6.0 * wave(t, PACE, -0.62), 1.5 * wave(t, PACE / 9)), tight=0.10 * pulse(t, PACE), worm=worm(t, PACE / 2, PACE, 10, 14),
                    peep=(8 * wave(t, PACE), 20 * wave(t, PACE, 0.3)))

    def talk(t):
        """The worm nods at every word."""
        return dict(turn=(0.0, 0.0, 1.3 * wave(t, 4 / 21)), tight=0.10 * pulse(t) + 0.15 * babble(t), drool=0.25 * wave(t, 2, 0.3),
                    bulge=(0.0, 0.4 * hold(t, 0.3, 0.6, 1.3, 1.7)),
                    worm=worm(t, 4 / 7, 4 / 3, 16, 9), peep=(6 * wave(t, 2), 14 * wave(t, 4, 0.1)))

    def greet(t):
        """It says hello too."""
        hello = hold(t, 0.8, 1.05, 1.9, 2.3)
        return dict(bulge=(0.4 * hold(t, 0.06, 0.22, 0.5, 0.9), 0.8 * hold(t, 0.06, 0.22, 0.5, 0.9)), tight=0.4 * hold(t, 0.06, 0.24, 0.5, 0.95),
                    hop=0.5 * hold(t, 0.1, 0.25, 0.3, 0.6),
                    worm=(0.9 * hold(t, 0.05, 0.12, 0.45, 0.85) - 0.18 * hello, 10 * hello, 24 * wave(t, 0.36) * hello, 12 * hello,
                          30 * wave(t, 0.36, -0.15) * hello))

    def hit(t):
        hurt = hold(t, 0.0, 0.07, 0.25, 0.85)
        return dict(tight=0.9 * hurt, hop=hold(t, 0.02, 0.10, 0.14, 0.42), bulge=(0.5 * hurt, 0.9 * hurt),
                    worm=(hold(t, 0.0, 0.06, 0.5, 0.95), 0.0, 0.0, 0.0, 0.0))

    soles = {}
    for side in (".R", ".L"):                                                     # how far her slippers reach
        foot = who.bones["foot" + side]
        ankle, way = V((foot.head.x, foot.head.y, 0)), V((foot.tail.x - foot.head.x, foot.tail.y - foot.head.y, 0)).normalized()
        soles[side] = (ankle - way * 0.075, ankle + way * 0.240)
    out = foggler_clips(who, seed=11, stride=0.36, pace=PACE, lively=0.95, drag=".R", lift=(0.045, 0.014), sad=0.10, soles=soles,
                        hold_right=(0, 0, 0, 8, 22, 14), hold_left=(-4, 4, 0, 6, 0, 10),
                        extra={"idle": idle, "walk": walk, "talk": talk, "greet": greet, "hit": hit})
    body = out["idle"].body
    bones = body.strike

    def strike(pose, **m):
        m = {**REST, **m}
        thick, where = m["lump"]
        bones(pose, **{**m, "lump": REST["lump"]})
        here, tight = 1 + 11 * (1 - where), m["tight"]
        for i in range(1, 13):
            big = thick * math.exp(-((i - here) / 0.85) ** 2) * (0.20 if i == 1 else 1.45)
            if i in loops:
                pose.move(f"gulp{i}", *((knot - loops[i]) * 0.20 * tight))
                big -= 0.11 * tight
            pose.scale(f"gulp{i}", 1 + big, 1 + 0.35 * big, 1 + big)
        for side, far in zip((".R", ".L"), m["bulge"]):
            for name in ("eye", "lid", "low"):
                pose.move(name + side, y=-0.022 * far)
                pose.scale(name + side, 1 + 0.13 * far)
        for i in range(1, 7):
            way = (who.bones[f"curl{i}"].tail - who.bones[f"curl{i}"].head).normalized()
            pose.move(f"curl{i}", *(way * 0.045 * m["hop"] * (0.6 + 0.4 * math.sin(i * 2.4))))
            pose.turn(f"curl{i}", x=16 * m["hop"] * math.sin(i * 1.7), y=20 * m["hop"] * math.cos(i * 2.9))
        hidden, bow, lean, bow_late, lean_late = m["worm"]
        pose.scale("worm1", 1 - 0.80 * hidden)
        pose.turn("worm2", x=bow, y=lean)
        pose.turn("worm3", x=bow_late, y=lean_late)
        pose.turn("eye.Worm", x=m["peep"][0], z=m["peep"][1])
        for name in ("drool1", "drip", "earring.R", "earring.L"):                 # these hang straight down, whatever she does
            pose.aim(name)
        pose.scale("drool1", 1 - 0.25 * max(0, m["drool"]), max(0.05, 1 + m["drool"]), 1 - 0.25 * max(0, m["drool"]))
        pose.scale("drip", 1 - 0.15 * tight, 1 + 0.9 * max(0, tight), 1 - 0.15 * tight)
    body.strike = strike

    shuffle = out["walk"].moment

    def walk_at(t):
        """Her slippers would fall off, so she hardly lifts her heels."""
        m = shuffle(t)
        return {**m, "feet": tuple((ahead, across, up, down * 0.45, turned) for ahead, across, up, down, turned in m["feet"])}
    out["walk"] = Clip(PACE, lambda pose, t: body.strike(pose, **walk_at(t)))         # stride 0.36 m in 1.333 s

    rest = out["idle"].moment(0.0)

    def trick(pose, t):
        """Slurp. Gulp. It is stuck, and it is as thick as her head. She heaves three times, higher each time, and her eyes come out, until it shoots round
        the knot and lands in her belly. Burp: the air comes up again, stops under her chin, and she has to swallow that as well."""
        sees, sucks, falls = hold(t, 0.05, 0.28, 0.40, 0.55), hold(t, 0.42, 0.55, 3.5, 4.6), ease(t, 0.80, 1.34)
        heave = sum(k * hold(t, a, a + 0.13, a + 0.25, a + 0.35) for a, k in ((1.42, 0.6), (1.78, 0.8), (2.14, 1.1)))
        stuck, through = hold(t, 1.2, 1.42, 2.40, 2.50), ease(t, 2.44, 2.98)
        lands, sighs, burp = hold(t, 2.92, 3.02, 3.25, 4.1), hold(t, 3.05, 3.5, 4.3, 4.85), 0.35 * hold(t, 3.60, 3.66, 3.78, 3.95)
        again = hold(t, 3.56, 3.66, 4.12, 4.24)                                       # half a second of: oh no
        shiver, bounce = wave(t, 0.071) * heave, ring(t, 2.95, 0.30, 5.0)
        up, down = hold(t, 0.44, 0.56, 0.62, 0.78), hold(t, 0.70, 0.82, 0.86, 1.15)
        m = more(rest, lump=(1.15 * hold(t, 0.74, 0.88, 2.97, 3.05) + 0.45 * heave + 1.05 * hold(t, 3.18, 3.30, 4.26, 4.44), 0.0), swell=1.15 * lands,
                 jiggle=(13 * bounce, 7 * ring(t, 3.0, 0.42, 4.5)),
                 head=(0.02 * shiver, 0.04 * up - 0.05 * down,
                       0.06 * up - 0.05 * sees - 0.09 * down + 0.05 * stuck + 0.13 * heave + 0.10 * ring(t, 2.46, 0.5, 6) - 0.13 * sighs),
                 hips=(0.0, 0.0, 0.030 * heave - 0.045 * hold(t, 2.92, 3.02, 3.1, 3.5) + 0.010 * bounce), tilt=(-4 * heave + 3 * sighs, 4 * sighs, 0.0),
                 turn=(15 * sees - 14 * up + 9 * down + 7 * stuck - 16 * heave - 9 * burp + 7 * sighs,
                       6 * shiver + 12 * sighs - 9 * sees, 9 * stuck - 7 * heave + 4 * shiver - 8 * sighs),
                 jaw=13 * sees - 4.5 * hold(t, 0.45, 0.56, 2.38, 2.46) + 19 * hold(t, 2.42, 2.50, 2.8, 3.3) + 7 * sighs + 20 * burp,
                 lids=(-0.45 * heave + 0.42 * sighs + blink(t, 0.80) - 0.5 * burp - 0.95 * again,
                       -0.40 * stuck - 0.25 * heave + 0.55 * sighs + blink(t, 0.83) - 0.4 * burp - 1.05 * again),
                 eyes=(20 * sees + 20 * stuck - 8 * sighs, 18 * sees - 12 * stuck - 10 * sighs,
                       20 * sees + 22 * stuck + 9 * sighs, -18 * sees - 8 * stuck + 16 * sighs),
                 snake=(0.05 * sighs - 0.03 * stuck, 0.03 * sighs, 0.0), breath=0.7 * heave + 0.6 * hold(t, 3.1, 3.5, 3.6, 4.0),
                 right=(-9 * heave + 16 * bounce, 30 * heave + 4 * shiver, 0.0, 26 * heave, 24 * wave(t, 0.15) * stuck - 34 * heave + 18 * sighs,
                        -28 * heave + 12 * sighs),
                 left=(14 * heave, 38 * heave + 5 * shiver + 9 * bounce, 0.0, 34 * heave, 22 * wave(t, 0.17, 0.3) * stuck - 38 * heave,
                       -24 * heave + 16 * sighs),
                 feet=((0.0, 0.0, 0.0, 13 * heave, 0.0), (0.0, 0.0, 0.0, 17 * heave, 0.0)),
                 tight=0.45 * stuck + 0.75 * heave - 0.7 * ring(t, 2.90, 0.34, 4.5),
                 bulge=(0.7 * stuck + 1.0 * heave + 1.5 * again, 0.8 * stuck + 1.3 * heave + 1.9 * again),
                 hop=0.9 * hold(t, 2.94, 3.02, 3.05, 3.3) + 0.45 * hold(t, 3.62, 3.67, 3.7, 3.9), drool=0.7 * sees - (0.95 + dribble(0.0)) * sucks,
                 worm=(0.95 * (hold(t, 2.44, 2.52, 2.95, 3.35) + hold(t, 3.60, 3.66, 4.0, 4.7)) - 0.15 * stuck, 15 * stuck, -10 * stuck + 5 * shiver,
                       26 * stuck, -14 * stuck),
                 peep=(24 * stuck, -14 * stuck))
        # the last part is the air, on its way up
        m["lump"] = (m["lump"][0], 1.02 - 0.300 * falls - 0.02 * heave - 0.735 * through + 0.94 * ease(t, 3.18, 3.60) - 0.95 * ease(t, 4.14, 4.50))
        body.strike(pose, **m)
    out["trick"] = Clip(5.0, trick, loop=False)
    return hang(out, curl=(6, 0.24, 0.16, 15), earring__R=(0, 0.50), earring__L=(0, 0.57), drool=(2, 0.75, 0.16, 50), drip=(0, 0.6, 0.2, 40),
                bow=(0, 0.62, 0.2, 40), apron=(2, 0.85, 0.3, 12))
