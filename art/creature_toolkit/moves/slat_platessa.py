"""Dame Platessa on the move: slow, grand and falling apart. She sings, and everything that lives on her has an opinion about it: the eyes on her fan
stare at the audience one by one, her tongue is a snake that has grown on in the wrong place, her boa crawls over her chest and looks for a way out, and the
eye in the back of her head is not as fast asleep as it looks."""
from all_slats import *

SPIES, FAN, COILS, END, LICK, FINGERS = range(1, 9), range(1, 6), range(1, 6), range(1, 5), range(1, 5), range(1, 6)
GUMS = {"gum.up": 1.0, "gum.back": -0.8, "gum.low": -1.0}
# the way up, and the tips (x, z) that must not sink into the floor
HEMS = {"hem.R": (1, [(-0.57, 0.050), (-0.44, 0.016), (-0.33, 0.045)]), "hem.L": (-1, [(0.26, 0.050), (0.41, 0.018), (0.58, 0.014), (0.79, 0.056)])}
# what moves by itself, and not with the sway that everybody has
ALIVE = ("gut", "eye.worm", "eye.B", "lid.B", *GUMS, *(f"eye.spy{k}" for k in SPIES), *(f"fan{k}" for k in FAN), *(f"coil{k}" for k in COILS),
         *(f"boa{k}" for k in END), *(f"tongue{k}" for k in LICK), *(f"drip{k}" for k in (1, 2, 3)),
         *(f"{part}{k}{side}" for part in ("finger", "claw") for k in FINGERS for side in OUT))


def fits(seconds, about):
    """A length of time near about that goes evenly into a clip."""
    return seconds / max(1, round(seconds / about))


def envelope(t, seconds, soft=0.45):
    """0 at both ends of a clip that plays once, 1 in between."""
    return ease(t, 0, soft) * (1 - ease(t, seconds - soft, seconds))


class Platessa(Mover):
    def __init__(self, who):
        super().__init__(who, seed=4, breath=1.15, hang=1.5, chatter=10.0, shut={"lid.R": 92.0, "lid.L": 70.0, "lid.W": 84.0}, wide=16.0, stride=0.5,
                         round_=1.7, limp=0.8, lean=5.0, still=ALIVE)
        self.busy = 0.0                                                               # 1 while the tongue has something else to do
        self.sides = []                                                               # her arms are up already, she moves them herself
        self.stares = {(k, s): darts(s, 300 + 17 * k + s, 26, 18) for k in SPIES for s in (4, 8)}
        self.sneaks = {s: darts(s, 77 + s, 34, 24) for s in (4, 8)}
        self.ahead = {n: self._ahead(n) for n in who.bones if n.startswith("eye")}

    def _ahead(self, name):
        """Degrees that turn an eye to whoever stands in front of her: (to the side, down)."""
        way = (self.bones[name].tail - self.bones[name].head).normalized()
        return -math.degrees(math.atan2(way.x, -way.y)), math.degrees(math.atan2(way.z, math.hypot(way.x, way.y)))

    # ------------------------------------------------------- what only she has

    def spies(self, pose, t, seconds, k=1.0, all_=None):
        """The eyes on the fan, each for itself. all_: a function of the number of an eye that says (how much, side, down) when they agree."""
        for n in SPIES:
            side, down = self.stares[n, seconds](t) if seconds in (4, 8) else (16 * wave(t, seconds, n / 8), 9 * wave(t, seconds, n / 5))
            much, a, b = all_(n) if all_ else (0, 0, 0)
            x, z = self.ahead[f"eye.spy{n}"]
            pose.turn(f"eye.spy{n}", z=k * side * (1 - much) + (x + a) * much, x=k * down * (1 - much) + (z + b) * much)

    def fan(self, pose, t, seconds, k=1.0, open_=0.0, shiver=0.0, back=0.0):
        """It breathes, opens by so many degrees and rattles like that of a peacock. back: how far the wind bends it."""
        slow = fits(seconds, 4)
        for i in FAN:
            side = (i - 3) / 2
            pose.turn(f"fan{i}", y=-side * (open_ + k * 3.5 * wave(t, slow, 0.1)) + k * 2.5 * wave(t, slow, -0.12 * i)
                      + shiver * 2.4 * wave(t, 0.13, 0.37 * i))
            sway = k * 5 * wave(t, slow, 0.3 - 0.13 * i) + shiver * 2.0 * wave(t, 0.16, 0.29 * i)
            pose.bend(f"fan{i}", sway * (0.4 if i == 1 else 1.0) - back * (1 + 0.3 * side))
        # the lowest ray lies close behind her neck. Any nearer, and its eye comes through the skin of her cheek
        pose.loc["fan1"] = pose.rest["fan1"].to_quaternion().inverted() @ V((0, 0.05, 0))

    def lick(self, pose, t, seconds, k=1.0):
        """The tongue never rests."""
        a, b, k = fits(seconds, 2.4), fits(seconds, 1.4), k * (1 - self.busy)
        for i, size in zip(LICK, (1.0, 5.0, 12.0, 20.0)):
            pose.turn(f"tongue{i}", y=k * size * (wave(t, a, -0.13 * i) + 0.45 * wave(t, b, -0.19 * i)),
                      x=0.55 * k * size * (wave(t, b, 0.3 - 0.13 * i) - 0.7))

    def wipe(self, pose, t, start):
        """The tongue comes up past her nose, licks the small eye clean, and falls down again. Takes 1.7 seconds."""
        up, rub = self.wiping(t, start), hold(t, start + 0.46, start + 0.54, start + 1.02, start + 1.12)
        for i, x, y in zip(LICK, (-21, -60, -126, -74), (-7, -9, 22, -3)):
            pose.turn(f"tongue{i}", x=x * up, y=y * up + 3.0 * i * rub * wave(t - start, 0.27))
        self.shut_up(pose, hold(t, start + 0.40, start + 0.47, start + 1.08, start + 1.24), ("lid.L",))

    def wiping(self, t, start):
        return hold(t, start, start + 0.48, start + 1.10, start + 1.65)

    def crawl(self, pose, t, seconds, k=1.0, look=0.0):
        """The boa pulls itself along like a caterpillar, and its head searches. look: it lifts that head and stares at the guest."""
        a, b = fits(seconds, 1.9), fits(seconds, 3.1)
        for i in COILS:
            hump = wave(t, a, -0.21 * i)
            pose.move(f"coil{i}", x=k * 0.016 * wave(t, a, 0.25 - 0.21 * i), y=-k * 0.011 * max(0.0, hump), z=k * 0.016 * hump)
            pose.turn(f"coil{i}", y=k * 8 * wave(t, a, 0.1 - 0.21 * i))
        for i, size, lift in zip(END, (5, 9, 13, 17), (10, 26, 38, 30)):
            pose.turn(f"boa{i}", y=k * size * wave(t, b, -0.15 * i) * (1 - 0.6 * look) + lift * look,
                      x=-k * 0.5 * size * (1 + wave(t, b, 0.3 - 0.15 * i)) - 0.35 * lift * look)
        if seconds in (4, 8):
            side, down = self.sneaks[seconds](t)
            pose.turn("eye.worm", z=k * side * (1 - look), x=k * down * (1 - look))

    def throb(self, pose, t, seconds, k=1.0, full=0.0):
        """Two beats, like a heart in the wrong place. full: how much breath is in it."""
        beat = fits(seconds, 1.15)
        part = (t / beat) % 1
        push = math.exp(-((part - 0.30) / 0.07) ** 2) + 0.65 * math.exp(-((part - 0.52) / 0.07) ** 2)
        pose.move("gut", y=-0.010 * k * push - 0.014 * full)
        pose.scale("gut", 1 + 0.10 * k * push + 0.16 * full, 1 + 0.05 * k * push + 0.08 * full, 1 + 0.16 * k * push + 0.20 * full)

    def claws(self, pose, t, seconds, k=1.0, curl=0.0, spread=0.0, about=2.2, sides=(".R", ".L")):
        """Ten fingers, one after the other, like the legs of a spider. curl: degrees they close, spread: degrees they open."""
        a = fits(seconds, about)
        for side in sides:
            for i in FINGERS:
                late = -0.12 * i + (0.37 if side == ".L" else 0.0)
                tap = max(0.0, wave(t, a, late)) ** 1.5
                pose.bend(f"finger{i}{side}", curl * 0.5 + k * (4 + 20 * tap), side=(i - 3) * (spread + k * 2.0 * wave(t, a, late + 0.2)))
                pose.bend(f"claw{i}{side}", curl + k * (6 + 30 * tap))

    def spit(self, pose, t, seconds, k=1.0):
        """Three strings of drool that swing and get longer."""
        for i, about, grows in ((1, 1.5, 0.45), (2, 1.2, 0.6), (3, 0.9, 0.8)):
            a = fits(seconds, about)
            pose.turn(f"drip{i}", y=k * 9 * wave(t, a, 0.2 * i), x=-k * 5 * (1 + wave(t, a, 0.3 + 0.2 * i)))
            long = k * grows * (0.5 - 0.5 * math.cos(math.tau * ((t / fits(seconds, 4.0) + 0.0) % 1) ** 2))
            pose.scale(f"drip{i}", 1 - 0.3 * long, 1 + long, 1 - 0.3 * long)

    def rattle(self, pose, t, k=1.0):
        """Teeth that do not sit tight."""
        for i, (name, way) in enumerate(GUMS.items()):
            pose.move(name, x=0.0030 * k * wave(t, 0.14, 0.3 * i), z=way * 0.0055 * k * wave(t, 0.10, 0.37 * i))
            pose.turn(name, y=way * 2.2 * k * wave(t, 0.12, 0.21 * i))

    def arm(self, pose, side, rise=0.0, open_=0.0, wrist=0.0, ahead=0.0):
        """Degrees: the upper arm up, the forearm away from the face, the hand further out, and all of it towards the guest."""
        s = OUT[side]
        pose.turn("upperarm" + side, y=s * rise, z=s * ahead)
        pose.turn("forearm" + side, y=-s * open_)
        pose.turn("hand" + side, y=-s * wrist)

    def waft(self, pose, t, seconds, k=1.0):
        """Two arms that conduct an orchestra nobody else can hear."""
        a = fits(seconds, 4)
        for side, late in ((".R", 0.0), (".L", 0.37)):
            self.arm(pose, side, k * 6 * wave(t, a, late), k * 9 * wave(t, a, late - 0.10), k * 16 * wave(t, a, late - 0.22), k * 6 * wave(t, a, late + 0.2))

    def things(self, pose, t, seconds, k=1.0):
        """Curls, feelers and the gown go on as with everybody, and so does all that is alive."""
        super().things(pose, t, seconds, k)
        self.fan(pose, t, seconds, k)
        self.lick(pose, t, seconds, k)
        self.crawl(pose, t, seconds, k)
        self.throb(pose, t, seconds, k)
        self.claws(pose, t, seconds, k)
        self.spit(pose, t, seconds, k)
        self.waft(pose, t, seconds, k)

    def sweep(self, pose):
        """Last of all: the gown lies on the floor, and never under it."""
        for name, (way, tips) in HEMS.items():
            b = self.bones[name]
            for _ in range(4):
                moved = pose.world(name) @ pose.rest[name].inverted()
                low = min((moved @ V((x, b.head.y + deep, z)) for x, z in tips for deep in (-0.07, 0.07)), key=lambda p: p.z)
                if low.z > 0.006:
                    break
                hinge = moved @ b.head
                far = math.hypot(low.x - hinge.x, low.y - hinge.y)
                pose.turn(name, y=way * math.degrees(math.atan2(0.010 - low.z, max(far, 0.12))))

    def shut_up(self, pose, k, names=("lid.R", "lid.L", "lid.W")):
        """Shuts her eyes, k from 0 to 1. The balls sink in like those of a toad."""
        for name in names:
            pose.turn(name, x=self.lids[name] * k)
            pose.move(name.replace("lid", "eye"), y=0.014 * k * (1.5 if name == "lid.R" else 0.6))

    def peek(self, pose, k, side=0.0, down=0.0):
        """Opens the eye in the back of her head, k from 0 to 1. side: where it looks, above 0 to her right."""
        pose.turn("lid.B", x=88 * k)
        pose.turn("eye.B", z=side, x=down)

    # ---------------------------------------------------------------- the clips

    def idle(self, pose, t):
        """8 seconds in the life of a star: the eyes on the fan follow somebody through the hall, the boa looks up, a hand has a cramp.
        And whoever stands behind her is seen."""
        self.busy = self.wiping(t, 0.95)
        super().idle(pose, t)
        self.busy = 0.0
        wakes = hold(t, 3.30, 3.55, 5.15, 5.30) * (1 - 0.95 * blink(t, 4.45)) * 0.72 + 0.10 * jerk(t, 2.6, 7.1, long=0.3)
        self.peek(pose, wakes, 24 * hold(t, 3.75, 3.80, 4.15, 4.20) - 22 * hold(t, 4.20, 4.25, 4.95, 5.0), 6 * hold(t, 3.75, 3.8, 4.95, 5.0))

        def gossip(n):
            late = 0.075 * n
            one, two = hold(t, 2.7 + late, 2.75 + late, 3.8 + late, 3.85 + late), hold(t, 3.8 + late, 3.85 + late, 5.0 + late, 5.05 + late)
            return one + two, -34 * one + 30 * two, 8 * one - 4 * two
        self.spies(pose, t, 8, all_=gossip)
        self.fan(pose, t, 8, 0.0, 9 * hold(t, 5.6, 5.8, 6.3, 7.1), hold(t, 5.65, 5.8, 6.2, 6.5))
        self.crawl(pose, t, 8, 0.0, hold(t, 4.3, 4.9, 6.1, 7.0))
        self.wipe(pose, t, 0.95)
        cramp = jerk(t, 5.05, 5.24, 5.5, long=0.2)
        self.claws(pose, 0, 8, 0.0, 55 * cramp, -5 * cramp, sides=(".R",))
        self.arm(pose, ".R", 8 * cramp, 14 * cramp, -18 * cramp)
        self.rattle(pose, t, 0.8 * hold(t, 6.5, 6.6, 6.9, 7.05))
        self.sweep(pose)

    def walk(self, pose, t):
        """One round of two steps, edge first, with the chin up. All that hangs on her comes after her."""
        super().walk(pose, t)
        whole, part = self.round, t / self.round
        beat = lambda shift=0.0, times=1: wave(t, whole / times, shift)
        thud = dip(part - 0.05) + 0.7 * dip(part - 0.60)
        self.spies(pose, t, whole, 1.0)
        for i in FAN:                                                                 # the wind of walking lays it back, and each step shakes it
            pose.turn(f"fan{i}", y=7 + 6 * beat(-0.1 * i, 2))
            pose.bend(f"fan{i}", (1.5 if i == 1 else 4) * beat(0.1 * i))
        for name, size in (("hem.R", 10), ("hem.L", 17)):
            pose.turn(name, y=-4 + size * beat(-0.18, 2) * 0.5, x=size * 0.8 * beat(-0.1))
        for i, size in zip(LICK, (0, 10, 16, 22)):                                    # the tongue flies past her cheek
            pose.turn(f"tongue{i}", y=-size + 0.6 * size * beat(-0.12 * i, 2))
        for i, size in zip(END, (12, 15, 12, 10)):
            pose.turn(f"boa{i}", y=-size + 0.7 * size * beat(-0.10 * i, 2))
        pose.turn("jaw", y=-5 * thud)
        self.rattle(pose, t, 0.5 * thud)
        self.arm(pose, ".R", 10 + 7 * beat(0.05), 6 + 10 * beat(-0.05), 26 + 16 * beat(-0.15))           # one hand leads the way, the other one trails
        self.arm(pose, ".L", 12 + 12 * beat(0.45), 22 + 12 * beat(0.35), -10 + 20 * beat(0.25))
        self.sweep(pose)

    def talk(self, pose, t):
        """4 seconds of an old story. She shuts her eyes at the best part, and those on the fan roll theirs."""
        super().talk(pose, t)
        word = babble(t)
        pose.turn("jaw", y=8 * (1 - word) * (1 - 0.5 * hold(t, 2.1, 2.3, 3.0, 3.3)))

        def rolls(n):
            late = 0.05 * n
            up = hold(t, 2.35 + late, 2.5 + late, 2.9 + late, 3.05 + late)
            return up, 30 * math.cos(math.pi * ease(t, 2.35 + late, 3.05 + late)), -38
        self.spies(pose, t, 4, all_=rolls)
        self.fan(pose, t, 4, 0.0, 9 * word + 6 * hold(t, 2.0, 2.3, 3.0, 3.5), 0.5 * hold(t, 2.3, 2.4, 2.9, 3.1))
        for i, size in zip(LICK, (1, 5, 9, 12)):
            pose.turn(f"tongue{i}", y=-size * word, x=-0.7 * size * word)
        one, two, beat = hold(t, 0.15, 0.55, 1.45, 1.9), hold(t, 1.9, 2.3, 3.1, 3.75), wave(t, 4 / 9, 0.1)
        self.arm(pose, ".R", 20 * one, 12 * one + 9 * beat * one, 30 * one - 14 * beat * one, 26 * one)
        self.claws(pose, t, 4, 0.0, -18 * one, 7 * one, sides=(".R",))
        self.arm(pose, ".L", 26 * two, -16 * two + 8 * beat * two, -34 * two, 30 * two)                  # the other hand goes to her heart, or where it was
        self.claws(pose, t, 4, 0.0, 26 * two, 5 * two, sides=(".L",))
        self.shut_up(pose, 0.9 * hold(t, 2.15, 2.3, 2.95, 3.1), ("lid.R", "lid.W"))
        self.sweep(pose)

    def greet(self, pose, t):
        """She vanishes, opens like a door, and every eye she has comes to rest on the guest, one after the other. Then a curtsy,
        and a hand to kiss, far too close."""
        seconds = 3.4
        self.rest(pose, t, seconds, 1.0)
        self.flip(pose, t, 0.05, 0.50)
        show, sink = hold(t, 0.62, 0.85, 2.45, 3.2), hold(t, 1.45, 1.80, 2.15, 2.85)
        self.fan(pose, t, seconds, 0.0, 16 * show - 9 * hold(t, 0.1, 0.3, 0.5, 0.7), hold(t, 0.75, 0.85, 1.1, 1.4))
        for n in SPIES:
            x, z = self.ahead[f"eye.spy{n}"]
            sees = hold(t, 0.85 + 0.075 * n, 0.89 + 0.075 * n, 2.6, 2.9)
            pose.turn(f"eye.spy{n}", z=x * sees, x=(z + 6) * sees)
            pop = hold(t, 0.85 + 0.075 * n, 0.90 + 0.075 * n, 0.92 + 0.075 * n, 1.05 + 0.075 * n)
            pose.scale(f"eye.spy{n}", 1 + 0.16 * pop)
        pose.move("hips", z=-0.060 * sink)
        pose.turn("spine", x=4 * sink, y=4 * sink)
        pose.turn("chest", x=6 * sink, y=4 * sink)
        pose.turn("head", x=5 * sink, y=-11 * sink + 5 * show, z=6 * show)
        pose.turn("jaw", y=-13 * hold(t, 0.62, 0.8, 1.3, 1.6) + 5 * sink)
        wind, kiss = hold(t, 0.75, 1.02, 1.05, 1.35), hold(t, 1.05, 1.42, 2.35, 3.05)
        nudge = kiss * (hold(t, 1.78, 1.86, 1.88, 2.0) + hold(t, 2.02, 2.10, 2.12, 2.24))                # well? twice
        self.arm(pose, ".R", 18 * wind + (22 + 7 * nudge) * kiss, 20 * wind + 66 * kiss, 24 * wind + (62 - 16 * nudge) * kiss,
                 -14 * wind + (74 + 5 * nudge) * kiss)
        self.claws(pose, t, 0.85, 0.8 * kiss, 8 * kiss, 5 * kiss, 0.85, (".R",))
        self.arm(pose, ".L", 20 * show, 26 * show, -30 * show - 20 * sink, 12 * show)
        self.claws(pose, t, 0.6, 0.0, -12 * show, 6 * show, sides=(".L",))
        for name, size in (("hem.R", 14), ("hem.L", -18)):                            # the gown is held out on both sides
            pose.turn(name, y=size * sink)
        self.crawl(pose, t, seconds, 0.0, hold(t, 0.9, 1.3, 2.4, 3.1))                # and the boa says hello too
        pose.turn("boa4", y=-26 * hold(t, 1.5, 1.62, 1.66, 1.8) - 22 * hold(t, 1.82, 1.94, 1.98, 2.15))
        self.shut_up(pose, hold(t, 1.55, 1.75, 1.95, 2.15), ("lid.R", "lid.L"))
        self.stand_or_turn(pose, t, 0.05, 0.78)
        self.sweep(pose)

    def hit(self, pose, t):
        """A flag in a gust, and everything on her lets go for a moment."""
        super().hit(pose, t)
        off, late = hold(t, 0.0, 0.06, 0.18, 0.75), hold(t, 0.03, 0.14, 0.24, 0.9)
        calm = 1 - ease(t, 0.7, 0.98)
        fold, wide = hold(t, 0.01, 0.10, 0.34, 0.44), hold(t, 0.38, 0.50, 0.54, 0.88)  # the fan snaps shut, and open again, too far
        self.fan(pose, t, 1.0, 0.0, -36 * fold + 16 * wide + 5 * flutter(t, 0.5, 3.5, 5) * calm, off + 0.8 * wide, 34 * off)
        for n in SPIES:                                                               # eight eyes want to leave
            a = n * 2.4
            pose.turn(f"eye.spy{n}", z=40 * math.cos(a) * off + 22 * flutter(t, 0.1, 5, 4, 0.02 * n) * calm, x=34 * math.sin(a) * off)
            pose.scale(f"eye.spy{n}", 1 + 0.30 * hold(t, 0.0, 0.05, 0.12, 0.45))
        for n, size in (("eye.R", 0.10), ("eye.L", 0.26), ("eye.W", 0.20)):
            pose.scale(n, 1 + size * hold(t, 0.0, 0.05, 0.12, 0.34))
        for i, size in zip(LICK, (4, 22, 34, 40)):                                    # the tongue hits her in the face
            pose.turn(f"tongue{i}", x=-size * late - 0.6 * size * flutter(t, 0.1, 3, 4, 0.03 * i) * calm, y=-0.9 * size * late)
        for i, size in zip(END, (26, 24, 18, 14)):
            pose.turn(f"boa{i}", y=size * late + 0.8 * size * flutter(t, 0.12, 3, 4, 0.03 * i) * calm)
        for i in COILS:
            pose.move(f"coil{i}", y=-0.020 * off, z=(0.030 + 0.012 * (-1) ** i) * off)
        for side, s in ((".R", 1.0), (".L", 0.8)):
            self.arm(pose, side, 34 * s * off, 30 * s * late + 20 * flutter(t, 0.1, 3, 4) * calm, 44 * late, -24 * off)
        self.claws(pose, t, 1.0, 0.0, -24 * off, 11 * off)
        self.throb(pose, 0, 1.0, 0.0, 1.5 * off)
        self.rattle(pose, t, 2.2 * hold(t, 0.0, 0.05, 0.35, 0.8))
        for name, size in (("hem.R", 30), ("hem.L", -36)):
            pose.turn(name, y=size * off, x=24 * off + 14 * flutter(t, 0.1, 4, 4) * calm)
        self.sweep(pose)

    def trick(self, pose, t):
        """The note. She fills up, opens everything that opens, and holds it until every eye trembles and her teeth rattle. Then silence, and a bow."""
        seconds = 5.8
        self.rest(pose, t, seconds, 0.8 * (1 - 0.75 * hold(t, 0.9, 1.2, 3.5, 3.9)))
        air = hold(t, 0.10, 0.80, 0.95, 1.15)                                         # she breathes in
        note = hold(t, 1.02, 1.16, 3.28, 3.36)
        loud = note * (0.35 + 0.65 * ease(t, 1.2, 3.1))                               # louder and louder
        still = hold(t, 3.36, 3.42, 3.95, 4.15)
        bow = hold(t, 4.0, 4.34, 4.90, 5.55)
        shake = wave(t, 0.17)                                                         # a voice like a sewing machine
        pose.scale("chest", 1 + 0.07 * air + 0.05 * note + 0.006 * shake * loud, 1 - 0.03 * air + 0.06 * note, 1.0)
        pose.move("hips", z=-0.030 * air + 0.030 * note - 0.040 * bow, x=0.03 * note - 0.02 * air)
        for name, tip, fold, trembles in (("hips", 2, 10, 0.3), ("spine", 3, 28, 0.5), ("chest", 4, 36, 0.8), ("head", 7, 42, 1.3)):
            pose.turn(name, y=tip * (0.7 * note - air) + trembles * loud * shake, x=fold * bow - 0.25 * fold * note + 0.20 * fold * air,
                      z=0.8 * trembles * loud * wave(t, 0.17, 0.3))
        pose.turn("jaw", y=9 * air - 21 * note - 2.5 * loud * shake + 9 * still)
        self.fan(pose, t, seconds, 0.0, -20 * air + 20 * note + 10 * still - 8 * bow, 2.3 * loud, -14 * bow + 10 * air)
        for n in SPIES:                                                               # each joins in a little later, and at the end they all ask: well?
            x, z = self.ahead[f"eye.spy{n}"]
            mine = hold(t, 1.25 + 0.14 * n, 1.45 + 0.14 * n, 3.28, 3.34)
            pose.turn(f"eye.spy{n}", z=x * (note + still) + 11 * mine * wave(t, 0.11, 0.31 * n),
                      x=(z - 10 * note) * (note + still) + 11 * mine * wave(t, 0.13, 0.23 * n))
            pose.scale(f"eye.spy{n}", 1 + 0.14 * mine * (0.6 + 0.4 * wave(t, 0.1, 0.4 * n)))
        self.rattle(pose, t, 2.6 * loud)
        sneaky = hold(t, 2.25, 2.33, 2.85, 2.95)                                      # one eye has to see how the guest takes it
        self.shut_up(pose, hold(t, 0.55, 0.85, 3.34, 3.42), ("lid.R",))
        self.shut_up(pose, hold(t, 0.55, 0.85, 3.34, 3.42) * (1 - 1.15 * sneaky), ("lid.L",))
        self.shut_up(pose, 0.8 * hold(t, 0.60, 0.9, 1.6, 1.7), ("lid.W",))
        pose.turn("eye.L", z=26 * hold(t, 2.40, 2.44, 2.60, 2.64) - 10 * hold(t, 2.64, 2.68, 2.85, 2.9))
        pose.turn("eye.W", z=9 * loud * wave(t, 0.12), x=9 * loud * wave(t, 0.15))
        for n in ("eye.R", "eye.L", "eye.W"):                                         # "well?"
            pose.turn(n, z=self.ahead[n][0] * still, x=self.ahead[n][1] * still)
        for i, size in zip(LICK, (3, 20, 34, 44)):                                    # the tongue stands out straight and flutters
            pose.turn(f"tongue{i}", x=-size * (0.85 * note + 0.25 * air) + 0.34 * size * loud * wave(t, 0.19, -0.2 * i), y=-0.35 * size * note)
        for i, size in zip(END, (30, 24, 12, 8)):                                     # and so does the boa
            pose.turn(f"boa{i}", y=size * note + 3.0 * i * loud * wave(t, 0.18, -0.2 * i) + 0.3 * size * still, x=-10 * bow)
        for i in COILS:
            pose.move(f"coil{i}", z=0.006 * loud * wave(t, 0.15, 0.3 * i), y=-0.010 * note)
        self.throb(pose, 0, 8, 0.0, 1.0 * air + 0.7 * note + 0.25 * loud * shake)
        behind = hold(t, 4.34, 4.42, 4.98, 5.10)                                      # the audience is seen during the bow too
        self.peek(pose, behind * (1 - blink(t, 4.68)), 0.0, 34 * behind)
        self.arm(pose, ".R", -10 * air + 30 * note + 8 * bow, 34 * note + 20 * bow + 2 * loud * shake, 24 * note + 30 * bow, 10 * note - 26 * bow)
        self.arm(pose, ".L", -12 * air + 34 * note + 4 * bow, 30 * note + 24 * bow - 2 * loud * shake, -36 * note + 20 * bow, 10 * note - 30 * bow)
        self.claws(pose, t, 1.0, 0.0, 50 * air - 16 * note + 30 * still, 8 * note + 3 * loud * shake)
        for name, size in (("hem.R", 9), ("hem.L", -12)):
            pose.turn(name, y=size * note + 1.5 * loud * shake, x=-20 * bow)
        for name, size in (("forelock", 6), ("braid", -6), ("lock", -5), ("feeler", 12)):
            count = sum(n.startswith(name) for n in self.bones)
            for i in range(1, count + 1):
                pose.turn(f"{name}{i}", y=-size * 0.5 * note + 0.5 * i * loud * wave(t, 0.16, 0.2 * i), x=(10 if name == "feeler" else 4) * i * bow)
        self.stand(pose)
        self.sweep(pose)


def clips(who):
    her = Platessa(who)
    return {**her.clips(), "greet": Clip(3.4, her.greet, False), "trick": Clip(5.8, her.trick, False)}
