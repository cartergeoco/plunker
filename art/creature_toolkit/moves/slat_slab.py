"""Slab on the move. Everything he ever lifted went into one arm, and since then the arm decides where he goes: it drags him round when he only
wants to stand, and when he walks, it is a third leg. The tiny one scratches him where it itches. What he is proud of beats under his skin."""
from all_slats import *

# what only he has: the shared movements leave these bones alone
OWN = ("low.X", "belly", "hump", "belt", "button", "heart", "drip", "brow", "ear", "cap", "tongue", "gut1", "gut2", "fingers.R")
PEAK = V((-0.438, -0.075, 1.158))                             # the peak of the cap


def throb(t, *moments):
    """A heart: two knocks, the second one weaker."""
    return max([0.0] + [max(hold(t, m, m + 0.05, m + 0.07, m + 0.17), 0.6 * hold(t, m + 0.17, m + 0.22, m + 0.24, m + 0.38)) for m in moments])


def path(t, *stops):
    """A flight from place to place: stops are (seconds, x, y, z, how high the arc is). Between them it moves evenly."""
    for (a, *p, _), (b, *q, high) in zip(stops, stops[1:]):
        if t < b or b == stops[-1][0]:
            s = min(max((t - a) / (b - a), 0.0), 1.0)
            return [u + (v - u) * s + (4 * high * s * (1 - s) if k == 2 else 0.0) for k, (u, v) in enumerate(zip(p, q))]


class Slab(Mover):
    def __init__(self, who):
        # stride 0.46 m in a round of 1.4 seconds
        super().__init__(who, seed=11, breath=0.9, hang=5.0, chatter=12.0, shut={"lid.R": 84.0, "lid.L": 92.0, "lid.X": 58.0}, wide=19.0,
                         stride=0.46, round_=1.4, edge=56.0, limp=0.9, lean=5.0, arms=0.8, still=OWN)

    # ------------------------------------------------------- what only he has

    def insides(self, pose, t, seconds, k=1.0):
        """Breath in hump and belly, the gut that turns over, the heart, and the spit."""
        n = lambda s: seconds / max(1, round(seconds / s))
        air, late = wave(t, n(4)), wave(t, n(4), -0.16)
        pose.scale("hump", 1 + 0.060 * k * air, 1 + 0.35 * k * air, 1 + 0.080 * k * air)
        pose.scale("belly", 1 - 0.030 * k * late, 1 + 0.24 * k * late, 1 - 0.045 * k * late)
        pose.move("belly", z=0.006 * k * late)
        for name, side in (("gut1", 1), ("gut2", -1)):
            squeeze = side * wave(t, n(2), 0.07 * side) + 0.5 * wave(t, n(1), 0.2 * side)
            pose.scale(name, 1 + 0.07 * squeeze, 1 + 0.25 * max(0.0, squeeze), 1 - 0.10 * squeeze)
            pose.move(name, x=0.007 * wave(t, n(2), 0.3), z=0.008 * squeeze)
        beats = max(1, round(seconds / 1.0))
        pulse = throb(t, *[(i + 0.2) * seconds / beats for i in range(beats)])
        pose.scale("heart", 1 + 0.05 * pulse, 1 + 0.10 * pulse, 1 + 0.05 * pulse)
        pose.move("drip", x=0.016 * wave(t, n(1.6), 0.2) + 0.010 * wave(t, n(2.7)), y=0.008 * wave(t, n(2), 0.4))
        pose.turn("tongue", y=3 * wave(t, n(1.3)) + 2 * wave(t, n(2)))
        pose.turn("fingers.R", x=-7 - 9 * wave(t, n(2), 0.1), y=6 * wave(t, n(1.3), 0.4))

    def dangle(self, pose, t, k=1.0):
        """The long fingers hang a bit higher than they were made, or they would go through the floor whenever he leans over."""
        super().dangle(pose, t, k)
        pose.turn("upperarm.R", y=10)
        pose.turn("forearm.R", y=-7)

    def squint(self, pose, k):
        """The eye in the vest shuts from below as well."""
        pose.turn("low.X", x=-24 * k)

    def look(self, pose, t, seconds, k=1.0):
        super().look(pose, t, seconds, k)
        self.squint(pose, blink(t, *[m for m in self.blinks["lid.X"] if m < seconds - 0.5]))
        side, down = self.gazes["eye.R", seconds](t)
        pose.move("brow", z=-0.0011 * down * k)
        pose.turn("brow", y=0.35 * side * k)

    def bring(self, pose, side, wrist, k, pole, **hand):
        """Brings a wrist to a place in the world and sets the hand there. k: 0 not at all, 1 is there."""
        names = [n + side for n in ("upperarm", "forearm", "hand")]
        before = [pose.quat[n].copy() for n in names]
        pose.reach(names[0], names[1], wrist, pole)
        pose.aim(names[2], **hand)
        for n, old in zip(names, before):
            pose.quat[n] = old.slerp(pose.quat[n], k)

    def pins(self, pose, side, upper, fore, hand, k, depth=0.0):
        """Turns an arm in the plane of the board like that of a paper doll, on its pins and to both sides. Where the parts point, in degrees:
        0 to the right of somebody who looks at him, 90 up, 180 to the left. depth: how far the wrist comes to the front, in metres."""
        names = [n + side for n in ("upperarm", "forearm", "hand")]
        before = 0.0
        for name, goal in zip(names, (upper, fore, hand)):
            b = self.bones[name]
            change = (goal - math.degrees(math.atan2(b.tail.z - b.head.z, b.tail.x - b.head.x))) % 360
            if name == names[0]:
                change -= 360 if change > (60 if side == ".R" else 300) else 0                                   # the whole arm goes round by the outside
            else:
                change = before + (change - before + 180) % 360 - 180                                            # elbow and wrist take the short way
            pose.quat[name] = pose.quat[name].slerp(Quaternion(), k)
            pose.turn(name, y=-k * (change - before))
            before = change
        if depth:
            way = math.radians(upper)
            lean = math.degrees(math.asin(max(-0.6, min(0.6, depth / 0.35)))) * k
            pose.turn(names[0], x=lean * math.sin(way), z=-lean * math.cos(way))

    def swing(self, pose, side, wrist, hand, k, elbow=1):
        """The same, but for a place in the world where the wrist has to go. elbow: 1 or -1 for the side to which it bends."""
        names = [n + side for n in ("upperarm", "forearm")]
        b, parent = self.bones[names[0]], self.bones[names[0]].parent
        way = (pose.world(parent) @ pose.rest[parent].inverted()).inverted() @ V(wrist) - b.head
        one, two = ((self.bones[n].tail - self.bones[n].head).length for n in names)
        far = min(max(math.hypot(way.x, way.z), abs(one - two) + 0.01), (one + two) * 0.999)
        bend = lambda p, q: math.degrees(math.acos(min(1.0, max(-1.0, (p * p + far * far - q * q) / (2 * p * far)))))
        straight = math.degrees(math.atan2(way.z, way.x))
        self.pins(pose, side, straight + elbow * bend(one, two), straight - elbow * bend(two, one), hand, k, -way.y)

    def plumb(self, pose, k=0.9):
        """Strings of spit hang straight down, whatever the jaw does."""
        down = V((0, 0, -0.26))
        tilt = pose.world("jaw").to_quaternion() @ pose.rest["jaw"].to_quaternion().inverted()
        way = (tilt.inverted() @ down - down) * k
        more, pose.hung = way - getattr(pose, "hung", V((0, 0, 0))), way                       # the clips that play once start with a pose that hangs already
        pose.move("drip", x=more.x, y=more.y, z=more.z)

    def on(self, pose, bone, point):
        """Where a place on something is now."""
        return pose.world(bone) @ pose.rest[bone].inverted() @ V(point)

    # ---------------------------------------------------------------- the clips

    def idle(self, pose, t):
        """8 seconds. He breathes, he itches, and then the arm wants to go somewhere."""
        self.breathe(pose, t, 1 + 0.2 * wave(t, 8))
        self.dangle(pose, t, 0.55)
        self.gape(pose, t, 8, 9 * jerk(t, 7.05, long=0.32))
        self.look(pose, t, 8)
        self.things(pose, t, 8)
        self.insides(pose, t, 8)
        slow = wave(t, 8)
        pose.move("hips", x=0.014 * slow, z=-0.006 + 0.006 * wave(t, 8, 0.25))
        pose.turn("hips", y=1.6 * slow)
        pose.turn("chest", y=-2.5 * wave(t, 8, -0.06))
        pose.turn("head", y=3.0 * wave(t, 8, -0.14))
        # the itch: the tiny hand goes to the belly, and the belly goes along with it
        itch = hold(t, 1.05, 1.45, 2.75, 3.15)
        claw = wave(t, 0.19) * hold(t, 1.42, 1.50, 2.62, 2.75)
        place = self.on(pose, "belly", (-0.315, -0.10, 0.470)) + V((0.016 * claw, -0.072, 0.030 * claw))
        self.swing(pose, ".R", place + V((-0.155, 0.0, 0.040)), -20 + 10 * claw, itch, -1)
        pose.turn("fingers.R", x=22 * itch + 20 * claw * itch)
        pose.move("belly", x=0.007 * claw, z=0.006 * claw)
        pose.turn("head", y=-5 * itch + 1.3 * claw, x=4 * itch)
        pose.turn("lid.R", x=26 * itch)                                                                    # that does him good
        pose.turn("lid.L", x=38 * itch)
        # he sees it coming: the arm swings to the front and takes him along, and his feet do not want to
        sees = hold(t, 3.42, 3.49, 5.92, 6.02)
        pose.turn("head", z=15 * sees, y=3 * sees)
        for n, side, down in (("eye.R", 11, 10), ("eye.L", 15, 6), ("eye.X", 13, 4)):
            pose.turn(n, z=side * hold(t, 3.36, 3.41, 5.70, 5.75), x=down * hold(t, 3.36, 3.41, 5.70, 5.75))
        drag, after = hold(t, 3.9, 4.75, 4.95, 6.0), hold(t, 4.1, 5.0, 5.15, 6.15)
        for name, share in (("hips", 0.22), ("spine", 0.30), ("chest", 0.34), ("head", -0.10)):
            pose.turn(name, z=-44 * share * (drag if name != "head" else after))
        pose.turn("chest", y=5 * drag)
        pose.turn("flap.L", z=-22 * after + 18 * flutter(t, 5.45, 1.7, 2.2) * (1 - ease(t, 7.0, 7.9)))
        pose.turn("flap.R", z=16 * flutter(t, 5.35, 1.9, 2.4) * (1 - ease(t, 7.0, 7.9)))
        swing = hold(t, 3.75, 4.7, 4.8, 5.7) - 0.45 * hold(t, 5.2, 5.9, 6.0, 7.0)
        pose.turn("upperarm.L", x=-30 * swing, y=-5 * drag)
        pose.turn("forearm.L", x=-13 * hold(t, 3.95, 4.95, 5.05, 5.9) + 7 * hold(t, 5.5, 6.1, 6.2, 7.2))
        pose.turn("hand.L", x=-16 * hold(t, 4.1, 5.05, 5.15, 6.1))
        # twitches: the head, one ear, half the face
        pose.turn("head", y=-8 * jerk(t, 0.62, 0.84), z=9 * jerk(t, 0.62))
        for m in (3.35, 3.52, 6.62):
            pose.turn("ear", y=16 * jerk(t, m, long=0.15), z=-14 * jerk(t, m, long=0.15))
        pose.turn("lid.L", x=52 * jerk(t, 6.45, 6.66, long=0.19))
        pose.move("brow", z=-0.012 * jerk(t, 6.45, 6.66, long=0.19))
        pose.turn("hand.L", y=10 * jerk(t, 7.1, 7.3, long=0.17))
        # one string gets longer and longer, until he draws it in
        long = ease(t, 0.3, 6.7) * (1 - ease(t, 7.02, 7.22))
        pose.move("drip", z=-0.050 * long)
        self.stand(pose)
        self.plumb(pose)

    def walk(self, pose, t):
        """Half a turn to the side. The fist stays where it lies until the arm is at its end, and then he has to haul it after him."""
        super().walk(pose, t)
        self.dangle(pose, t, 0.0)
        pose.turn("upperarm.R", y=12)
        pose.turn("forearm.R", y=-7)
        whole, part, down = self.round, t / self.round, 0.68
        self.insides(pose, t, whole, 1.3)
        behind = part % 1
        drag = behind / down if behind < down else 1 - ease(behind, down, 1.0)           # the arm pulls him back more and more, until he hauls it after him
        haul = hold(behind, down - 0.08, down + 0.08, down + 0.12, 1.0)
        pose.turn("spine", y=4 * drag - 4 * haul)
        pose.turn("chest", y=5 * drag - 5 * haul)
        pose.move("hips", z=-0.022 + 0.022 * haul)
        pose.turn("brow", y=-8 * haul)
        if behind < down:
            far, up = self.stride * (behind - down / 2), 0.0
        else:
            s = (behind - down) / (1 - down)
            far, up = self.stride * down * (0.5 - ease(s, 0, 1)), 0.085 * math.sin(math.pi * s)
        place = (0.53 + 0.3 * up, 0.50 + far, 0.325 + up)                             # in front of the vest, or its edge comes through the arm
        self.bring(pose, ".L", place, 1.0, (0.8, 0.8, 0.2), z=self.edge, x=-10 * far / self.stride - 60 * up)
        self.step(pose, ".R", part, 0.62, 0.10)                                       # once more, because the hips have moved since
        self.step(pose, ".L", part - 0.5 - 0.06 * self.limp, 0.66, 0.10 - 0.05 * self.limp)
        self.plumb(pose, 0.75)

    def talk(self, pose, t):
        """4 seconds. The lip is heavy, the tiny hand explains, and the big one knocks on the floor where there should be a full stop."""
        self.breathe(pose, t, 0.9)
        self.dangle(pose, t, 0.6)
        word, after = babble(t), babble((t - 0.10) % 4)
        self.gape(pose, t, 4, self.chatter * word)
        self.look(pose, t, 4, 0.8)
        self.things(pose, t, 4, 1.35)
        self.insides(pose, t, 4, 1.1)
        pose.move("hips", x=0.012 * wave(t, 4), z=-0.006 + 0.006 * wave(t, 4, 0.25))
        pose.turn("hips", z=7 * wave(t, 4))
        pose.turn("chest", y=-2.5 * wave(t, 2, 0.08), z=5 * wave(t, 4, -0.08))
        pose.turn("head", y=4 * wave(t, 2, -0.02) + 4.5 * word, x=-3 * word, z=7 * wave(t, 4, -0.16))
        pose.turn("tongue", y=11 * (after - 0.4), z=5 * wave(t, 4 / 7))
        pose.move("drip", x=0.035 * (word - after) + 0.012 * wave(t, 4 / 5), z=0.020 * (after - word))
        pose.move("brow", z=0.010 * hold(t, 0.35, 0.5, 1.5, 1.8) - 0.008 * hold(t, 2.3, 2.4, 3.1, 3.4))
        pose.turn("brow", y=-9 * hold(t, 2.3, 2.4, 3.1, 3.4))
        pose.move("belly", z=0.006 * word)
        up = hold(t, 0.10, 0.50, 2.05, 2.55)                                                               # the tiny one
        beat = wave(t, 4 / 13, 0.1) * up
        self.pins(pose, ".R", 168 + 7 * beat, 88 - 16 * beat, 96 - 26 * wave(t, 4 / 13, -0.1), up, 0.05)
        pose.turn("fingers.R", x=(-12 - 26 * max(0.0, wave(t, 4 / 13, 0.35))) * up, y=10 * beat)
        for m in (2.42, 2.95, 3.28):                                                                       # the big one
            raised, knock = hold(t, m - 0.26, m - 0.05, m - 0.02, m + 0.08), jerk(t, m + 0.06, long=0.26)
            pose.turn("upperarm.L", y=-12 * raised, x=-14 * raised)
            pose.turn("forearm.L", x=-44 * raised, y=-6 * raised)
            pose.turn("hand.L", x=14 * raised)
            pose.turn("hips", y=-1.5 * raised + 3.0 * knock)
            pose.turn("chest", y=-2.5 * raised + 2.6 * knock)
            pose.scale("belly", 1 + 0.03 * knock, 1 + 0.2 * knock, 1 - 0.05 * knock)
        self.stand(pose)
        self.plumb(pose)

    def greet(self, pose, t):
        """The tiny hand lifts the cap for him. Below it the feelers say hello themselves."""
        seconds = 3.0
        self.rest(pose, t, seconds, 1.0)
        early, up, lift = hold(t, 0.0, 0.22, 0.26, 0.55), hold(t, 0.22, 0.72, 2.20, 2.90), hold(t, 0.80, 1.05, 1.85, 2.10)
        pose.turn("chest", y=3 * early - 6 * lift, x=4 * lift)
        pose.turn("spine", y=-4 * lift)
        pose.turn("head", y=5 * early - 7 * lift + 2.5 * wave(t, 0.38) * lift, x=5 * lift, z=7 * up)
        pose.move("cap", z=0.085 * lift, x=-0.012 * lift)
        pose.turn("cap", y=15 * lift + 4 * hold(t, 2.10, 2.16, 2.18, 2.34))
        pose.move("brow", z=0.016 * lift)
        pose.turn("jaw", y=-11 * lift - 2.5 * wave(t, 0.27) * lift)
        pose.turn("ear", y=14 * jerk(t, 0.9, 1.3, 1.7, long=0.2))
        for name, count, side in (("feeler1_", 4, 1), ("feeler2_", 3, -1)):
            for i in range(1, count + 1):
                pose.turn(f"{name}{i}", y=(side * 11 + 17 * wave(t, 0.46, -0.08 * i + 0.25 * (side < 0))) * lift * 0.6)
        self.things(pose, t, seconds, 0.6 * lift)
        peak = self.on(pose, "cap", PEAK)
        self.swing(pose, ".R", peak + V((-0.150, -0.02, -0.140)), 43, up)
        pose.turn("fingers.R", x=-34 * hold(t, 0.72, 0.84, 2.05, 2.2))
        heavy = hold(t, 0.95, 1.35, 1.7, 2.6)
        pose.turn("upperarm.L", y=-8 * heavy, x=7 * heavy)
        pose.turn("forearm.L", y=8 * heavy)
        for n, a in (("eye.R", -13), ("eye.L", 9), ("eye.X", 15)):
            pose.turn(n, x=a * hold(t, 0.78, 0.83, 1.5, 1.56))
        pose.turn("lid.R", x=-10 * lift)
        pose.move("drip", x=0.05 * flutter(t, 1.05, 1.4, 1.6) * (1 - ease(t, 2.3, 2.95)))
        self.stand(pose)
        self.plumb(pose)

    def hit(self, pose, t):
        """The flag. Only that the great arm does not stop when he does: it goes right round over his hump and knocks his own cap off."""
        super().hit(pose, t)
        calm, knock = 1 - ease(t, 0.72, 0.98), 0.25
        over = ease(t, 0.0, knock + 0.01) * (1 - ease(t, 0.36, 0.94))
        pose.turn("upperarm.L", x=-14 * hold(t, 0.0, 0.05, 0.12, 0.22))               # the shoulder drops, and the fist would go into the floor
        pose.turn("forearm.L", x=-46 * hold(t, 0.0, 0.05, 0.12, 0.22))
        self.pins(pose, ".L", 138, 166, 188, over, 0.16)
        fly, daze = hold(t, knock - 0.01, 0.36, 0.42, 0.74), hold(t, knock, knock + 0.05, 0.40, 0.85)
        pose.move("cap", z=0.20 * fly, x=-0.10 * fly)
        pose.turn("cap", y=-38 * fly + 7 * hold(t, 0.72, 0.78, 0.80, 0.94))
        pose.turn("head", y=-13 * daze, x=17 * daze)
        pose.turn("jaw", y=6 * hold(t, 0.0, 0.08, 0.30, 0.85))
        shake = flutter(t, 0.06, 5.0, 4.0) * calm
        pose.scale("belly", 1 + 0.07 * shake, 1 + 0.5 * shake, 1 - 0.09 * shake)
        pose.move("belly", x=0.02 * shake, z=0.012 * flutter(t, 0.10, 5.0, 4.0) * calm)
        pose.scale("hump", 1 - 0.06 * shake, 1 - 0.25 * shake, 1 + 0.05 * shake)
        pose.move("drip", x=0.11 * flutter(t, 0.03, 2.4, 3.4) * calm, z=0.05 * hold(t, 0.03, 0.12, 0.2, 0.5))
        pose.turn("tongue", y=-22 * hold(t, 0.03, 0.12, 0.3, 0.7))
        pose.move("brow", z=0.020 * hold(t, 0.0, 0.05, 0.18, 0.26) - 0.012 * hold(t, 0.26, 0.32, 0.5, 0.7))
        pose.turn("ear", y=26 * flutter(t, 0.05, 6.0, 5.0) * calm)
        pose.move("belt", z=-0.018 * hold(t, 0.06, 0.16, 0.35, 0.6))
        for i, n in enumerate(("gut1", "gut2")):
            pose.move(n, x=0.014 * flutter(t, 0.08, 5.0, 4.0, 0.05 * i) * calm)
        self.squint(pose, hold(t, 0.30, 0.36, 0.46, 0.60))

    def trick(self, pose, t):
        """He flexes, both arms of it. The heart beats, the belly pushes, and the button of his trousers leaves him, right at the guest. When it comes back,
        it sticks between his eyes, and both of them look at it for as long as it takes."""
        seconds, off, bonk, falls, home = 5.8, 2.40, 3.40, 4.74, 5.10
        self.rest(pose, t, seconds, 1.1)
        flex, tense = hold(t, 0.45, 0.95, 2.44, 2.95), hold(t, 0.55, 1.05, 2.36, 2.46)
        air = hold(t, 0.35, 1.10, 2.34, 2.46)
        shiver = wave(t, 0.085) * ease(t, 1.1, 2.3) * tense
        shock, slack = hold(t, off, off + 0.07, 3.28, 3.40), hold(t, off + 0.03, off + 0.20, home - 0.05, home + 0.05)
        sad = hold(t, 2.66, 3.00, 3.26, 3.36)                                         # so that was the button
        stuck = hold(t, bonk - 0.02, bonk + 0.04, falls - 0.02, falls + 0.06)
        end = 1 - ease(t, 5.3, 5.75)
        knock, land = flutter(t, bonk, 3.2, 5.0) * (1 - ease(t, 4.0, 4.4)), flutter(t, home, 3.6, 4.2) * end
        # he turns his good side to the guest and breathes in
        pose.turn("hips", z=-9 * flex, y=3 * flex)
        pose.turn("spine", z=-7 * flex, y=2.5 * flex - 3 * sad)
        pose.turn("chest", z=-8 * flex + 0.8 * shiver, y=3 * flex + 0.7 * shiver - 4 * sad, x=-5 * flex + 5 * sad)
        pose.turn("head", z=12 * flex, y=-4 * flex + 0.9 * shiver - 7 * sad + 9 * knock, x=-4 * flex + 14 * sad + 11 * abs(knock) - 7 * stuck)
        pose.move("chest", z=0.022 * air)
        pose.move("hips", z=0.024 * hold(t, home, home + 0.07, home + 0.10, home + 0.24) - 0.014 * hold(t, 0.1, 0.4, 0.45, 0.8))
        beats = throb(t, 1.02, 1.42, 1.78, 2.08, 2.30) * (0.65 + 0.35 * ease(t, 1.0, 2.2))
        strong = 0.20 * tense + 0.24 * beats
        pose.scale("heart", 1 + strong, 1 + 2.2 * strong, 1 + strong)
        pose.scale("hump", 1 + 0.09 * air + 0.010 * shiver, 1 + 0.55 * air, 1 + 0.10 * air)
        fat = 0.10 * air + 0.03 * beats * tense - 0.10 * flutter(t, off, 3.4, 3.2) * (1 - ease(t, 3.4, 4.2)) + 0.05 * land
        pose.scale("belly", 1 + fat, 1 + 4.5 * max(-0.1, fat), 1 + 0.8 * fat)
        pose.move("belly", z=-0.020 * slack + 0.012 * flutter(t, off, 3.4, 3.2, 0.06) * (1 - ease(t, 3.4, 4.2)))
        for n in ("gut1", "gut2"):
            pose.scale(n, 1 + 0.10 * tense, 1 + 0.5 * tense, 1 + 0.08 * tense)
        # the good arm in front of the belly, and the other one does the same as well as it can
        self.pins(pose, ".L", -52 + 1.2 * shiver, -178 + 1.5 * shiver, -182, flex, 0.15)
        pose.turn("forearm.L", z=20 * flex)
        self.pins(pose, ".R", 186 + 5 * shiver, 72 + 4 * shiver, 40, hold(t, 0.55, 1.02, 2.50, 2.80), 0.02)
        pose.turn("fingers.R", x=-50 * tense - 26 * stuck * max(0.0, wave(t, 0.5)))
        pose.turn("upperarm.R", y=10 * sad)                                           # the long fingers stay above the floor
        # the face: proud, then purple, then sorry, and then cross-eyed
        pose.turn("jaw", y=6.5 * tense + 1.2 * shiver - 12 * shock - 9 * stuck)
        pose.move("brow", z=0.012 * hold(t, 0.12, 0.2, 0.3, 0.42) - 0.010 * tense + 0.024 * shock + 0.016 * stuck)
        pose.turn("brow", y=-7 * tense + 6 * shock + 9 * stuck)
        cross = hold(t, bonk + 0.16, bonk + 0.28, falls, falls + 0.05)
        for n, side, down, inward, up in (("eye.R", -6, 30, -30, 14), ("eye.L", 14, 26, 37, -22), ("eye.X", -16, 26, -20, -34)):
            pose.turn(n, x=-12 * hold(t, off + 0.05, off + 0.09, 2.66, 2.72) + down * hold(t, 2.72, 2.80, 3.24, 3.29))
            pose.turn(n, z=side * hold(t, 1.20, 1.25, 1.95, 2.0) + inward * cross, x=up * cross + 24 * hold(t, falls + 0.08, falls + 0.13, 5.34, 5.40))
        for n, angle in self.lids.items():
            flinch = hold(t, bonk - 0.03, bonk + 0.02, bonk + 0.10, bonk + 0.22)
            pose.turn(n, x=angle * (0.42 * tense * (n != "lid.X") + flinch + blink(t, 0.22, 4.10, 5.45)) - 16 * shock - 12 * cross)
        self.squint(pose, hold(t, bonk - 0.03, bonk + 0.02, bonk + 0.10, bonk + 0.22) + 0.5 * tense)
        for m in (1.05, 1.5, 1.8, 2.1, 3.9, 4.3):
            pose.turn("ear", y=14 * jerk(t, m, long=0.16))
        for name, count, side in (("feeler1_", 4, 1), ("feeler2_", 3, -1)):
            for i in range(1, count + 1):
                pose.turn(f"{name}{i}", y=side * (7 * tense - 13 * shock - 9 * cross) + 15 * flutter(t, bonk, 3.0, 3.2, 0.05 * i) * (1 - ease(t, 4.4, 5.1)),
                          x=2.5 * shiver)
        pose.move("cap", z=0.055 * hold(t, off, off + 0.08, off + 0.10, off + 0.30) + 0.020 * hold(t, bonk, bonk + 0.04, bonk + 0.06, bonk + 0.20))
        pose.turn("cap", y=8 * hold(t, off, off + 0.08, off + 0.10, off + 0.30) - 9 * hold(t, bonk, bonk + 0.05, 3.75, 4.15))
        # trousers and button
        pose.move("belt", z=-0.066 * slack + 0.008 * land, x=0.010 * slack)
        pose.turn("belt", y=-8 * slack + 3 * land)
        pose.turn("button", z=9 * shiver, x=6 * shiver)
        if off <= t < home:
            own = V(self.bones["button"].head)
            sits = V((-0.250, -0.150, 1.062))                                         # between the two eyes
            at = path(t, (off, *own, 0.0), (off + 0.16, 0.02, -0.95, 0.60, 0.0), (off + 0.46, 0.20, -2.35, 1.42, 0.12), (off + 0.60, 0.20, -2.45, 1.50, 0.02),
                      (bonk, *sits, 0.25), (falls, *sits, 0.0), (home, *own, 0.0))
            frame = pose.world("belt") @ pose.rest["belt"].inverted()
            place = V(at)
            if bonk <= t:                                                             # it goes along with the head, and then it peels off
                place = self.on(pose, "head", sits) if t < falls else self.on(pose, "head", sits).lerp(frame @ own, ((t - falls) / (home - falls)) ** 2)
            pose.loc["button"] = V((0, 0, 0))
            way = frame.inverted() @ place - own
            pose.move("button", x=way.x, y=way.y, z=way.z)
            big = 1 + 1.5 * hold(t, off + 0.02, off + 0.12, falls + 0.10, home - 0.02) + 0.35 * hold(t, bonk, bonk + 0.03, bonk + 0.05, bonk + 0.16)
            pose.scale("button", big, big, big)
            flat = ease(t, bonk - 0.06, bonk)                                         # it spins until it hits him
            pose.turn("button", x=760 * (min(t, bonk) - off) * (1 - flat) - 7 * stuck * wave(t, 0.5), y=14 * stuck * ease(t, bonk + 0.3, falls) ** 2)
        self.stand(pose)
        self.plumb(pose)


def bulging(move):
    """His large eye has come out of its socket over the years, whatever he does."""
    def clip(pose, t):
        move(pose, t)
        for name, out in (("eye.R", 0.032), ("lid.R", 0.026)):
            pose.size[name] = pose.size.get(name, V((1, 1, 1))) * 1.17
            pose.move(name, x=0.010, y=-out, z=0.004)
        pose.move("brow", y=-0.012, z=0.012)
    return clip


def clips(who):
    slab = Slab(who)
    out = slab.clips()
    out["greet"], out["hit"], out["trick"] = Clip(3.0, slab.greet, False), Clip(1.0, slab.hit, False), Clip(5.8, slab.trick, False)
    return {name: Clip(c.seconds, bulging(c.fn), c.loop) for name, c in out.items()}
