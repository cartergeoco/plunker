"""Captain Leeward moves: a hand that never lets go of the cap, an eye on a leash, and a fish in the beard that is not quite dead.
One round of his walk covers 0.66 m in 1.5 s (# stride 0.66 m). Turns towards the player: head, chest, eye.R and eye.L."""
from all_gustlings import *


class Captain(Storm):
    def __init__(self, who):
        super().__init__(who, seed=3, arms=(0.0, 0.0), jaw=8.0, edges={"lidTop": (40.0, 5.0), "lowTop": (-38.0, 5.0)})
        del self.things                                                 # its place is taken by the one below
        self.halts = (1.12, 7.10)
        b = self.bones
        self.looks.pop("eyeFish", None)                                 # dead. Or is it?
        self.elbow = {}
        for side in (".R", ".L"):
            a, e, w = b["upperarm" + side].head, b["forearm" + side].head, b["hand" + side].head
            way = (w - a).normalized()
            self.elbow[side] = (e - a) - way * way.dot(e - a)

    # -------------------------------------------------------- hands and feet: last of all, wherever the rest of him has gone

    def carried(self, pose, bone):
        """What a bone has done to everything that hangs on it."""
        return pose.world(bone) @ pose.rest[bone].inverted()

    def plant(self, pose, steps=None):
        super().plant(pose, steps)
        pose.loc["cap"] = pose.loc["cap"] - getattr(pose, "pulled", V())
        cap, trunk, chest = (self.carried(pose, n) for n in ("cap", "spine", "chest"))
        for side, on in ((".R", cap), (".L", trunk)):
            (x, y, z), turn_ = getattr(pose, "hand" + side[1], ((0, 0, 0), (0, 0, 0)))
            wrist = on @ self.bones["hand" + side].head + V((x, y, z)) * self.s
            pose.reach("upperarm" + side, "forearm" + side, wrist, chest.to_quaternion() @ self.elbow[side])
            spin = Quaternion()
            for axis, degrees in zip(((1, 0, 0), (0, 1, 0), (0, 0, 1)), turn_):
                spin = Quaternion(axis, math.radians(degrees)) @ spin
            pose._set_world_turn("hand" + side, spin @ on.to_quaternion() @ pose.rest["hand" + side].to_quaternion())
            if side == ".R":                                            # where his arm is too short, the cap comes along with the hand
                before, short = pose.loc["cap"], pose.world("hand.R").translation - wrist
                pose.move("cap", *(self.carried(pose, "head").to_quaternion().inverted() @ short))
                pose.pulled = pose.loc["cap"] - before

    def _step(self, side, p):
        """His boots are longer than those of the others: when the heel comes up, the toe cap stays on the ground and not below it."""
        x, y, z, toes = super()._step(side, p)
        a, ankle = math.radians(toes), self.ankle[side].z
        lowest = min(reach * math.sin(a) - ankle * math.cos(a) for reach in (-0.325 * self.s, 0.120 * self.s)) + ankle
        return x, y, max(z, -lowest), toes

    # --------------------------------------------------- what only he has: runs in every clip

    def things(self, pose, t, seconds, wind):
        flap = lambda name, count, degrees, **more: self.flap(pose, name, count, t, seconds, degrees, wind=wind, **more)
        flap("beard", 5, 4.4, every=0.62, droop=9, late=0.15, shift=0.2)
        flap("tailA", 3, 9.5, every=0.56, droop=15, late=0.17, shift=0.35)
        flap("tailB", 3, 10.5, every=0.47, droop=18, late=0.17, shift=0.8)
        flap("stalk", 3, 2.9, every=1.35, droop=8, late=0.10, shift=0.6)
        flap("fishtail", 0, 5, every=0.8, droop=4, shift=0.5)
        g = self.gust(t, seconds) * wind
        lifted = smoothstep(0.58, 0.98, g)
        pose.move("cap", z=0.020 * lifted)                               # the storm tries it again and again
        pose.turn("cap", y=10 * lifted + 1.6 * g * wave(t, beat(seconds, 0.19)), x=-4 * lifted)
        self.shut(pose, "Top")                                           # the one under the cap sleeps
        self.toes(pose, 4 + 4 * wave(t, beat(seconds, 1.7), 0.2), 3 + 3 * wave(t, beat(seconds, 1.3), 0.7))
        air = wave(t, beat(seconds, 4), -0.02)                           # the belly breathes after the ribs, and sags back
        pose.scale("belly", 1 + 0.045 * air, 1 + 0.030 * air, 1 + 0.055 * air)
        pose.turn("belly", x=3.0 * wave(t, beat(seconds, 4), 0.13), y=3.5 * (g - 0.5))

    def toes(self, pose, big, rest=None):
        """Up, in degrees: the big one, and the four others that look out of his left boot."""
        pose.turn("toeBig", x=-big, y=-0.25 * big)
        pose.turn("toes", x=-(big if rest is None else rest), y=0.2 * (big if rest is None else rest))

    def wobble(self, pose, t, start, how=1.0, seconds=0.24, fade=0.20):
        """The belly after a blow."""
        k = how * ringing(t, start, seconds, fade)
        pose.turn("belly", x=11 * k, y=6 * k)
        pose.move("belly", z=-0.016 * k)

    def left(self, pose, move=(0, 0, 0), turn=(0, 0, 0)):
        """Where his free hand goes, away from its place in front of the belly."""
        (x, y, z), (a, b, c) = getattr(pose, "handL", ((0, 0, 0), (0, 0, 0)))
        pose.handL = ((x + move[0], y + move[1], z + move[2]), (a + turn[0], b + turn[1], c + turn[2]))

    def rest_hand(self, pose, t):
        swing = wave(t, 8, 0.1)
        self.left(pose, (0.012 * swing, -0.010 * swing, 0.012 * wave(t, 4, 0.2)), (4 * swing, 0, 6 * wave(t, 8, 0.4)))

    def start(self, pose, t, seconds, wind=1.0, eyes=0.0):
        self.rest_hand(pose, 0.0)
        super().start(pose, t, seconds, wind, eyes)

    # ----------------------------------------------------------------- the clips

    def idle(self, pose, t):
        """Scratches his belly, and then the fish remembers something."""
        self.rest_hand(pose, t)
        there, nail = hold(t, 2.55, 2.95, 4.05, 4.55), wave(t, 0.19) * hold(t, 2.95, 3.05, 3.95, 4.05)
        self.left(pose, (0.070 * there, -0.075 * there, (-0.100 + 0.030 * nail) * there), (58 * there + 14 * nail, 0, -16 * there))
        super().idle(pose, t)
        pose.turn("belly", x=7 * wave(t - 0.05, 0.19) * hold(t, 2.98, 3.08, 3.95, 4.15), y=3 * nail)
        pose.turn("jaw", x=9 * there, z=-5 * there)
        pose.turn("head", x=5 * there, y=6 * there)
        self.shut(pose, ".R", 0.45 * there)
        for k in (hold(t, 1.30, 1.40, 2.05, 2.25), 0.8 * hold(t, 7.30, 7.38, 7.66, 7.86)):                # bored toes
            self.toes(pose, 20 * k * (0.5 + 0.5 * math.sin(math.tau * t / 0.24)), 17 * k * (0.5 + 0.5 * math.sin(math.tau * t / 0.24 + 2.2)))
        flop = hold(t, 5.28, 5.33, 5.95, 6.20)                            # the fish
        for bone, degrees, late in (("fish", 24, 0.0), ("fishtail", -46, 0.14)):
            pose.turn(bone, y=degrees * flop * math.sin(math.tau * (t / 0.17 - late)))
        up, lee = dart(t, [(5.05, 12, -30), (5.22, -14, 25), (6.5, 0, 0)])
        pose.turn("eyeFish", x=-up, z=lee)
        seen = hold(t, 5.45, 5.50, 6.55, 6.60)                            # and the captain
        pose.turn("eye.R", x=17 * seen, z=30 * seen)
        pose.turn("eye.L", x=34 * seen, z=14 * seen)
        pose.turn("head", x=8 * hold(t, 5.48, 5.62, 6.5, 6.9), z=12 * hold(t, 5.48, 5.62, 6.5, 6.9))
        pose.turn("brow.L", y=-16 * seen)
        for i in (1, 2):
            pose.turn(f"beard{i}", y=5 * flop * math.sin(math.tau * (t / 0.17 - 0.3)))
        # twice he stands dead still, and then something in him goes off: the neck, and the arm that has nothing to hold
        k, whip = spike(t, 1.12, 0.15) - 0.45 * spike(t, 1.25, 0.16), ringing(t, 1.14, 0.26, 0.22) * (1 - ease(t, 1.9, 2.2))
        pose.turn("head", x=-10 * k, y=-24 * k, z=16 * k)
        pose.turn("jaw", x=14 * k, z=-10 * k)
        for i in (1, 2, 3):
            pose.turn(f"stalk{i}", y=9 * whip, z=5 * whip)
        k = spike(t, 7.10, 0.17) + 0.6 * spike(t, 7.27, 0.14)
        self.left(pose, (0.160 * k, -0.050 * k, 0.090 * k), (-46 * k, -20 * k, 40 * k))
        pose.turn("chest", y=5 * k)
        self.wobble(pose, t, 7.12, 0.9 * (1 - ease(t, 7.6, 7.95)))
        self.plant(pose)

    def walk(self, pose, t):
        """The free hand rows, the belly arrives after him."""
        p = t / self.WALK
        row = wave(p, 1, 0.02)
        self.left(pose, (0.050 + 0.035 * wave(p, 1, 0.25), 0.120 * row, 0.020 + 0.035 * wave(p, 0.5, 0.1)), (-26 * row, 0, 14 * wave(p, 1, 0.15)))
        super().walk(pose, t)
        late = lambda shift: 0.6 * wave(p, 0.5, shift) + 0.4 * wave(p, 1, shift)
        pose.turn("belly", x=8 * late(-0.14), y=7 * wave(p, 1, 0.12))
        pose.move("belly", z=0.013 * late(-0.22))
        pose.turn("cap", y=4 * late(0.05))
        self.toes(pose, 24 * ease(p, 0.38, 0.55) * (1 - ease(p, 0.60, 0.74)) + 14 * ease(p, 0.74, 0.90) * (1 - ease(p, 0.97, 1.0)),
                  18 * ease(p, 0.40, 0.56) * (1 - ease(p, 0.63, 0.78)))
        for i in (1, 2, 3):
            pose.turn(f"stalk{i}", x=3.0 * late(-0.10 * i), z=3.5 * wave(p, 1, -0.08 * i))
        self.plant(pose, {side: self._step(side, (p + (0.0 if side == ".L" else 0.47)) % 1) for side in self.legs})

    def talk(self, pose, t):
        """Tells how large the wave was. It gets larger every time."""
        up, far = hold(t, 0.25, 0.60, 3.20, 3.75), ease(t, 0.9, 1.2) + ease(t, 1.7, 2.0) + ease(t, 2.5, 2.8) - 3 * ease(t, 3.2, 3.7)
        chop = wave(t, 4 / 9, 0.1) * up
        self.left(pose, ((0.190 + 0.040 * far) * up, (-0.020 + 0.005 * far) * up, (0.010 + 0.055 * far) * up + 0.024 * chop),
                  (-18 * up - 12 * chop, -10 * far * up, 22 * up + 10 * wave(t, 4 / 5) * up))
        super().talk(pose, t)
        for i, late in ((2, 0.0), (3, 0.04)):                            # and so does the eye: this high!
            high = (ease(t, 0.9 + late, 1.15 + late) + 1.2 * ease(t, 1.7 + late, 1.95 + late) + 1.5
                    * ease(t, 2.5 + late, 2.75 + late)) * (1 - ease(t, 3.25, 3.55))
            pose.move(f"stalk{i}", z=0.030 * self.s * high, x=0.008 * self.s * high)
            pose.turn(f"stalk{i}", y=-3 * high)
        pose.turn("brow.L", y=-5 * far * up)
        self.toes(pose, 20 * max(0.0, wave(t, 0.5, 0.2)) * up, 5 * wave(t, 0.5, 0.55) * up)                   # beats time
        pose.turn("belly", x=5 * babble(t - 0.10) - 2)
        self.wide(pose, ".R", 6 * far * up)
        self.plant(pose)

    def greet(self, pose, t):
        """Tips his cap. Under it lives his third eye, and the string shuts his mouth."""
        s = self.s
        off, bow = hold(t, 0.26, 0.52, 1.72, 1.94), hold(t, 0.22, 0.60, 1.60, 2.10)
        slap, duck = hold(t, 1.88, 1.96, 1.98, 2.45), hold(t, 0.0, 0.16, 0.18, 0.34)
        wag = math.sin(math.tau * (t - 0.75) / 0.34) * hold(t, 0.72, 0.85, 1.45, 1.65)
        self.start(pose, t, 2.8)
        pose.move("hips", z=(-0.040 * duck - 0.050 * slap) * s, y=-0.03 * s * bow)
        pose.turn("spine", x=7 * duck + 6 * bow + 5 * slap)
        pose.turn("chest", x=3 * bow, z=5 * bow, y=6 * off)
        pose.turn("head", x=5 * duck + 9 * bow + 9 * slap, y=5 * bow, z=8 * bow)
        pose.move("cap", x=-0.045 * s * off, y=0.065 * s * off, z=(0.085 * off - 0.012 * slap) * s)
        pose.turn("cap", x=-52 * off + 5 * wag, y=-6 * off + 6 * wag)
        pose.turn("jaw", x=-15 * off + 24 * hold(t, 1.96, 2.04, 2.10, 2.60) + 5 * duck)        # the string runs under his chin
        self.shut(pose, "Top", -hold(t, 0.72, 0.80, 1.66, 1.74) + blink(t, 1.02, 1.50))
        self.wide(pose, "Top", 26 * hold(t, 0.74, 0.82, 1.64, 1.72))
        up, lee = dart(t, [(0.90, 4, -24), (1.16, 2, 22), (1.34, -14, 0), (1.76, 0, 0)])
        pose.turn("eyeTop", x=-up, z=lee)
        up_ = hold(t, 0.62, 0.68, 1.62, 1.70)                                                   # all others roll up to it
        pose.turn("eye.R", x=-24 * up_, z=8 * up_)
        pose.turn("eye.L", x=-30 * up_, z=-26 * up_)
        for name in self.looks:
            if "Mite" in name:
                pose.turn(name, x=-22 * up_)
        self.wide(pose, ".R", 9 * up_)
        pose.turn("brow.R", y=-14 * up_)
        pose.turn("brow.L", y=-20 * up_)
        self.shut(pose, ".R", blink(t, 0.10, 1.96))
        self.wobble(pose, t, 1.94, 1.1)
        # hello from down here too
        self.toes(pose, 24 * (0.5 + 0.5 * math.sin(math.tau * t / 0.26)) * hold(t, 0.80, 0.95, 1.50, 1.65), 8 * hold(t, 0.80, 0.95, 1.50, 1.65))
        k = hold(t, 0.50, 0.75, 1.55, 1.95)
        self.left(pose, (0.290 * k + 0.02 * wag, 0.040 * k, -0.030 * k + 0.02 * wag), (-38 * k, -24 * k + 22 * wag, 38 * k))
        for i in (1, 2, 3):
            pose.turn(f"stalk{i}", y=-7 * ringing(t, 1.95 + 0.03 * i, 0.30, 0.22) * (1 - ease(t, 2.4, 2.75)))
        self.plant(pose)

    def hit(self, pose, t):
        k, soft, ends = ease(t, 0.0, 0.055) * (1 - ease(t, 0.12, 0.90)), ease(t, 0.03, 0.14) * (1 - ease(t, 0.20, 0.92)), 1 - ease(t, 0.60, 0.95)
        self.left(pose, (0.170 * soft, -0.060 * soft, 0.130 * soft), (-50 * soft, -20 * soft, 26 * soft))
        super().hit(pose, t)
        pose.move("cap", x=-0.030 * self.s * soft, z=0.020 * self.s * soft)
        pose.turn("cap", x=-16 * soft + 7 * ringing(t, 0.10, 0.24, 0.20) * ends, y=12 * soft)
        for i, far in ((1, 12), (2, 22), (3, 30)):                                               # the loose eye goes once round the corner
            late = 0.02 * i
            pose.turn(f"stalk{i}", z=-far * ease(t, late, 0.08 + late) * (1 - ease(t, 0.15, 0.80)) + 0.8 * far * ringing(t, 0.12 + late, 0.26, 0.24) * ends,
                      y=0.5 * far * ringing(t, 0.08 + late, 0.34, 0.24) * ends)
        pose.turn("eye.L", z=50 * ringing(t, 0.06, 0.22, 0.28) * ends, x=35 * ringing(t, 0.09, 0.30, 0.28) * ends)
        pose.turn("fish", y=40 * ringing(t, 0.06, 0.20, 0.25) * ends)
        for i in (1, 2, 3):
            pose.turn(f"beard{i}", y=-10 * soft + 6 * ringing(t, 0.1 + 0.03 * i, 0.28, 0.2) * ends, z=-9 * soft)
            pose.turn(f"tailA{i}", y=-9 * soft, z=-7 * soft)
            pose.turn(f"tailB{i}", y=-12 * soft, z=-9 * soft)
        self.wobble(pose, t, 0.03, 1.7 * ends, 0.20, 0.26)
        self.toes(pose, 34 * soft, 26 * soft)
        self.plant(pose, {".L": (0.02 * self.s * k, -0.04 * self.s * k, 0.05 * self.s * k, -18 * k)})

    def face_to(self, pose, bone, amount, **degrees):
        """Lets an eye look somewhere whatever it hangs on, in degrees away from straight ahead."""
        loose = pose.quat[bone].copy()
        pose.aim(bone, **degrees)
        pose.quat[bone] = loose.slerp(pose.quat[bone], amount)

    def trick(self, pose, t):
        """The wind stops. All that flew hangs down, and so does he. The loose eye swings on its leash until it finds out who is at the other end of it.
        Then the wind comes back, and the eye spins until it remembers where the front is."""
        s, end = self.s, 1 - ease(t, 4.05, 4.60)
        calm, blow = hold(t, 0.32, 0.60, 2.94, 3.02), hold(t, 2.96, 3.04, 3.30, 4.15)
        self.start(pose, t, 4.6, 1 - calm + 0.8 * blow)
        tip, back = ease(t, 0.45, 1.15) * (1 - ease(t, 2.96, 3.14)), hold(t, 2.98, 3.14, 3.24, 4.20)
        sway = math.sin(math.tau * (t - 1.05) / 0.74) * hold(t, 0.95, 1.25, 1.75, 2.05)                  # he waves his arm until he has it
        pose.move("hips", x=(-0.125 * tip + 0.030 * sway + 0.12 * back) * s, z=(-0.045 * tip - 0.02 * back) * s)
        pose.turn("hips", y=-8 * tip + 3 * sway + 6 * back)
        pose.turn("spine", y=-12 * tip + 5 * sway + 14 * back, x=-3 * tip - 6 * back)
        pose.turn("chest", y=-7 * tip - 4 * sway + 8 * back)
        stare, sees = hold(t, 1.72, 1.80, 2.95, 3.00), hold(t, 2.22, 2.27, 2.95, 3.00)                   # first it, then he
        alive = tip * wave(t, 1.5, 0.1)
        pose.turn("chest", x=-2.2 * alive, y=1.2 * alive)
        pose.turn("head", y=17 * tip + 6 * sway - 16 * back + 1.5 * alive, x=-5 * tip + 9 * sees - 12 * back + 2.5 * alive, z=9 * sees + 8 * back)
        pose.turn("jaw", x=7 * tip + 9 * sees + 19 * back + 6 * ringing(t, 3.08, 0.15, 0.35) * end)
        for bone, x, y in (("beard1", -44, -8), ("beard2", 14, 6), ("beard3", 8, 0), ("tailA1", -6, 4), ("tailA2", 0, -18), ("tailA3", 0, -54),
                           ("tailB1", -14, -6), ("tailB2", 0, -12), ("tailB3", 0, -40)):
            # in front of his belly, and the coat trails on the ground
            pose.turn(bone, x=x * calm - 27 * sees * (bone == "beard1"), y=y * calm)
        # the eye on its leash
        late = lambda i: t - 0.60 - 0.045 * i
        for i, far in ((1, 20), (2, 15), (3, 15)):
            pendulum = far * math.cos(math.tau * late(i) / 0.78) * math.exp(-max(late(i), 0) / 0.80) * ease(t, 0.50, 0.66) * (1 - ease(t, 2.90, 2.98))
            pose.turn(f"stalk{i}", y=pendulum - (6 + 9 * i) * ringing(t, 3.00 + 0.03 * i, 0.30, 0.30) * end, x=10 * calm * (i < 3),
                      z=10 * ringing(t, 3.06 + 0.03 * i, 0.36, 0.24) * end)
        self.face_to(pose, "stalk3", 0.85 * stare, x=-8, z=-26)                                       # it lifts its head
        ask = hold(t, 2.46, 2.51, 2.74, 2.79)                                                        # a glance at the player: is that me?
        self.face_to(pose, "eye.L", stare, x=-24 + 20 * ask, z=-34 + 46 * ask)
        u = min(max((t - 3.08) / 1.05, 0), 1)
        pose.turn("eye.L", z=720 * (1 - (1 - u) ** 2.5))                                             # round and round, until it remembers where the front is
        pose.turn("eye.R", x=26 * sees - 8 * stare, z=27 * sees)
        for name in self.looks:
            if "Mite" in name:
                pose.turn(name, x=12 * sees, z=22 * sees)
        self.wide(pose, ".R", 9 * hold(t, 0.66, 0.74, 1.5, 1.6) + 15 * sees)
        self.shut(pose, ".R", blink(t, 1.95, 2.60) + hold(t, 2.98, 3.02, 3.20, 3.42))
        pose.turn("brow.R", y=-20 * sees)
        pose.turn("brow.L", y=10 * calm - 18 * back)
        for i in (2, 3):
            pose.turn(f"tongue{i}", y=-14 * back)
        # cap, fish, belly, hands and feet
        slide, hop = ease(t, 0.60, 1.60) * (1 - ease(t, 2.96, 3.04)), hold(t, 2.99, 3.08, 3.12, 3.45)
        pose.move("cap", x=-0.018 * s * slide, y=-0.050 * s * slide, z=(-0.030 * slide + 0.060 * hop) * s)
        pose.turn("cap", x=15 * slide - 10 * hop, y=-9 * slide + 14 * hop)
        flop = hold(t, 1.28, 1.34, 1.58, 1.70)
        for bone, degrees, after in (("fish", 30, 0.0), ("fishtail", -50, 0.14)):
            pose.turn(bone, y=degrees * flop * math.sin(math.tau * (t / 0.17 - after)))
        self.wobble(pose, t, 0.62, 0.7, 0.34, 0.30)
        self.wobble(pose, t, 3.02, 1.5 * end)
        self.toes(pose, 26 * tip * (1 - sees) + 30 * back, 16 * tip * (1 - sees) + 24 * back)
        round_, save = math.tau * (t - 0.55) / 0.44, hold(t, 0.62, 0.90, 2.92, 3.02)
        row = hold(t, 0.62, 0.90, 1.40, 1.72)
        self.left(pose, (0.240 * save + 0.050 * math.cos(round_) * row + 0.150 * back, -0.010 * save,
                         0.050 * save + 0.070 * math.sin(round_) * row + 0.150 * back),
                  (-30 * save - 40 * back, -20 * save, 30 * save + 20 * back))
        up_ = back * (1 - ease(t, 3.25, 3.70))
        self.plant(pose, {".L": (0.05 * s * tip, 0.02 * s * tip, 0.15 * s * tip, 20 * tip), ".R": (0.06 * s * up_, 0, 0.07 * s * up_, 12 * up_)})

    def clips(self):
        return {**super().clips(), "greet": Clip(2.8, self.greet, loop=False), "trick": Clip(4.6, self.trick, loop=False)}


def clips(who):
    return Captain(who).clips()
