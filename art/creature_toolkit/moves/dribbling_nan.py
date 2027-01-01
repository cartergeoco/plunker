"""How Nan Tallow moves. She is a puddle with a face on it, so nothing in her has to stay where it is: the face slips and is hitched up again,
the eyes in the wax swim about and look wherever they like, the false teeth chatter along, and the tongue drinks the tea.
Arms and tongue are wax as well. They are laid along points in the world, and stretch a little where they are too short."""
from all_dribblings import *                                                                          # keys, place and carried come from there

SIDES, FLOOR = (".R", ".L"), (0, 0, 0)
ARMS = {side: [n + side for n in ("arm1", "arm2", "arm3", "hand")] for side in SIDES}
TONGUE = [f"tongue{i}" for i in range(1, 6)]
SWIMMERS = {"stray": "eye.Stray", "bubble3": "eye.3", "bubble4": "eye.4", "bubble6": "eye.6", "bubble7": "eye.7"}
SHUT = {"lid.R": (36, -62), "lid.L": (60, 30), "lid.Stray": (76, 0), "lid.4": (60, 0), "lid.6": (67, 0), "lid.7": (50, 0)}     # x and z, until it is down
SLIDE, OUT, CHIN = V((0, -0.79, -0.62)), V((0, -0.62, 0.79)), V((0.02, -0.50, 0.05))                  # down and out of the face, and where it ends


# ------------------------------------------------------------------- helpers

def jumps(t, stops):
    """Where an eye looks, from stops of (second, (degrees to her left, degrees up)): it stays there, and is at the next place within 0.05 s."""
    out = stops[0][1]
    for when, goal in stops[1:]:
        k = ease(t, when, when + 0.05)
        out = tuple(x + (y - x) * k for x, y in zip(out, goal))
    return out


def swing(t, seconds, shift=0.0):
    """wave(), but it is 0 at 0 seconds, where the clips that do not repeat start and end."""
    return wave(t, seconds, shift) - wave(0, seconds, shift)


def jerk(t, *moments, long=0.16):
    """A twitch: there and back again within so many seconds."""
    return max([0.0] + [hold(t, m, m + 0.3 * long, m + 0.45 * long, m + long) for m in moments])


def fades(t, start, beats, soon, stop=99.0):
    """Swings that die away. beats: how many in a second. soon: 3 is slow, 8 is over quickly. stop: when it has to be over."""
    s = t - start
    return math.sin(math.tau * beats * s) * math.exp(-s * soon) * (1 - ease(t, stop - 0.35, stop)) if s > 0 else 0.0


def wander(seed, seconds, wide=34, high=15):
    """Where an eye looks that has a mind of its own: a new place every second or so, and in the end back to the first."""
    rng, t, out = np.random.default_rng(seed), 0.0, [(0.0, (0, 0))]
    while (t := t + rng.uniform(0.3, 1.25)) < seconds - 0.35:
        out.append((t, (rng.uniform(-wide, wide), rng.uniform(-high, high))))
    return out + [(seconds - 0.15, (0, 0))]


def lay(pose, names, points):
    """Lays a row of bones along points in the world, one point more than bones."""
    for name, a, b in zip(names, points, points[1:]):
        bone = pose.bones[name]
        place(pose, name, a)
        pose._set_world_turn(name, (bone.tail - bone.head).rotation_difference(b - a) @ pose.rest[name].to_quaternion())


# ---------------------------------------------------------------- her things

def joints(pose, side, by=FLOOR, high=0.0, out=0.0):
    """Shoulder, two joints and wrist, with the wrist so many metres away from its place on the floor, whatever the body does.
    high, out: the joints in between go up and away from her by so much on top."""
    s, bones = -1 if side == ".R" else 1, [pose.bones[n] for n in ARMS[side]]
    shoulder, by = carried(pose, bones[0].parent, bones[0].head), V(by)
    pull = shoulder - bones[0].head
    bend = lambda i, far: bones[i].head + pull * (1 - far) + by * far + V((s * out, 0, high))
    return [shoulder, bend(1, 0.34), bend(2, 0.70) - V((0, 0, high * 0.35)), bones[3].head + by]


def arm(pose, side, by=FLOOR, tilt=FLOOR, high=0.0, out=0.0, goal=None, k=0.0):
    """Lays an arm with joints(), and tilts the hand. goal: another place for the two joints and the wrist, k: how near it is, from 0 to 1."""
    points = joints(pose, side, by, high, out)
    if goal:
        points[1:] = [a.lerp(V(b), k) for a, b in zip(points[1:], goal)]
    lay(pose, ARMS[side][:3], points)
    place(pose, ARMS[side][3], points[3])
    pose.aim(ARMS[side][3], *tilt)


def slurp(pose, side, gone, flat=0.0, wag=0.0, flap=0.0):
    """Pulls an arm into her like a noodle, by so many metres, and the hand goes last. flat: how far her body has sunk.
    wag: degrees that the hand waves. flap: how high it flies, in metres."""
    points = joints(pose, side)
    points[1].z, points[2].z = points[1].z * (1 - 0.35 * flat), points[2].z * (1 - 0.1 * flat)
    line = curve([tuple(p) for p in points], 10)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    there = lambda s: V([np.interp(s, far, line[:, i]) for i in range(3)]) + V((0, 0, min(s, 0)))
    at = [there(far[10 * i] - gone) + V((0, 0, flap * i / 3)) for i in range(4)]
    lay(pose, ARMS[side][:3], at)
    hand = ARMS[side][3]
    place(pose, hand, at[3])
    rest, s = (pose.bones[hand].tail - pose.bones[hand].head).normalized(), far[-1] - gone
    way = rest.lerp((there(s + 0.10) - there(s - 0.06)).normalized(), ease(gone, 0, 0.2))
    spin = Quaternion((0, 1, 0), math.radians(wag)) @ Quaternion((1, 0, 0), math.radians(-200 * flap)) @ rest.rotation_difference(way)
    pose._set_world_turn(hand, spin @ pose.rest[hand].to_quaternion())


def fingers(pose, side, lift=0.0, spread=0.0, drum=None):
    """Lifts the fingers of a hand by degrees. drum: a function of the finger's number that gives more of it."""
    s = -1 if side == ".R" else 1
    for i in range(1, 6):
        up = lift + (drum(i) if drum else 0.0)
        if i < 5:
            pose.turn(f"finger{i}{side}", x=-up, z=s * spread * (i - 2.0) * 0.5)
        else:
            pose.turn(f"finger5{side}", y=-s * up * 0.8, z=-s * spread * 0.5)


def chin(pose):
    """However far she leans back, her chin does not leave the puddle. To be called when body and face are where they belong."""
    high = carried(pose, "face", CHIN).z - CHIN.z
    pose.turn("face", x=math.degrees(max(0.0, high - 0.012) / 0.44))


def tongue(pose, lap=0.0, curl_=0.0, free=0.0, wiggle=FLOOR):
    """The tongue lies on the puddle with its tip in the tea, however the jaw moves. lap: how far the tip is out of the cup.
    curl_: how much it rolls up. free: 1 lets go of the cup and follows the jaw. wiggle: metres for its middle."""
    heads = [pose.bones[n].head for n in TONGUE] + [pose.bones[TONGUE[-1]].tail]
    cup = carried(pose, "cup", pose.bones["cup"].head) - pose.bones["cup"].head
    points = []
    for p, hold_, k in zip(heads, (1, 0.72, 0.35, 0.12, 0.0, 0.0), (0, 0.3, 1.0, 0.8, 0.3, 0)):
        hold_ = hold_ + (1 - hold_) * free
        points.append(p + (carried(pose, "jaw", p) - p) * hold_ + cup * (1 - hold_) + V(wiggle) * k)
    points[3] += V((-0.012, 0, 0.018)) * lap
    points[4] += V((-0.030, 0.004, 0.050)) * lap + V((-0.01, 0, 0.02)) * curl_
    points[5] += V((-0.030, 0.000, 0.095)) * lap + V((-0.075, 0.0, 0.040)) * curl_
    lay(pose, TONGUE, points)


def look(pose, t, name, stops):
    """Turns an eye along stops of (second, (degrees to her left, degrees up))."""
    side, up = jumps(t, stops)
    pose.turn(name, x=-up, z=side)


def shut(pose, name, k, more=0.0):
    """Pulls a lid down by k: 0 is how it hangs, 1 is shut, below 0 is torn open."""
    pose.turn(name, x=SHUT[name][0] * k, y=more, z=SHUT[name][1] * k)


def chatter(pose, t, k, beats=9.0):
    """The false teeth snap by themselves, and every snap makes them hop."""
    snap = 0.5 + 0.5 * math.sin(math.tau * beats * t)
    pose.turn("bite2", x=31 * k * snap)
    pose.move("bite1", z=0.010 * k * (1 - snap) ** 2, x=0.004 * k * wave(t, 0.23))
    pose.turn("bite1", x=-5 * k * (1 - snap), y=3 * k * wave(t, 0.31), z=4 * k * wave(t, 0.37))


def boils(pose, t, seconds, k=1.0):
    """Every one of them swells at its own pace."""
    for i in range(1, 11):
        beat = wave(t, seconds / max(1, round(seconds / (1.1 + 0.27 * (i % 5)))), 0.31 * i)
        pose.scale(f"boil{i}", 1.0 + k * (0.10 + 0.20 * max(0.0, beat) ** 2 + 0.06 * beat))


def swimmers(pose, t, seconds, k=1.0, seed=0):
    """The eyes in the puddle drift about in their wax, each on a way of its own, and the slippers bob."""
    for i, name in enumerate(SWIMMERS):
        turns = 1 + i % 2
        pose.move(name, x=0.022 * k * swing(t, seconds / turns, 0.23 * i), y=0.018 * k * swing(t, seconds / turns, 0.23 * i + 0.25),
                  z=0.008 * k * swing(t, seconds / (turns + 1), 0.4 * i))
        look(pose, t, SWIMMERS[name], wander(seed + 11 + i, seconds))
    for i, side in enumerate(SIDES):
        pose.turn("slipper" + side, x=3.5 * k * wave(t, seconds / 2, 0.1 + 0.37 * i), y=5 * k * wave(t, seconds / 2, 0.3 * i),
                  z=4 * k * wave(t, seconds, 0.2 * i))


def breath(pose, t, seconds, k=1.0, creep=1.0):
    """She swells and sinks with every breath, and the wax creeps down her in slow rings."""
    last = 1.0
    for i in range(1, 6):
        ring_ = 1 + 0.045 * k * wave(t, seconds, -0.05 * i) + 0.030 * creep * wave(t, seconds, 0.24 * i)
        pose.scale(f"body{i}", ring_ / last, 1.0, ring_ / last)
        last = ring_
        pose.move(f"body{i}", z=0.0085 * k * wave(t, seconds, -0.05 * i))
        pose.turn(f"body{i}", x=0.9 * k * wave(t, seconds, -0.10 * i), y=1.5 * k * wave(t, 2 * seconds, -0.07 * i))
    for i, (name, (x, y)) in enumerate(LOBES.items()):
        far = 0.010 * k * wave(t, seconds, -0.12 - 0.17 * i) + 0.007 * creep * wave(t, 2 * seconds, 0.25 * i)
        pose.move(name, x=x * far, y=y * far)


def hanging(pose, t, seconds, k=1.0):
    """Cap, ice bag, glasses, stick and bag follow a little later."""
    pose.turn("cap", x=2.4 * k * wave(t, seconds, -0.22), y=2.0 * k * wave(t, 2 * seconds, -0.45))
    pose.turn("icebag", x=4.0 * k * wave(t, seconds, -0.32), y=4.5 * k * wave(t, 2 * seconds, -0.52))
    pose.turn("stick", x=1.3 * k * wave(t, seconds, -0.2), y=1.6 * k * wave(t, 2 * seconds, -0.1))
    pose.aim("bag", x=5 * k * wave(t, seconds, -0.40), y=7 * k * wave(t, 2 * seconds, -0.30), z=5 * k * wave(t, 2 * seconds, 0.1))


def dripping(clips):
    """The drips on her arms are heavy and tough: each is a weight on a soft spring, which swings after the arm, creeps down and snaps back again.
    All of it is worked out once for each clip, when that is played for the first time."""
    known, steps = {}, 8

    def weigh(pose, key):
        """How far the end of every drip is from its root, in every frame."""
        if key in known:
            return known[key]
        clip, bones = clips[key], [pose.bones[n] for n in pose.bones if n.startswith("string")]
        frames, i = round(clip.seconds * 30), np.arange(len(bones))
        roots, long = np.empty((frames + 1, len(bones), 3)), np.array([(b.tail - b.head).length for b in bones])
        for f in range(frames + 1):
            still = type(pose)(pose.bones, pose.rest)
            clip.fn(still, f / 30)
            roots[f] = [carried(still, b.parent, b.head) for b in bones]
        start, often = 0.25 + 0.65 * (0.37 * i % 1), np.maximum(1, np.round(clip.seconds / (2.7 + 0.5 * (i % 4))))
        down = lambda t: np.outer(long * (1 + 0.5 * ((start + often * t / clip.seconds) % 1) ** 2), (0, 0, -1))
        if not clip.loop:                                                                             # starts and ends like idle
            first = weigh(pose, "idle")[0]
            down = lambda t: first
        end, out = roots[0] + down(0), np.empty_like(roots)
        speed, out[0] = 0 * end, down(0)
        for f in range(frames * (3 if clip.loop else 1)):                                             # a loop has come to rest in its third round
            a, b = roots[f % frames], roots[f % frames + 1]
            for s in np.arange(1, steps + 1) / steps:
                pull = a + (b - a) * s + down((f % frames + s) / 30) - end
                speed = speed + (pull * (70, 70, 190) - speed * (4.5, 4.5, 8.0)) / (30 * steps)
                end = end + speed / (30 * steps)
            out[f % frames + 1] = end - b
        if clip.loop:
            out[0] = out[frames]
        else:
            out += (down(0) - out) * np.array([ease(f / 30, clip.seconds - 0.35, clip.seconds) for f in range(frames + 1)])[:, None, None]
        out[:, :, 2] = np.maximum(out[:, :, 2], np.where(roots[:, :, 2] > 0.07, 0.03 - roots[:, :, 2], -9))      # the floor
        known[key] = out
        return out

    def wet(key, clip):
        def fn(pose, t):
            clip.fn(pose, t)
            names = [n for n in pose.bones if n.startswith("string")]
            away = weigh(pose, key) if names else []
            f = min(max(t * 30, 0.0), len(away) - 1)
            for i, name in enumerate(names):
                bone, way = pose.bones[name], V(away[int(f), i] * (1 - f % 1) + away[min(int(f) + 1, len(away) - 1), i] * (f % 1))
                k = min(max(way.length / (bone.tail - bone.head).length, 0.35), 2.2)
                pose._set_world_turn(name, (bone.tail - bone.head).rotation_difference(way) @ pose.rest[name].to_quaternion())
                pose.scale(name, k ** -0.4, k, k ** -0.4)
        return Clip(clip.seconds, fn, clip.loop)
    return {key: wet(key, clip) for key, clip in clips.items()}


# ------------------------------------------------------------------- the clips

def idle(pose, t):
    """She lies there and breathes, and every part of her is busy with something else."""
    breath(pose, t, 4, 1.6, 1.2)
    hanging(pose, t, 4, 1.4)
    boils(pose, t, 8)
    fat, gone = ease(t, 5.35, 6.50) * (1 - ease(t, 6.60, 6.65)), hold(t, 6.60, 6.65, 7.05, 7.85)       # one of them gets as large as an eye, and bursts
    pose.scale("boil4", (1 + 2.9 * fat + 0.10 * fat * wave(t, 0.11)) * (1 - 0.85 * gone))
    swimmers(pose, t, 8)
    slip = keys(t, (0.0, 0.018), (5.05, 0.070), (5.20, -0.020), (5.40, 0.006), (8.0, 0.018))      # the face slides, and is hitched up with a jerk
    hitch = fades(t, 5.12, 3.2, 4.5)
    twitch, shiver = jerk(t, 1.38, 1.62), 1.8 * jerk(t, 6.61, 6.80, long=0.15)
    pose.move("face", *(SLIDE * slip))
    pose.turn("face", x=40 * (slip - 0.018) + 2.0 * hitch, y=1.8 * swing(t, 8, 0.1) - 5 * twitch, z=6 * twitch - 7 * shiver)
    pose.turn("cap", x=-9 * hitch)
    pose.turn("icebag", x=-16 * fades(t, 5.18, 2.8, 3.5), y=8 * twitch)
    pose.turn("glasses", x=5 * hitch, y=-4 * twitch)
    pose.move("glasses", *(SLIDE * (0.012 * ease(t, 1.5, 5.0) * (1 - ease(t, 5.1, 5.2)))))
    drop = 11 * ease(t, 2.0, 4.9) * (1 - ease(t, 5.08, 5.25)) + 9 * hitch                       # the jaw hangs lower and lower, and trembles
    pose.turn("jaw", x=3 + drop + 3.5 * swing(t, 4, -0.15) + 1.1 * wave(t, 0.16) * hold(t, 2.6, 3.4, 4.6, 5.0), z=4 * twitch)
    laps = max(hold(t, a, a + 0.14, a + 0.20, a + 0.34) for a in (2.10, 2.50, 2.90, 3.36))       # it drinks
    chin(pose)
    tongue(pose, laps, laps * 0.8, 0.0, (0.008 * wave(t, 4), 0.010 * wave(t, 8 / 3), 0.012 * max(0.0, wave(t, 2))))
    k = hold(t, 0.72, 0.80, 1.28, 1.34) + hold(t, 5.82, 5.90, 6.20, 6.26)
    chatter(pose, t, k)
    for name, stops in (("eye.L", [(0, (0, 0)), (0.80, (-10, -14)), (1.50, (12, 8)), (2.02, (24, -16)), (3.70, (-22, 6)), (4.45, (-30, -6)), (5.22, (6, 12)),
                                   (6.02, (34, -17)), (7.15, (0, 0))]),
                        ("eye.R", [(0, (0, 0)), (0.42, (18, 6)), (1.12, (-20, 12)), (1.95, (-4, -12)), (3.05, (24, 2)), (4.08, (8, 16)), (4.88, (-26, -4)),
                                   (5.80, (33, -16)), (7.30, (0, 0))]),
                        ("eye.Tea", [(0, (0, 0)), (2.00, (-30, 20)), (2.34, (30, -5)), (2.52, (-32, 20)), (2.84, (26, 10)), (3.02, (-20, -10)),
                                     (3.75, (14, 24)), (5.6, (-34, 4)), (7.3, (0, 0))])):
        look(pose, t, name, stops)
    pose.move("eye.Tea", z=0.006 * wave(t, 2) - 0.010 * laps)
    for name, k in (("lid.R", blink(t, 1.05, 4.84, 5.14)), ("lid.L", blink(t, 2.72, 5.10, 6.63) - 0.4 * fat + 0.35 * twitch),
                    ("lid.Stray", blink(t, 1.66, 4.10, 4.40)),
                    ("lid.4", blink(t, 0.5, 3.3, 6.1)), ("lid.6", blink(t, 2.3, 5.5)), ("lid.7", blink(t, 3.9, 6.7))):
        shut(pose, name, k)
    dive = hold(t, 3.40, 3.75, 4.55, 4.64)                                                     # one of them goes under and pops up again
    pose.move("bubble3", z=-0.085 * dive + 0.020 * fades(t, 4.62, 3.5, 6))
    pose.move("stray", z=0.022 * shiver)
    drum = lambda i: 26 * max(0.0, wave(t, 0.52, -0.16 * i)) ** 1.5 * hold(t, 6.15, 6.3, 7.35, 7.5)
    arm(pose, ".R", high=0.022 * swing(t, 4, -0.2) + 0.03 * twitch)
    fingers(pose, ".R", 2 + 2 * wave(t, 4), drum=drum)
    arm(pose, ".L", high=0.022 * swing(t, 4, -0.3) + 0.05 * shiver, out=0.015 * shiver)
    fingers(pose, ".L", 3 + 3 * wave(t, 8, 0.3) + 24 * shiver, 6 * wave(t, 8))


STRIDE, ROUND = 0.6, 2.0                                                                              # metres and seconds of two pulls


def drag(p, late=0.0):
    """Where the puddle is on its way, in metres behind the middle. It lies still on the floor while an arm reaches out, and is dragged twice a round."""
    p = (p - late) % 1
    return STRIDE * p - 0.36 * ease(p, 0.02, 0.30) - 0.24 * ease(p, 0.52, 0.76) + 0.08


def grab(pose, side, p, down, up, front, pull):
    """One arm of the walk: the hand lies still on the floor from down to up, then it is thrown ahead. front: metres ahead of its place."""
    far = (p - down) % 1
    lies = (up - down) % 1
    if far < lies:                                                                                    # on the floor it goes back as fast as the floor
        y, lift, s = -front + STRIDE * far, 0.0, 0.0
    else:
        s = (far - lies) / (1 - lies)
        y, lift = -front + STRIDE * lies * (1 - ease(s, 0.10, 0.80)), hold(s, 0.0, 0.42, 0.72, 1.0)
    dig = hold(far, 0.0, 0.05, lies - 0.1, lies)
    arm(pose, side, (0, y, 0.17 * lift), (-34 * lift + 16 * hold(s, 0.74, 0.86, 0.92, 1.0), 0, 0), 0.10 * lift + 0.07 * pull, 0.05 * pull)
    fingers(pose, side, 40 * lift - 5 * dig, 16 * lift)


def walk(pose, t):
    """She throws an arm ahead, digs her fingers in and drags the rest of herself after it. The right arm is the strong one."""
    # stride 0.6 m
    p = t / ROUND
    tug = hold(p, 0.02, 0.12, 0.20, 0.32) + 0.7 * hold(p, 0.52, 0.61, 0.68, 0.78)
    side_ = wave(p, 1, 0.09)
    breath(pose, t, ROUND / 2, 0.45, 0.8)
    boils(pose, t, ROUND)
    swimmers(pose, t, ROUND, 0.7, 50)
    pose.move("puddle", y=drag(p))
    for name, late in (("lobe1", -0.035), ("lobe4", -0.045), ("lobe2", 0.06), ("lobe3", 0.075)):       # like a slug: the front first, the end last
        pose.move(name, y=drag(p, late) - drag(p), x=LOBES[name][0] * 0.02 * tug)
    for i in range(1, 6):
        lag = drag(p, 0.032 * i) - drag(p, 0.032 * (i - 1))
        pose.move(f"body{i}", y=0.5 * lag, z=0.005 - 0.014 * tug)
        pose.turn(f"body{i}", x=-(30, 40, 130, 150, 160)[i - 1] * lag, y=-2.9 * side_, z=1.8 * side_)
    late = drag(p, 0.16) - drag(p, 0.08)
    pose.move("face", *(SLIDE * (0.02 - 0.25 * late)))
    pose.turn("face", x=-60 * late - 2, y=-4 * side_, z=5 * wave(p, 1, 0.02))
    pose.turn("jaw", x=-6 + 24 * tug + 1.5 * wave(t, 0.2) * tug)
    pose.turn("cap", x=-90 * (drag(p, 0.22) - drag(p, 0.12)), y=-5 * wave(p, 1, -0.02))
    pose.turn("icebag", x=-150 * (drag(p, 0.28) - drag(p, 0.16)), y=-8 * wave(p, 1, -0.08))
    pose.turn("glasses", x=-40 * (drag(p, 0.20) - drag(p, 0.10)))
    pose.turn("stick", x=-95 * (drag(p, 0.13) - drag(p)), y=-4 * wave(p, 1, 0.0))
    pose.aim("bag", x=-210 * (drag(p, 0.25) - drag(p, 0.05)), y=-14 * wave(p, 1, -0.1), z=10 * side_)
    for i, side in enumerate(SIDES):
        pose.move("slipper" + side, y=0.6 * (drag(p, 0.10 + 0.03 * i) - drag(p, 0.02)))
    chatter(pose, t, tug)
    chin(pose)
    tongue(pose, 0.9 * hold(p, 0.36, 0.42, 0.46, 0.51), 0.5 * tug, 0.0, (0.02 * side_, 0, 0.02 * tug))
    look(pose, t, "eye.L", [(0, (0, 0)), (0.9, (-16, -12)), (1.5, (14, 8)), (1.94, (0, 0))])           # at the hand that is next
    look(pose, t, "eye.R", [(0, (0, 0)), (0.5, (26, 4)), (1.2, (-22, 8)), (1.9, (0, 0))])
    look(pose, t, "eye.Tea", [(0, (0, 0)), (0.3, (-30, 20)), (1.1, (30, 10)), (1.9, (0, 0))])
    shut(pose, "lid.L", 0.30 * tug)
    shut(pose, "lid.R", blink(t, 0.34) + 0.25 * tug)
    shut(pose, "lid.Stray", blink(t, 1.25))
    grab(pose, ".R", p, 0.94, 0.44, 0.20, hold(p, 0.02, 0.14, 0.24, 0.40))
    grab(pose, ".L", p, 0.44, 0.90, 0.17, hold(p, 0.52, 0.62, 0.70, 0.84))


def talk(pose, t):
    """She tells one of her stories. The false teeth tell it along, half a word behind, and nobody else in her is listening."""
    word, echo = babble(t, 4), babble((t - 0.13) % 4, 4)
    breath(pose, t, 2, 1.0)
    hanging(pose, t, 2, 1.2)
    boils(pose, t, 4)
    swimmers(pose, t, 4, 1.0, 30)
    pose.move("face", *(SLIDE * (0.018 - 0.022 * word)))
    pose.turn("face", x=5 - 9 * word, y=5 * wave(t, 4, 0.1) + 2 * wave(t, 1, 0.2), z=8 * wave(t, 4, 0.35) + 3 * wave(t, 4 / 3))
    pose.turn("jaw", x=-22 + 40 * word, z=4 * wave(t, 4 / 3, 0.2))
    pose.turn("icebag", x=7 * (word - 0.4), y=4 * wave(t, 1, 0.1))
    pose.turn("glasses", x=4 * (word - 0.4))
    chin(pose)
    tongue(pose, 1.1 * hold(t, 1.05, 1.20, 1.50, 1.70) + 0.7 * hold(t, 3.0, 3.1, 3.3, 3.5), 0.55 + 0.30 * word, 0.15,
           (0.02 * wave(t, 1), 0.012 * wave(t, 4 / 3), 0.030 * word))
    pose.turn("bite2", x=31 * (1 - echo))
    pose.move("bite1", z=0.010 * echo ** 2, x=0.006 * wave(t, 1))
    pose.turn("bite1", z=6 * wave(t, 2), x=-5 * echo)
    look(pose, t, "eye.L", [(0, (0, 0)), (1.3, (-12, 14)), (1.85, (0, 0)), (2.95, (20, -14)), (3.4, (0, 0))])
    look(pose, t, "eye.R", wander(7, 4))
    look(pose, t, "eye.Tea", wander(8, 4, 30, 20))
    shut(pose, "lid.L", blink(t, 0.62, 2.55) - 0.28 * hold(t, 1.0, 1.1, 1.7, 1.9))
    shut(pose, "lid.R", blink(t, 1.75, 3.55) + 0.2 * word)
    shut(pose, "lid.Stray", 0.75 * hold(t, 0.9, 1.4, 2.9, 3.0) + 0.25 * blink(t, 2.2))                 # it nods off
    shut(pose, "lid.6", blink(t, 1.2, 3.1))
    up = hold(t, 0.30, 0.62, 2.20, 2.55)                                                               # "now you listen to me"
    arm(pose, ".R", (0.16 * up, -0.10 * up, 0.24 * up + 0.03 * up * wave(t, 0.5, 0.1)), (-62 * up, 10 * up, 20 * up * wave(t, 0.5)), 0.06 * up)
    for i, down in ((1, 46), (2, -34), (3, 50), (4, 58)):
        pose.turn(f"finger{i}.R", x=down * up + 16 * (i == 2) * up * wave(t, 0.5, -0.12))
    slap = max(hold(t, a, a + 0.14, a + 0.18, a + 0.27) for a in (2.72, 3.08, 3.44))                   # and she beats the time
    arm(pose, ".L", (0, 0, 0.11 * slap), (-26 * slap, 0, 0), 0.05 * slap)
    fingers(pose, ".L", 4 + 26 * slap, 6 * slap)


def greet(pose, t):
    """Yoo-hoo: one arm shoots up and waves, she tips her cap without a hand, and every eye she has comes up to see who it is."""
    idle(pose, 0.0)
    up, call = hold(t, 0.12, 0.46, 1.95, 2.45), hold(t, 0.34, 0.46, 0.62, 0.80) + hold(t, 0.90, 1.02, 1.42, 1.70)
    dip = hold(t, 0.0, 0.12, 0.16, 0.34)
    for i in range(1, 6):
        pose.move(f"body{i}", z=0.014 * up - 0.008 * dip)
        pose.turn(f"body{i}", y=1.4 * up + 0.5 * up * wave(t, 0.5, 0.05 * i))
    pose.turn("face", x=-9 * up + 5 * dip - 4 * call, y=5 * up * wave(t, 1.0), z=-5 * up)
    pose.turn("jaw", x=17 * call - 8 * up)
    tip = hold(t, 0.55, 0.75, 1.35, 1.60)
    pose.move("cap", z=0.055 * tip, y=-0.03 * tip)
    pose.turn("cap", x=20 * tip, y=7 * tip * wave(t, 0.5))
    pose.turn("icebag", x=14 * fades(t, 0.62, 2.2, 3), y=12 * tip * wave(t, 0.5, -0.1))
    pose.turn("glasses", x=-5 * up + 6 * fades(t, 0.4, 3, 4))
    pose.turn("stick", x=4 * fades(t, 0.3, 1.6, 2, 2.6), y=7 * fades(t, 0.25, 1.5, 1.8, 2.6))
    pose.turn("bag", x=10 * fades(t, 0.4, 1.3, 1.5, 2.6), y=24 * fades(t, 0.35, 1.3, 1.5, 2.6))
    for i, (name, eye_) in enumerate(SWIMMERS.items()):
        pop = hold(t, 0.28 + 0.07 * i, 0.42 + 0.07 * i, 1.85 + 0.09 * i, 2.2 + 0.07 * i)
        pose.move(name, z=(0.050 if i else 0.060) * pop + 0.02 * fades(t, 0.40 + 0.07 * i, 3, 5))
        pose.turn(eye_, x=10 * pop, z=8 * pop * wave(t, 0.8, 0.2 * i))
    for name in SHUT:
        shut(pose, name, -0.30 * up + blink(t, 1.55 if name == "lid.R" else 1.72))
    pose.move("eye.Tea", z=0.030 * hold(t, 0.5, 0.6, 1.7, 1.9))
    chatter(pose, t, hold(t, 0.9, 1.0, 1.5, 1.6))
    out = hold(t, 0.4, 0.6, 1.7, 2.1)
    chin(pose)
    tongue(pose, 1.3 * out, (0.8 + 0.8 * wave(t, 0.5)) * out, 0.1 * up)
    waves = wave(t, 0.46) * hold(t, 0.38, 0.52, 1.85, 2.05)
    arm(pose, ".R", FLOOR, (-98 * up, 30 * waves, 0), k=up,
        goal=((-0.37, 0.06, 0.60), (-0.50 + 0.03 * waves, 0.00, 0.90), (-0.56 + 0.09 * waves, -0.08, 1.20)))
    fingers(pose, ".R", 8 * up + 10 * wave(t, 0.46, -0.15) * up, 22 * up)
    arm(pose, ".L", (0, 0, 0), high=0.03 * up)
    fingers(pose, ".L", 20 * hold(t, 0.4, 0.5, 0.6, 0.7))


def hit(pose, t):
    """Splat. Everything in her jumps, and comes down one after the other."""
    idle(pose, 0.0)
    k = ease(t, 0.0, 0.06) * (1 - ease(t, 0.16, 0.62))
    after = fades(t, 0.30, 2.6, 4.5, 0.9)
    hop = lambda start, long: max(0.0, 1 - ((t - start - long / 2) / (long / 2)) ** 2)
    for i, far in enumerate((0.030, 0.050, 0.055, 0.045, 0.030), 1):
        pose.move(f"body{i}", z=-far * k + 0.018 * after, y=0.014 * k)
        pose.turn(f"body{i}", x=-4 * k + 2.5 * after)
    for name, (x, y) in LOBES.items():
        pose.move(name, x=x * (0.09 * k - 0.02 * after), y=y * (0.09 * k - 0.02 * after))
    pose.move("face", *(SLIDE * (0.10 * ease(t, 0.02, 0.14) * (1 - ease(t, 0.34, 0.52)) - 0.02 * fades(t, 0.50, 3, 7, 0.9))))
    pose.turn("face", x=-10 * k + 6 * after, z=-9 * k + 5 * after, y=7 * k)
    pose.turn("jaw", x=26 * ease(t, 0.0, 0.08) * (1 - ease(t, 0.25, 0.70)) + 6 * after)
    for side, out in ((".R", (26, -14)), (".L", (-30, 12))):
        pose.scale("eye" + side, 1 + 0.20 * k)
        pose.move("eye" + side, *(OUT * 0.030 * k))
        pose.turn("eye" + side, x=-out[1] * k, z=out[0] * k)
        shut(pose, "lid" + side, -0.55 * k + ease(t, 0.16, 0.22) * (1 - ease(t, 0.34, 0.48)))
    for i, (name, eye_) in enumerate(SWIMMERS.items()):
        pose.move(name, z=0.085 * hop(0.03 + 0.03 * i, 0.34) - 0.02 * hop(0.37 + 0.03 * i, 0.2))
        pose.turn(eye_, x=-26 * hop(0.03 + 0.03 * i, 0.4), z=(-1) ** i * 34 * hop(0.03 + 0.03 * i, 0.45))
    pose.move("bite1", z=0.13 * hop(0.03, 0.40), y=-0.04 * hop(0.03, 0.40))
    pose.turn("bite1", x=-38 * hop(0.03, 0.44), z=30 * hop(0.03, 0.44))
    pose.turn("bite2", x=-24 * hop(0.03, 0.40) + 30 * abs(wave(t, 0.14)) * hold(t, 0.43, 0.47, 0.66, 0.72))
    pose.move("cup", z=0.055 * hop(0.05, 0.30))
    pose.turn("cup", x=-14 * hop(0.05, 0.36), y=12 * hop(0.05, 0.36))
    pose.move("eye.Tea", z=0.075 * hop(0.06, 0.40))
    pose.move("cap", z=0.07 * hop(0.03, 0.36))
    pose.turn("cap", x=-16 * k - 6 * after)
    pose.move("icebag", z=0.13 * hop(0.05, 0.46))
    pose.turn("icebag", x=-20 * k + 18 * after, y=14 * hop(0.05, 0.46))
    pose.move("glasses", z=0.05 * hop(0.02, 0.34), y=-0.035 * hop(0.02, 0.34))
    pose.turn("glasses", x=-18 * hop(0.02, 0.38), y=10 * hop(0.02, 0.38))
    pose.turn("stick", x=-17 * k + 10 * after, y=8 * k)
    pose.turn("bag", x=-26 * hop(0.05, 0.5) + 16 * after, y=18 * hop(0.05, 0.5))
    for i, side in enumerate(SIDES):
        pose.move("slipper" + side, z=0.07 * hop(0.05 + 0.03 * i, 0.3))
        pose.turn("slipper" + side, x=-24 * hop(0.05 + 0.03 * i, 0.34))
    chin(pose)
    tongue(pose, 1.6 * k, 2.2 * k, 0.5 * k)
    for side, late, s in ((".R", 0.0, -1), (".L", 0.03, 1)):
        up = hold(t, late, late + 0.09, late + 0.16, late + 0.40)
        arm(pose, side, (s * 0.06 * up, 0.10 * up, 0.24 * up), (-48 * up, 0, s * 14 * up), 0.10 * up, 0.05 * up)
        fingers(pose, side, 42 * up, 26 * up)


LOOKOUT = {".L": (0.15, -0.30, 0.050), ".R": (-0.13, -0.24, 0.026)}                                    # where her own eyes come up again


def trick(pose, t):
    """Goes under completely. Her hands are sucked in after her like noodles, two eyes come up and look round, and then she bursts out again."""
    idle(pose, 0.0)
    flat = keys(t, (0.0, 0.0), (0.32, -0.16), (1.15, 1.0), (3.66, 1.0), (3.86, -0.26), (4.14, 0.08), (4.42, -0.05), (4.75, 0.0))
    under = keys(t, (0.0, 0.0), (0.32, -0.05), (1.28, 1.0), (3.64, 1.0), (3.84, -0.11), (4.12, 0.03), (4.42, -0.015), (4.75, 0.0))
    last = 0.0
    for i, far in enumerate((-0.055, -0.140, -0.220, -0.300, -0.400), 1):                              # all of her body ends as high as the puddle
        pose.move(f"body{i}", z=far * flat - last)
        last = far * flat
    wide = 0.053 * keys(t, (0.0, 0.0), (0.32, -0.5), (1.25, 1.0), (3.6, 1.0), (3.84, -0.4), (4.15, 0.25), (4.75, 0.0))
    for i, (name, (x, y)) in enumerate(LOBES.items()):
        ripple = 0.008 * wave(t, 0.8, 0.25 * i) * hold(t, 0.6, 1.0, 3.2, 3.6)
        pose.move(name, x=x * (wide + ripple), y=y * (wide + ripple))
    pose.move("face", z=-0.66 * under + 0.140 * flat)
    gasp, burst = hold(t, 0.06, 0.28, 0.42, 0.75), hold(t, 3.66, 3.80, 4.05, 4.45)
    pose.turn("face", x=-10 * gasp - 14 * burst + 9 * fades(t, 4.02, 2, 3, 5.0))
    pose.turn("jaw", x=12 * gasp - 24 * hold(t, 0.42, 0.62, 3.5, 3.66) + 24 * burst)
    settle = fades(t, 3.95, 2.2, 3.2, 5.0)
    pose.turn("cap", x=-16 * burst + 14 * settle, y=8 * settle)
    pose.move("cap", z=0.09 * hold(t, 3.80, 3.90, 3.96, 4.12))
    pose.move("icebag", z=0.13 * hold(t, 3.82, 3.95, 4.02, 4.20))
    pose.turn("icebag", x=24 * settle, y=-16 * settle)
    pose.move("glasses", z=0.05 * hold(t, 3.80, 3.90, 3.96, 4.10))
    pose.turn("glasses", x=14 * settle)
    sink = fades(t, 0.35, 1.2, 1.2, 3.4)
    pose.turn("stick", x=9 * sink - 13 * burst + 10 * settle, y=-7 * sink + 9 * settle)
    pose.turn("bag", x=-20 * sink + 34 * settle, y=16 * sink - 26 * settle)
    # the eyes that live in the puddle watch her go, wait, and get out of the way
    for i, (name, eye_) in enumerate(SWIMMERS.items()):
        up = hold(t, 0.7 + 0.1 * i, 0.95 + 0.1 * i, 3.3 + 0.04 * i, 3.5) + 0.8 * hold(t, 3.68, 3.78, 3.84, 4.05)
        pose.move(name, z=0.035 * up)
        see = hold(t, 0.45 + 0.06 * i, 0.50 + 0.06 * i, 1.5 + 0.12 * i, 1.55 + 0.12 * i) + hold(t, 3.50 + 0.03 * i, 3.55 + 0.03 * i, 4.3, 4.35)
        if name != "bubble7":                                                                          # that one looks the other way
            pose.turn(eye_, x=-24 * see, z=(70 if pose.bones[name].head.x < 0 else -70) * see)
    chatter(pose, t, hold(t, 2.42, 2.50, 2.98, 3.02))
    shut(pose, "lid.Stray", blink(t, 1.95, 2.2))
    shut(pose, "lid.6", blink(t, 2.3))
    # her own two come up one after the other, look left and right, at the teeth, at each other, and dive
    for side, start, stop, *glance in (
            (".L", 1.52, 3.52, (1.72, (-46, 0)), (2.10, (46, 4)), (2.52, (-26, -10)), (3.06, (-74, 0)), (3.34, (0, 8)), (3.7, (0, 0))),
            (".R", 1.78, 3.56, (1.95, (40, 4)), (2.30, (-44, 0)), (2.58, (30, -10)), (3.14, (74, 0)), (3.36, (0, 8)), (3.7, (0, 0)))):
        if 1.34 < t < 3.66:
            x, y, z = LOOKOUT[side]
            rise = hold(t, start, start + 0.16, stop - 0.10, stop)
            drift = 0.035 * wave(t, 1.9, 0.0 if side == ".L" else 0.3)
            point = V((x + drift, y + 0.5 * drift, z - 0.26 * (1 - rise) + 0.014 * fades(t, start + 0.14, 2.5, 3)))
            for name in ("eye" + side, "lid" + side):
                place(pose, name, point)
        look(pose, t, "eye" + side, [(0, (0, 0)), *glance])
    peep = hold(t, 1.40, 1.45, 3.60, 3.65)
    shut(pose, "lid.L", -0.4 * gasp - 0.25 * peep + 1.2 * blink(t, 2.04, 2.92) - 0.35 * burst)
    shut(pose, "lid.R", -0.5 * gasp - 0.75 * peep + 1.7 * blink(t, 2.22, 3.02, 3.30) - 0.5 * burst)
    chin(pose)
    tongue(pose, 1.5 * burst, 1.6 * burst, ease(t, 0.3, 0.6) * (1 - ease(t, 4.1, 4.6)))
    for side, a, b in ((".L", 0.52, 3.70), (".R", 0.80, 3.78)):
        gone = 1.42 * ease(t, a, a + 1.05) * (1 - ease(t, b, b + 0.30))
        flap = hold(t, b + 0.12, b + 0.27, b + 0.32, b + 0.45)
        slurp(pose, side, gone, max(0.0, flat), 24 * wave(t, 0.24) * ease(gone, 0.55, 0.9), 0.17 * flap)
        fingers(pose, side, 22 * ease(gone, 0.1, 0.4) + 30 * flap, 20 * ease(gone, 0.3, 0.8), lambda i: 20 * ease(gone, 0.2, 0.5) * wave(t, 0.3, 0.17 * i))


def clips(who):
    out = {"idle": Clip(8, idle), "walk": Clip(ROUND, walk), "talk": Clip(4, talk), "greet": Clip(2.6, greet, False), "hit": Clip(0.9, hit, False),
           "trick": Clip(5.0, trick, False)}
    return dripping(out)
