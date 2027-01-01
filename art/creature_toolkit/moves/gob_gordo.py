"""Gordo has not slept for weeks, because the nightclub in his mouth never shuts. Everything in there jumps to one beat, 120 a minute, and so does he:
loudspeakers pump, bars climb, sacs of light throb one after the other, maggots nod in the queue (the last one always too late), DJ Molar scratches.
Once in a while the bass is too much for him, and he winces. In the trick the bass drops, his cheeks go in and out, and he nearly falls asleep."""
from all_gobs import *

LEVELS = np.random.default_rng(6).uniform(0.10, 1.0, (6, 16))                               # how high each bar jumps on each beat


def clips(who):
    # he sits up on stretched arms and holds both eyes as high as they go, so that nobody in the club misses him
    house = Household(who, seed=3, arms=0.0, beat=0.5, calm=0.9, waves=".R",
                      posture={"hips": ((-11, 0, 0), (0, 0.03, 0.10)), "stalk": ((-4, -10, 0), (0, 0, 0.03)), "bump.L": ((4, -6, 0), (0, 0, 0.07)),
                               "bump.R": ((4, 6, 0), (0, 0, 0.05)), "eye.L": ((11, 0, 0), (0, 0, 0)), "eye.R": ((7, 0, 0), (0, 0, 0))})
    base, bones, rest = house.clips(), who.bones, house.rest
    lamps = [f"{kind}{i}" for kind in ("arch", "fence") for i in range(1, 40) if f"{kind}{i}" in bones]
    queue = [(name, math.degrees(math.atan2(way.x, -way.y))) for name in ("guest1", "guest2", "guest3", "guest4")
             for way in [bones[name + "b"].tail - bones[name + "b"].head]]
    out = {n: (bones[n].tail - bones[n].head).normalized() for n in ("woofer.R", "woofer.L", "cork.R", "cork.L")}
    disc, up = bones["record.L"].head, (bones["record.L"].tail - bones["record.L"].head).normalized()
    wrist = bones["lodger_arm2.L"].tail
    groove = wrist - up * ((wrist - disc).dot(up) - 0.024)                                  # where his left hand lies on the record
    grip = who.at["cup"] + V((0.006, -0.012, -0.040))                                      # and where it holds the headphones

    def kick(n, late=0.0, every=1):
        """1 on every beat. n: beats so far. It rises just before the beat and has sunk before the next one."""
        u = ((n - late) / every) % 1
        return ease(u, 0.86, 1.0) + 1 - ease(u, 0.0, 0.62)

    def bars_of(beats, wanted):
        """How many beats something slow takes, so that it ends with the clip."""
        return beats / max(1, round(beats / wanted))

    def club(pose, n, beats, loud=1.0, lights=1.0, boom=0.0, slide=0.0):
        """Everything with a plug, and the audience. n: beats so far, beats: how many the clip has. loud: 0 is a power cut. boom: far too much bass.
        slide: how far the floor tips to his left, for walking."""
        four, eight = bars_of(beats, 4), bars_of(beats, 8)
        for side, s, late in ((".R", -1, 0.0), (".L", 1, 0.10)):
            k = loud * kick(n, late) + 1.3 * boom
            pose.move("woofer" + side, *(out["woofer" + side] * (0.024 * k - 0.008 * loud)))
            grow(pose, "woofer" + side, 1 + 0.07 * k)
            grow(pose, "speaker" + side, 1 + 0.050 * k, 1 - 0.055 * k + 0.05 * boom)
            pose.move("speaker" + side, x=0.020 * slide, z=0.010 * loud * kick(n, 0.35 + late) + 0.02 * boom)
            pose.turn("speaker" + side, x=-2.5 * k, y=3.5 * loud * wave(n, four, 0.25 * s) + 9 * slide)
        pose.move("booth", x=0.030 * slide, z=0.011 * loud * kick(n, 0.45) + 0.030 * boom)
        pose.turn("booth", x=-2.0 * boom, y=2.4 * loud * wave(n, 2, 0.1) + 5 * slide, z=1.5 * loud * wave(n, four))
        for i in range(6):
            high = sum(LEVELS[i][k % int(beats)] * ease(n - k, -0.16, 0.0) * (1 - ease(n - k, 0.04, 1.1)) for k in range(math.floor(n) - 1, math.floor(n) + 2))
            pose.scale(f"bar{i + 1}", 1 + 0.10 * boom, 0.22 + (0.95 * high + 0.35 * boom) * loud, 1 + 0.10 * boom)
        for i, name in enumerate(lamps):                                                    # the swelling runs along the string
            throb = (0.5 + 0.5 * math.cos(math.tau * (n / 2 - i / 3))) ** 2
            grow(pose, name, 0.62 + 0.20 * lights + 0.46 * lights * throb + 0.22 * boom)
        for i, (name, facing) in enumerate(queue):
            late, every, much = ((0.10, 1, 1.0), (0.22, 1, 1.25), (0.16, 2, 0.9), (0.62, 1, 0.7))[i]       # the last one has no feeling for it
            nod = loud * much * kick(n, late, every)
            lean(pose, name, 4 * nod - 3, 7 * much * wave(n, four, 0.21 * i) + 10 * slide, 0, facing)
            lean(pose, name + "b", 30 * nod - 8, 6 * wave(n, four, 0.21 * i - 0.1) + 12 * slide, 9 * wave(n, eight, 0.3 * i), facing)
        lift = 7 * loud * kick(n, 0.3) + 12 * boom
        pose.turn("rope1", x=5 * wave(n, four, 0.1), y=-lift - 4 * slide)
        pose.turn("rope2", x=5 * wave(n, four, 0.1), y=lift - 4 * slide)
        for side, late in ((".R", 0.15), (".L", 0.25)):                                     # the pressure pushes the corks out
            pose.move("cork" + side, *(out["cork" + side] * (0.007 * loud * kick(n, late))))
        pose.turn("mask", x=1.6 * loud * kick(n, 0.2), y=1.5 * wave(n, four, 0.3))

    def turntables(pose, left, right, ball):
        """All that goes round, in degrees."""
        for name, a in (("record.L", left), ("record.R", right), ("ball", ball)):
            pose.bend(name, 0, twist=a)

    def molar(pose, n, beats, arm=1.0, rub=0.0, deck=0.0, cup=0.0, high=0.0, groovy=1.0, stiff=0.0):
        """The man himself. arm: how much the one in the air goes along, stiff: it is stretched and still. His left hand: deck on the record,
        where rub turns it by so many degrees, cup at the headphones, high in the air too, and else above the record."""
        f, b, four = house.facing, groovy * kick(n, 0.08), bars_of(beats, 4)
        shift_(pose, "lodger_hips", 0.013 * groovy * wave(n, four, 0.05), -0.006 * b, -0.010 * b, f)
        lean(pose, "lodger_hips", 4 * b, 4 * groovy * wave(n, four, 0.05), 0, f)
        lean(pose, "lodger_chest", 3 * b + 9 * deck, -7 * groovy * wave(n, four, -0.02) + 4 * cup, 6 * groovy * wave(n, 2, 0.1) - 5 * deck, f)
        lean(pose, "lodger_head", 9 * groovy * kick(n, 0.18) - 4 + 5 * deck, 6 * groovy * wave(n, four, -0.08) + 15 * cup, 0, f)
        pose.move("cap", z=0.007 * groovy * kick(n, 0.45))
        lean(pose, "cap", -5 * groovy * kick(n, 0.45), 0, 0, f)
        pose.move("glasses", z=-0.003 * groovy * kick(n, 0.2))
        house.plant(pose)
        swing, snap = arm * wave(n, 2, 0.20), arm * (1 - kick(n, 0.05))
        lean(pose, "lodger_arm1.R", 9 * snap + 6 * stiff, -9 * arm - 15 * swing + 9 * stiff, 0, f)
        lean(pose, "lodger_arm2.R", 38 * snap, -12 * arm - 20 * arm * wave(n, 2, 0.08) + 4 * stiff, 0, f)
        turned = Matrix.Rotation(math.radians(rub), 3, up)
        above = carried(pose, "booth", wrist + V((0, 0, 0.010 + 0.010 * kick(n, 0.3))))
        on, hold_ = carried(pose, "booth", disc + turned @ (groove - disc)), carried(pose, "lodger_head", grip)
        air = carried(pose, "lodger_chest", bones["lodger_arm1.L"].head + V((0.070 + 0.035 * wave(n, 2, 0.2), -0.045, 0.135 + 0.010 * kick(n))))
        goal = above.lerp(on, deck).lerp(hold_, cup).lerp(air, high)
        pose.reach("lodger_arm1.L", "lodger_arm2.L", goal, V((0.8, 0.4, -0.5)).lerp(V((0.35, -0.3, -1.0)), cup).lerp(V((1.0, 0.2, 0.0)), high))

    def rubs(t, *spans):
        """How far he has turned the record by hand: two long pulls and quick ones, in these seconds. Spans are whole halves of a second."""
        return sum(ease(t, a, a + 0.05) * (1 - ease(t, b - 0.05, b)) * (15 * wave(t, 0.25) + 13 * wave(t, 1.0)) for a, b in spans)

    def runs_on(t, seconds, turns, *spans):
        """Degrees of a record that turns by itself, but not while a hand lies on it."""
        free = seconds - sum(b - a for a, b in spans)
        return 360 * turns * (t - sum(min(max(t - a, 0), b - a) for a, b in spans)) / free

    def wince(pose, k, late=None):
        """It hurts. k: 0 to 1, late: the same a little later, for what follows."""
        late = k if late is None else late
        pose.turn("head", x=4.5 * k, y=3.0 * k)
        pose.turn("jaw", x=-3.5 * k)
        pose.turn("stalk", x=-13 * late, y=11 * late)
        for eye, shut in (("eye.R", 0.95 * k), ("eye.L", 0.72 * late)):                     # the small eyes do not care
            house.look(pose, eye, 0, -3 * k, shut)
        for side, s, a in ((".R", -1, k), (".L", 1, 0.6 * late)):
            house.sneer(pose, side, 1.1 * a)
            shift_(pose, "cheek" + side, 0.020 * s * a, -0.010 * a, 0.045 * a)
        for side in (".R", ".L"):
            for i in range(1, 7):
                if f"finger{i}{side}" in bones:
                    pose.bend(f"finger{i}{side}", 26 * (k if side == ".R" else late))

    # ------------------------------------------------------------------ idle

    DECK, AWAY = ((0.5, 2.0), (5.0, 7.5)), 2.25
    # right after a beat that was too much, and never at a blink
    hurt = lambda t: hold(t, 2.03, 2.11, 2.42, 2.72) + 0.85 * hold(t, 7.03, 7.11, 7.34, 7.62)

    def idle(pose, t):
        w = t % 8
        boom = 0.45 * (pulse(w, 1.96, 0.05, 0.22) + 0.8 * pulse(w, 6.96, 0.05, 0.22))
        club(pose, t * 2, 16, boom=boom)
        wince(pose, hurt(w), hurt(w - 0.07))
        rub = rubs(w, *DECK)
        turntables(pose, runs_on(w, 8, 2, *DECK) + rub, 720 * t / 4, 45 * t)
        deck = hold(w, 0.30, 0.5, 2.0, 2.2) + hold(w, 4.75, 5.0, 7.5, 7.8)
        cup = hold(w, AWAY, 2.60, 4.25, 4.70)
        molar(pose, t * 2, 16, rub=rub, deck=deck, cup=cup, arm=1 - 0.65 * cup)

    # ------------------------------------------------------------------ walk: stride 0.55 m, and the music goes as fast as he does

    def walk(pose, t):
        T = 1.8
        n, roll = 4 * t / T, lambda ago: -wave(t - ago, T, 0.02)
        club(pose, n, 4, slide=roll(0.22))
        turntables(pose, 9 * wave(t, T, 0.1), 360 * t / T, 40 * wave(t, T, 0.35))
        molar(pose, n, 4, arm=1.25, deck=1.0, rub=9 * wave(t, T, 0.1), groovy=0.5)
        pose.turn("mask", x=5 * wave(t, T / 2, 0.1), y=6 * roll(0.3))

    # ------------------------------------------------------------------ talk

    def talk(pose, t):
        """He is his own announcer: one hand at the headphones, the other beats every word into the air."""
        club(pose, t * 2, 8, loud=0.75)
        turntables(pose, 360 * t / 4, 720 * t / 4, 90 * t)
        says = lambda ago: babble((t + 0.35 - ago) % 4, 2)
        cup = 1 - hold(t, 2.3, 2.7, 3.35, 3.75)
        molar(pose, t * 2, 8, arm=0.8, cup=cup, high=1 - cup, groovy=0.8)
        lean(pose, "lodger_arm1.R", 16 * says(0.05), 0, 0, house.facing)
        lean(pose, "lodger_arm2.R", 26 * says(0.0), 0, 0, house.facing)
        for i, (name, facing) in enumerate(queue):                                          # the queue looks up at him and back again
            lean(pose, name + "b", 0, 0, (22 if i % 2 else -18) * max(0.0, wave(t, 4, 0.1 * i)), facing)
        hurts = 0.5 * says(0.15)
        pose.turn("bump.R", x=3 * hurts)
        for side in (".R", ".L"):
            pose.move("cork" + side, *(out["cork" + side] * 0.010 * says(0.12)))

    # ------------------------------------------------------------------ greet

    def greet(pose, t):
        """Hands up, everybody. The maggots turn round to see who comes in."""
        n, k = 6 * t / 2.6, hold(t, 0.35, 0.65, 1.85, 2.45)
        club(pose, n, 6, boom=0.35 * k * kick(n))
        turntables(pose, 360 * t / 2.6, 360 * t / 2.6, 360 * ease(t, 0, 2.6))
        molar(pose, n, 6, arm=1 + 0.5 * k, high=k, groovy=1 + 0.5 * k)
        for i, (name, facing) in enumerate(queue):
            a = hold(t, 0.30 + 0.09 * i, 0.50 + 0.09 * i, 1.8 + 0.08 * i, 2.2 + 0.08 * i)
            lean(pose, name, 0, 0, -0.8 * facing * a, facing)
            lean(pose, name + "b", -16 * a, 10 * a * wave(t, 0.43, 0.2 * i), 0, 0)

    # ------------------------------------------------------------------ hit

    def hit(pose, t):
        """The needle jumps, the power goes, and for half a second it is quiet in there."""
        k, toss = ease(t, 0.0, 0.07) * (1 - ease(t, 0.16, 0.72)), ease(t, 0.03, 0.17) * (1 - ease(t, 0.18, 0.46))
        back = ring(t, 0.16, 0.30, 0.18) * (1 - ease(t, 0.7, 0.88))
        dark = ease(t, 0.02, 0.08) * (1 - ease(t, 0.48, 0.80))
        club(pose, 2 * t / 0.9, 2, loud=1 - dark, lights=1 - 1.4 * dark)
        molar(pose, 2 * t / 0.9, 2, arm=1 - 0.5 * dark, groovy=1 - dark, high=0.9 * toss)
        turntables(pose, 110 * k, -150 * k, 70 * back)
        for name, high in (("record.R", 0.085), ("record.L", 0.055), ("booth", 0.045), ("speaker.R", 0.050), ("speaker.L", 0.030)):
            pose.move(name, z=high * toss)
            pose.turn(name, x=(30 if name.startswith("record") else 7) * toss, y=6 * back)
        pose.move("cap", z=0.075 * toss, y=-0.015 * toss)
        lean(pose, "cap", 35 * toss, 20 * toss, 0, house.facing)
        pose.move("glasses", z=-0.014 * k, y=-0.012 * k)
        lean(pose, "glasses", 0, 16 * k, 0, house.facing)
        pose.turn("mask", x=-22 * k + 12 * back, y=-10 * k)
        for side, far in ((".R", 0.075), (".L", 0.040)):
            pose.move("cork" + side, *(out["cork" + side] * far * k))
            pose.turn("cork" + side, x=14 * back, z=20 * back)
        for i, (name, facing) in enumerate(queue):
            lean(pose, name, -30 * k + 14 * back, (20 if i % 2 else -24) * k, 0, facing)
            lean(pose, name + "b", -38 * k + 26 * back, 0, 0, facing)

    # ------------------------------------------------------------------ trick

    BOOMS, WAKE = (1.0, 1.5, 2.0, 2.5), 4.0

    def trick(pose, t):
        """Wait for it: silence, a stiff finger in the air, his cheeks go hollow. Then the bass drops: cheeks out and in, corks out of his ears and back.
        At the last one the sleeping mask slides over the large eye, and for one blessed second he sleeps. Then somebody turns it up again."""
        rest(pose)
        wait = hold(t, 0.12, 0.45, 0.93, 1.0)
        shiver = ease(t, 0.35, 0.95) * (1 - ease(t, 0.97, 1.02)) * wave(t, 1 / 14)
        blow = lambda ago=0.0, down=0.27: sum(pulse(t - ago, b, 0.055, down) for b in BOOMS) + 0.8 * pulse(t - ago, WAKE, 0.05, down)
        suck = lambda ago=0.0: wait + 0.75 * sum(hold(t - ago, b + 0.24, b + 0.34, b + 0.44, b + 0.50) for b in BOOMS[:-1])
        last, later, dream = blow(0.0, 0.33), blow(0.05, 0.33), hold(t, 2.85, 3.25, WAKE - 0.03, WAKE + 0.13)
        rattle = (sum(ring(t, b + 0.05, 0.16, 0.10) for b in BOOMS) + ring(t, WAKE + 0.04, 0.2, 0.16)) * (1 - ease(t, 4.6, 4.95))
        loud = 1 - 0.95 * hold(t, 0.10, 0.35, 0.97, 1.0) - 0.95 * hold(t, 2.72, 2.95, WAKE - 0.05, WAKE)
        club(pose, t * 2, 10, loud=loud, lights=loud, boom=1.15 * last)
        # ---- Gordo
        odd = 1 if int((t - BOOMS[0]) / 0.5) % 2 else -1                                    # leans to one side and then to the other
        side_ = odd * sum(hold(t, b, b + 0.08, b + 0.30, b + 0.48) for b in BOOMS[:-1])
        snore = hold(t, 3.05, 3.60, 3.72, 3.98)
        pose.move("hips", x=0.030 * side_, z=0.110 * last - 0.030 * wait - 0.045 * dream + 0.012 * rattle + 0.004 * shiver)
        pose.turn("hips", x=-4.5 * last + 1.5 * wait + 3 * dream, y=4.0 * side_ + 0.5 * shiver)
        pose.turn("head", x=-11 * last + 3.0 * wait + 6.0 * dream - 3 * snore, y=-3 * side_ + 4 * dream + 0.5 * shiver)
        pose.turn("jaw", x=8.5 * last - 6.0 * suck() - 3 * dream + 3 * snore + 2.5 * rattle + 1.0 * shiver)
        pose.turn("tongue", x=-5 * last)
        # the sack at the throat is his bass: in, and then twice as large as he is used to
        grow(pose, "throat1", 1 + 0.80 * last - 0.30 * wait + 0.24 * snore, 1 + 0.28 * last - 0.10 * wait, 1 + 1.05 * last - 0.34 * wait + 0.40 * snore)
        pose.turn("throat2", x=12 * rattle)
        for side, s, k, in_ in ((".R", -1, last, suck()), (".L", 1, later, suck(0.05))):
            shift_(pose, "cheek" + side, s * (0.150 * k - 0.110 * in_ + 0.03 * rattle), -0.050 * k, 0.040 * k)
            grow(pose, "cheek" + side, 1 + 0.38 * k - 0.16 * in_)
            house.sneer(pose, side, 0.9 * k)
            pose.move("cork" + side, *(out["cork" + side] * (0.120 * k - 0.014 * in_)))
            pose.turn("cork" + side, x=16 * rattle, y=s * 14 * rattle)
        pose.turn("stalk", x=14 * wait - 9 * last + 9 * rattle + 12 * dream, y=-9 * side_ + 8 * dream + 30 * last)                   # the eyes fly apart
        pose.turn("bump.R", x=7 * wait, y=-30 * last)
        pose.turn("bump.L", x=8 * wait - 9 * later + 9 * rattle + 7 * dream)
        awake = 1 - dream
        fear = wait * awake
        for eye, x, down in (("eye.R", 15, -17), ("eye.L", -12, -14), ("eyeX1", 20, -14), ("eyeX2", -16, -18), ("eyeX3", 6, -20)):
            if eye in bones:                                                                # they look at what is coming, pop out, and fall shut
                squint = ((-18, 9) if eye in ("eye.L", "eyeX2") else (16, 12)) if last > 0.02 else (0, 0)
                house.look(pose, eye, x * fear + squint[0] * last, down * fear + squint[1] * last,
                           -0.20 * max(wait, last) * awake + (1.0 if eye != "eye.L" else 0.9) * dream)
                grow(pose, eye, 1 + 0.07 * last)
        slip = ease(t, 2.60, 2.95) * (1 - ease(t, WAKE, WAKE + 0.20))
        pose.turn("mask", x=47 * slip - 20 * pulse(t, WAKE + 0.06, 0.08, 0.3) + 8 * ring(t, 2.95, 0.3, 0.2) * slip - 7 * last, y=5 * slip)
        house.dangle(pose, lambda ago: (30 * blow(ago, 0.34) - 9 * wait + 12 * sum(ring(t - ago, b + 0.2, 0.42, 0.2) for b in (*BOOMS, WAKE))
                                        * (1 - ease(t, 4.5, 4.9)), 14 * side_))
        for side, k in ((".R", last), (".L", later)):
            for i in range(1, 7):
                if f"finger{i}{side}" in bones:
                    pose.bend(f"finger{i}{side}", 22 * wait + 26 * k)
        # ---- the man who did it
        party = sum(hold(t, b - 0.02, b + 0.06, b + 0.40, b + 0.50) for b in BOOMS[:-1])
        party += hold(t, 2.48, 2.56, 2.75, 3.0) + hold(t, WAKE, WAKE + 0.08, 4.45, 4.85)
        party = min(1.0, party)
        house.lodger(pose, x=7 * wait - 9 * last, y=8 * side_, down=0.022 * wait - 0.085 * last + 0.010 * dream,
                     head=(8 * wait - 14 * last + 16 * dream, -6 * side_, 0),
                     ears=75 * last + 18 * rattle, jaw=20 * last + 9 * party)
        spun = 360 * 2 * (ease(t, 0.9, 2.7) * 0.5 + ease(t, WAKE, 4.95) * 0.5)
        molar(pose, t * 2, 10, arm=(1 - wait) * (1 + 0.4 * party) * (1 - 0.8 * dream), stiff=wait, deck=wait + hold(t, 3.15, 3.5, WAKE - 0.05, WAKE + 0.06),
              high=party, groovy=(1 - wait) * (1 - 0.85 * dream))
        turntables(pose, spun, spun, 360 * (ease(t, 0.95, 2.8) + ease(t, WAKE, 4.95)))
        for name, high in (("record.R", 0.060), ("record.L", 0.045)):
            pose.move(name, z=high * later)
        pose.move("cap", z=0.060 * later)
        lean(pose, "cap", 18 * later, 12 * later, 0, house.facing)
        pose.move("glasses", z=0.012 * later)
        for i, (name, facing) in enumerate(queue):
            jump = blow(0.03 * i, 0.30)
            pose.move(name, z=0.055 * jump * (0.5, 1.0, 0.7, 1.2)[i])
            grow(pose, name, 1 - 0.10 * jump, 1 + 0.16 * jump - 0.12 * wait)
            lean(pose, name + "b", 14 * wait - 40 * jump + 34 * hold(t, 3.0 + 0.1 * i, 3.4 + 0.1 * i, WAKE - 0.02, WAKE + 0.1), 0, 0, facing)
        house.stand(pose)

    made = {"idle": also(base["idle"], idle), "walk": also(base["walk"], walk), "talk": also(base["talk"], talk), "greet": also(base["greet"], greet),
            "hit": also(base["hit"], hit), "trick": Clip(5.0, trick, loop=False)}
    return {name: also(clip, on_the_floor) for name, clip in made.items()}
