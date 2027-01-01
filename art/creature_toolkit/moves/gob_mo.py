"""Mo has given up, and he has the hiccups. Everything about him is slow and heavy, until it throws the whole room into the air.
Lionel wants to read his paper in peace: he turns a page, loses it again with the next hiccup, and looks up at the ceiling in reproach."""
from all_gobs import *

HIC = 5.55                                                                                   # the small hiccup in idle


def after(t, at, seconds=0.30, dies=1.0):
    """What a jolt leaves behind in something loose: it swings on, and every swing is 1/e^dies of the one before."""
    u = (t - at) / seconds
    return math.sin(math.tau * u) * math.exp(-u * dies) if u > 0 else 0.0


def fall(t, at, high, pull=6.5):
    """Thrown up at this second, falling down again, and two small bounces. Metres."""
    out = 0.0
    for part in (1.0, 0.16, 0.04):
        long_ = 2 * math.sqrt(2 * high * part / pull)
        u = (t - at) / long_
        if 0 < u < 1:
            out = 4 * high * part * u * (1 - u)
        at += long_
    return out


class House(Household):
    """Mo moves like every Gob. Who lives in him has a will of his own."""

    def lodger(self, pose, **_):
        pass


def clips(who):
    # he cannot even be bothered to hold his eye up
    gob = House(who, seed=3, waves="", posture={"hips": ((3, 0, 0), (0, 0, -0.015)), "head": ((5, 2, 0), (0, 0, 0)), "stalk": ((10, 40, 0), (0.02, 0, -0.02)),
                                                "bump.L": ((6, 26, 0), (0, 0, 0)), "eye.L": ((-16, 0, 0), (0, 0, 0))})
    for side in (".R", ".L"):
        gob.gaze.pop("lodger_eye" + side)
    neck = who.bones["lodger_chest"].tail
    NUDGE = gob.bumps["idle"][0]                                                             # the twitch of a shoulder that every Gob has in idle

    def his(x, y, z):
        """A way along Lionel's own axes: to his left, back, up."""
        return Matrix.Rotation(math.radians(gob.facing), 3, "Z") @ V((x, y, z))

    # ------------------------------------------------------------ the room

    def loose(pose, t, seconds, much=1.0, jolts=(), loop=True):
        """Everything that hangs or wriggles. seconds: how long the clip is, so that it ends where it begins. jolts: (second, how hard)."""
        fit = lambda wanted: seconds / max(1, round(seconds / wanted))
        if loop:
            jolts = (*jolts, *((at - seconds, hard) for at, hard in jolts))                     # what is left of them from the round before
        out = 1.0 if loop else 1 - ease(t, seconds - 0.45, seconds - 0.05)
        shaken = lambda late=0.0, swing=0.30, dies=1.0: out * sum(hard * after(t - late, at, swing, dies) for at, hard in jolts)
        pose.turn("bell", x=7 * much * wave(t, fit(2.0), 0.3) + 32 * shaken(0.03, 0.34, 0.7), y=9 * much * wave(t, fit(1.6)) + 16 * shaken(0.06, 0.30, 0.7))
        pose.turn("cord", x=9 * much * wave(t, fit(2.0), 0.12) + 36 * shaken(0.10, 0.34, 0.6), y=12 * much * wave(t, fit(1.6), -0.2))
        pose.turn("number2", y=5 * much * wave(t, fit(2.7), 0.1) + 26 * shaken(0.02, 0.40, 0.7))
        pose.turn("aerial1", x=2 * much * wave(t, fit(2.7)) + 9 * shaken(0.03, 0.20, 0.6), y=2.5 * much * wave(t, fit(1.6), 0.2))
        pose.turn("aerial2", x=4 * much * wave(t, fit(2.7), -0.14) + 18 * shaken(0.07, 0.20, 0.5),
                  y=5 * much * wave(t, fit(1.6), 0.06) + 9 * shaken(0.05, 0.25, 0.5))
        pose.turn("portrait", y=3 * (much - 1) * wave(t, fit(1.6), 0.1) + 15 * shaken(0.03, 0.42, 0.5))
        pose.turn("spring", x=5 * (much - 1) * wave(t, fit(0.9)) + 26 * shaken(0.02, 0.13, 0.35), y=14 * shaken(0.04, 0.16, 0.35))
        sway(pose, "steam", 2, t, fit(2), 11 * much, axis="y")
        grab = hold((t / seconds + 0.35) % 1, 0.40, 0.45, 0.55, 0.70)                           # what lives in the tea feels about, and grabs something
        for i, (slow, deg) in enumerate(((2.7, 9), (2.0, 14), (1.6, 20)), 1):
            pose.turn(f"guest{i}", y=deg * much * wave(t, fit(slow), -0.12 * i) - (10, 18, 34)[i - 1] * grab + 12 * shaken(0.03 * i, 0.3),
                      x=0.6 * deg * much * wave(t, fit(4), 0.2 - 0.1 * i), z=6 * much * wave(t, fit(2.7), 0.3 * i))
        beat = (t / seconds) % 1
        for at, x, z in ((0.10, -10, 25), (0.24, 14, -22), (0.45, 0, -30), (0.62, -14, 8), (0.86, 0, 0)):
            if beat >= at:
                look_ = (x, z)
        pose.turn("eye.cup", **dict(zip("xz", look_ if beat >= 0.10 else (0, 0))))

    def furniture(pose, t, jolts, stay=1.0):
        """Nothing in here is nailed down. Each piece flies by its own weight, the chair highest. jolts: (second, metres)."""
        for name, k, late, side in (("chair", 1.0, 0.0, 1), ("table", 0.55, 0.02, -1), ("cup", 0.75, 0.05, 1), ("wireless", 0.45, 0.03, -1)):
            for at, high in jolts:
                hard = min(1.0, high / 0.06) * stay
                pose.move(name, z=fall(t, at + late, high * k))
                pose.turn(name, y=side * 8 * hard * after(t, at + late, 0.30, 1.5), x=-5 * hard * after(t, at + late + 0.05, 0.24, 1.5))

    # --------------------------------------------------------------- Lionel

    def fold(pose, degrees):
        """Both halves of the paper, towards him."""
        pose.bend("paper.L", 0, side=degrees)
        pose.bend("paper.R", 0, side=-degrees)

    def hands(pose, right=(0.0, None), left=(0.0, None)):
        """Both hands hold on to the paper, wherever it goes. right, left: (how far a hand has let go, and where it is then)."""
        for side, (off, other) in ((".R", right), (".L", left)):
            upper, lower = "lodger_arm1" + side, "lodger_arm2" + side
            goal = carried(pose, "paper" + side, who.bones[lower].tail)
            if off > 0:
                goal = goal.lerp(V(other), off)
            pose.reach(upper, lower, goal, pose._bend_side(upper, lower))

    def face(pose, down, left, lids=0.0, frown=0.0, squint=0.0):
        """Where he looks (degrees down and to his left), how far his lids are shut, and his eyebrows: -1 astonished to 1 furious.
        squint: how much further the lid of the large eye is down."""
        for side, s, k in ((".R", -1, 1.0), (".L", 1, 0.85)):
            gob.look(pose, "lodger_eye" + side, left * k, -down * k, max(0.0, lids, squint if s > 0 else 0.0))
            if lids < 0:                                                                     # wide open
                lean(pose, "lodger_lid" + side, 26 * lids, facing=gob.facing)
            lean(pose, "lodger_brow" + side, 0, -s * 18 * frown, 0, gob.facing)
            pose.move("lodger_brow" + side, z=-0.006 * max(frown, 0) - 0.012 * min(frown, 0))

    def ears(pose, t, much=1.0, fly=0.0, seconds=4.0):
        """fly: how far they are in the air, in degrees."""
        for side, s in ((".R", -1), (".L", 1)):
            lean(pose, "lodger_ear1" + side, 5 * much * wave(t, seconds, 0.1 * s), -s * (0.55 * fly + 3 * much * wave(t, seconds / 2, 0.1 * s)), 0,
                 gob.facing)
            lean(pose, "lodger_ear2" + side, 7 * much * wave(t, seconds, 0.1 * s - 0.1), -s * (0.85 * fly + 6 * much * wave(t, seconds / 2, 0.1 * s - 0.1)),
                 0, gob.facing)

    def feet(pose, right=0.0, left=0.0, slip_right=0.0, slip_left=0.0):
        """Shanks and slippers, in degrees forwards and up."""
        for side, shank, slip in ((".R", right, slip_right), (".L", left, slip_left)):
            lean(pose, "lodger_leg2" + side, -shank, facing=gob.facing)
            lean(pose, "slipper" + side, -slip, facing=gob.facing)

    def page_edge(pose):
        """The outer edge of the page he turns."""
        bone = who.bones["page"]
        return carried(pose, "page", bone.head.lerp(bone.tail, 0.93)) + V((0, 0, 0.010))

    def reading(t, start, lines, each=0.62):
        """Eyes that go along the lines in small jumps. Degrees (down, to his left)."""
        n = (t - start) / each
        if not 0 <= n < lines:
            return 16.0, 0.0
        return 14.0 + 2.5 * math.floor(n), -12 + 24 * min(math.floor((n % 1) * 5) / 4, 1.0)

    def sit(pose, x=0.0, y=0.0, z=0.0, up=0.0, head=(0.0, 0.0, 0.0), jaw=0.0):
        """His trunk nods x, tilts y and turns z degrees, and up metres above the seat. head: the same three on top."""
        f = gob.facing
        pose.move("lodger_hips", z=up)
        lean(pose, "lodger_hips", 0.4 * x, 0.5 * y, 0.3 * z, f)
        lean(pose, "lodger_chest", 0.6 * x, 0.5 * y, 0.7 * z, f)
        lean(pose, "lodger_head", *head, f)
        lean(pose, "lodger_jaw", jaw, facing=f)

    def paper(pose, x=0.0, y=0.0, z=0.0, up=0.0, ahead=0.0, folded=0.0):
        """x: degrees that its upper edge leans away from him. folded: how far both halves come together."""
        shift_(pose, "paper", 0, -ahead, up, gob.facing)
        lean(pose, "paper", x, y, z, gob.facing)
        fold(pose, folded)

    NOSE, FOLD = V((0.165, -0.448, 0.866)), who.bones["paper.R"].head                              # the tip of his nose, and the middle of the paper

    def onto_nose(pose, k):
        """The paper slides from his lap (0) onto his face (1)."""
        way = carried(pose, "lodger_head", NOSE) - carried(pose, "paper", FOLD)
        pose.move("paper", *((pose.world("chair") @ pose.rest["chair"].inverted()).to_3x3().inverted() @ (way * k)))

    # ------------------------------------------------------------------ idle

    def idle(pose, t):
        """Lionel reads, turns the page, and the hiccup turns it back."""
        gob.idle(pose, t)
        k, back = pulse(t, HIC, 0.045, 0.22), after(t, HIC + 0.05, 0.36, 1.2)
        pose.move("hips", z=0.040 * k)
        pose.turn("hips", x=-1.8 * k)
        pose.turn("head", x=-5.5 * k + 1.0 * back)
        pose.turn("jaw", x=5.5 * k + 1.5 * back)
        pose.turn("throat1", x=-12 * k - 5 * back)
        pose.turn("throat2", x=-10 * k - 9 * back)
        pose.turn("stalk", x=-9 * k - 6 * back)
        pose.turn("bump.L", x=-7 * k - 7 * back)
        for side in (".R", ".L"):
            gob.sneer(pose, side, 0.5 * k)
            shift_(pose, "cheek" + side, 0, 0, 0.020 * k + 0.010 * back)
        lean(pose, "lid.L", -24 * hold(t, HIC, HIC + 0.05, 6.1, 6.9))                               # wide awake for a moment
        gob.dangle(pose, lambda ago: (20 * after(t - ago, HIC, 0.45, 0.8), 7 * after(t - ago, HIC, 0.55, 0.8)))
        kick = pulse(t, NUDGE, 0.06, 0.16)
        gob.stand(pose, {"frontleg.L": (0, 0, 0.045 * kick + 0.030 * k)}, {"frontleg.L": (12 * kick, 0, 0)})
        furniture(pose, t, ((HIC, 0.026),))
        loose(pose, t, 8, jolts=((HIC, 0.6), (NUDGE, 0.25)))

        over = ease(t, 2.05, 2.95) * (1 - ease(t, HIC + 0.02, HIC + 0.30))
        lifting, taking = hold(t, 1.72, 2.02, 2.42, 2.66), hold(t, 2.20, 2.46, 2.98, 3.22)
        turning = max(lifting, taking)
        flick = (after(t, 3.18, 0.15, 0.8) + 0.8 * after(t, 7.60, 0.13, 1.0)) * (1 - ease(t, 7.85, 7.98))
        above, you = hold(t, HIC + 0.14, HIC + 0.34, 6.38, 6.52), hold(t, 6.42, 6.56, 7.36, 7.60)          # at the ceiling, and then at whoever stands there
        cross = max(above, you)
        peeked = hold(t, 5.06, 5.16, 5.50, 5.62)  # Mo's big eye reads over his shoulder, and he takes the paper away
        seat = after(t, HIC + 0.06, 0.30, 1.2)
        mutter = hold(t, 5.92, 6.0, 6.36, 6.44) * (0.5 + 0.5 * wave(t, 0.17))
        sniff = pulse(t, 4.25, 0.05, 0.12) + pulse(t, 4.52, 0.05, 0.16)
        puff = 0.5 - 0.5 * math.cos(math.tau * t / 2)
        swing = math.sin(math.pi * over)                                                        # 1 while the page stands upright between his hands
        sit(pose, x=-2.5 * puff - 6 * cross + 7 * seat, y=2.0 * wave(t, 8), up=0.010 * max(0.0, seat),
            head=(1.5 * puff - 18 * above - 7 * you - 9 * peeked - 9 * sniff + 8 * seat - 7 * swing, 3 * wave(t, 8, 0.3) - 9 * above + 6 * you,
                  -8 * lifting * (1 - taking) + 11 * taking + 6 * above * wave(t, 0.8) + 9 * you), jaw=3 + 20 * mutter + 6 * sniff)
        paper(pose, x=9 * cross - 13 * peeked + 2 * wave(t, 4, -0.1), z=3 * flick, up=-0.022 * cross + 0.012 * peeked + 0.010 * max(0.0, seat),
              ahead=0.014 * turning - 0.008 * peeked,
              folded=11 * turning + 15 * flick)
        pose.bend("page", 0, side=158 * over)
        pose.move("page", z=0.045 * swing + 0.035 * abs(math.sin(math.tau * over)))
        edge = page_edge(pose)
        hands(pose, (taking, edge), (lifting, edge))
        down, left = reading(t, 0.1, 3) if t < 2 else reading(t, 3.35, 3, 0.68)
        to_page = hold(t, 1.96, 2.0, 3.0, 3.05)
        rest_ = 1 - max(to_page, cross, peeked)
        winks = max(blink(t, 1.98, 4.9, 7.55), blink(t, 6.86, shut=0.08, hold=0.08))                 # the one in between is a slow one
        face(pose, down * rest_ + 8 * to_page - 24 * above - 3 * you - 17 * peeked,
             left * rest_ + (12 - 26 * ease(t, 2.2, 2.9)) * to_page - 8 * above + 2 * you + 14 * peeked,
             winks, max(cross, peeked) - 0.5 * sniff, 0.12 * above + 0.20 * you + 0.05 * peeked)
        ears(pose, t, 1.0, 34 * after(t, HIC + 0.05, 0.36, 0.9) + 16 * after(t, 4.95, 0.13, 0.7), 4)
        stamp = pulse(t, 6.58, 0.05, 0.10) + pulse(t, 6.80, 0.05, 0.10) + pulse(t, 7.02, 0.05, 0.10)
        bob = 1 - cross
        feet(pose, 7 * bob * wave(t, 1) + 12 * seat, 3 * wave(t, 4, 0.3) + 16 * stamp + 12 * seat,
             10 * bob * wave(t, 1, -0.16) + 16 * after(t, HIC + 0.12, 0.25, 0.9), 6 * wave(t, 2, 0.1) + 12 * stamp + 16 * after(t, HIC + 0.14, 0.27, 0.9))

    # ------------------------------------------------------------------ walk

    def walk(pose, t):                                                                       # stride 0.55 m, like every Gob
        """The room slides from wall to wall. Lionel holds his head still, as well as he can, and reads on."""
        T = gob.pace
        gob.walk(pose, t)
        roll, surge = lambda ago: -wave(t - ago, T, 0.02), lambda ago: wave(t - ago, T / 2, 0.05)
        for name, far, late, tip in (("chair", 0.026, 0.28, 5), ("table", 0.030, 0.22, -7), ("cup", 0.022, 0.40, 8), ("wireless", 0.022, 0.34, 9)):
            shift_(pose, name, far * roll(late), 0.5 * far * surge(late + 0.1), 0.006 * max(0.0, surge(late - 0.2)))
            lean(pose, name, 0.5 * tip * surge(late), tip * roll(late + 0.08), 0.8 * tip * roll(late + 0.2))
        loose(pose, t, T, 1.7, [(at, 0.28) for at in gob.bumps["walk"]])
        sit(pose, x=5 * surge(0.35), y=12 * roll(0.34), z=6 * wave(t, T, 0.1), up=0.006 * surge(0.4),
            head=(-6 * surge(0.45), -13 * roll(0.44), -6 * wave(t, T, 0.05)), jaw=5 + 4 * surge(0.5))
        paper(pose, x=5 * surge(0.5), y=7 * roll(0.48), z=5 * roll(0.55), up=0.008 * surge(0.5), folded=9 + 11 * surge(0.62))
        hands(pose)
        face(pose, 13 + 5 * surge(0.45), -10 * roll(0.44), max(0.16, pulse(t, 0.95, 0.06, 0.14)), 0.7, 0.08)
        ears(pose, t, 2.0, 13 + 15 * surge(0.58), T)
        feet(pose, 12 * surge(0.5), 9 * surge(0.66), 16 * surge(0.62), 14 * surge(0.78))

    # ------------------------------------------------------------------ talk

    def talk(pose, t):
        """Lionel reads out the news, which is always the same, and Mo's mouth has to go along with it. His fist comes up in the middle."""
        gob.talk(pose, t)
        says = lambda ago=0.0: babble((t - ago) % 4, 4)
        quick = babble((t + 0.35) % 4, 2)
        loose(pose, t, 4, 1.3)
        fist = hold(t, 1.05, 1.30, 2.35, 2.62)
        shake = wave(t, 0.26) * fist
        slap = pulse(t, 3.02, 0.05, 0.14) + pulse(t, 3.34, 0.05, 0.14)                          # RENT, UP
        for name, k, late in (("chair", 1.0, 0.0), ("table", 0.8, 0.05), ("cup", 1.3, 0.10), ("wireless", 0.7, 0.07)):
            pose.move(name, z=0.008 * k * (says(late) - 0.3) + 0.008 * k * slap)
            lean(pose, name, 0, 2.5 * k * (says(late) - says(late + 0.12)), 0)
        sit(pose, x=7 * quick - 6 * fist + 9 * slap, y=5 * wave(t, 4 / 3, 0.2) + 5 * fist, z=8 * wave(t, 4, 0.05),
            head=(-13 - 11 * quick + 6 * slap, 6 * wave(t, 1.0, 0.3), 9 * wave(t, 4, 0.0) + 4 * wave(t, 4 / 3)), jaw=4 + 19 * quick + 8 * slap)
        paper(pose, x=6 + 5 * quick - 9 * slap, y=3 * wave(t, 2), z=4 * wave(t, 4 / 3, 0.1) + 3 * shake, up=-0.014 + 0.016 * slap, ahead=0.010 * slap,
              folded=5 + 7 * wave(t, 1, 0.2) - 6 * slap)
        raised = carried(pose, "lodger_chest", neck + his(-0.105, -0.062, 0.062)) + his(0, -0.026 * shake, 0.016 * shake)
        hands(pose, (fist, raised))
        face(pose, -2 + 3 * wave(t, 4), 5 * wave(t, 2, 0.2), max(0.10, blink(t, 0.5, 1.9, 2.9)), 0.9 * quick + 0.3 * fist - 0.9 * slap, 0.06)
        ears(pose, t, 1.0, 20 * quick + 14 * slap, 4)
        feet(pose, 8 * wave(t, 0.5) + 10 * fist, 6 * quick, 14 * wave(t, 0.5, -0.15), 10 * wave(t, 1, 0.2))

    # ------------------------------------------------------------- greet and hit

    def still(pose, t, seconds):
        """Lionel and his room as in the first moment of idle, and how much may be added."""
        loose(pose, 0.0, 8, jolts=((HIC, 0.6), (NUDGE, 0.25)))
        face(pose, 16, 0)
        ears(pose, 0.0)
        feet(pose, 0.0, 3 * wave(0, 4, 0.3), 10 * wave(0, 1, -0.16), 6 * wave(0, 2, 0.1))
        return ease(t, 0.0, 0.2) * (1 - ease(t, seconds - 0.3, seconds))

    def swinging(pose, t, seconds, jolts):
        """What the jolts do to everything loose, on top of its first moment."""
        out = 1 - ease(t, seconds - 0.40, seconds - 0.05)
        s = lambda late, swing, dies=0.8: out * sum(hard * after(t - late, at, swing, dies) for at, hard in jolts)
        pose.turn("bell", x=32 * s(0.03, 0.34), y=16 * s(0.06, 0.30))
        pose.turn("cord", x=36 * s(0.10, 0.34))
        pose.turn("number2", y=26 * s(0.02, 0.40))
        pose.turn("aerial1", x=9 * s(0.03, 0.20))
        pose.turn("aerial2", x=18 * s(0.07, 0.20), y=9 * s(0.05, 0.25))
        pose.turn("portrait", y=15 * s(0.03, 0.42, 0.5))
        pose.turn("spring", x=26 * s(0.02, 0.13, 0.35), y=14 * s(0.04, 0.16, 0.35))
        for i in (1, 2, 3):
            pose.turn(f"guest{i}", y=14 * s(0.03 * i, 0.30), x=10 * s(0.04 * i, 0.38))
        pose.turn("steam1", y=14 * s(0.06, 0.5))
        pose.turn("steam2", y=18 * s(0.16, 0.5))

    def as_always(pose, x=0.0, head=(0.0, 0.0, 0.0), y=0.0, z=0.0, up=0.0, jaw=0.0):
        """sit() on top of where he sits at the beginning of idle."""
        sit(pose, x, y, z, up, (head[0], head[1] + 3 * wave(0, 8, 0.3), head[2]), 3 + jaw)

    def greet(pose, t):
        """Mo waves, so the whole room slides to the other side. Lionel sees who is at the door, and holds the news under their nose."""
        seconds = 2.6
        gob.greet(pose, t)
        k = still(pose, t, seconds)
        slide = hold(t, 0.34, 0.60, 2.02, 2.34)
        for name, far, late, turn_ in (("chair", 0.034, 0.0, 6), ("table", 0.030, 0.04, -5), ("cup", 0.030, 0.10, 8), ("wireless", 0.018, 0.06, 7)):
            go = hold(t - late, 0.34, 0.60, 2.02, 2.34)
            shift_(pose, name, -far * go, 0, 0.010 * (pulse(t - late, 0.38, 0.06, 0.10) + pulse(t - late, 2.06, 0.06, 0.10)))
            lean(pose, name, 0, -0.5 * turn_ * go, turn_ * go)
        sees = hold(t, 0.42, 0.52, 2.0, 2.4)
        show = hold(t, 0.72, 0.92, 1.88, 2.28)
        rattle = wave(t, 0.17) * hold(t, 0.90, 1.0, 1.28, 1.40) + wave(t, 0.17) * hold(t, 1.50, 1.58, 1.80, 1.92)
        as_always(pose, x=12 * show - 5 * sees * (1 - show), y=9 * slide, up=0.016 * show, head=(-21 * sees - 4 * show, -5 * slide, 4 * sees),
                  jaw=14 * show * (0.5 + 0.5 * wave(t, 0.30)))
        paper(pose, x=2 * wave(0, 4, -0.1) - 7 * show, y=4 * rattle, z=5 * rattle, up=0.014 * show + 0.005 * rattle, ahead=0.026 * show,
              folded=-8 * show + 6 * rattle)
        hands(pose)
        face(pose, -19 * sees, -3 * sees, max(-0.8 * sees * k, blink(t, 0.40, 2.28)), -0.9 * sees + 1.3 * show)
        ears(pose, t, 0.0, 26 * sees * k + 9 * rattle)
        feet(pose, 14 * show, 10 * show, 10 * rattle, 8 * show)
        swinging(pose, t, seconds, ((0.45, 0.6), (2.05, 0.3)))

    def hit(pose, t):
        """The chair flies, the paper lands on his head, and he comes out from under it."""
        seconds = 0.9
        gob.hit(pose, t)
        still(pose, t, seconds)
        toss = ease(t, 0.03, 0.17) * (1 - ease(t, 0.19, 0.40))
        thud = pulse(t, 0.40, 0.04, 0.16)
        duck = hold(t, 0.36, 0.44, 0.58, 0.84)
        pose.turn("head", x=-9 * toss)                                                       # the lips part again, or nobody sees him fly
        pose.turn("jaw", x=10 * toss)
        for name, high, late, turn_ in (("chair", 0.062, 0.0, -11), ("table", 0.045, 0.02, 14), ("cup", 0.050, 0.04, -24), ("wireless", 0.040, 0.02, 12)):
            up = ease(t, 0.03 + late, 0.17 + late) * (1 - ease(t, 0.19 + late, 0.40 + late))
            pose.move(name, z=high * up + 0.010 * pulse(t, 0.44 + late, 0.04, 0.08))
            lean(pose, name, -0.4 * turn_ * up, turn_ * up, 0.5 * turn_ * up)
        as_always(pose, x=-9 * toss + 16 * duck, y=-9 * toss, up=0.016 * toss - 0.010 * thud, head=(-16 * toss + 9 * duck, 12 * toss, 0), jaw=30 * toss)
        paper(pose, x=2 * wave(0, 4, -0.1) - 36 * toss + 8 * duck, z=12 * toss, up=0.050 * toss + 0.030 * duck, folded=30 * toss + 12 * duck)
        pose.bend("page", 0, side=70 * toss)
        hands(pose)
        face(pose, -26 * toss - 20 * duck, 0, max(-1.0 * toss, blink(t, 0.37, shut=0.04)), -1.0 * toss + 0.9 * duck)
        ears(pose, t, 0.0, 80 * toss)
        feet(pose, 42 * toss, 56 * toss, 30 * toss, 26 * toss)
        swinging(pose, t, seconds, ((0.03, 1.4),))

    # ------------------------------------------------------------------ trick

    HICS = ((0.72, 0.40), (1.62, 0.75), (3.02, 1.55), (4.90, 0.16))                          # second, how hard

    def trick(pose, t):
        """Three hiccups, and the third one is on its way for a whole second. Lionel meets the ceiling, chair and all, and the paper lands on his nose.
        Both wait whether it is over. It is not."""
        seconds = 5.6
        gob.rest(pose)
        out = 1 - ease(t, 5.05, 5.55)
        gulp = 0.55 * hold(t, 0.28, 0.52, 0.66, 0.74) + 0.8 * hold(t, 1.15, 1.42, 1.55, 1.64) + 1.5 * hold(t, 2.05, 2.75, 2.97, 3.04) + 0.2 * hold(t, 4.72,
            4.82, 4.87, 4.92)
        hic = sum(hard * pulse(t, at, 0.045, 0.26 + 0.10 * hard) for at, hard in HICS)
        shake = sum(hard * ring(t, at + 0.03, 0.24, 0.17) for at, hard in HICS) * out
        strain = hold(t, 2.25, 2.85, 2.97, 3.04) * wave(t, 1 / 13)
        there = 1 - 2 * ease(t, 4.22, 4.30)                                                      # first to the one side, then to the other
        listen = hold(t, 3.66, 3.78, 4.80, 4.90)                                             # is it over?
        sink = hold(t, 3.35, 3.75, 4.9, 5.5)
        pose.move("hips", x=0.006 * strain, y=0.02 * gulp, z=-0.030 * gulp + 0.075 * hic - 0.02 * shake - 0.018 * sink)
        pose.turn("hips", x=2.6 * gulp - 4.0 * hic, y=1.5 * shake + 0.8 * strain)
        pose.turn("head", x=5.0 * gulp - 8.5 * hic + 2 * shake + 0.9 * strain)
        pose.turn("jaw", x=-3.6 * gulp + 8.5 * hic - 2.5 * shake - 0.9 * strain + 2 * sink)
        pose.turn("tongue", x=2 * gulp - 5 * hic)
        grow(pose, "throat1", 1 + 0.34 * gulp - 0.10 * hic, 1 + 0.06 * gulp, 1 + 0.46 * gulp - 0.12 * hic)
        pose.turn("throat2", x=-9 * gulp + 13 * shake)
        for side, s in ((".R", -1), (".L", 1)):
            shift_(pose, "cheek" + side, s * (0.050 * gulp - 0.02 * shake + 0.004 * strain), -0.02 * gulp, 0.01 * gulp)
            gob.sneer(pose, side, 0.75 * hic)
        pose.turn("stalk", x=6 * gulp - 15 * hic + 10 * shake, y=8 * shake + 2 * strain, z=14 * listen * there)
        pose.turn("bump.L", x=-9 * hic + 13 * shake, y=5 * listen)
        for i, eye in enumerate(n for n in gob.gaze if n in pose.bones):
            wide = -0.5 * min(1.0, gulp) if eye == "eye.L" else 0.0
            gob.look(pose, eye, 20 * listen * there * (1 if i % 2 else 0.8), (-15 * gulp + 9 * hic) * out, 0.97 * min(1.0, hic) if i != 1 else 0.0)
            lean(pose, eye.replace("eye", "lid"), 44 * wide - 20 * listen * (eye == "eye.L"))
        gob.dangle(pose, lambda ago: (sum(hard * (34 * pulse(t - ago, at, 0.08, 0.3) + 12 * ring(t - ago, at + 0.15, 0.4, 0.25)) for at, hard in HICS) * out,
                                      9 * shake))
        gob.stand(pose, {"frontleg.R": (0, 0, 0.055 * max(0.0, hic - 0.9)), "frontleg.L": (0, 0, 0.075 * max(0.0, hic - 0.7))})

        # the room: two hops, and one flight up to the palate
        still(pose, t, seconds)
        fly = ease(t, 3.03, 3.17) * (1 - ease(t, 3.27, 3.50))
        land = pulse(t, 3.50, 0.04, 0.20)
        askew = ease(t, 1.66, 1.80) * (1 - ease(t, 3.03, 3.15)) * 0.6 + ease(t, 3.3, 3.5) * (1 - ease(t, 5.1, 5.5))
        furniture(pose, t, ((0.72, 0.020), (1.62, 0.050), (4.90, 0.010)), out)
        for name, high, turn_ in (("chair", 0.200, -9), ("table", 0.110, 12), ("cup", 0.060, -30), ("wireless", 0.085, 16)):
            pose.move(name, z=high * fly + 0.10 * high * max(0.0, after(t, 3.50, 0.34, 1.6)))
            lean(pose, name, -0.5 * turn_ * fly, turn_ * fly + 0.3 * turn_ * after(t, 3.50, 0.30, 1.3) * out, 1.1 * turn_ * askew)
        # and Lionel
        looks = hold(t, 0.86, 0.98, 1.18, 1.34)
        glare = hold(t, 1.84, 1.96, 2.24, 2.36)
        worry = hold(t, 2.28, 2.50, 2.98, 3.04)
        bonk = pulse(t, 3.15, 0.04, 0.22)
        small = sum(fall(t, at + 0.03, high) for at, high in ((0.72, 0.010), (1.62, 0.024), (4.90, 0.016)))
        blind = ease(t, 3.20, 3.46) * (1 - ease(t, 4.16, 4.32))                                  # the paper hangs over his nose
        puff = pulse(t, 3.84, 0.05, 0.16) * blind                                               # he blows at it once
        shock = hold(t, 4.10, 4.22, 4.72, 5.16)
        as_always(pose, x=-5 * looks - 4 * glare + 13 * worry + 10 * bonk + 8 * land - 5 * puff + 3 * blind, y=5 * glare + 1.5 * strain,
                  up=small + 0.040 * fly - 0.010 * land,
                  head=(-22 * looks - 19 * glare - 12 * worry + 30 * bonk - 12 * shock + 6 * land + 5 * blind - 9 * puff, 8 * looks - 6 * glare + 4 * strain,
                        20 * worry * wave(t, 0.36) + 4 * glare),
                  jaw=10 * worry + 24 * fly + 18 * shock - 6 * bonk + 14 * glare * (0.5 + 0.5 * wave(t, 0.17)) + 16 * puff)
        clutch = max(0.8 * worry, 0.5 * fly * (1 - blind))
        flop = after(t, 3.50, 0.30, 0.9) * blind
        paper(pose, x=2 * wave(0, 4, -0.1) + 7 * looks + 8 * glare - 6 * clutch + 12 * shock - 24 * blind + 26 * puff + 14 * flop,
              y=7 * shock + 9 * blind, z=3 * strain, up=-0.012 * looks - 0.014 * glare + 0.022 * clutch - 0.026 * shock * (1 - blind),
              folded=34 * clutch + 12 * shock + 16 * blind + 12 * (after(t, 5.20, 0.13, 0.9) * (1 - ease(t, 5.44, 5.56))))
        onto_nose(pose, blind)
        pose.bend("page", 0, side=60 * fly * (1 - blind))
        limp, off = ease(t, 3.44, 3.58), hold(t, 3.15, 3.23, 4.02, 4.14)                        # his arms are thrown up, and then hang over the sides
        free = [carried(pose, "lodger_chest", neck + his(s * (0.150 - 0.018 * limp), -0.030 - 0.055 * limp, 0.075 - 0.190 * limp)) for s in (-1, 1)]
        hands(pose, (off, free[0]), (off, free[1]))
        lids = max(blink(t, 0.90, 1.30, 1.86, 2.30, 4.46, 4.60, 5.10), 0.34 * glare, 0.97 * bonk, 0.9 * blind) - 0.9 * max(worry, shock * (1 - blind)) * (
            1 - bonk) * (1 - blink(t, 4.46, 4.60))
        face(pose, -38 * looks - 20 * glare - 26 * worry - 10 * shock, 8 * looks + 24 * worry * wave(t, 0.36, 0.1), lids,
             0.9 * looks + glare - 1.0 * max(worry, shock, fly), 0.10 * glare)
        ears(pose, t, 0.0, 22 * worry + 88 * fly + 30 * ring(t, 3.5, 0.34, 0.25) + 24 * ring(t, 1.66, 0.34, 0.22) + 12 * ring(t, 4.92, 0.3, 0.15))
        feet(pose, 30 * worry + 50 * fly + 12 * shake, 34 * worry + 64 * fly + 14 * shake, 20 * fly + 18 * shake, 26 * fly + 20 * shake)
        swinging(pose, t, seconds, HICS)

    UP_THERE, STUCK = 3.145, 0.7                                                              # the top of the flight, and how long he sticks to the palate

    def stuck(pose, t):
        """At the top of the flight the world stands still: chair, table and Lionel stick to the ceiling, and he looks at us. Then everything comes down."""
        trick(pose, min(t, UP_THERE) if t < UP_THERE + STUCK else t - STUCK)
        looks = hold(t, UP_THERE + 0.10, UP_THERE + 0.20, UP_THERE + STUCK - 0.06, UP_THERE + STUCK)
        lean(pose, "lodger_head", 7 * looks, 13 * looks, 9 * looks, gob.facing)
        for side in (".R", ".L"):
            gob.look(pose, "lodger_eye" + side, 0, -4 * looks, 0.9 * pulse(t, UP_THERE + 0.40, 0.05, 0.07))
        pose.turn("stalk", y=5 * looks * wave(t, 0.09))

    made = {"idle": Clip(8.0, idle), "walk": Clip(gob.pace, walk), "talk": Clip(4.0, talk), "greet": Clip(2.6, greet, loop=False),
            "hit": Clip(0.9, hit, loop=False), "trick": Clip(5.6 + STUCK, stuck, loop=False)}
    return {name: also(clip, on_the_floor) for name, clip in made.items()}
