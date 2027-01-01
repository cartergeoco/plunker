"""Dribblings, the people of Swelter: three suns, no shade, and everybody melts a little, all the time.
A soft candle without legs that runs out into its own puddle, with long dripping arms and a face that slides down on its left side.

    who = Dribbling(height=1.35, face=0.9)       # all numbers are explained in __init__
    who.skin(angle, z, lift)                     # a point on the body at a height: angle 0 in front, 90 to its left
    who.on(u, v, lift)                           # a point on the face: u metres to its left and v metres up from the middle of the face
    who.lip(t, up, lift)                         # a point on the edge of the mouth: t from -1 (its right corner) to 1, up=1 upper lip, -1 lower
    who.add(...); who.bones.update(...); who.finish("dribbling_somebody")

The face is a Piece of its own, a thick slab of wax that lies on the body and can slide on it.
"""
import bmesh

import creature
from creature import *

creature.COARSE = max(creature.COARSE, 1.2)                                       # real builds need 4.5 GB instead of 7, and nobody sees a difference

PISTACHIO, MINT, LIME, RASPBERRY, BUTTER = "#8ed03c", "#3f9148", "#d2dc2a", "#d11c58", "#f4e26a"      # toxic, swamp, acid, sore, pus
SIDES = (".R", ".L")
FACES = {"face": 5000, "body": 4000, "arm": 1500, "lid": 320, "eye": 260, "tongue": 160, "teeth": 560}      # four-sided ones; lid, eye: for 8 cm


def few_charts(me, limit=62, crumbs=16, bend=0.72):
    """Pieces of the texture layout that have less than so many faces join the neighbour with the longest common border. Folds, warts and drips
    would otherwise make thousands of tiny pieces, and the gaps between them eat up the whole texture.
    bend: 1 joins only what is flat together, 0.64 half a tube. What bends further is squeezed when it is laid flat, and looks smeared."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    chart, least, middle = [-1] * len(bm.faces), math.cos(math.radians(limit)), {}
    for seed in sorted(bm.faces, key=lambda f: -f.calc_area()):
        if chart[seed.index] >= 0:
            continue
        chart[seed.index], stack, mine = seed.index, [seed], [seed]
        while stack:
            for e in stack.pop().edges:
                for f in e.link_faces:
                    if chart[f.index] < 0 and f.normal.dot(seed.normal) > least:
                        chart[f.index] = seed.index
                        stack.append(f)
                        mine.append(f)
        middle[seed.index] = [len(mine), sum((f.normal * f.calc_area() for f in mine), Vector()), {}, sum(f.calc_area() for f in mine)]
    for e in bm.edges:
        sides = {chart[f.index] for f in e.link_faces}
        if len(sides) == 2:
            a, b = sides
            for one, other in ((a, b), (b, a)):
                middle[one][2][other] = middle[one][2].get(other, 0) + e.calc_length()
    now = {c: c for c in middle}

    def home(c):
        while now[c] != c:
            c = now[c]
        return c
    for c in sorted(middle, key=lambda c: middle[c][0]):
        c = home(c)
        size, way, border, skin = middle[c]
        if size >= crumbs:
            continue
        near_ = {}
        for other, long in border.items():
            other = home(other)
            if other != c and (way + middle[other][1]).length >= bend * (skin + middle[other][3]):
                near_[other] = near_.get(other, 0) + long
        if near_:
            best = max(near_, key=near_.get)
            now[c] = best
            middle[best][0] += size
            middle[best][1] += way
            middle[best][3] += skin
            for other, long in border.items():
                middle[best][2][other] = middle[best][2].get(other, 0) + long
    chart = [home(c) for c in chart]
    for e in bm.edges:
        e.seam = len({chart[f.index] for f in e.link_faces}) != 1
    bm.to_mesh(me)
    bm.free()
    return len(set(chart))


kit._mark_charts = few_charts


def wax(name, tone=PISTACHIO, light="#d9ee6a", dark="#1d5226", flush=RASPBERRY, stripes=MINT, belly=LIME, tips=BUTTER, spots=None, spot_size=0.03, rough=0.24,
        dab=15, contrast=1.5, pores=0.0005, vein="#7c1744", veins=0.5):
    """The wet, sick skin of all Dribblings, with dark creases, blotches and veins. Masks: "stripes" goes over to swamp green, "belly" to acid yellow,
    "tips" to pus, "flush" is sore raspberry, "spots", "line" and "deep" darken, "wet" shines."""
    s = Shader(name)
    broad, fine = s.dabs(dab, (0.45, 1, 1), 0.3), s.dabs(dab * 2.4, (0.45, 1, 1), 0.25)
    mottle = s.noise(dab * 0.22, 3, 0.55)
    up = s.node("ShaderNodeSeparateXYZ", [s.node("ShaderNodeNewGeometry", output="Normal")], output=2) * 0.5 + 0.5
    tone_ = (broad * 0.34 + fine * 0.2 + mottle * 0.6 - 0.53) * contrast + 0.5 + (up - 0.5) * 0.36

    def shades(base, bright, deep):
        c = s.mix(rgb(deep), rgb(base), tone_.step(-0.15, 0.55))
        return s.mix(c, rgb(bright), tone_.step(0.50, 1.15) * 0.75)
    c = shades(tone, light, dark)
    ragged = (broad - 0.5) * 0.35 + (mottle - 0.5) * 0.3
    for key, other in (("belly", belly), ("stripes", stripes), ("tips", tips)):
        if other:
            c = s.mix(c, shades(other, shift(other, 0.3), shift(other, -0.5)), (s.mask(key) + ragged * s.mask(key).step(0.02, 0.3)).step(0.35, 0.65))
    c = s.mix(c, rgb(shift(dark, -0.1)), s.noise(6.5, 3, 0.6, distort=0.8).step(0.56, 0.70) * 0.42)                     # blotches
    wander = s.noise(8.0, 5, 0.58, distort=2.4)
    c = s.mix(c, rgb(vein), (1 - (wander - 0.5).step(0.0, 0.017) - (0.5 - wander).step(0.0, 0.017)).step(0.0, 1.0) * mottle.step(0.35, 0.6) * veins)
    c = s.mix(c, rgb(flush), s.mask("flush") * (mottle * 0.7 + 0.5))
    if spots:
        cell = s.cells(1 / spot_size) + (s.noise(3 / spot_size, 2) - 0.5) * 0.25
        c = s.mix(c, rgb(spots), cell.step(0.34, 0.24) * s.mask("spots"))
    hollow = s.cavity()
    c = s.mix(c, s.mix(rgb(shift(dark, -0.45)), rgb(shift(flush, -0.6)), 0.4), hollow * 0.88)
    c = s.mix(c, rgb(shift(dark, -0.5)), s.mask("line") * 0.8)
    c = s.mix(c, rgb(shift(shift(flush, -0.6), -0.3)), s.mask("deep") * 0.88)
    return s.done(c, rough=fine * 0.12 + rough - 0.06 + hollow * 0.12 - s.mask("wet") * 0.18, height=broad * 0.5 + s.cells(900) * 0.5, depth=pores)


_clean_eye = eye


def eye(name, centre, radius, white="#e9da86", iris="#ee7d1c", vein="#b8152f", look=(0, -1, 0), iris_size=20.0, pupil_size=8.5, slit=2.8,
        parent="face", faces=None):
    """eye() of creature.py, but yellowish, bloodshot up to the iris, and with the pupil of a goat (slit=1 is a round one)."""
    faces = faces or max(70, round(FACES["eye"] * min(radius / 0.08, 1.4) ** 1.2))
    pieces, bones = _clean_eye(name, centre, radius, white, iris, vein, look, iris_size, pupil_size, slit, parent, faces)
    piece, way = pieces[0], np.array(V(look).normalized(), "f4")
    q = piece._points - np.array(V(centre), "f4")
    angle = np.degrees(np.arccos(np.clip(q @ way / np.maximum(np.linalg.norm(q, axis=1), 1e-6), -1, 1)))
    piece._write("sore", smoothstep(iris_size + 1.0, 80.0, angle))
    piece._write("rim", 1 - smoothstep(iris_size + 1.5, iris_size + 4.0, angle))
    piece._write("glow_", 1 - smoothstep(pupil_size * 0.8, iris_size * 0.95, angle))
    s = Shader("Sore" + name)
    sore, tangle = s.mask("sore"), s.noise(1.9 / radius, 5, 0.62, distort=3.0)
    line = 1 - (tangle - 0.5).step(0.0, 0.034) - (0.5 - tangle).step(0.0, 0.034)
    c = s.mix(rgb(white), rgb(shift(vein, 0.2)), sore.step(0.10, 1.0) * 0.8)
    c = s.mix(c, rgb(vein), line.step(0.0, 1.0) * sore.step(0.004, 0.16) * 0.92)
    c = s.mix(c, rgb(shift(iris, -0.75)), s.mask("rim") * 0.9)
    c = s.mix(c, s.mix(rgb(shift(iris, -0.25)), rgb("#ffd24a"), s.mask("glow_")), s.mask("iris"))
    c = s.mix(c, rgb("#070506"), s.mask("pupil"))
    piece.high.data.materials[0] = s.done(c, rough=0.06 + sore * 0.05)
    return pieces, bones


def run(points, thick=0.011, drop=0.022, neck=0.8):
    """A run of wax along points, with a fat drop at its end: a shape for Clay.add()."""
    line = curve([p[:3] for p in points], 5)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    long = max(float(far[-1]), 1e-4)
    swell = min(0.45, drop * 2.2 / long)                                        # how much of it is drop
    at = np.concatenate([np.linspace(0, 1 - swell, 7), 1 - swell * np.array((0.72, 0.45, 0.22, 0.0))])
    places = np.stack([np.interp(at * long, far, line[:, i]) for i in range(3)], 1)
    size = np.concatenate([thick * np.linspace(0.75, 1.0, 6), [thick * neck], thick * neck + (drop - thick * neck) * np.array((0.30, 0.72, 0.96, 1.0))])
    return rope(np.concatenate([places, size[:, None]], 1), 0, 2)


class Loose(Clay):
    """Clay for many small things that do not touch each other: none of them is dropped."""

    def mesh(self, name, smooth=0, biggest=False):
        return super().mesh(name, smooth, False)


class Dribbling(Being):
    backdrop = "#d98f5f"

    def __init__(self, height=1.35, puddle=0.6, girth=1.0, lean=(0.05, -0.03), face=0.90, slide=0.20, tilt=25, eyes=(0.075, 0.092), lids=(0.3, 0.5),
                 drips=30, melted=0.4, tone=PISTACHIO, seed=1, arms=True, look_up=58, mouth=0.34, gape=0.046, smile=0.0, smirk=0.0, nose=0.0, teeth=11,
                 missing=(), shoulders=((-84, 0.60), (80, 0.49)), hands=(None, None), arm_paths=None, hand_pose=None, hand_size=1.2, face_size=None,
                 iris="#e8782a", look=(0.0, 0.0),
                 lid_lean=(0.12, -0.25), oval=1.0, hunch=0.05, swell=0.10, sores=0, skin=None, faces=None, more=None):
        """height of the body, puddle: how far it reaches, girth: 0.7 thin, 1.3 fat. melted: 0 a firm new candle, 1 nearly a puddle.
        face: height of the middle of the face. Below a height of 0.8 it lies on top and looks up by look_up degrees.
        slide: how much lower the left eye sits. tilt, mouth, gape, smile: lean, width, half the opening and bend of the mouth.
        smirk: above 0 lifts its left corner, below 0 the right one.
        eyes, lids: radius and open height (-1 shut, 1 open) of the right and the left one. lid_lean: how the lids lean. look: degrees to its left and up.
        nose: its radius, 0 is none. teeth: how many pegs of hard wax hang in the mouth. missing=(".L",): an empty socket.
        shoulders: (angle, share of the height) of both arms. hands: where the wrists are, or None.
        arm_paths={".L": [(x, y, z), ... or (x, y, z, radius)]}: a way of its own from the shoulder to the wrist.
        hand_pose={".L": "bowl"}: "hang", "flat" (palm down on the puddle), "bowl" (palm up, round a ball of 0.085), "grip", or (way of the fingers, way of
        the palm, how bent from 0 to 1). hand_size: 1 is small. face_size: scale of everything in the face, by itself it follows the body.
        oval: above 1 the puddle is wider to the sides than to the front.
        hunch: how far the head hangs ahead of the body. swell: how much thicker the head is than it was, above a thinner neck.
        sores: how many holes have melted into the body, with strings across them. The first one has grown teeth of its own.
        faces: how many the game gets: a factor for all, or {"face": 5000, "body": 4000, "arm": 1500, "lid": 320, "eye": 260, "tongue": 160, "teeth": 560}.
        more: a function of the Dribbling that runs when all clays are ready and before the Pieces are made, to add to who.clays, who.masks and who.covers."""
        super().__init__()
        self.height, self.puddle, self.girth, self.melted, self.seed, self.tilt = height, puddle, girth, melted, seed, tilt
        self.rng = np.random.default_rng(seed * 101)
        self.lean, self.flat = lean, height < 0.8
        self._hunch, self._swell, self._head = (0.0, 0.0, 0.5) if self.flat else (hunch, swell, face / height)
        fat = girth * (1.35 / height) ** 0.5
        self.base = min(fat * (0.245 + 0.21 * melted), puddle * 0.80)
        self.mid, self.top = fat * (0.205 + 0.075 * melted), fat * (0.165 + 0.02 * melted)
        self.top = min(self.top, height * 0.62)
        self.wax = self.skin_mat = self.lid_mat = skin or wax("Wax", tone)
        self.teeth_mat = flesh("Teeth", "#d9c265", light="#f6ecb0", dark="#6b4a1a", flush="#8c5a24", rough=0.16, dab=60, contrast=1.6, pores=0.0001)
        self.faces = {**FACES, **faces} if isinstance(faces, dict) else {key: round(n * (faces or 1)) for key, n in FACES.items()}
        self.covers, self.oval, self.hands = [], oval, {}                          # covers: (clay, depth) of clothes that hide the skin below
        self.runs, self.ends = [], []                                            # lines of the drips and their drops, for the colours
        self._rolls = []                                                         # where the wax has slid down onto itself: half rings and bags
        for i in range(round(2 + 6 * melted) if not self.flat else 3):
            share_, ring_ = 0.14 + 0.46 * ((i * 0.382 + self.rng.random() * 0.15) % 1), i % 2 == 0
            tall = height * self.rng.uniform(0.060, 0.095) * (1.0 if ring_ else 1.35)
            self._rolls.append((height * share_, tall, min((0.022 + 0.034 * melted) * self.rng.uniform(0.75, 1.3), tall * 0.62),
                                self.rng.uniform(0.02, 0.06) * min(height, 1.3),
                                i * 2.4 + self.rng.uniform(0, 1.0), self.rng.uniform(1.1, 1.7) if ring_ else self.rng.uniform(0.55, 0.8)))
        self.hand_size, self._face_size = hand_size, face_size
        self._waves = self.rng.uniform(0, math.tau, 9)
        self._find_face(face, look_up)
        self._shoulders = []
        for side, (a, share_) in zip(SIDES, shoulders):
            if arms and side not in (arm_paths or {}):
                z = height * share_
                way = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
                self._shoulders.append(V((*self.axis(z), z)) + way * (float(self.radius(z)) - 0.030))
            elif arms:
                self._shoulders.append(V(arm_paths[side][0][:3]))
        self._count_sores = sores
        self._body(drips)
        self._smirk = smirk
        self._features([e or (0.075, 0.092)[i] for i, e in enumerate(eyes)], slide, tilt, mouth, gape, smile, nose,
                       tuple(missing) + tuple(s for s, e in zip(SIDES, eyes) if not e))
        self._set_bones()
        made = self._arms(shoulders, hands, arm_paths or {}, hand_pose or {}) if arms else []
        self.masks = self._colours()
        if more:
            more(self)
        self._pieces(lids, look, lid_lean, iris, teeth)
        self.add(*[self._arm_piece(side, *parts) for side, parts in made])

    # ------------------------------------------------------------- the shape

    def axis(self, z):
        """The middle of the body at a height."""
        s = np.clip(z / self.height, 0, 1)
        soft = 0.25 + self.melted
        return (self.lean[0] * 1.5 * s + 0.030 * soft * np.sin(s * 5.5 + self._waves[0]) * s,
                self.lean[1] * 1.5 * s + 0.020 * soft * np.sin(s * 4.5 + self._waves[1]) * s
                + self._hunch * (0.55 * np.sin(np.pi * np.clip(s / 0.72, 0, 1)) - 1.1 * smoothstep(0.34, 1.0, s)))

    def radius(self, z):
        s = np.clip(z / self.height, 0, 1)
        head, neck = self._head, self._head - 0.33
        swollen = 1 + self._swell * (np.exp(-((s - head - 0.02) / 0.19) ** 2) - 0.95 * smoothstep(0.12, 0.34, neck) * np.exp(-((s - neck) / 0.10) ** 2))
        return swollen * np.interp(s, (0, 0.11, 0.30, 0.50, 0.72, 1.0), (self.base * 1.04, self.base, (self.base + self.mid) * 0.49, self.mid,
                                                                       self.mid * 0.45 + self.top * 0.55, self.top))

    def trunk(self, x, y, z):
        """Distance to the bare body, without drips."""
        zz = np.asarray(z, "f4")
        ax, ay = self.axis(zz)
        dx, dy = x - ax, y - ay
        rho = np.sqrt(dx * dx + dy * dy)
        angle = np.arctan2(dx, -dy)
        w, soft = self._waves, 0.35 + self.melted
        r = self.radius(zz) * (1 + 0.045 * soft * np.sin(angle + zz * 4 + w[2]) + 0.035 * soft * np.sin(2 * angle - zz * 6 + w[3])
                               + 0.022 * soft * np.sin(3 * angle + zz * 9 + w[4]))
        for z0, tall, out, tip, turn_, *wide in self._rolls:
            off = (angle - turn_ + math.pi) % math.tau - math.pi
            u = np.clip((z0 + tall - tip * np.cos(off) + 0.012 * np.sin(3 * angle + turn_) - zz) / (2 * tall), 0, 1)
            r = r + out * np.exp(-(off / (wide[0] if wide else 9)) ** 2) * u ** 1.1 * np.sqrt(1 - u ** 7)
        high = self.height - self.top
        tube = np.maximum((rho - r) * 0.92, zz - high)
        tx, ty = self.axis(np.float32(high))
        dome = np.sqrt((x - tx) ** 2 + (y - ty) ** 2 + (zz - high) ** 2) - self.top * (1 + 0.04 * soft * np.sin(angle * 2 + w[5]))
        return sculpt._melt(tube, dome, 0.05)

    def _shore(self, angle):
        """How far the puddle reaches at an angle."""
        w = self._waves
        edge = 0.845 + 0.085 * np.sin(2 * angle + w[6]) + 0.075 * np.sin(3 * angle + w[7]) + 0.05 * np.sin(5 * angle + w[8])
        return self.puddle * np.sqrt((np.sin(angle) * self.oval ** 0.5) ** 2 + (np.cos(angle) / self.oval ** 0.5) ** 2) * edge

    def _body(self, drips):
        H, wide = self.height, self.oval ** 0.5
        rx, ry = self.puddle * 1.06 * wide + 0.02, self.puddle * 1.06 / wide + 0.02
        size = max(0.0036, (4 * rx * ry * (H + 0.06) / 10e6) ** (1 / 3))
        body = Clay((-rx, -ry, -0.012), (rx, ry, H + 0.045), size)
        x, y, z = body.grid()
        bare = self.trunk(x, y, z)
        angle = np.arctan2(x, -y)
        rho = np.sqrt(x * x + y * y)
        cap = H - self.top * 1.25 + 0.05 * np.sin(3 * angle + self._waves[2]) + 0.03 * np.sin(5 * angle + self._waves[3])
        over = np.clip((z - cap) / 0.022, 0, 1)                                  # a thicker layer that has run over the top, like icing
        bare = bare - 0.020 * np.sqrt(1 - (1 - over) ** 2)
        edge = self._shore(angle) - rho                                          # the puddle
        rim = 0.034 + 0.012 * np.sin(4 * angle + 1)
        tall = rim * (0.62 + 0.38 * np.exp(-((edge - 0.045) / 0.030) ** 2)) + 0.0035 * np.sin(edge * 75) * smoothstep(0.05, 0.10, edge)
        r = 0.026
        a, b = -edge + r, np.abs(z) - tall + r * 0.8
        pool = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
        body.d = sculpt._melt(bare, pool, 0.05 + 0.13 * self.melted).astype("f4")
        del bare, pool, a, b, over, cap, rho, angle, edge, tall
        self.clays["body"] = body
        self.at["crown"] = V((*self.axis(H), H))
        self.at["puddle"] = V((0, 0, 0.03))
        rng, lines = self.rng, []
        flows = 5 + round(3 * self.melted)
        for i in range(flows):                                                   # broad flows from the body out into the puddle
            a = 360 * (i + rng.uniform(0.1, 0.7)) / flows - 160
            far = float(self._shore(math.radians(a))) * rng.uniform(0.78, 0.93)
            start = self.skin(a, H * rng.uniform(0.20, 0.34), -0.012)
            foot = self.skin(a, 0.10, 0.0)
            way = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
            lines.append(([tuple(start), tuple(foot), tuple(way * (foot.xy.length * 0.45 + far * 0.55) + V((0, 0, 0.034))),
                           tuple(way * far + V((0, 0, 0.022)))],
                          rng.uniform(0.020, 0.030), rng.uniform(0.034, 0.046), 0.03))
        for root_ in self._shoulders:                                            # a soft lump where each arm grows out
            body.add(ball(root_, 0.078 * (0.6 + 0.4 * self.girth)), 0.05)
        for i in range(drips):                                                   # runs all round, most from the icing on top
            a = (i * 137.5 + rng.uniform(-14, 14) + 40) % 360 - 180
            if rng.random() < 0.66:
                start = H - self.top * rng.uniform(0.85, 1.5)
                long = H * rng.uniform(0.07, 0.42)
            else:
                start = H * rng.uniform(0.25, 0.60)
                long = H * rng.uniform(0.06, 0.22)
            stop = max(start - long, 0.07)
            drift = rng.uniform(-9, 9)
            thick = (rng.uniform(0.010, 0.017) if i % 4 else rng.uniform(0.022, 0.030)) * (0.6 + 0.4 * self.girth)
            line = [tuple(self.skin(a + drift * t + 3 * math.sin(7 * t + i), start + (stop - start) * t, thick * (0.15 + 0.55 * t * t)))
                    for t in np.linspace(0, 1, 7)]
            lines.append((line, thick, thick * rng.uniform(1.55, 2.1), thick * 0.9))
        for line, thick, drop, melt in lines:
            body.add(run(line, thick, drop), melt)
            self.runs.append((line, thick))
            self.ends.append((line[-1], drop))
        body.uneven(9, 0.006, self.seed)
        body.folds(19, 0.0035, self.seed + 2, (1, 1, 0.16), 0.35, lambda x, y, z: smoothstep(0.05, 0.25, z / H))
        for i in range(18):                                                      # it simmers
            a, far = rng.uniform(0, math.tau), rng.uniform(0.62, 0.93)
            far *= float(self._shore(a))
            r = rng.uniform(0.007, 0.021)
            p = np.array((math.sin(a) * far, -math.cos(a) * far, 0.0), "f4")
            z = float(np.interp(0.0, body.distance(p + np.linspace(0.0, 0.09, 40)[:, None] * np.array((0, 0, 1), "f4")), np.linspace(0.0, 0.09, 40)))
            body.add(ball((p[0], p[1], z + r * 0.10), (r, r, r * 0.85)), r * 0.22)
        self.sores = []
        for i in range(self._count_sores):
            a, share_ = ((36, 0.31), (-64, 0.42), (118, 0.55), (-142, 0.60), (168, 0.33))[i % 5]
            r = (0.050 if i == 0 else rng.uniform(0.030, 0.042)) * (0.55 + 0.45 * self.girth)
            c, rise = self.skin(a, H * share_), V((0, 0, 1))
            n = outward(body, c)
            side = n.cross(rise).normalized()
            body.add(ball(c - n * r * 0.6 - rise * r * 0.4, (r * 1.45, r * 1.45, r * 2.0)), 0.03)              # swollen all round
            c = V(skin_point(body, c - n * 0.1, c)) - n * 0.004
            for high, wide, size in ((0.0, 0.0, 1.0), (-0.95, 0.15, 0.85), (0.85, -0.12, 0.55)):
                body.cut(ball(c + rise * high * r + side * wide * r - n * r * 0.05, r * size), 0.012)
            for q in (-0.50, 0.12, 0.62)[:3 if i else 2]:
                top, low_ = c + rise * r * 1.35 + side * q * r * 0.7, c - rise * r * 1.75 + side * (q * 0.9 + 0.15) * r
                body.add(rope([(*top, 0.011), (*(top.lerp(low_, 0.35) + n * r * 0.06), 0.0048),
                               (*(top.lerp(low_, 0.7) + n * r * 0.02), 0.0042), (*low_, 0.012)], 0, 3), 0.010)
            self.sores.append((c - rise * r * 0.1, r, n, side))
        patch = lambda p: smoothstep(0.10, 0.45, noise(p[:, 0], p[:, 1], p[:, 2], 7.0, self.seed + 40)) * smoothstep(0.10, 0.25, p[:, 2] / H)
        spots = scatter(body, 75, self.seed + 41, patch, 0.020)
        body.warts(spots, (0.004, 0.0135), self.seed + 42, 0.45)
        self.blisters = [(tuple(p), 0.020) for p in spots[::3]]
        body.cut(half_space((0, 0, 0), (0, 0, 1)), 0.004)

    def skin(self, angle, z, lift=0.0):
        """The point on the body at a height; angle 0 is in front, 90 to its left."""
        a = math.radians(angle)
        start = np.array((*self.axis(z), z), "f4")
        return V(skin_point(self._solid(), start, start + np.array((math.sin(a), -math.cos(a), 0), "f4"), lift, 1.2))

    def _solid(self):
        return [self.clays[k] for k in ("body", "face") if k in self.clays]

    # -------------------------------------------------------------- the face

    def _find_face(self, height, look_up):
        """Where the middle of the face lies and which way it looks."""
        up = math.radians(look_up if self.flat else 2.0)
        self.out, self.up, self.across = V((0, -math.cos(up), math.sin(up))), V((0, math.sin(up), math.cos(up))), V((1, 0, 0))
        probe = np.linspace(0, 1.0, 600, dtype="f4")
        z = height
        for _ in range(12):
            start = V((*self.axis(max(z, 0.02)), max(z, 0.02)))
            ray = np.array(start, "f4") + np.array(self.out, "f4") * probe[:, None]
            d = self.trunk(ray[:, 0], ray[:, 1], ray[:, 2])
            far = float(probe[len(probe) - 1 - int(np.argmax(d[::-1] < 0))])
            z = height - far * self.out.z
        self.inner, self.round = V((*self.axis(max(z, 0.02)), max(z, 0.02))), far + 0.03
        self.size = self._face_size or min(max(self.round / 0.235, 0.74), 1.15)  # everything in the face grows with the body
        self.middle = self.inner + self.out * far

    def _where(self, x, y, z):
        """u and v of points."""
        x, y, z = x - self.inner.x, y - self.inner.y, z - self.inner.z
        b, c = y * self.up.y + z * self.up.z, y * self.out.y + z * self.out.z
        u = np.arctan2(x, c) * self.round
        return u, (np.arctan2(b, np.sqrt(x * x + c * c)) * self.round if self.flat else b)

    def _ray(self, u, v):
        a = u / self.round
        if self.flat:
            b = v / self.round
            return self.inner, (self.across * math.sin(a) + self.out * math.cos(a)) * math.cos(b) + self.up * math.sin(b)
        return self.inner + self.up * v, self.across * math.sin(a) + self.out * math.cos(a)

    def on(self, u, v, lift=0.0):
        """A point on the face: u metres to its left and v metres up from the middle."""
        start, way = self._ray(u, v)
        p = V(skin_point(self._solid(), start, start + way, 0.0, 1.0))
        if (p - start).length > 0.98:                                            # right through the open mouth: where the skin would be
            p = start + way * self.round
        return p + way * lift

    def way(self, u, v):
        """The direction away from the face at u and v."""
        return self._ray(u, v)[1].normalized()

    def _slab(self, x, y, z):
        """Distance to the slab of wax that the face is made in."""
        u, v = self._where(x, y, z)
        k = self.size
        v0 = (v + 0.075 * k) / (0.345 * k)                                       # -1 at its lower edge, 1 at the upper one
        u0 = (u - 0.030 * k * (1 - v0)) / (k * (0.205 + 0.020 * np.cos(v0 * 3 + 0.5)))
        e = np.sqrt(u0 * u0 + v0 * v0) + 0.055 * np.sin(u * 31 / k + 1) * np.sin(v * 24 / k) + 0.03 * np.sin(u * 57 / k)
        thick = (0.040 - 0.016 * v0) * k * np.sqrt(np.clip(1 - np.clip(e, 0, 1) ** 3.0, 0, 1))
        bare = self.trunk(x, y, z)
        return np.maximum(sculpt._melt(bare - thick, bare - 0.004, 0.0), np.maximum((e - 1.0) * 0.2 * k, -(bare + 0.16)))

    def _features(self, eyes, slide, tilt, mouth, gape, smile, nose, missing):
        k = self.size
        self.eyes, self.missing = {}, missing
        places = {".R": (-0.088 * k, 0.15 * k), ".L": (0.094 * k, 0.15 * k - slide)}
        reach = 0.30 * k + 0.06
        corners = np.array([self.middle + self.across * (a * reach) + self.up * (b * reach * (1.0 if b > 0 else 1.36)) + self.out * c
                            for a in (-1, 1) for b in (-1, 1) for c in ((-0.40 * k, 0.24 * k) if self.flat else (-0.24 * k, 0.17 * k))])
        face = Clay(corners.min(0), corners.max(0), 0.0030)
        x, y, z = face.grid()
        face.d = np.broadcast_to(self._slab(x, y, z), face.count).astype("f4").copy()
        self.clays["face"] = face
        vm = -0.205 * k
        lean, half = math.tan(math.radians(tilt)), mouth * k / 2
        gape *= k

        def line(t):
            """The middle line of the mouth."""
            u = t * half
            bow = (smile + abs(self._smirk) * (t * self._smirk > 0)) * 0.06 * k * t * t
            return 0.005 * k + u, vm - lean * u + bow - 0.022 * k * max(0.0, t - 0.55) ** 1.5 * 4

        def opening(t):
            return gape * math.sqrt(max(0.0, 1 - abs(t) ** 2.4)) * (1 + 0.30 * t) + 0.0015
        self._mouth_line, self._opening = line, opening
        # lumps: cheeks, brows, the second chin on its way down
        face.add(ball(self.on(0.125 * k, vm + 0.015 * k, -0.02 * k), (0.060 * k, 0.050 * k, 0.075 * k)), 0.05 * k)
        face.add(ball(self.on(-0.115 * k, vm + 0.075 * k, -0.02 * k), (0.055 * k, 0.050 * k, 0.065 * k)), 0.05 * k)
        chin = [(-0.150, 0.010), (-0.090, -0.075), (0.000, -0.125), (0.085, -0.150), (0.150, -0.120), (0.185, -0.060)]
        points = [(*self.on(u * k, vm + v * k, -0.008 * k), (0.030 + 0.016 * smoothstep(0.16, 0.0, abs(u - 0.04))) * k) for u, v in chin]
        face.add(rope(points, 0, 4), 0.022 * k)
        self.at["chin"] = self.on(0.06 * k, vm - 0.155 * k)
        if nose:
            tip = self.on(0.018 * k, vm + 0.115 * k, 0)
            face.add(limb(self.on(-0.012 * k, vm + 0.20 * k, -nose * 0.5), nose * 0.55, tip + self.out * nose * 0.55, nose), nose * 0.7)
            for s in (-1, 1):
                face.cut(ball(tip + self.out * nose * 1.15 + self.across * s * nose * 0.42 - self.up * nose * 0.75, nose * 0.26), nose * 0.25)
            self.at["nose"] = tip + self.out * nose
        # sockets and bags. The left eye has come down and left a track behind.
        wrinkles, self.socket_lines = [], []
        for side, r in zip(SIDES, eyes):
            u, v = places[side]
            way, skin_ = self.way(u, v), self.on(u, v)
            c = skin_ + way * r * 0.10
            self.eyes[side] = (c, r, way)
            self.at["eye" + side] = c
        if slide > 0.05:
            c, r, way = self.eyes[".L"]
            u, v = places[".L"]
            track = [self.on(u - 0.014 * k * q, v + r * 0.5 + (slide - r * 0.3) * q, r * (0.50 + 0.28 * q * q)) for q in np.linspace(0, 1, 6)]
            face.cut(rope([(*p, r * 0.72) for p in track], 0, 3), 0.045 * k)
        for side, (c, r, way) in self.eyes.items():
            s = -1 if side == ".R" else 1
            u, v = places[side]
            face.add(ball(c - way * r * 0.46, r * 1.16), 0.030 * k)
            for n, (drop, thick) in enumerate(((0.12, 0.20), (0.48, 0.18), (0.92, 0.14))):    # bags that were pulled down
                arc_ = []
                for a in np.linspace(math.pi + 0.30, math.tau - 0.30, 9):
                    du, dv = math.cos(a) * r * (1.10 - 0.10 * n), math.sin(a) * r * (1.06 + drop * 0.95) - r * drop * 0.10
                    arc_.append((*self.on(u + du, v + dv, r * (0.05 - 0.05 * n)), r * thick * (0.55 + 0.45 * abs(math.sin(a)))))
                face.add(rope(arc_, 0, 3), r * 0.11)
                wrinkles.append([p[:3] for p in arc_])
            brow = [(*self.on(u + math.cos(a) * r * 1.16, v + math.sin(a) * r * 1.26 + s * math.cos(a) * r * -0.22, r * 0.06),
                     r * 0.23 * (0.6 + 0.4 * math.sin(a)))
                    for a in np.linspace(0.35, math.pi - 0.35, 8)]
            face.add(rope(brow, 0, 3), r * 0.20)
        # lips and the hole between them
        self.lips = {}
        for up, fat in ((1, 0.0165), (-1, 0.0245)):
            lip = []
            for t in np.linspace(-1.02, 1.02, 15):
                u, v = line(t)
                size = fat * k * (0.60 + 0.40 * math.sqrt(max(0.0, 1 - abs(t) ** 3))) * (1 + (0.28 * t if up < 0 else 0.10 * t))
                lip.append((*self.on(u, v + up * (opening(t) + size * 0.72), size * (0.10 if up > 0 else 0.26)), size))
            self.lips[up] = lip
        for up in (1, -1):
            face.add(rope(self.lips[up], 0, 3), 0.014 * k)
        holes, grow = [], 0.007
        for t in np.linspace(-1, 1, 34):
            u, v = line(t)
            h = opening(t)
            front = self.on(u, v, 0.03 * k)
            deep = self.on(u * 0.62 + 0.002, line(t * 0.62)[1] - 0.006 * k, 0) - self.out * 0.088 * k * (1 - 0.35 * t * t)
            holes.append((front, h, deep, h * 0.55 + 0.014 * k * (1 - t * t)))
        inside = face.blank()
        for front, h, deep, back in holes:
            inside.add(limb(front, h, deep, back), 0.004)
        face.without(inside, 0, 0.007)
        for front, h, deep, back in holes:
            self.clays["body"].cut(limb(front, h + grow, deep, back + grow), 0)
        self.clays["mouth"] = inside
        u, v = line(0)
        self.at["mouth"] = self.on(u, v - opening(0) - 0.02 * k)
        # runs of wax from the lower lip, the bags and the edge of the slab
        own = []
        for t, long, thick in ((0.80, 0.17, 0.0125), (0.34, 0.085, 0.0100), (-0.42, 0.060, 0.0085), (0.60, 0.05, 0.008)):
            u, v = line(t)
            v -= opening(t) + 0.018 * k
            own.append(([self.on(u + 0.006 * math.sin(6 * q), v - long * k * q, thick * 0.35) for q in np.linspace(0, 1, 6)], thick * k, thick * 2.05 * k))
        for side, at, long, thick in ((".R", -0.35, 0.15, 0.0095), (".R", 0.45, 0.07, 0.008), (".L", -0.85, 0.11, 0.010)):
            c, r, way = self.eyes[side]
            u, v = places[side]
            u, v = u + at * r, v - r * 1.65
            own.append(([self.on(u + 0.005 * math.sin(5 * q + 1), v - long * k * q, thick * 0.35) for q in np.linspace(0, 1, 6)], thick * k, thick * 2.0 * k))
        for path, thick, drop in own:
            face.add(run(path, thick, drop), thick * 0.9)
            self.runs.append((path, thick))
            self.ends.append((path[-1], drop))
        face.uneven(12, 0.0045, self.seed + 5)
        face.folds(21, 0.0030, self.seed + 2, (1, 1, 0.25), 0.33)
        patch = lambda p: smoothstep(0.05, 0.40, noise(p[:, 0], p[:, 1], p[:, 2], 8.0, self.seed + 44)) * (self.trunk(*p.T) > 0)
        spots = scatter(face, 34, self.seed + 43, patch, 0.017)
        face.warts(spots, (0.003, 0.0095), self.seed + 45, 0.45)
        self.blisters += [(tuple(p), 0.014) for p in spots[::3]]
        for side, (c, r, way) in self.eyes.items():
            if side in missing:
                face.cut(ball(c + way * r * 0.35, r * 0.80), r * 0.25)
                face.cut(ball(c - way * r * 0.25, r * 0.62), r * 0.30)
            else:
                face.cut(ball(c, r + 0.002), 0.003)
                self.clays["body"].cut(ball(c, r + 0.008), 0)
        face.cut(half_space((0, 0, 0.010), (0, 0, 1)), 0.004)
        self._mouth = (vm, gape, holes)
        self.face = (tuple(self.middle - self.up * 0.06 * k), 0.68 * k)

    def _pieces(self, lids, look, lid_lean, iris, teeth):
        """The Pieces of body, face, eyes, lids, tongue and teeth."""
        k, face, inside = self.size, self.clays["face"], self.clays["mouth"]
        _, gape, holes = self._mouth
        fine = face.copy().folds(34, 0.0013, self.seed + 9, (1, 1, 1.5), 0.22)
        creases = []
        for side, (c, r, way) in self.eyes.items():
            u, v = self._where(*c)
            for n in range(4):
                e = 1.30 + 0.17 * n
                creases.append([self.on(u + math.cos(a) * r * (1.02 + 0.03 * n), v + math.sin(a) * r * e)
                                for a in np.linspace(math.pi * 1.16, math.pi * 1.84, 9)])
        for q in (1.10, 1.24):
            creases.append([self.on(*self._mouth_line(t)) + self.up * 0.0 for t in np.linspace(q - 0.05, q + 0.12, 4)])
        fine.carve(creases[:8], 0.0011, 0.005)
        in_mouth = lambda p: 1 - smoothstep(0.0, 0.010, inside.distance(p))
        lips = along([[p[:3] for p in lip] for lip in self.lips.values()], 0.036 * k)
        under = {n: self._where(*(c - self.up * r * 1.16)) for n, (c, r, _) in self.eyes.items()}
        bags = near(*[(self.on(under[n][0], under[n][1] - r * 0.1 * q, r * 0.1) + self.across * r * q * 0.45, r * 0.62)
                      for n, (_, r, _) in self.eyes.items() for q in (-1, 0, 1)])
        below = lambda p: 1 - smoothstep(-0.44 * k, -0.30 * k, self._where(*p.T)[1])
        masks = {**self.masks, "stripes": lambda p: self.masks["stripes"](p) * below(p), "belly": lambda p: self.masks["belly"](p) * below(p),
                 "flush": lambda p: np.maximum(np.maximum(lips(p) * 0.95, smoothstep(0.15, 0.75, bags(p)) * 0.85), in_mouth(p)),
                 "deep": lambda p: in_mouth(p) * 0.8, "line": lambda p: in_mouth(p) * 0.3}
        self.add(Piece("Face", face, self.wax, self.faces["face"], "Skin", masks, fine=fine, weights=self._face_weights, thin=True,
                       under=[(self.clays["body"], 0.02), *self.covers]))
        self.add(self._body_piece())
        if self.sores:
            self.add(self._stray_teeth())
        for (side, (c, r, way)), open_, lean_ in zip(self.eyes.items(), lids, (1, -1)):
            if side in self.missing:
                continue
            aim = (way * 0.35 + self.out * 0.65).normalized()
            aim = Matrix.Rotation(math.radians(look[0]), 3, self.up) @ Matrix.Rotation(-math.radians(look[1]), 3, self.across) @ aim
            self.add(eye(side, c, r, iris=iris, look=aim, iris_size=19, pupil_size=9.5, parent="face"))
            self.add(self.lid(side, c, r, open_, (lid_lean[0] * lean_, lid_lean[1]), way))
        self._teeth(teeth)
        spread = np.array([p for h in holes for p in (h[0], h[2])], "f4")
        tongue = Clay(spread.min(0) - 0.07 * k, spread.max(0) + 0.07 * k, 0.0026)
        a, b = self.on(*self._mouth_line(-0.25)) - self.out * 0.085 * k, self.on(*self._mouth_line(0.22)) - self.out * 0.022 * k
        tongue.add(limb(a - self.up * gape * 0.75, 0.032 * k, b - self.up * gape * 0.85, 0.028 * k))
        raw = flesh("Tongue", "#c02a5c", light="#ee6f92", dark="#6d1238", flush="#8f1c46", rough=0.25, dab=40)
        self.add(Piece("Tongue", tongue, raw, self.faces["tongue"], "Skin", bone="jaw", thin=True))

    def lip(self, t, up=1, lift=0.0):
        """A point on the edge of the mouth, from its right corner (-1) to the left one (1). lift: outwards."""
        u, v = self._mouth_line(t)
        start, way = self._ray(u, v + up * self._opening(t))
        p = np.array(self.lips[up], "f4")
        at = (np.clip(t, -1.02, 1.02) + 1.02) / 2.04 * (len(p) - 1)
        i = min(int(at), len(p) - 2)
        q = V(p[i, :3] + (p[i + 1, :3] - p[i, :3]) * (at - i))
        return start + way * ((q - start).dot(way) + lift)

    def _teeth(self, count):
        """Hard drips of wax that hang from the upper gum, and one that stands."""
        if not count:
            return
        k = self.size
        rng = np.random.default_rng(self.seed + 3)
        edge = np.array([p[:3] for lip in self.lips.values() for p in lip], "f4")
        gums = {up: Clay(edge.min(0) - 0.05 * k, edge.max(0) + 0.07 * k, 0.0021) for up in (1, -1)}
        for up, gum in gums.items():                                             # a strip behind the lip holds them together, or only the biggest would stay
            gum.add(rope([self.lip(t, up, -0.034 * k) + self.up * up * 0.018 * k for t in np.linspace(-0.7, 0.75, 9)], 0.006 * k, 2))
        for up, number in ((1, count), (-1, round(count * 0.75))):
            for i in range(number):
                t = -0.84 + 1.70 * (i + rng.uniform(0.15, 0.85)) / max(number, 1)
                long = self._opening(t) * rng.uniform(0.55, 1.75)
                p = self.lip(t, up, (-0.026 - 0.016 * (i % 2)) * k)
                wide = k * rng.uniform(0.0052, 0.0098)
                lean_ = self.across * rng.normal(0, 0.30) + self.out * rng.uniform(-0.25, 0.30)
                tip = p - (self.up * up - lean_ * 0.8).normalized() * long
                middle = p.lerp(tip, 0.55) + self.across * rng.normal(0, 0.0025)
                gums[up].add(rope([(*(p + self.up * up * 0.018 * k), wide * 1.25), (*p, wide * 1.1), (*middle, wide * 0.85), (*tip, wide * 0.30)], 0, 3),
                             0.003)
        if count > 1:
            self.add(Piece("TeethLow", gums[-1], self.teeth_mat, round(self.faces["teeth"] * 0.8), "Skin", bone="jaw"))
        gum = gums[1]
        self.add(Piece("Teeth", gum, self.teeth_mat, self.faces["teeth"], "Skin", bone="face"))

    def lid(self, name, c, r, open_=0.3, lean=(0.1, -0.25), way=None, parent="face", runs=2, faces=None):
        """A lid like melted cheese: a thick bowl over the ball, with runs that hang over its edge. Bone lid<name>."""
        way = V(way or self.out).normalized()
        side = V((0, 0, 1)).cross(-way).normalized()
        if side.x < 0:
            side = -side
        up = way.cross(side)
        up = up if up.z > 0 or up.dot(self.up) > 0 else -up
        t = max(r * 0.15, 0.006)
        clay = Clay(c - V((r, r, r)) * 1.5, c + V((r, r, r)) * 1.5, r / 30)
        clay.add(ball(c, r + t))
        edge = c + up * r * open_
        normal = (up + side * lean[0] + way * -lean[1]).normalized()
        clay.cut(half_space(edge, normal), t * 0.9)
        rng = np.random.default_rng(sum(map(ord, name)) + self.seed)
        ends = []
        for i in range(runs):
            a = (i + 0.5) / runs * 1.6 - 0.8 + rng.uniform(-0.15, 0.15)
            el = math.asin(max(-0.95, min(0.95, open_ - lean[0] * math.sin(a))))
            long = rng.uniform(0.18, 0.42)
            at = lambda e: c + ((way * math.cos(a) + side * math.sin(a)) * math.cos(e) + up * math.sin(e)) * (r + t * 0.45)
            path = [at(el + 0.30), at(el + 0.05), at(el - long * 0.6), at(el - long)]
            clay.add(run(path, t * 0.72, t * 1.15), t * 0.8)
            ends.append((path[-1], t * 1.6))
        clay.cut(ball(c, r * 1.02), 0)
        clay.cut(half_space(c - way * r * 0.55, way), 0.004)
        fine = clay.copy()
        for e in (0.45, 0.85):
            fine.cut(rope([c + ((way * math.cos(a) + side * math.sin(a)) * math.cos(e) + up * math.sin(e)) * (r + t * 1.03)
                           for a in np.linspace(-1.2, 1.2, 14)],
                          r * 0.016, 2), r * 0.07)
        height = lambda p: (p - np.array(edge, "f4")) @ np.array(normal, "f4")
        faces = faces or max(90, round(self.faces["lid"] * min(r / 0.08, 1.4) ** 1.2))
        piece = Piece("Lid" + name, clay, self.wax, faces, "Skin", {"flush": lambda p: (1 - smoothstep(-r * 0.02, r * 0.20, height(p))) * 0.9,
                      "tips": near(*ends)},
                      fine=fine, bone="lid" + name, thin=True)
        return [piece], {"lid" + name: Bone(c, c + way * r * 1.2, parent, r)}

    # ------------------------------------------------------------ colours

    def _colours(self):
        """Masks for body, face and arms: pistachio on top, mint in the middle, lime below, butter where drops have gone hard."""
        H = self.height
        wander = lambda p: H * (0.060 * np.sin(p[:, 0] * 9 + p[:, 2] * 5) + 0.035 * np.sin(p[:, 1] * 14 - p[:, 2] * 11))
        broad = along([line for line, thick in self.runs if thick > 0.0125], 0.030)
        share_ = lambda p: (p[:, 2] + wander(p)) / H + 0.17 * broad(p)
        runs = along([line for line, thick in self.runs], 0.016)
        ends = near(*[(p, r * 1.5) for p, r in self.ends[::2]], *self.blisters)
        low = 0.05 / H
        raw = near(*[(tuple(c - V((0, 0, r * 0.25))), r * 2.9) for c, r, *_ in self.sores]) if self.sores else (lambda p: np.zeros(len(p), "f4"))
        inner = lambda p: smoothstep(0.1, 0.5, raw(p)) * smoothstep(0.010, 0.034, -self.trunk(*p.T))
        return {"flush": lambda p: smoothstep(0.30, 0.85, raw(p)) * 0.95, "deep": lambda p: inner(p) * 0.75,
                "stripes": lambda p: smoothstep(0.02 + low, 0.27 + low, share_(p)) * (1 - smoothstep(0.30, 0.74, share_(p))),
                "belly": lambda p: 1 - smoothstep(0.02 + low, 0.30 + low, share_(p)),
                "tips": ends, "wet": lambda p: 0.35 + 0.65 * runs(p)}

    def _body_piece(self):
        body = self.clays["body"]
        fine = body.copy().folds(26, 0.0012, self.seed + 11, (1, 1, 1.6), 0.22)
        return Piece("Body", body, self.wax, self.faces["body"], "Skin", self.masks, fine=fine, weights=self._body_weights, under=self.covers, thin=True)

    def _stray_teeth(self):
        """Teeth that have come up in the first sore, where no mouth should be."""
        c, r, n, side = self.sores[0]
        rng, rise = np.random.default_rng(self.seed + 50), V((0, 0, 1))
        loose = Loose(c - V((r, r, r)) * 3.0, c + V((r, r, r)) * 3.0, 0.0017)
        for i in range(11):
            a = math.tau * (i + rng.uniform(-0.25, 0.25)) / 11
            way = (side * math.cos(a) * 0.95 + rise * (math.sin(a) * 1.45 - 0.35)) * r
            root = V(skin_point(self.clays["body"], c + way * 1.25 - n * 0.10, c + way * 1.25)) - n * 0.006
            tip = root - way.normalized() * r * rng.uniform(0.45, 0.85) + n * r * rng.uniform(0.02, 0.30)
            wide = rng.uniform(0.0060, 0.0092)
            loose.add(rope([(*(root - n * 0.008), wide * 1.2), (*root.lerp(tip, 0.45), wide), (*tip, wide * 0.35)], 0, 3), 0.002)
        return Piece("StrayTeeth", loose, self.teeth_mat, 420, "Skin", weights=self._body_weights)

    def drip(self, name, clay, faces, flush=None, **more):
        """A Piece of the same wax, for runs over clothes and things: who.add(who.drip("Spill", clay, 200, bone="body3"))."""
        masks = {**self.masks, **({"flush": flush} if flush else {}), "wet": lambda p: np.full(len(p), 0.7)}
        return Piece(name, clay, self.wax, faces, "Skin", masks, **more)

    # -------------------------------------------------------------- bones

    def _levels(self):
        H = self.height
        return [H * s for s in (0.0, 0.14, 0.32, 0.50, 0.68, 0.84, 1.0)]

    def _set_bones(self):
        at = self._levels()
        place = lambda z: (*self.axis(z), z)
        ahead = (0, -1, 0)
        self.bones["puddle"] = Bone((0, 0, 0.0), (0, 0, at[1]), "root", self.puddle, ahead)
        for i in range(1, 6):
            self.bones[f"body{i}"] = Bone(place(at[i]), place(at[i + 1]), f"body{i - 1}" if i > 1 else "puddle", 0.3, ahead, soft=self.height * 0.08)
        inner = self.inner + self.out * self.round * 0.45
        on = max([i for i in range(1, 6) if at[i] <= max(inner.z, at[1])])
        self.bones["face"] = Bone(inner, inner + self.up * 0.18 * self.size, f"body{on}", 0.2, ahead)
        hinge = self.at["mouth"] - self.out * 0.13 * self.size
        self.bones["jaw"] = Bone(hinge, self.at["mouth"] - self.up * 0.02, "face", 0.1)
        for i in range(4):
            a = math.radians(45 + 90 * i)
            far = float(self._shore(a))
            way = V((math.sin(a), -math.cos(a), 0))
            self.bones[f"lobe{i + 1}"] = Bone(way * far * 0.55 + V((0, 0, 0.02)), way * far + V((0, 0, 0.02)), "puddle", 0.2, (0, 0, 1))

    def _body_weights(self, p):
        """The body bends from bottom to top, and the puddle has four lobes of its own."""
        x, y, z = p.T
        at = self._levels()
        names = ["puddle"] + [f"body{i}" for i in range(1, 6)]
        centres = [0.0] + [(at[i] + at[i + 1]) / 2 for i in range(1, 6)]
        out = {n: np.interp(z, centres, np.eye(6)[i]) for i, n in enumerate(names)}
        rho, angle = np.hypot(x, y), np.arctan2(x, -y)
        pool = smoothstep(0.5, 0.85, rho / self._shore(angle)) * (1 - smoothstep(0.06, 0.16, z))
        whole = {n: w * (1 - pool) for n, w in out.items()}
        for i in range(4):
            a = math.radians(45 + 90 * i)
            near_ = np.maximum(np.cos(angle - a), 0) ** 2
            whole[f"lobe{i + 1}"] = pool * near_ / np.maximum(sum(np.maximum(np.cos(angle - math.radians(45 + 90 * j)), 0) ** 2 for j in range(4)), 1e-4)
        return whole

    def _face_weights(self, p):
        """Lower lip and chin go with the jaw, everything else with the face."""
        u, v = self._where(*p.T)
        t = np.clip((u - 0.005 * self.size) / (self._mouth_line(1)[0] - self._mouth_line(0)[0]), -1.3, 1.3)
        edge = np.interp(t, np.linspace(-1.3, 1.3, 40), [self._mouth_line(q)[1] for q in np.linspace(-1.3, 1.3, 40)])
        k = self.size
        below = 1 - smoothstep(-0.003, 0.003, v - edge)
        corner = 1 - smoothstep(0.82, 1.18, np.abs(t))
        chin = smoothstep(-0.20 * k, -0.10 * k, v - edge)
        jaw = below * corner * chin
        return {"jaw": jaw, "face": 1 - jaw}

    # --------------------------------------------------------------- arms

    def _arms(self, shoulders, hands, paths, poses):
        H, made = self.height, []
        for side, (angle, share_), hand in zip(SIDES, shoulders, hands):
            s = -1 if side == ".R" else 1
            if side in paths:
                path = [tuple(p) for p in paths[side]]
            else:
                root = self.skin(angle, H * share_, -0.035)
                wrist = V(hand) if hand else V((root.x + s * 0.20, root.y - 0.20, max(0.085, root.z - (0.46 if s < 0 else 0.60))))
                way = wrist - root
                path = [root, root + way * 0.33 + V((s * 0.075, 0.0, 0.0)), root + way * 0.68 + V((s * 0.060, -0.01, -0.055)), wrist]
            made.append((side, self._arm(side, path, poses.get(side, "hang"))))
        return made

    def _arm(self, side, path, pose="hang", length=0.165):
        """A long soft arm along a path from the shoulder to the wrist, with a mitten hand."""
        s, g, big = -1 if side == ".R" else 1, 0.6 + 0.4 * self.girth, self.hand_size * (0.7 + 0.3 * self.girth)
        rng = np.random.default_rng(self.seed + (7 if s < 0 else 8))
        line = curve([p[:3] for p in path], 8)
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        at = lambda t: V([np.interp(t * far[-1], far, line[:, i]) for i in range(3)])
        root, one, two, wrist = (at(t) for t in (0, 0.34, 0.68, 1.0))
        if len(path[0]) > 3:
            thick = lambda t: np.interp(t, np.linspace(0, 1, len(path)), [p[3] for p in path])
        else:
            thick = lambda t: g * np.interp(t, (0, 0.17, 0.34, 0.51, 0.68, 0.88, 1.0), (0.060, 0.034, 0.046, 0.026, 0.041, 0.022, 0.029))
        along_ = (wrist - at(0.85)).normalized()
        spread, curl_ = 1.0, 0.35
        if pose == "flat":
            way, face, curl_, spread = V((along_.x, along_.y - 0.3, -0.10)).normalized(), V((0, 0, -1)), 0.10, 1.5
        elif pose == "bowl":
            way, face, curl_, spread = (along_ * 0.5 + V((s * 0.2, -0.45, 0.30))).normalized(), V((0, -0.25, 1)), 0.62, 1.7
        elif pose == "grip":
            way, face, curl_ = (along_ * 0.6 + V((0, -0.6, 0))).normalized(), V((-s, 0, 0.1)), 1.0
        elif pose == "hang":
            way, face = (along_ * 0.55 + V((0, -0.45, -0.35))).normalized(), V((-s * 0.8, 0.15, -0.5))
        else:
            way, face, curl_ = V(pose[0]).normalized(), V(pose[1]), pose[2]
        face = (face - way * face.dot(way)).normalized()
        wide = way.cross(face).normalized()                                      # across the palm, towards the thumb
        if (wide.y > 0) if abs(wide.y) > 0.3 else (wide.x * s > 0 if abs(wide.x) > 0.3 else wide.z < 0):
            wide = -wide
        ends_ = np.array([tuple(p) for p in line[:, :3]] + [tuple(wrist + way * 0.24 * big)])
        clay = Clay(ends_.min(0) - 0.17, ends_.max(0) + 0.17, 0.0034)
        clay.add(rope([(*at(t), float(thick(t))) for t in np.linspace(0, 1, 9)], 0, 4))
        for t, out_ in ((0.90, 0.012), (0.95, 0.008), (0.58, 0.007), (0.12, 0.006)):
            p, q = at(t), at(min(t + 0.03, 1)) - at(t - 0.03)
            clay.add(ring(p + V((0, 0, -0.003)), q + V((rng.uniform(-0.01, 0.01), rng.uniform(-0.01, 0.01), 0)),
                          float(thick(t)) - 0.004, 0.006 + out_, 16), 0.009)
        heart = wrist + way * 0.050 * big
        for off, size in ((0.020, 0.034), (-0.018, 0.036)):
            clay.add(ball(heart + wide * off * big, size * big), 0.02)
        tips, drops = [], []
        # long, uneven, with thick joints
        for across, long, fat in ((0.040, 0.86, 0.0150), (0.015, 1.22, 0.0160), (-0.010, 0.98, 0.0145), (-0.034, 0.66, 0.0140)):
            a = heart + wide * across * big + way * 0.015 * big
            b = a + (way + wide * across * 2.5 * spread + face * (0.35 * curl_ - 0.12)).normalized() * length * big * 0.50 * long
            c = b + (way * (1 - 0.5 * curl_) + wide * across * 2.0 * spread + face * (1.5 * curl_ + 0.10)).normalized() * length * big * 0.52 * long
            clay.add(rope([(*a, fat * big * 1.15), (*a.lerp(b, 0.55), fat * big * 0.74),
                           (*b, fat * big * 1.16), (*b.lerp(c, 0.5), fat * big * 0.70), (*c, fat * big * 1.10)], 0, 4), 0.010)
            tips.append((c, fat * big * 2.6))
        a, b = heart + wide * 0.032 * big - way * 0.02 * big, heart + wide * 0.078 * big + way * 0.030 * big + face * (0.02 + 0.03 * curl_) * big
        c = b + (way + face * (0.5 + curl_ * 0.6)).normalized() * 0.060 * big
        clay.add(rope([(*a, 0.021 * big), (*b, 0.0155 * big), (*c, 0.0170 * big)], 0, 4), 0.016)
        tips.append((c, 0.05 * big))
        down = V((0, 0, -1))
        hang = [(at(0.44), float(thick(0.44)), 0.008, 0.07), (at(0.60), float(thick(0.60)), 0.010, 0.12), (at(0.70), float(thick(0.70)), 0.0075, 0.05),
                (at(0.24), float(thick(0.24)), 0.007, 0.05), (tips[1][0], 0.016, 0.0065, 0.04)]
        for p, fat, size, long in hang:
            long *= rng.uniform(0.75, 1.25)
            start = p + down * fat * 0.55
            if start.z - long < 0.04:
                continue
            clay.add(run([start, start + down * (fat * 0.35 + long * 0.5) + V((0.004, 0, 0)),
                          start + down * (fat * 0.35 + long)], size, size * 2.0), size * 2.2)
            drops.append((start + down * (fat * 0.35 + long), size * 3))
        clay.uneven(16, 0.0045, self.seed + (21 if s < 0 else 22))
        clay.cut(half_space((0, 0, 0.0), (0, 0, 1)), 0.004)
        self.clays["arm" + side] = clay
        self.at["hand" + side] = heart + face * 0.045 * big
        self.hands[side] = (heart, way, face, wide)                               # middle of the palm, along the fingers, out of the palm, to the thumb
        level = self._levels()
        parent = f"body{max([i for i in range(1, 6) if level[i] <= max(root.z, level[1])])}"
        for n, a, b in zip(("arm1", "arm2", "arm3"), (root, one, two), (one, two, wrist)):
            self.bones[n + side] = Bone(a, b, parent, 0.05, (0, -1, 0), soft=0.06)
            parent = n + side
        self.bones["hand" + side] = Bone(wrist, heart + way * 0.05, parent, 0.06, face, soft=0.03)
        return tips, drops

    def arm(self, side, root, wrist, sag=0.10, fingers=None, palm=None, curl_=0.35, length=0.12):
        """One arm from root to wrist, for who.add(), when the Dribbling was made with arms=False."""
        s, root, wrist = -1 if side == ".R" else 1, V(root), V(wrist)
        way = wrist - root
        path = [root, root + way * 0.33 + V((s * 0.075, 0, 0.02 - sag * 0.2)), root + way * 0.68 + V((s * 0.060, -0.01, -sag * 0.55)), wrist]
        pose = (fingers or way, palm or (-s * 0.8, 0.15, -0.5), curl_) if fingers or palm else "hang"
        return self._arm_piece(side, *self._arm(side, path, pose, length))

    def _arm_piece(self, side, tips, drops):
        clay, rosy, ends = self.clays["arm" + side], near(*tips), near(*drops) if drops else (lambda p: np.zeros(len(p)))
        fine = clay.copy().folds(40, 0.0012, self.seed + 31, (1, 1, 1.5), 0.22)
        masks = {"stripes": self.masks["stripes"], "belly": self.masks["belly"], "flush": lambda p: smoothstep(0.12, 0.72, rosy(p)) * 0.95,
                 "tips": ends, "wet": lambda p: np.full(len(p), 0.45)}
        return Piece("Arm" + side, clay, self.wax, self.faces["arm"], "Skin", masks, fine=fine, only=[f"{b}{side}" for b in ("arm1", "arm2", "arm3", "hand")],
                     under=[(self.clays["body"], 0.012), *self.covers], thin=True)

    def finish(self, name, size=2048, **options):
        """Being.finish(). Pieces of the texture layout as large as those of few_charts() may only bend by 57 degrees, or they come to lie on themselves."""
        super().finish(name, size, **{"widest": 57, **options})
