"""Bix moves like all Fogglers, only quicker, and on tin cans. The eye up in the pipe has a will of its own: it looks where the free one does not.
The trick: the cans slip away, and Bix hangs on the periscope in the empty air, until the eye up there notices that there is nothing to hang on."""
from all_fogglers import *

TIN, STEPS = 0.21, 32 / 30                                                         # height of the cans, seconds for two steps
BASE = {".R": V((-0.138, -0.052, 0)), ".L": V((0.157, -0.045, 0))}            # the middle below each can
WIDE = {".R": 0.085, ".L": 0.095}
SOLES = {s: (BASE[s] + V((0, WIDE[s], 0)), BASE[s] - V((0, WIDE[s], 0))) for s in BASE}


def jumps(t, *steps, quick=0.13):
    """Jumps to each value at its second, and stays there. It begins with 0."""
    x = 0.0
    for at, goal in steps:
        x += (goal - x) * ease(t, at, at + quick)
    return x


def boing(t, start, seconds, calm):
    """Springs away from 0 at start, and back, and away again."""
    return math.sin(math.tau * (t - start) / seconds) * math.exp(-calm * (t - start)) if t > start else 0.0


def fall(t, start, stop):
    """From 0 to 1, faster and faster."""
    return min(1, max(0, (t - start) / (stop - start))) ** 2


def knock(t, *moments):
    return max(0.0, *(1 - abs(t - m) / 0.07 for m in moments))


def looks_at(pose, eye):
    """Where an eye looks, in degrees: down, to its left."""
    r = pose.rest[eye].to_quaternion()
    e = (r @ pose.quat[eye] @ r.inverted()).to_euler()
    return math.degrees(e.x), math.degrees(e.z)


def place(pose, name, goal):
    """Puts a bone somewhere in the world, whatever carries it. goal: how it is moved away from where it was built."""
    up = pose.bones[name].parent
    own = (world(pose, up) @ pose.rest[up].inverted() @ pose.rest[name]).inverted() @ goal @ pose.rest[name]
    pose.loc[name], pose.quat[name] = own.to_translation(), own.to_quaternion()


def reach_for(pose, side, goal, much):
    """Moves a wrist so much of the way to a point."""
    arm = ["upperarm" + side, "forearm" + side]
    before = [pose.quat[n].copy() for n in arm]
    pose.reach(*arm, goal, V((-1 if side == ".R" else 1, 0.5, -0.4)))
    for n, q in zip(arm, before):
        pose.quat[n] = q.slerp(pose.quat[n], much)


def periscope(pose, yaw=0.0, dip=0.0, lean=0.0, roll=0.0, look=(0.0, 0.0), lid=0.0, pop=0.0):
    """yaw, dip: the upper half of the pipe turns to its left and bends forward. lean, roll: the whole pipe. look: the eye in it, down and to its left.
    lid: 1 is shut, below 0 wide open. pop: how much it bulges."""
    pose.turn("scope1", x=lean, y=roll)
    pose.turn("scope2", x=dip, z=yaw)
    pose.turn("eye.P", x=max(-26, min(26, look[0])), z=max(-30, min(30, look[1])))
    pose.turn("lid.P", x=47 * lid)
    pose.turn("low.P", x=-41 * lid)
    pose.scale("eye.P", 1 + pop)


def lodger(pose, t, seconds, hide=0.0, look=(0.0, 0.0)):
    """The worm under the right can."""
    sway(pose, "worm", 2, t, seconds, 15, axis="y")
    sway(pose, "worm", 2, t, seconds, 8, shift=0.2)
    pose.scale("worm1", 1 - 0.7 * hide)
    pose.turn("eye.W", x=look[0], z=look[1])


# ------------------------------------------------------------------ the trick

def can(t, side, away, back):
    """Where a can is while nobody stands on it: it slips away, tips over and rocks, and flies back with a somersault."""
    c, axis = BASE[side] + V((0, 0, TIN / 2)), V((-1, 0, 0)) if side == ".R" else V((0, 1, 0))
    edge = BASE[side] + (V((0, WIDE[side], 0)) if side == ".R" else V((WIDE[side], 0, 0)))
    over, far, home = ease(t, away, away + 0.24), 1 - math.exp(-6 * max(0, t - away)), ease(t, back, back + 0.24)
    lying = edge + Quaternion(axis, math.radians(90 * over)) @ (c - edge) + (V((-0.24, -0.24, 0)) if side == ".R" else V((0.15, -0.10, 0))) * far
    rock = 0.035 * boing(t, away + 0.24, 0.8, 1.6) * (1 - home)
    along_ = V((1, 0, 0)) if side == ".R" else V((0, 1, 0))
    at = (lying + along_ * rock).lerp(c, home) + V((0, 0, 0.9 * home * (1 - home)))
    roll = Quaternion(V((0, 1, 0)) if side == ".R" else V((-1, 0, 0)), rock / WIDE[side])
    return Matrix.Translation(at) @ (roll @ Quaternion(axis, math.radians(90 * over + 270 * home))).to_matrix().to_4x4() @ Matrix.Translation(-c)


def trick_of(body, bare, here):
    """Seconds: 0.40 the cans slip, 1.6 the eye at the top looks down, 2.35 the body falls, 2.78 the head follows, 3.5 a hop, 3.76 back on the cans.
    body stands on the cans, bare on its own soles. here: the first moment of idle."""
    n = body.long

    def legs(t, high, hangs, down, hop):
        """In the air they look for the cans, on the ground they stand wide."""
        out = []
        for s, shift in ((-1, 0.0), (1, 0.46)):
            ahead, lift = 0.085 * wave(t, 0.52, shift), 0.045 * wave(t, 0.52, shift + 0.25)
            out.append((ahead * hangs + 0.03 * s * down, 0.085 * s * down - 0.03 * s * hangs, (high + 0.025 + lift) * hangs - TIN * down + 0.07 * hop,
                        (24 + 200 * lift) * hangs + 30 * hop, 12.0 * down))
        return tuple(out)

    def arms(t, swing):
        """First they row, then they hang, and at 3.4 they pull at the strings."""
        row, pull, late = hold(t, 0.05, 0.2, 1.0, 1.35), hold(t, 3.30, 3.44, 3.66, 4.1), hold(t, 3.36, 3.5, 3.72, 4.2)
        right = ((30 + 34 * wave(t, 0.27)) * row + 52 * pull, (62 + 18 * wave(t, 0.19)) * row + 14 * pull + 8 * swing, 0.0,
                 (34 + 20 * wave(t, 0.23)) * row + 62 * pull, -20 * row, -24 * row)
        left = ((18 - 30 * wave(t, 0.31, 0.3)) * row + 40 * late, (70 + 16 * wave(t, 0.22, 0.4)) * row + 20 * late - 8 * swing, 0.0,
                (26 + 22 * wave(t, 0.26, 0.2)) * row + 70 * late, 15 * row, -20 * row)
        return dict(right=right, left=left, breath=0.4 * row)

    def face(t, hangs, hop):
        """The free eye looks down, then at you. It knows before the body does."""
        below = hold(t, 0.95, 1.0, 1.42, 1.47) + hold(t, 2.40, 2.44, 2.5, 2.54)
        you, dizzy = hold(t, 2.54, 2.58, 2.74, 2.78), hold(t, 2.84, 2.9, 3.2, 3.35)
        lid = 0.35 * hold(t, 1.6, 1.8, 2.2, 2.3) - 0.45 * hold(t, 0.1, 0.2, 1.5, 1.8) - 0.5 * hold(t, 2.36, 2.42, 2.76, 2.84) + hold(t, 2.84, 2.88, 2.98, 3.12)
        jaw = 14 * hold(t, 0.05, 0.2, 1.0, 1.35) + 6 * hangs + 12 * hold(t, 2.36, 2.42, 2.9, 3.1) + 8 * hop
        return dict(jaw=jaw, lids=(0.0, lid + blink(t, 1.52, 2.62, 3.85)),
                    eyes=(0.0, 0.0, 22 * below - 8 * hop, 8 * wave(t, 0.33) * hold(t, 0.05, 0.2, 0.9, 0.95) - 5 * you + 20 * wave(t, 0.3) * dizzy))

    def trick(pose, t):
        shaky = wave(t, 0.21) * hold(t, 0.02, 0.15, 0.36, 0.44) + boing(t, 3.78, 0.34, 3.6) * (1 - ease(t, 4.4, 4.75))
        back = 1 - ease(t, 3.48, 3.62)
        air, down, head_down = ease(t, 0.46, 0.60) * back, fall(t, 2.32, 2.47) * back, fall(t, 2.70, 2.89) * back
        hangs, hop = air * (1 - down), hold(t, 3.48, 3.60, 3.63, 3.76)
        ready = hold(t, 3.22, 3.42, 3.45, 3.53)
        squash = hold(t, 2.42, 2.50, 2.52, 2.78) + 0.55 * hold(t, 2.85, 2.90, 2.93, 3.12) + 0.75 * ready
        bounce, swing = boing(t, 0.48, 0.44, 2.4) * hangs, boing(t, 0.6, 1.15, 0.5) * hangs
        high = 0.10 * hop - 0.01 * hangs - 0.15 * bounce - 0.225 * down - 0.095 * squash
        sunk = 0.50 * hold(t, 2.80, 2.90, 2.94, 3.16) + 0.36 * ready + (0.225 / n + 0.10) * head_down
        tall = 0.24 * (air - head_down) - 0.05 * bounce - sunk + 0.28 * hop - 0.10 * boing(t, 3.76, 0.4, 5) * (1 - ease(t, 4.4, 4.75))
        m = more(here, hips=(0.022 * shaky + 0.065 * swing, 0.03 * hangs, high), tilt=(5 * hangs + 8 * squash, 6 * shaky + 14 * swing, 8 * swing),
                 jiggle=(16 * boing(t, 2.46, 0.24, 6), 0.0), swell=0.45 * squash, head=(0.05 * shaky - 0.05 * hangs, 0.05 * hangs - 0.06 * head_down, tall),
                 turn=(10 * hold(t, 0.95, 1.05, 1.4, 1.5) - 8 * hangs + 16 * hold(t, 2.84, 2.9, 2.94, 3.15) - 8 * hop,
                       19 * hangs - 7 * shaky + 12 * wave(t, 0.4) * hold(t, 2.84, 2.9, 3.2, 3.35), 8 * wave(t, 1.3) * hangs),
                 snake=(0.10 * hold(t, 2.84, 2.92, 3.2, 3.5), 0.0, 0.0), **arms(t, swing), **face(t, hangs, hop))
        if t < 0.40 or t > 3.77:                                                      # on the cans
            rock = 11 * hold(t, 0.02, 0.1, 0.28, 0.38) * wave(t, 0.21) + 9 * boing(t, 3.78, 0.34, 4.0) * (1 - ease(t, 4.3, 4.6))
            body.strike(pose, **{**m, "feet": ((0.0, 0.0, 0.0, max(0, rock), 0.0), (0.0, 0.0, 0.0, min(0, rock), 0.0))})
        else:
            bare.strike(pose, **{**m, "feet": legs(t, high, hangs, down, hop)})
            place(pose, "tin.R", can(t, ".R", 0.40, 3.48))
            place(pose, "tin.L", can(t, ".L", 0.49, 3.53))
        sees = hold(t, 1.60, 1.72, 2.36, 2.8)
        lid = jumps(t, (0.8, 0.45), (1.56, 0.0), (2.08, -0.55), (2.76, 0.0), (2.86, 0.95), (3.1, 0.0))
        periscope(pose, yaw=jumps(t, (0.72, -44), (1.16, 34), (1.5, 0)), dip=40 * sees, lean=6 * hangs, roll=-17 * hangs - 8 * swing,
                  look=(24 * sees, jumps(t, (0.8, 12), (1.1, 0))), lid=lid + blink(t, 1.84, 2.02), pop=0.20 * hold(t, 2.10, 2.16, 2.4, 2.8))
        lodger(pose, t, 2.4, hide=hold(t, 0.42, 0.5, 3.9, 4.5))
    return trick


# ----------------------------------------------------------------- all clips

def clips(who):
    up, small = darts(91, 8.0, 15), darts(17, 8.0, 24)

    def wobbles(t):                                                                   # there was a noise, and the cans nearly slip away
        w, e = boing(t, 6.42, 0.42, 2.6) * (1 - ease(t, 7.4, 7.8)), hold(t, 6.42, 6.55, 6.9, 7.6)
        s = boing(t, 2.35, 0.36, 3.0) * (1 - ease(t, 3.0, 3.3))
        return dict(hips=(0.020 * w + 0.008 * s, 0.0, 0.0), tilt=(2.0 * w, 6.0 * w + 3.0 * s, 0.0), head=(-0.03 * w, 0.0, 0.0),
                    feet=((0.0, 0.0, 0.0, 12 * max(0, w), 0.0), (0.0, 0.0, 0.0, -9 * max(0, -w) + 7 * max(0, s), 0.0)),
                    right=(10 * w, 24 * e + 8 * w, 0.0, 12 * e, 0.0, -14 * e), left=(-12 * w, 30 * e - 8 * w, 0.0, 16 * e, 0.0, -10 * e))

    def pulls(t):                                                                     # each hand lifts its own can by the string
        u = (t / STEPS) % 1
        r, l = hold(u, 0.56, 0.74, 0.84, 1.0), hold(u, 0.10, 0.28, 0.38, 0.54)
        return dict(tilt=(0.0, 4.0 * wave(u, 1, -0.24), 0.0), right=(12 * r, 5 * r, 0.0, 34 * r, -12 * r, 4 * r),
                    left=(8 * l, 8 * l, 0.0, 26 * l, -8 * l, 6 * l))

    def sinks(t):                                                                     # so far down that the hand gets to the pipe
        k = hold(t, 0.15, 0.55, 1.2, 1.65)
        return dict(head=(-0.05 * k, 0.03 * k, -0.27 * k), turn=(0.0, -6 * k, 0.0), hips=(0.0, 0.0, -0.012 * k))

    def yanks(t):                                                                     # the string is tied to the hand that waves
        arm, wag = hold(t, 0.55, 0.95, 1.85, 2.4), wave(t, 0.34) * hold(t, 0.85, 1.0, 1.75, 2.0)
        foot = (0.03 * arm, -0.02 * arm, 0.115 * arm + 0.045 * wag, 16 * arm + 12 * wag, 6 * arm)
        return dict(hips=(0.040 * arm, 0.0, 0.0), tilt=(0.0, 5.0 * arm + 1.5 * wag, 0.0), left=(0.0, 24 * arm + 6 * wag, 0.0, 10 * arm, 0.0, 0.0),
                    feet=(foot, (0.0, 0.0, 0.0, 3.5 * arm + 3.5 * wag, 0.0)))

    def topples(t):
        far = ease(t, 0.0, 0.07) * (1 - ease(t, 0.16, 0.55))
        return dict(feet=((0.0, 0.0, 0.0, -15 * far, 0.0), (0.04 * far, 0.02 * far, 0.05 * far, -16 * far, 10 * far)), tilt=(-4 * far, 0.0, 0.0))

    def idle(pose, t):
        pose.quat["eye.L"] = pose.quat["eye.L"].slerp(Quaternion(), hold(t, 6.42, 6.46, 7.25, 7.3))       # it stares at you
        x, z = looks_at(pose, "eye.L")
        mine = up(t)
        about = jumps(t, (0.95, -42), (2.3, 0), (3.45, 46), (4.55, 0), (4.95, -26), (5.7, 0), (6.53, 30), (6.95, 0))
        lid = 0.35 * hold(t, 2.6, 3.0, 3.4, 3.46) - 0.5 * hold(t, 6.5, 6.55, 6.9, 7.2)
        periscope(pose, yaw=about, dip=14 * hold(t, 4.95, 5.05, 5.7, 5.9), lean=3 * wave(t, 4), look=(mine[0] * 0.6 - 0.5 * x, mine[1] * 0.6 - 1.1 * z),
                  lid=lid + blink(t, 1.9, 4.2, 4.42, 7.3, shut=0.06), pop=0.12 * hold(t, 6.5, 6.55, 6.8, 7.1))
        s = small(t)
        lodger(pose, t, 8 / 3, hide=hold(t, 6.42, 6.5, 7.2, 7.75), look=s)

    def walk(pose, t):                                                                # stride 0.36 m
        u = t / STEPS
        periscope(pose, yaw=16 * wave(u, 1, 0.3), lean=5 * wave(u, 0.5, -0.1), look=(6 * wave(u, 0.5, 0.2), -14 * wave(u, 1, 0.1)),
                  lid=0.10 + blink(t, 0.50, shut=0.05) - 0.1 * wave(u, 1))
        lodger(pose, t, STEPS)

    def talk(pose, t):
        k, tap = hold(t, 0.15, 0.55, 1.15, 1.65), knock(t, 0.68, 0.86, 1.04)
        cuff = world(pose, "scope1").translation
        reach_for(pose, ".R", cuff + V((-0.115 - 0.05 * tap, 0.03, -0.155)), k)
        pose.turn("hand.R", x=-62 * k + 10 * tap, y=34 * k)
        awake = hold(t, 1.06, 1.14, 3.0, 3.35)
        shut = min(1, tap * 1.6)
        periscope(pose, yaw=-38 * (1 - awake) + 20 * hold(t, 2.05, 2.15, 2.5, 2.6), dip=8 * awake, roll=-5 * tap, look=(4 * awake, 20 * awake - 14),
                  lid=0.42 * (1 - awake) * (1 - shut) + shut + blink(t, 1.9, 2.75) - 0.25 * hold(t, 1.1, 1.16, 1.5, 1.9))
        lodger(pose, t, 2.0)

    def greet(pose, t):
        near_, up_ = hold(t, 0.62, 1.05, 2.0, 2.7), hold(t, 0.10, 0.28, 0.5, 0.9)
        periscope(pose, yaw=12 * near_, dip=34 * hold(t, 0.8, 1.15, 2.0, 2.6) - 10 * up_, lean=12 * near_, look=(-6 * near_, 6 * near_),
                  lid=blink(t, 1.42, 1.62) - 0.4 * up_ - 0.2 * near_, pop=0.10 * up_)
        lodger(pose, t, 2.8, hide=0.6 * hold(t, 0.9, 1.1, 2.0, 2.3))

    def hit(pose, t):
        far = ease(t, 0.0, 0.07) * (1 - ease(t, 0.14, 0.50))
        periscope(pose, yaw=30 * far, dip=-16 * far, lean=-15 * far, look=(0.0, 22 * math.sin(t * 40) * math.exp(-5 * t) * (1 - ease(t, 0.6, 0.9))),
                  lid=hold(t, 0.0, 0.04, 0.36, 0.55) - 0.4 * hold(t, 0.5, 0.6, 0.72, 0.95), pop=0.15 * hold(t, 0.5, 0.58, 0.7, 0.95))
        lodger(pose, t, 1.0, hide=hold(t, 0.0, 0.08, 0.5, 0.95))

    base = foggler_clips(who, seed=7, stride=0.36, pace=STEPS, lively=1.15, lift=(0.085, 0.040), soles=SOLES,
                         hold_right=(8, 4, 0, 18, 0, 64), hold_left=(4, 3, 0, 12, 0, 60),
                         extra=dict(idle=wobbles, walk=pulls, talk=sinks, greet=yanks, hit=topples))

    def both(clip, things):
        def fn(pose, t):
            clip.fn(pose, t)
            things(pose, t)
        return Clip(clip.seconds, fn, clip.loop)
    out = {name: both(base[name], things) for name, things in dict(idle=idle, walk=walk, talk=talk, greet=greet, hit=hit).items()}
    bare = Body(who, soles={s: (a + V((0, 0, TIN)), b + V((0, 0, TIN))) for s, (a, b) in SOLES.items()})
    out["trick"] = Clip(4.8, trick_of(base["idle"].body, bare, base["idle"].moment(0.0)), False)
    return hang(out, bow__R=(0, 0.45), bow__L=(0, 0.55), drool=(2, 0.7), scope1=(0, 0.30, 0.22, 10), scope2=(0, 0.28, 0.25, 12))
