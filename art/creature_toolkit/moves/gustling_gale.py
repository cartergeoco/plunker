"""How Gale moves: a lady who keeps her composure, while the storm takes her umbrella, her hair, her face and in the end all of her.
One round of walk covers 0.81 m (# stride 0.81 m), the storm works it out from her legs."""
from all_gustlings import *

LONG = 4.6                                                                             # of her trick


def steady(pose, name, k, **degrees):
    """Goes over from what a bone does already to a fixed direction in the world, as far as k (0..1)."""
    if k > 0:
        before = pose.quat[name].copy()
        pose.aim(name, **degrees)
        pose.quat[name] = before.slerp(pose.quat[name], k)


def clips(who):
    storm = Storm(who, seed=2, arms=(0.22, 0.55), jaw=8.0, wander=19)
    s = storm.s

    def things(pose, t, seconds, wind):
        """Scarf, hair, handbag, the black that runs out of her eye, and an umbrella that wants to leave."""
        flap = lambda name, count, degrees, **more: storm.flap(pose, name, count, t, seconds, degrees, wind=wind, **more)
        flap("scarf", 5, 9, shift=0.25, every=0.50, droop=14)
        flap("hair", 4, 3.4, shift=0.6, every=0.72, droop=6, late=0.16)
        flap("bag", 2, 8, shift=0.45, every=0.66, droop=20)
        flap("mascara", 2, 9, shift=0.3, every=0.36, droop=14)
        flap("earring", 0, 16, shift=0.1, every=0.30)
        g = storm.gust(t, seconds) * wind
        pose.turn("umbrella", y=9 * g + 3.5 * g * wave(t, beat(seconds, 0.19)) + 3 * wave(t, beat(seconds, 1.3), 0.2),
                  x=4 * g * wave(t, beat(seconds, 0.31), 0.4))
        pose.turn("lidPurse", x=58 * blink(t, *[m for m in (1.15, 3.05, 5.60) if m < seconds - 0.4]))
    storm.things = things
    out = storm.clips()

    def hoist(pose, k, longer=0.0):
        """The umbrella pulls her arm up on the windy side, k: 0..1, and then makes it longer than it is, by so many metres at both joints."""
        if k > 0:
            shoulder, wrist = pose.world("upperarm.R").translation, pose.world("hand.R").translation
            pose.reach("upperarm.R", "forearm.R", wrist.lerp(shoulder + V((-0.27, -0.17, 0.28)), k), V((-0.5, 0.35, -1)))
            for bone, before in (("forearm.R", "upperarm.R"), ("hand.R", "forearm.R")):
                pose.move(bone, *((who.bones[before].tail - who.bones[before].head).normalized() * longer))
            steady(pose, "hand.R", 0.7 * k, y=10)

    def idle(pose, t):
        storm.idle(pose, t)
        tug = hold(t, 2.86, 2.98, 3.30, 3.75)                                            # it nearly gets away. She pulls it back and looks straight ahead
        pose.turn("upperarm.R", y=20 * tug, x=-5 * tug)
        pose.turn("umbrella", y=-16 * tug + 7 * tug * wave(t, 0.11), x=-8 * tug)
        pose.turn("chest", y=-4 * tug)
        pose.turn("head", y=-5 * tug, z=-9 * hold(t, 2.95, 3.06, 3.35, 3.5))
        snap = spike(t, 5.25, 0.18) + 0.8 * spike(t, 5.47, 0.16)                         # the handbag snaps at something
        pose.turn("bag1", y=-34 * snap)
        pose.turn("bag2", y=-30 * snap, z=26 * snap)
        pose.turn("hair1", y=5 * spike(t, 6.40, 0.34), x=-4 * spike(t, 2.45, 0.30))
        storm.plant(pose)

    def talk(pose, t):
        storm.talk(pose, t)
        mouth, answer = babble(t), babble(t - 0.30)                                        # the handbag has to say something, too
        shut = max(0.0, 0.62 - mouth) / 0.62                                             # her mouth is open anyway, so what one sees is how it closes
        pose.turn("jaw", x=-9 * shut, y=-19 * shut)
        pose.turn("cheek", y=-10 * shut, z=-8 * shut)
        pose.scale("bag2", 1 + 0.10 * answer, 1 - 0.12 * answer, 1 + 0.05 * answer)
        pose.turn("bag2", y=-12 * answer)
        pose.turn("hair1", y=-3.5 * babble(t - 0.1), x=3 * wave(t, 2, 0.1))
        pose.turn("umbrella", x=10 * max(0.0, wave(t, 2, 0.45)) * babble(t))
        storm.plant(pose)

    def greet(pose, t):
        """Drops a curtsy and waves with the whole umbrella, until a gust tears at it. Down there the handbag snaps at somebody."""
        storm.start(pose, t, 2.6)
        down, up, blown = hold(t, 0.0, 0.24, 0.28, 0.46), hold(t, 0.28, 0.50, 1.95, 2.50), hold(t, 1.34, 1.54, 1.72, 2.25)
        sweep = math.sin(math.tau * (t - 0.50) / 0.46) * hold(t, 0.46, 0.60, 1.28, 1.42)
        pose.move("hips", z=(-0.095 * down + 0.025 * up) * s, x=(0.02 * sweep - 0.02 * blown) * s, y=0.03 * s * down)
        pose.turn("hips", y=-5 * blown, z=8 * down)
        pose.turn("spine", x=9 * down - 6 * up, y=-5 * up + 4 * sweep - 7 * blown)
        pose.turn("chest", x=5 * down - 4 * up, y=-4 * up + 4 * sweep - 5 * blown, z=-5 * up)
        pose.turn("head", x=9 * down - 7 * up, y=5 * up - 6 * sweep + 8 * blown, z=10 * up - 14 * hold(t, 1.34, 1.42, 1.80, 1.95))
        pose.turn("jaw", x=-5 * down + 13 * hold(t, 0.40, 0.54, 1.20, 1.34) * (0.6 + 0.4 * wave(t, 0.23)) + 15 * hold(t, 1.38, 1.48, 1.80, 2.20),
                  y=-14 * down - 9 * hold(t, 1.95, 2.10, 2.15, 2.45))
        hoist(pose, hold(t, 0.28, 0.50, 1.80, 2.35), 0.065 * s * blown)
        steady(pose, "umbrella", hold(t, 0.28, 0.46, 1.80, 2.40), y=-16 * up + 38 * sweep + 9 * blown * wave(t, 0.11), x=-8 * up - 10 * blown)
        pose.turn("upperarm.L", y=14 * down - 9 * up + 6 * sweep, x=16 * down - 10 * up)
        pose.turn("forearm.L", y=8 * up, x=-8 * up)
        for at in (0.62, 0.92, 1.16):
            snap = spike(t, at, 0.20)
            pose.turn("bag1", y=40 * snap)
            pose.turn("bag2", y=38 * snap, x=-14 * snap)
        pose.turn("bag1", y=18 * hold(t, 0.50, 0.66, 1.25, 1.50), x=-10 * sweep)
        pose.turn("hair1", x=-6 * hold(t, 0.1, 0.26, 0.30, 0.6), y=-6 * sweep + 8 * blown)
        pose.turn("hair2", y=-6 * math.sin(math.tau * (t - 0.60) / 0.46) * hold(t, 0.56, 0.70, 1.36, 1.5) + 9 * blown)
        for side in (".R", ".L"):
            storm.wide(pose, side, 10 * hold(t, 0.34, 0.46, 1.1, 1.3) + 16 * hold(t, 1.36, 1.44, 1.80, 2.1))
        storm.shut(pose, ".R", blink(t, 0.08, 2.15))
        storm.shut(pose, ".L", blink(t, 0.12))
        storm.shut(pose, "3", blink(t, 0.75, 1.9))
        for name in storm.looks:
            pose.turn(name, x=12 * hold(t, 0.64, 0.69, 0.84, 0.89), z=10 * hold(t, 0.64, 0.69, 0.84, 0.89) - 20 * hold(t, 1.36, 1.41, 1.85, 1.90))
        lifted = hold(t, 1.38, 1.58, 1.70, 2.00)                                         # only the right foot is left on the ground
        storm.plant(pose, {".L": ((0.02 * down + 0.06 * lifted) * s, 0.13 * s * down, 0.10 * s * lifted, 14 * down + 30 * lifted)})

    def hit(pose, t):
        """The horn whips round, and the lodgers pull in their eyes. Then they look out again, one after the other."""
        storm.hit(pose, t)
        soft = ease(t, 0.03, 0.14) * (1 - ease(t, 0.20, 0.95))
        swing = ringing(t, 0.10, 0.30, 0.24) * (1 - ease(t, 0.6, 0.95))
        pose.turn("hair1", x=-16 * soft + 10 * swing, y=12 * soft, z=-20 * soft + 8 * swing)
        pose.turn("hair2", x=-14 * soft + 14 * swing, y=12 * soft, z=-26 * soft + 14 * swing)
        pose.turn("hair3", x=12 * swing, z=-22 * soft + 18 * swing)
        for k in range(1, 5):
            away = hold(t, 0.02 + 0.01 * k, 0.07 + 0.01 * k, 0.42 + 0.10 * k, 0.50 + 0.10 * k)
            pose.scale(f"eyeLodger{k}", 1 - 0.85 * away)
        pose.turn("umbrella", x=-38 * soft + 16 * swing, y=20 * soft)
        pose.turn("bag1", y=-26 * soft, x=-30 * soft + 12 * swing)
        pose.turn("scarf1", z=-16 * soft)

    def trick(pose, t):
        """The umbrella takes her along. She screams, paddles, remembers her manners, looks down, and then it lets go of the wind."""
        drop = min(max((t - 2.96) / 0.22, 0.0), 1.0)                                     # she falls faster and faster
        up = ease(t, 0.92, 1.50) * (1 - drop * drop)
        pull = ease(t, 0.34, 0.62) * (1 - ease(t, 2.94, 3.06))
        storm.start(pose, t, LONG, 1 + 0.5 * hold(t, 0.1, 0.45, 2.7, 3.1))
        land, stretch = ease(t, 3.14, 3.24) * (1 - ease(t, 3.34, 4.05)), hold(t, 0.55, 0.90, 0.95, 1.35)
        swing = math.sin(math.tau * (t - 1.05) / 1.25)
        calm = hold(t, 1.95, 2.12, 2.42, 2.55)                                           # a lady does not paddle
        kick = up * (1 - 0.85 * calm)
        high, far = (0.44 * up + 0.030 * up * math.sin(math.tau * t / 0.62) + 0.05 * stretch * (1 - up)) * s, (0.16 * up + 0.055 * swing * up) * s
        pose.move("hips", x=far - 0.02 * s * pull + 0.03 * s * land, z=high - 0.17 * s * land, y=0.02 * s * land)
        pose.turn("hips", y=(-15 - 8 * swing) * up - 4 * pull + 7 * land, x=6 * land, z=7 * swing * up)
        pose.turn("spine", y=-6 * pull - 5 * swing * up, x=10 * land - 8 * stretch)
        pose.turn("chest", y=-6 * pull, x=6 * land - 6 * stretch)
        look_up, look_down = hold(t, 0.32, 0.46, 0.98, 1.12), hold(t, 2.46, 2.56, 2.90, 3.06)
        pose.turn("head", x=-14 * look_up + 22 * look_down - 5 * land + 10 * ringing(t, 3.18, 0.36, 0.3), y=-6 * look_up + 23 * up + 8 * swing * up,
                  z=-20 * look_up + 9 * look_down)
        scream, gasp = hold(t, 0.90, 1.02, 1.90, 2.02), hold(t, 2.90, 2.98, 3.12, 3.18)
        pose.turn("jaw", x=17 * scream + 3 * scream * wave(t, 0.09) + 20 * gasp - 9 * hold(t, 3.16, 3.22, 3.5, 3.8) - 6 * calm,
                  y=-16 * max(calm, hold(t, 3.16, 3.22, 3.5, 3.8)))
        hoist(pose, pull, (0.085 * max(up, 0.7 * stretch) + 0.012 * up * wave(t, 0.31)) * s)
        steady(pose, "umbrella", max(pull, land), y=-9 * pull + 5 * pull * wave(t, 0.13) + 30 * land, x=-6 * pull + 14 * land)
        lazy = math.sin(math.tau * (t - 1.2) / 0.52)
        pose.turn("upperarm.L", y=-34 * kick + 16 * kick * lazy - 24 * land, x=14 * kick * math.cos(math.tau * (t - 1.2) / 0.52))
        pose.turn("forearm.L", y=-18 * kick - 14 * calm, x=-18 * calm)
        pose.turn("hand.L", x=24 * calm, y=18 * kick * lazy)
        pose.turn("bag1", y=-6 * up + 40 * hold(t, 3.16, 3.28, 3.32, 3.7), x=12 * up * swing)
        pose.turn("hair1", x=-9 * land + 9 * ringing(t, 3.20, 0.42, 0.35), y=(17 - 6 * swing) * up)
        pose.turn("hair2", x=10 * ringing(t, 3.26, 0.42, 0.35), y=(11 - 5 * swing) * up)
        pose.turn("scarf1", y=-26 * hold(t, 2.98, 3.10, 3.16, 3.5) + 10 * up)
        for side in (".R", ".L"):
            storm.wide(pose, side, 15 * hold(t, 0.40, 0.48, 1.90, 2.05) + 17 * hold(t, 2.50, 2.58, 3.10, 3.2))
        storm.shut(pose, ".L", blink(t, 2.16) + hold(t, 3.15, 3.20, 3.42, 3.60) + blink(t, 3.86))
        storm.shut(pose, ".R", 0.8 * calm + hold(t, 3.15, 3.20, 3.60, 3.80) + blink(t, 4.02))
        storm.shut(pose, "3", blink(t, 0.70, 2.70, 3.95))
        for name in storm.looks:
            pose.turn(name, x=-17 * look_up + 20 * look_down, z=-22 * look_up + 5 * look_down)
        steps = {}
        for side, out, shift in ((".R", -1, 0.0), (".L", 1, 0.5)):                       # they ride a bicycle that is not there
            turn_ = math.tau * ((t - 1.0) / 0.46 + shift)
            together = -out * 0.085 * calm * up
            steps[side] = (far + (0.17 * up + 0.05 * kick * math.sin(turn_)) * s + together * s, (0.03 * up + 0.13 * kick * math.cos(turn_)) * s,
                           high * 0.98 + (0.085 * kick * (1 + math.sin(turn_)) - 0.01 * stretch * (1 - up)) * s * (up > 0), 42 * up + 18 * stretch * (1 - up))
        storm.plant(pose, steps)

    out.update(idle=Clip(8.0, idle), talk=Clip(4.0, talk), greet=Clip(2.6, greet, loop=False), hit=Clip(0.95, hit, loop=False),
               trick=Clip(LONG, trick, loop=False))
    return out
