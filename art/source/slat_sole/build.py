"""Mr. Sole, accountant from the Crack: eight centimetres thick, bent like a question mark over other people's numbers, and so thin-skinned
that ribs, organs and a glowing gut show. The pinstripe suit only has a front and is tied at the back, the monocle is screwed into an eye
that is too large for it, and a third eye has wandered off to the back of the head. Under the bowler his brain lies open: the two feelers are
its own, and it wears a bowler too. 1.8 m with the hat. He faces -Y and looks to his right, -X."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from slats import *

kit.reset()

# ------------------------------------------------------------------- colours

STRIPES = 40                                                                     # pinstripes per metre


def pinstripe(name, color="#34363f", light="#5f6370", dark="#101117", stripe="#bdb9a4", dab=30, rough=0.84):
    """Charcoal wool. The mask "across" says where a point lies across the cloth, so the stripes stay sharp and follow the cut."""
    s = Shader(name)
    broad, fine, mottle = s.dabs(dab, (0.45, 1, 1), 0.3), s.dabs(dab * 2.6, (0.4, 1, 1), 0.25), s.noise(dab * 0.25, 4, 0.55)
    up = s.node("ShaderNodeSeparateXYZ", [s.node("ShaderNodeNewGeometry", output="Normal")], output=2) * 0.5 + 0.5
    tone = (broad * 0.32 + fine * 0.2 + mottle * 0.6 - 0.52) * 1.25 + 0.5 + (up - 0.5) * 0.3
    c = s.mix(s.mix(rgb(dark), rgb(color), tone.step(0.0, 0.5)), rgb(light), tone.step(0.5, 1.05) * 0.7)
    at = s.node("ShaderNodeMath", [s.mask("across") * STRIPES + (fine - 0.5) * 0.05], operation="FRACT")
    line = s.node("ShaderNodeMath", [at - 0.5], operation="ABSOLUTE").step(0.085, 0.055)
    c = s.mix(c, rgb(stripe), line * (fine * 0.35 + 0.55))
    c = s.mix(c, rgb("#6a6a3c"), (s.noise(7, 4, 0.6) + (broad - 0.5) * 0.2).step(0.56, 0.72) * 0.45)                                          # stains
    c = s.mix(c, rgb(shift(light, 0.3)), s.edges(0.004) * fine.step(0.05, 0.6) * 0.45)
    hollow = s.cavity(0.014)
    c = s.mix(c, rgb(shift(dark, -0.4)), hollow * 0.8)
    c = s.mix(c, rgb(stripe), s.mask("thread") * 0.9)
    return s.done(c, rough=fine * 0.1 + rough - 0.05, height=broad * 0.35 + fine * 0.35 + s.cells(900) * 0.3, depth=0.0007)


def see_through(name, skin="#b9cdb4", deep="#5d8a86", organ="#3b1f45", bone="#efe7c4", vein="#6d3f94", shine="#ee8a4c"):
    """Skin as thin as wet paper. Masks: "organ" dark things behind it, "bone", "vein", and "shine" where the gut lights it from inside."""
    s = Shader(name)
    broad, mottle = s.dabs(24, (0.45, 1, 1), 0.3), s.noise(9, 4, 0.6)
    c = s.mix(rgb(deep), rgb(skin), (broad * 0.4 + mottle * 0.8 - 0.1).step(0.1, 0.75))
    c = s.mix(c, s.mix(rgb(organ), rgb(shift(organ, 0.18)), broad), (s.mask("organ") + (mottle - 0.5) * 0.35 * s.mask("organ").step(0.02, 0.4)).step(0.15,
            0.85) * 0.92)
    c = s.mix(c, rgb(shine), s.mask("shine") * 0.7)
    c = s.mix(c, rgb(bone), (s.mask("bone") + (broad - 0.5) * 0.2 * s.mask("bone")).step(0.25, 0.75) * 0.85)
    c = s.mix(c, rgb(vein), s.mask("vein") * 0.8)
    c = s.mix(c, rgb(shift(organ, -0.3)), s.cavity(0.01) * 0.6)
    return s.done(c, rough=broad * 0.08 + 0.16, height=broad * 0.5 + s.cells(700) * 0.5, depth=0.0005)


def lit(name, core="#ffb548", rim="#9c2419", strength=0.75):
    """A gut that glows. The mask "core" is 1 in the middle of it, "vein" paints what runs across."""
    s = Shader(name)
    c = s.mix(rgb(rim), rgb(core), (s.mask("core") + (s.noise(45, 3) - 0.5) * 0.9).step(0.15, 1.0))
    c = s.mix(c, rgb(shift(rim, -0.35)), s.mask("vein") * 0.85)
    return s.done(c, rough=0.3, emit=c, strength=strength)


glowing = lit("Gut")
wool = pinstripe("Pinstripe")
linen = fabric("Collar", "#d8cca6", light="#f6efd6", dark="#857a58", rough=0.9, dab=26, weave=1100, contrast=1.5, accent="#a6a04c", amount=0.45)
silk = fabric("Silk", "#b3262b", light="#e8604f", dark="#4f0c1c", rough=0.42, dab=34, weave=900, contrast=1.4, wear=0.3)
felt = fabric("Bowler", "#2c2a33", light="#3b3843", dark="#100e15", rough=0.9, dab=24, weave=0, contrast=1.0, wear=0.4, accent="#5d5a34", amount=0.35)
gold = fabric("Gold", "#d09a35", light="#ffe7a0", dark="#6b4415", rough=0.26, dab=50, weave=0, wear=1.0, metal=0.9, relief=0.0003)
cord_silk = fabric("Cord", "#2a2230", light="#6a5a70", dark="#0e0b12", rough=0.6, dab=60, weave=0)
leather = fabric("Case", "#7c4526", light="#b97a42", dark="#2f150d", rough=0.46, dab=22, weave=0, wear=0.9, contrast=1.6, accent="#4c4a22", amount=0.35,
                 relief=0.001)
paper = fabric("Paper", "#ded3ac", light="#f8f1d4", dark="#94875c", rough=0.9, dab=30, weave=0, contrast=1.2, thread="#2f6f8a")
polish = fabric("Shoes", "#221b25", light="#6f6474", dark="#0b080d", rough=0.22, dab=26, weave=0, wear=0.7, contrast=1.5)
horn = fabric("Buttons", "#5d3d2c", light="#a87c55", dark="#22130d", rough=0.35, dab=60, weave=0, wear=0.8)
needle = flesh("Needles", "#d9d49a", light="#f8f6dc", dark="#8a7a34", flush="#9a4a5c", rough=0.16, dab=60, pores=0.0001)
drool_mat = flesh("Drool", "#cfe2b4", light="#f6ffe6", dark="#8fb28a", rough=0.05, dab=40, pores=0.00005, contrast=0.6)
tenant = flesh("Lodger", "#b07a9c", light="#e6c3cf", dark="#552f5c", flush="#e0a08c", rough=0.22, dab=40, pores=0.0002)
claw = flesh("Claws", "#4a3a4e", light="#a58fa0", dark="#1d1420", rough=0.2, dab=60, pores=0.0001)
raw = flesh("Raw", "#b8414f", light="#f4a092", dark="#5a1532", flush="#e0566a", rough=0.10, dab=50, pores=0.0002)
grey = flesh("Brain", "#cf7f93", light="#ffcdbd", dark="#6d2a58", flush="#d8455e", rough=0.14, dab=40, pores=0.0003, contrast=1.3)
insides = see_through("Insides")

# ------------------------------------------------------------------- the man

WIDE, TALL, LEGS = 0.58, 1.10, 0.55
OUTLINE = [(0.02, 0.548), (0.10, 0.555), (0.165, 0.60), (0.195, 0.70), (0.222, 0.84), (0.262, 0.97), (0.300, 1.09), (0.298, 1.19), (0.248, 1.255),
           (0.196, 1.29), (0.190, 1.37), (0.208, 1.47),
           (0.178, 1.565), (0.095, 1.632), (-0.01, 1.650), (-0.11, 1.640), (-0.195, 1.590), (-0.238, 1.510), (-0.264, 1.440), (-0.330, 1.412), (-0.425, 1.400),
           (-0.505, 1.362), (-0.545, 1.300),
           (-0.540, 1.248), (-0.512, 1.244), (-0.488, 1.284), (-0.440, 1.318), (-0.375, 1.322), (-0.315, 1.302), (-0.288, 1.262), (-0.298, 1.232),
           (-0.286, 1.200), (-0.322, 1.172), (-0.330, 1.120),
           (-0.270, 1.082), (-0.170, 1.078), (-0.095, 1.060), (-0.066, 1.010), (-0.080, 0.930), (-0.130, 0.850), (-0.186, 0.760), (-0.198, 0.680),
           (-0.150, 0.600), (-0.06, 0.555)]
SOCKETS = (50, 59, 56)                                                           # how much of each eye shows, in degrees from its middle
LOST_EYE = (0.108, 1.345, 0.041)                                                 # x, z and radius of the one that has wandered


def ragged(a):
    """The fin: torn on his back, none in the face, under the hat and under the collar."""
    back = smoothstep(-100, -84, a) * (1 - smoothstep(6, 14, a)) + smoothstep(32, 40, a) * (1 - smoothstep(54, 66, a))
    return 0.058 * back * (0.62 + 0.38 * abs(math.sin(a * 0.13 + 0.6)))


def sick(clay, who):
    """Belly, third eye, the warts on his nose, and a skull that is open at the top."""
    at = lambda x, z: float(who.surface(x, z))
    clay.add(ball((-0.035, at(-0.035, 0.70) + 0.012, 0.695), (0.135, 0.048, 0.105)), 0.05)                                                  # the gut sags out
    ex, ez, r = LOST_EYE
    c = V((ex, at(ex, ez) + 0.35 * r, ez))
    who.lost = c, r
    clay.add(ball((ex, at(ex, ez) + 0.010, ez), (r * 1.5, r * 0.9, r * 1.4)), 0.025)
    for n, rr in enumerate((1.30, 1.62)):
        clay.add(rope([(ex + math.cos(a) * r * rr, c.y - r * (0.35 - 0.2 * n), ez + math.sin(a) * r * rr,
                        0.0065 * (1 + 0.4 * math.sin(3 * a))) for a in np.linspace(0, math.tau, 12, False)], 0, 3, True), 0.006)
    clay.cut(ball(c, r * 1.02), 0.003)
    top = V((-0.012, float(who.middle(np.float32(-0.012), np.float32(1.616))), 1.616))
    who.hat = Matrix.Translation(top) @ Matrix.Rotation(math.radians(-9), 4, "Y")                # where the bowler sits
    brim = [who.hat @ V((math.cos(a) * 0.080 - 0.030, math.sin(a) * 0.033, 0.034 - 0.006 * math.cos(a) + 0.003 * math.sin(4 * a))) for a in
            np.linspace(0, math.tau, 20, False)]
    clay.add(rope([(*q, 0.0085 * (1 + 0.3 * math.sin(n * 1.7))) for n, q in enumerate(brim)], 0, 2, True), 0.010)
    for (c, r), deg in zip((*who.eyes.values(), who.lost), SOCKETS):               # every ball sits in flesh that has a clean edge
        b = math.radians(deg)
        clay.add(rope([c + V((math.cos(a) * math.sin(b + 0.15), -math.cos(b + 0.15), math.sin(a) * math.sin(b + 0.15))) * r * 1.09 for a in
                       np.linspace(0, math.tau, 28, False)], r * 0.10, 1, True), r * 0.22)
        clay.cut(limb(c - V((0, math.cos(b) * r, 0)), math.sin(b) * r * 1.02, c - V((0, 2.2 * r, 0)), math.sin(b) * r * 1.3), 0.002)
    clay.warts([who._lay(clay, [q, q])[0] for q in ((-0.395, 1.390), (-0.520, 1.275))], (0.013, 0.018), 7, 0.45)


who = Slat(outline=OUTLINE, width=WIDE, height=TALL, legs=LEGS, eyes=(0.108, 0.050), lids=(0.80, 0.05), eye_at=((-0.140, 0.812), (-0.365, 0.700)),
           look=((-0.30, -1, -0.14), (-0.45, -1, -0.10)), nose=0, mouth=0.03, smile=-0.35, mouth_long=0.60, mouth_up=0.586, lips=(0.014, 0.018), teeth=0,
           fin=ragged,
           arms=False, pupil_size=(5.5, 7.0), iris="#c9c23a", bend=1.1, seed=4, shape=sick, faces=6800,
           neck=((-0.20, 1.065), (0.26, 1.215)))
body, hold = who.clays["body"], who.drape
who.swap("Leg.R").swap("Leg.L")                                                  # he has thinner ones
skin, strained = (next(p for p in who.pieces if p.name == name) for name in ("Body", "Eye.R"))
(c, r), way = who.eyes[".R"], who.bones["eye.R"]                                 # the monocle hurts
ahead = (strained._points - np.array(c, "f4")) / r @ np.array((way.tail - way.head).normalized(), "f4")
strained._write("back", smoothstep(12, 62, np.degrees(np.arccos(np.clip(ahead, -1, 1)))))
roots = [flat_rope([(x + 0.004 * (i % 3), z + up * 0.022, 0.0022), (x + 0.003 * math.sin(i * 2.1), z + up * (0.052 + 0.014 * (i % 2)), 0.0012)], 0, 0.5, 1,
                   0.001)[2]
         for up in (-1, 1) for i, (x, z, w) in enumerate(who.gap[3:-1])]         # of his teeth, through the skin
q, white = skin._points, np.empty(len(skin._points), "f4")
skin.high.data.attributes["belly"].data.foreach_get("value", white)
skin._write("belly", np.maximum(white, 0.9 * (1 - smoothstep(0, 0.003, np.min([d(q[:, 0], q[:, 1] * 0, q[:, 2]) for d in roots], 0)))))
c, r = who.lost
who.add(who._eye("3", c, r, "#b9412f", (0.5, -1, 0.45), 7.0), who._lid("3", c, r, 0.25))


def lighter(name, faces):
    """Fewer faces for something that the shared body has made."""
    piece = next(p for p in who.pieces if p.name == name)
    piece.faces = faces
    if piece.low:
        old, piece.low = piece.low, thin_out(piece.low, faces, name)
        bpy.data.objects.remove(old)


for name, faces in (("Fin", 1050), ("LipUpper", 430), ("LipLower", 430), ("Eye.L", 130), ("Lid.L", 210), ("Eye3", 70), ("Lid3", 110)):
    lighter(name, faces)


def shutter(name, c, r, low, high, faces, parent="head", rim=1):
    """A lid like the visor of a helmet: it turns round the line from one corner of the eye to the other, and closes all the way.
    low, high: from where to where it reaches, in degrees above straight ahead. rim: 1 if its fat edge is the lower one, -1 if the upper one."""
    t, above = r * 0.10, lambda a: V((0, math.sin(math.radians(a)), math.cos(math.radians(a))))
    clay = Clay(np.array(c) - r * 1.3, np.array(c) + r * 1.3, r / 34).add(ball(c, r * 1.03 + t))
    clay.cut(half_space(c, above(low))).cut(half_space(c, -above(high)))

    def arc(a, far):
        ahead = V((0, -math.cos(math.radians(a)), math.sin(math.radians(a))))
        return [c + (V((math.sin(b), 0, 0)) + ahead * math.cos(b)) * far for b in np.linspace(-1.36, 1.36, 15)]
    edge = low if rim > 0 else high
    clay.add(rope(arc(edge, r * 1.03 + t * 0.5), t * 0.62, 2), t * 0.5).cut(ball(c, r * 1.03))
    fine = clay.copy().carve([arc(edge + rim * far, r * 1.035 + t) for far in (17, 31, 44)], r * 0.016, r * 0.07)
    bone = name[0].lower() + name[1:]
    piece = Piece(name, clay, who.lid_skin, faces, "Skin",
                  {"flush": lambda p: (1 - smoothstep(0, r * 0.22, np.abs((p - np.array(c, "f4")) @ np.array(above(edge), "f4")))) * 0.6},
                  fine=fine, bone=bone, thin=True)
    return [piece], {bone: Bone(c, c + V((0, -1, 0)) * r * 1.2, parent, r)}


def sore(name, c, r, deg, thick, faces):
    """The raw rim of an eye."""
    line = []
    for a in np.linspace(0, math.tau, 32, False):
        b = math.radians(deg + 2.5 * math.sin(2 * a + r * 40) + 1.5 * math.sin(5 * a))
        line.append((*(c + V((math.cos(a) * math.sin(b), -math.cos(b), math.sin(a) * math.sin(b))) * r * 1.01), thick * (1 + 0.35 * math.sin(3 * a + r * 90))))
    clay = sculpt.Clay(np.array(c) - r * 1.25, np.array(c) + r * 1.25, 0.0024).add(rope(line, 0, 1, True))
    return Piece(name, clay, raw, faces, "Skin", {"wet": lambda p: np.ones(len(p))}, bone="head", thin=True)


c, r = who.eyes[".R"]
who.swap("Lid.R").add(shutter("Lid.R", c, r, 47, 132, 230), shutter("Low.R", c, r, -118, -61, 110, rim=-1))
who.add(sore("Sore.R", c, r, SOCKETS[0], 0.0078, 130), sore("Sore.L", *who.eyes[".L"], SOCKETS[1], 0.0046, 70),
        sore("Sore3", *who.lost, SOCKETS[2], 0.0042, 60))
on_board = lambda x, z: V((x, float(who.middle(np.float32(x), np.float32(z))), z))
who.bones["head"] = Bone(on_board(0.120, 1.150), on_board(0.000, 1.595), "chest", 0.3, (0, -1, 0))
who.bones["nose1"] = Bone(on_board(-0.270, 1.385), on_board(-0.430, 1.362), "head", 0.05, (0, -1, 0))
who.bones["nose2"] = Bone(on_board(-0.430, 1.362), on_board(-0.535, 1.262), "nose1", 0.05, (0, -1, 0))
who.bones["gut"] = Bone(on_board(-0.030, 0.700), on_board(-0.030, 0.700) + V((0, -0.1, 0)), "spine", 0.1)


def limber(p, base=who.hold):
    """Skin, but the nose is a trunk of its own, and the belly swells."""
    x, z = p[:, 0], p[:, 2]
    trunk = smoothstep(-0.262, -0.345, x) * smoothstep(1.212, 1.240, z)
    tip = smoothstep(-0.405, -0.490, x)
    belly = 0.9 * np.exp(-((x + 0.03) / 0.085) ** 2 - ((z - 0.70) / 0.065) ** 2) * (p[:, 1] < who.middle(x, z))
    belly = belly * smoothstep(0.0, -0.016, area(BELLY)[2](x, x * 0, z)) * smoothstep(0.622, 0.652, z)            # under the cloth it lies still
    out = {k: w * (1 - trunk) * (1 - belly) for k, w in base(p).items()}
    out.update({"nose1": trunk * (1 - tip), "nose2": trunk * tip, "gut": belly})
    return out


skin.weights = limber

# -------------------------------------------------------------------- helpers


def solid(clay, grow=0.0):
    """A clay as a shape, thicker by grow metres, so that it fits into a block of its own."""
    def distance(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z)
        return clay.distance(np.stack((x.ravel(), y.ravel(), z.ravel()), 1)).reshape(x.shape) - grow
    return clay.low - grow, clay.low + clay.voxel * (clay.count - 1) + grow, distance


def area(outline, side=0, past=0.0):
    """Everything inside an outline (x, z). side: -1 only what is in front of the middle of the board, 1 only what is behind it, past metres further."""
    low, high, flat = plate(outline, 0, 9, 0.0005)
    return low, high, lambda x, y, z: np.maximum(flat(x, y * 0, z), side * (who.middle(x, z) - y) - past) if side else flat(x, y * 0, z)


def layer(base, outline, lift, voxel=0.003, soft=0.003, side=-1):
    """A piece of cloth of any outline that lies on the front (or the back) of a clay, lift metres high."""
    low, high = np.min(outline, 0) - 0.02, np.max(outline, 0) + 0.02
    clay = Clay((low[0], -0.20, low[1]), (high[0], 0.16, high[1]), voxel)
    return clay.add(solid(base, lift)).keep(area(outline, side), soft)


def drape(clay, points, lift=0.0, steps=5):
    """Lays a line of (x, z) points onto the front of a clay."""
    return [skin_point(clay, (x, float(who.middle(x, z)), z), (x, -1, z), lift, 0.3) for x, z in curve(points, steps)]


def put(piece, where):
    """Moves a piece to its place, and lets its neighbours know where it is, or the shoes would cast their shadow on the hat."""
    move = lambda m, p: np.asarray(p, "f4") @ np.array(m.to_3x3(), "f4").T + np.array(m.translation, "f4")
    piece.place(where)
    clay, back = piece.clay, where.inverted()
    piece._points, piece._normals = move(where, piece._points), piece._normals @ np.array(where.to_3x3(), "f4").T
    far = clay.low + clay.voxel * (clay.count - 1)
    corners = move(where, [[(clay.low, far)[i >> k & 1][k] for k in range(3)] for i in range(8)])
    piece.clay = SimpleNamespace(low=corners.min(0), voxel=1.0, count=np.ptp(corners, 0) + 1, distance=lambda p: clay.distance(move(back, p)))
    who.add(piece)
    return piece


def beside(line):
    """Mask: 0.5 and how far points lie to the left of a line of (x, z), in metres. For stripes that run along it."""
    line = [np.array(p, "f4") for p in line]

    def fn(p):
        q = p[:, [0, 2]]
        best, out = np.full(len(p), 1e9, "f4"), np.zeros(len(p), "f4")
        for i, (a, b) in enumerate(zip(line, line[1:])):
            long = np.linalg.norm(b - a)
            way = (b - a) / long
            t = np.clip((q - a) @ way, -9 if i == 0 else 0, 9 if i == len(line) - 2 else long)
            gap = np.linalg.norm(q - a - t[:, None] * way, axis=1)
            out = np.where(gap < best, np.sign((q - a) @ np.array((way[1], -way[0]), "f4")) * gap, out)
            best = np.minimum(best, gap)
        return 0.5 + out
    return fn


def drawn(lines, soft=0.003):
    """Mask: strokes of (x, z, half their width), the same on both sides of the board."""
    shapes = [flat_rope(line, 0, 0.5, 4, 0.001)[2] for line in lines]
    return lambda p: 1 - smoothstep(0, soft, np.min([d(p[:, 0], p[:, 1] * 0, p[:, 2]) for d in shapes], 0))


def stitches(lines, width=0.0028, often=420):
    return lambda p: along(lines, width)(p) * (np.sin((p[:, 0] + p[:, 2]) * often) > -0.2)


# ------------------------------------------------- what one sees through his skin

spine = curve([(0.190, 1.20), (0.205, 1.08), (0.172, 0.95), (0.112, 0.82), (0.072, 0.70), (0.060, 0.60)], 6)
vertebrae = [[(x - 0.004, z, 0.0135), (x + 0.004, z + 0.002, 0.0135)] for x, z in spine[::2]]
ribs = []
for n in range(6):
    x, z = spine[5 + 3 * n]
    ribs += [[(x, z, 0.0058), (x - 0.070, z + 0.010, 0.0062), (x - 0.135 - 0.004 * n, z - 0.030, 0.0058), (x - 0.168, z - 0.078, 0.0040)],
             [(x, z, 0.0055), (x + 0.038, z - 0.004, 0.0055), (x + 0.062, z - 0.040, 0.0035)]]
GUT = [(0.060, 0.890, 0.006), (0.034, 0.840, 0.011), (-0.030, 0.806, 0.014), (-0.095, 0.796, 0.017), (-0.126, 0.762, 0.018), (-0.078, 0.738, 0.016),
       (-0.010, 0.762, 0.017), (0.058, 0.770, 0.016), (0.086, 0.735, 0.017),
       (0.030, 0.712, 0.016), (-0.050, 0.692, 0.017), (-0.126, 0.702, 0.016), (-0.140, 0.660, 0.017), (-0.072, 0.644, 0.016), (0.010, 0.664, 0.017),
       (0.090, 0.676, 0.013)]
organs = [[(0.050, 0.775, 0.045), (0.070, 0.690, 0.060)], [(-0.040, 0.800, 0.040), (-0.025, 0.735, 0.082), (-0.015, 0.665, 0.085)],
          [(0.050, 0.975, 0.030), (0.085, 0.945, 0.036), (0.070, 0.915, 0.022)], [(0.030, 0.868, 0.022), (0.110, 0.880, 0.030)],
          [(0.130, 0.760, 0.022), (0.128, 0.720, 0.026), (0.112, 0.690, 0.016)],
          [(-0.140, 0.720, 0.012), (-0.150, 0.690, 0.016)]]
veins = [[(0.020, 1.06, 0.0022), (0.035, 1.00, 0.0030), (0.055, 0.975, 0.0035)], [(0.035, 1.00, 0.0020), (0.000, 0.97, 0.0022), (-0.030, 0.91, 0.0018)],
         [(0.110, 0.88, 0.0028), (0.155, 0.84, 0.0024), (0.190, 0.78, 0.0018)],
         [(-0.150, 0.79, 0.0016), (-0.135, 0.74, 0.0026), (-0.160, 0.66, 0.0020)], [(0.000, 0.62, 0.0018), (-0.050, 0.665, 0.0024), (-0.130, 0.63, 0.0018)],
         [(0.140, 1.13, 0.0020), (0.120, 1.05, 0.0026), (0.090, 0.99, 0.0026)]]
gut_veins = [[(-0.100, 0.805, 0.0018), (-0.060, 0.755, 0.0024), (-0.072, 0.700, 0.0020), (-0.035, 0.645, 0.0016)],
             [(0.045, 0.795, 0.0016), (0.020, 0.740, 0.0024), (0.052, 0.700, 0.0020), (0.030, 0.650, 0.0014)],
             [(-0.060, 0.755, 0.0020), (0.020, 0.740, 0.0018)], [(-0.072, 0.700, 0.0018), (-0.130, 0.680, 0.0014)]]
# where the jacket bursts
BELLY = [(-0.155, 0.50), (0.135, 0.50), (0.122, 0.63), (0.090, 0.72), (0.036, 0.787), (-0.020, 0.787), (-0.092, 0.74), (-0.140, 0.65)]
TORSO = [(-0.30, 0.57), (0.36, 0.57), (0.40, 1.18), (0.20, 1.14), (0.0, 1.08), (-0.30, 1.03)]
window = Clay((-0.24, -0.16, 0.55), (0.34, 0.15, 1.20), 0.0032).add(solid(body, 0.0025)).keep(area(TORSO), 0.002)
relief = window.copy()
x, y, z = relief.grid()
bare = lambda x, y, z: 1 - (area(BELLY)[2](x, y, z) < 0.006) * (y < who.middle(x, z))          # no bones between the folds of the gut
for strokes, high in ((ribs, 0.0035), (vertebrae, 0.0045), (veins, 0.0016)):
    near_ = np.min([flat_rope(line, 0, 0.5, 4, 0.001)[2](x, y * 0, z) for line in strokes], 0)
    relief.d = (relief.d - high * (1 - smoothstep(-0.004, 0.004, near_)) * bare(x, y, z)).astype("f4")
gut_shape = flat_rope(GUT, 0, 0.5, 4, 0.001)
who.add(Piece("Insides", window, insides, 1500, "Skin", {"bone": lambda p: np.maximum(drawn(ribs)(p) * 0.8, drawn(vertebrae)(p)) * bare(*p.T),
                                                         "organ": drawn(organs, 0.012), "vein": drawn(veins, 0.002),
                                                         "shine": lambda p: np.exp(-(np.maximum(gut_shape[2](p[:, 0], p[:, 1] * 0, p[:, 2]),
                                                                                                0) / 0.011) ** 2)}, fine=relief, weights=lambda p: limber(p,
                                                                                                        hold)))
gut = Clay((-0.16, -0.16, 0.60), (0.11, 0.15, 0.88), 0.0026)
x, y, z = gut.grid()
tube = gut_shape[2](x, y * 0, z)
free = np.where(y < who.middle(x, z), smoothstep(0.004, -0.012, area(BELLY)[2](x, y, z)) * smoothstep(0.645, 0.665, z), 1.0)
gut.d = np.maximum(solid(body)[2](x, y, z) - 0.0005 - 0.0115 * free * np.sqrt(np.clip(-tube / 0.016, 0, 1)), tube).astype("f4")
who.add(Piece("Gut", gut, glowing, 560, "Glow", {"core": lambda p: smoothstep(0.0, 0.012, -gut_shape[2](p[:, 0], p[:, 1] * 0, p[:, 2])),
                                                 "vein": drawn(gut_veins, 0.002)}, weights=lambda p: limber(p, hold), thin=True))

# ------------------------------------------------------------------ the suit

JACKET = [(-0.16, 1.035), (0.0, 1.072), (0.15, 1.125), (0.42, 1.195), (0.42, 0.600), (0.18, 0.588), (0.108, 0.600), (-0.118, 0.612), (-0.18, 0.604),
          (-0.30, 0.625)]
CHEST = [(0.000, 1.10), (0.215, 1.19), (0.205, 1.03), (0.165, 0.92), (0.045, 0.812), (-0.014, 0.812), (-0.020, 0.90), (-0.012, 1.00)]
LAPELS = [[(-0.008, 1.062), (-0.054, 1.045), (-0.064, 0.985), (-0.040, 0.975), (-0.062, 0.945), (-0.054, 0.880), (-0.024, 0.797), (-0.010, 0.814),
           (-0.018, 0.90), (-0.010, 1.00)],
          [(0.212, 1.150), (0.264, 1.130), (0.280, 1.065), (0.240, 1.050), (0.258, 1.010), (0.218, 0.900), (0.056, 0.791), (0.044, 0.813), (0.165, 0.92),
           (0.205, 1.03)]]
WELT = [(0.162, 0.806), (0.222, 0.820), (0.220, 0.842), (0.160, 0.829)]
FLAP = [(0.128, 0.680), (0.196, 0.692), (0.194, 0.728), (0.126, 0.716)]
ALL = [(-1, 0), (1, 0), (1, 2), (-1, 2)]

jacket = Clay((-0.26, -0.18, 0.57), (0.36, 0.13, 1.20), 0.0030).add(solid(body, 0.017)).keep(area(JACKET), 0.003)
# no back, and too small
jacket.cut(area(ALL, 1, 0.004), 0.004).cut(area(CHEST, -1, 0.1), 0.003).cut(area(BELLY, -1, 0.1), 0.003)
jacket.uneven(9, 0.004, 11).folds(10, 0.006, 12, (1, 1, 1.5))
pulls = [[(0.010 + math.cos(a) * d * far, 0.800 + math.sin(a) * d * far + 0.010 * d * d) for d in (0.25, 0.6, 1.0)] for a,
         far in ((2.95, 0.12), (3.35, 0.13), (3.75, 0.12), (0.05, 0.17), (-0.40, 0.15), (0.45, 0.16))]
jacket.carve([drape(jacket, line) for line in pulls], 0.0034, 0.014)
for cut, lift in ((LAPELS[0], 0.0065), (LAPELS[1], 0.0065), (WELT, 0.005), (FLAP, 0.0055)):
    jacket.add(solid(layer(jacket, cut, lift)), 0.001)
jacket.merge(jacket.blank().add(solid(relief, 0.004)).keep(area(JACKET)).cut(area(ALL, 1, 0.004)).cut(area(CHEST, -1, 0.1)).cut(area(BELLY, -1, 0.1)), 0.004)
seams = [drape(jacket, line) for line in (LAPELS[0][1:7], LAPELS[1][1:7], FLAP[:2], WELT[:2])]
middle = beside([(0.010, 0.55), (0.030, 0.75), (0.105, 0.95), (0.135, 1.25)])
slant = [beside([(-0.010, 1.07), (-0.030, 0.90), (-0.012, 0.80)]), beside([(0.220, 1.10), (0.180, 0.92), (0.050, 0.80)])]
on_lapel = [area(cut)[2] for cut in LAPELS]


def across(p):
    out = middle(p)
    for inside, way in zip(on_lapel, slant):
        out = np.where(inside(p[:, 0], p[:, 1], p[:, 2]) < 0.001, way(p), out)
    return out


who.add(Piece("Jacket", jacket, wool, 2700, masks={"across": across, "thread": stitches(seams)}, weights=hold, thin=True))
dressed = jacket.blank().add(solid(body, 0.003)).merge(jacket)
collar = Clay((-0.20, -0.18, 0.97), (0.38, 0.13, 1.28), 0.0028).add(solid(body, 0.019))
collar.keep(area([(-0.130, 1.012), (0.0, 1.042), (0.15, 1.096), (0.38, 1.160), (0.38, 1.232), (0.15, 1.158), (0.0, 1.098), (-0.130, 1.066)]), 0.003)
collar.cut(area([(0.080, 1.05), (0.092, 1.098), (0.060, 1.15), (0.128, 1.17), (0.096, 1.098), (0.112, 1.06)], -1, 0.1), 0.003).uneven(12, 0.004, 9)
for wing in ([(-0.010, 1.098), (0.080, 1.122), (0.052, 1.050)], [(0.110, 1.134), (0.200, 1.166), (0.166, 1.082)]):
    collar.add(solid(layer(body, wing, 0.030, 0.0028)), 0.002)
who.add(Piece("Collar", collar, linen, 560, weights=hold, thin=True))

# hangs straight, he does not
TIE = [(0.084, 1.060), (0.112, 1.066), (0.106, 0.97), (0.104, 0.895), (0.078, 0.862), (0.056, 0.892), (0.074, 0.97)]
tie = layer(dressed, TIE, 0.0105, 0.0026, 0.004).uneven(14, 0.004, 15)
tie.add(solid(layer(dressed, [(0.068, 1.100), (0.130, 1.116), (0.114, 1.052), (0.086, 1.046)], 0.026, 0.0026, 0.008)), 0.003)
tie.carve([drape(tie, [(0.096, 1.035), (0.090, 0.99), (0.086, 0.94)])], 0.0022, 0.012)
knot = [V(p) for p in drape(dressed, [(0.099, 1.072), (0.105, 0.970), (0.078, 0.862)], 0.005, 1)]
who.bones.update(chain("tie", knot, "chest", 0.05))


def on_tie(p):
    """It hangs from the knot."""
    first, second = smoothstep(1.085, 1.045, p[:, 2]), smoothstep(0.990, 0.940, p[:, 2])
    return {**{k: w * (1 - first) for k, w in hold(p).items()}, "tie1": first * (1 - second), "tie2": first * second}


who.add(Piece("Tie", tie, silk, 300, weights=on_tie, thin=True))
kerchief = layer(jacket, [(0.166, 0.818), (0.154, 0.873), (0.174, 0.860), (0.190, 0.906), (0.204, 0.863), (0.224, 0.886), (0.218, 0.834)],
                 0.011, 0.0026, 0.003)
kerchief.cut(solid(layer(jacket, WELT, 0.006, 0.0026)))
who.add(Piece("Kerchief", kerchief, linen, 130, weights=hold))
p = V(drape(jacket, [(0.010, 0.801), (0.011, 0.801)])[0])
button = Clay(p - V((0.03, 0.03, 0.03)), p + V((0.03, 0.03, 0.03)), 0.0014)
button.add(disc(p + V((0, -0.003, 0)), (0.25, -1, 0.2), 0.0195, 0.005, 0.003)).cut(disc(p + V((0.002, -0.0085, 0.002)), (0.25, -1, 0.2), 0.0130, 0.0025,
                                                                                        0.001), 0.002)
for a in np.arange(4) * math.pi / 2 + 0.7:
    button.cut(limb(p + V((0.005 * math.cos(a), -0.03, 0.005 * math.sin(a))), 0.0018, p + V((0.005 * math.cos(a), 0, 0.005 * math.sin(a))), 0.0018))
who.add(Piece("Button", button, horn, 70, bone="spine"))

# behind: bows, as on a doctor's gown
for n, (bx, bz, tilt) in enumerate(((0.110, 0.985, 0.10), (0.020, 0.725, -0.05)), 1):
    lie = lambda x: bz + (x - bx) * tilt
    ribbon = Clay((-0.26, -0.16, bz - 0.06), (0.36, 0.15, bz + 0.06), 0.0030).add(solid(body, 0.0085))
    ribbon.keep(area([(-0.3, lie(-0.3) - 0.011), (0.4, lie(0.4) - 0.011), (0.4, lie(0.4) + 0.011), (-0.3, lie(-0.3) + 0.011)], 1, 0.012), 0.002)
    p = V(who.back(bx, bz, 0.012))
    bow = Clay(p - V((0.12, 0.04, 0.13)), p + V((0.12, 0.04, 0.07)), 0.0028).add(ball(p + V((0, 0.006, 0)), (0.014, 0.014, 0.014)))
    for s in (-1, 1):
        bow.add(rope([p, p + V((s * 0.040, 0.010, 0.030)), p + V((s * 0.078, 0.006, 0.016)), p + V((s * 0.070, 0.006, -0.012)),
                      p + V((s * 0.030, 0.008, -0.006)), p], 0.0070, 4), 0.003)
        bow.add(rope([p, p + V((s * 0.030, 0.004, -0.040)), p + V((s * 0.042, -0.002, -0.095))], 0.0075, 4), 0.003)
    who.add(Piece(f"Ribbon{n}", ribbon, silk, 130, weights=hold, thin=True), Piece(f"Bow{n}", bow, silk, 260, weights=hold, thin=True))

# --------------------------------------------------------- long thin arms and legs

ARMS = {".R": [(-0.045, 1.000), (-0.300, 0.800), (-0.395, 0.505)], ".L": [(0.262, 1.070), (0.478, 0.820), (0.418, 0.505)]}
bruised = lambda p: np.maximum(who.veins(p[:, 0], p[:, 2]), who._bruise(p))
for side, points in ARMS.items():
    s = -1 if side == ".R" else 1
    a, b, c = (on_board(*points[0]) + V((d * (q[0] - points[0][0]), 0, q[1] - points[0][1])) for d, q in zip((1, 1, 1), points))
    way = (c - b).normalized()
    arm = Clay(np.min([a, b, c], 0) - (0.13, 0.085, 0.30), np.max([a, b, c], 0) + (0.13, 0.085, 0.08), 0.0030)
    arm.add(flat_rope([(a.x, a.z, 0.038), ((a.x + b.x) / 2, (a.z + b.z) / 2, 0.025), (b.x, b.z, 0.024),
                       (b.x * 0.65 + c.x * 0.35, b.z * 0.65 + c.z * 0.35, 0.028), (c.x, c.z, 0.0165)], a.y, 0.021))
    arm.add(ball(b + V((s * 0.008, 0, 0)), (0.031, 0.025, 0.030)), 0.015).add(ball(c, (0.021, 0.022, 0.020)), 0.010)                         # knobbly joints
    palm = c + way * 0.055
    arm.add(flat_rope([(c.x, c.z, 0.016), (palm.x, palm.z, 0.030)], a.y, 0.017, 1), 0.012)
    tips, knuckles, fingers = [], [], {}
    # one finger too many, and all too long
    for k, (lean, long) in enumerate(((-46, 0.120), (-20, 0.185), (-3, 0.215), (15, 0.190), (38, 0.150))):
        off = (k - 2) * 0.0145
        root = palm + V((off, 0, 0.004 * abs(k - 2)))
        if s < 0:                                                                # wound round the handle of the case
            line = [root, root + V((off * 0.4, -0.030, -0.020)), root + V((off * 0.7, -0.036, -0.052)), root + V((off * 0.9, -0.010, -0.072)),
                    root + V((off, 0.026, -0.058)), root + V((off * 1.1, 0.032, -0.026))]
        else:
            dir_ = V((math.sin(math.radians(lean)), 0, -math.cos(math.radians(lean))))
            line = [root, root + dir_ * long * 0.36 + V((0.008 * (k % 2), -0.012, 0)), root + dir_ * long * 0.70 + V((-0.006 * (k % 2), -0.020, 0)),
                    root + V((dir_.x * long * 0.8, -0.004, dir_.z * long))]
        arm.add(rope([(*p, rr) for p, rr in zip(line, (0.0110, 0.0118, 0.0098, 0.0100, 0.0090, 0.0080))], 0, 4), 0.007)
        for p in line[1:-1]:
            arm.add(ball(p, 0.0132), 0.005)
        if s > 0:
            fingers.update(chain(f"finger{k + 1}", [root, line[1], line[-1]], "hand.L", 0.02, soft=0.012))
        tips.append((line[-1], (line[-1] - line[-2]).normalized()))
        knuckles += line[1:-1]
    arm.uneven(14, 0.004, 31 + s).folds(30, 0.0022, 33 + s, (1, 1, 1))
    bones = ["upperarm" + side, "forearm" + side, "hand" + side]
    who.bones.update({bones[0]: Bone(a, b, "flap" + side, 0.05, (0, -1, 0)), bones[1]: Bone(b, c, bones[0], 0.05, (0, -1, 0)),
                      bones[2]: Bone(c, c + way * (0.13 if s < 0 else 0.06), bones[1], 0.08 if s < 0 else 0.04, (0, -1, 0)), **fingers})
    who.clays["arm" + side] = arm
    who.add(Piece("Arm" + side, arm, who.skin, 1600, "Skin", {"flush": near(*[(p, 0.024) for p in knuckles], (b, 0.05)), "belly": who._pale, "line": bruised,
                                                              "wet": who._wet, "spots": lambda p: np.full(len(p), 0.8)},
                  only=["flap" + side, *bones, *fingers], thin=True))
    for n, (p, d) in enumerate(tips):
        one = sculpt.Clay(np.array(p) - 0.035, np.array(p) + 0.035, 0.0018)
        one.add(rope([(*(p - d * 0.006 + V((0, -0.004, 0))), 0.0066), (*(p + d * 0.010 + V((0, -0.006, 0))), 0.0052), (*(p + d * 0.026), 0.0014)], 0, 3))
        who.add(Piece(f"Claw{n}{side}", one, claw, 18, "Skin", bone=f"finger{n + 1}2" if fingers else bones[2], thin=True))
    end = c + (b - c) * 0.34                                                     # much too short
    sleeve = Clay(arm.low, arm.low + arm.voxel * (arm.count - 1), 0.0030).add(solid(arm, 0.016)).add(ball(a + V((s * 0.004, 0, 0.010)), (0.058, 0.046, 0.050)),
                                                                                                     0.03)
    sleeve.folds(13, 0.009, 21 + s, (1, 1, 1.5)).uneven(12, 0.004, 23).cut(half_space(end, -way), 0.003)
    who.clays["sleeve" + side] = sleeve
    who.add(Piece("Sleeve" + side, sleeve, wool, 740, masks={"across": beside([(p.x, p.z) for p in (a + (a - b), a, b, c + way)])},
                  only=["flap" + side, *bones[:2]], thin=True))
    cuff = Clay(arm.low, arm.low + arm.voxel * (arm.count - 1), 0.0030).add(solid(arm, 0.0120)).keep(half_space(end + way * 0.036, way),
                                                                                                     0.003).cut(half_space(end - way * 0.02, way),
                                                                                                             0.002).uneven(20, 0.004, 3)
    who.add(Piece("Cuff" + side, cuff, linen, 180, bone=bones[1]))

LEGS_AT = {".R": [(-0.055, 0.610), (-0.125, 0.350), (-0.070, 0.085)], ".L": [(0.105, 0.610), (0.172, 0.335), (0.128, 0.085)]}
WAIST = [(-0.3, 0.0), (0.4, 0.0), (0.4, 0.668), (0.06, 0.632), (-0.06, 0.632), (-0.3, 0.655)]
trousers = Clay((-0.27, -0.16, 0.22), (0.33, 0.13, 0.70), 0.0032).add(solid(body, 0.014)).keep(area(WAIST), 0.003)
for side, points in LEGS_AT.items():
    a, b, c = (on_board(points[0][0], points[0][1]) + V((q[0] - points[0][0], 0, q[1] - points[0][1])) for q in points)
    end = b + (c - b) * 0.26
    trousers.add(flat_rope([(a.x, a.z + 0.02, 0.066), ((a.x + b.x) / 2, (a.z + b.z) / 2, 0.053), (b.x, b.z, 0.047), (end.x, end.z - 0.03, 0.052)], a.y, 0.038),
                 0.02)
    LEGS_AT[side] = [a, b, c, end]
trousers.folds(12, 0.008, 31, (1, 1, 1.6)).uneven(10, 0.004, 32)
trousers.merge(trousers.blank().add(solid(relief, 0.004)).keep(area(WAIST)), 0.004)
for a, b, c, end in LEGS_AT.values():
    trousers.cut(both(half_space(end, b - c), ball(c + (end - c) * 0.3, 0.19)), 0.003)
crease = [beside([(a.x * 2 - b.x, a.z * 2 - b.z), (b.x, b.z), (c.x, c.z)]) for a, b, c, _ in LEGS_AT.values()]
gap_x = (LEGS_AT[".R"][0].x + LEGS_AT[".L"][0].x) / 2


def on_legs(p):
    """The top moves with the board, the rest with thigh and shin of its side."""
    low, knee = 1 - smoothstep(0.53, 0.62, p[:, 2]), 1 - smoothstep(0.315, 0.385, p[:, 2])
    right = smoothstep(0.012, -0.012, p[:, 0] - gap_x)
    out = {k: v * (1 - low) for k, v in hold(p).items()}
    for side, share_ in ((".R", right), (".L", 1 - right)):
        out.update({"thigh" + side: low * share_ * (1 - knee), "shin" + side: low * share_ * knee})
    return out


who.add(Piece("Trousers", trousers, wool, 1450, masks={"across": lambda p: np.where(p[:, 0] < gap_x, crease[0](p), crease[1](p))}, weights=on_legs, thin=True))
for side, (a, b, c, end) in LEGS_AT.items():
    who.bones.update({"thigh" + side: Bone(a, b, "hips", 0.07, (0, -1, 0)), "shin" + side: Bone(b, c, "thigh" + side, 0.06, (0, -1, 0)),
                      "foot" + side: Bone(c, c + V((-0.16, 0, -0.03)), "shin" + side, 0.06)})
    shin = Clay((min(b.x, c.x) - 0.06, a.y - 0.06, 0.03), (max(b.x, c.x) + 0.06, a.y + 0.06, b.z + 0.04), 0.0030)
    shin.add(flat_rope([(b.x, b.z, 0.030), (b.x * 0.6 + c.x * 0.4, b.z * 0.6 + c.z * 0.4, 0.021), (c.x, c.z, 0.017)], a.y, 0.020)).uneven(18, 0.005,
            35).folds(34, 0.002, 36)
    who.add(Piece("Shin" + side, shin, who.skin, 260, "Skin", {"belly": who._pale, "spots": lambda p: np.full(len(p), 0.9), "flush": near((c, 0.06))},
                  bone="shin" + side))
    sock = Clay((c.x - 0.07, a.y - 0.07, 0.06), (c.x + 0.07, a.y + 0.07, 0.17), 0.0028)
    for n, (up, wide) in enumerate(((0.135, 0.036), (0.118, 0.041), (0.100, 0.038))):                                                         # slipped down
        sock.add(ring((c.x + 0.003 * (-1) ** n, a.y, up), (0.1 * (-1) ** n, 0, 1), (wide, wide * 0.86), 0.0115, 18), 0.006)
    sock.add(limb((c.x, a.y, 0.07), 0.034, (c.x, a.y, 0.125), 0.030), 0.006)
    at = lambda pts: [(c.x + x, z) for x, z in pts]
    taper = lambda wide: lambda x, z: wide - 0.026 * smoothstep(c.x - 0.08, c.x - 0.22, x)
    shoe = Clay((c.x - 0.28, a.y - 0.07, -0.005), (c.x + 0.10, a.y + 0.07, 0.12), 0.0026)
    shoe.add(plate(curve(at([(0.050, 0.016), (0.056, 0.045), (0.044, 0.088), (-0.040, 0.090), (-0.085, 0.064), (-0.150, 0.056), (-0.215, 0.064),
                             (-0.232, 0.048), (-0.215, 0.026), (-0.10, 0.014)]), 4, True)[:-1], a.y, taper(0.082), 0.022))
    shoe.uneven(16, 0.005, 37).cut(ball((c.x, a.y, 0.104), (0.033, 0.028, 0.030)), 0.006)
    shoe.carve([[(c.x - 0.110 - 0.022 * n, a.y + y_, 0.066 - abs(y_) * 0.4) for y_ in np.linspace(-0.045, 0.045, 7)] for n in range(3)], 0.0020, 0.006)
    shoe.add(plate(at([(0.058, 0.0), (0.058, 0.018), (-0.08, 0.018), (-0.215, 0.034), (-0.234, 0.030), (-0.10, 0.006), (-0.010, 0.006), (-0.014, 0.0)]), a.y,
                   taper(0.092), 0.004), 0.001)
    who.add(Piece("Sock" + side, sock, silk, 200, bone="foot" + side), Piece("Shoe" + side, shoe, polish, 480, bone="foot" + side))

# ------------------------------------------------------- the bowler and the feelers

HAT = who.hat
dome_line = curve([(-0.158, -0.02), (-0.170, 0.05), (-0.160, 0.120), (-0.122, 0.172), (-0.048, 0.196), (0.030, 0.194), (0.100, 0.174), (0.148, 0.126),
                   (0.164, 0.05), (0.156, -0.02)], 4, True)[:-1]
hat = Clay((-0.31, -0.12, -0.04), (0.31, 0.12, 0.23), 0.0029)
hat.add(plate(dome_line, 0, lambda x, z: 0.132 * np.sqrt(np.clip(1 - (x / 0.20) ** 4, 0.05, 1)) * np.sqrt(np.clip(1 - (np.maximum(z, 0) / 0.235) ** 3, 0.05,
        1)), 0.034))
# somebody sat on it
hat.cut(ball((0.060, -0.01, 0.216), (0.070, 0.08, 0.050), (0, 14, 0)), 0.03).uneven(8, 0.008, 41)
dome = hat.copy()
rise = lambda x: 0.060 * np.clip(np.abs(x + 0.01) / 0.27, 0, 1.2) ** 3.2 - 0.010 * np.sin(x * 14)
hat.add((np.array((-0.285, -0.10, -0.02)), np.array((0.285, 0.10, 0.10)), lambda x, y,
         z: np.maximum(np.abs(z - rise(x)) - 0.005, (np.sqrt((x / 0.275) ** 2 + (y / 0.092) ** 2) - 1) * 0.092)), 0.010)
hat.add(rope([(0.275 * math.cos(a), 0.092 * math.sin(a), float(rise(0.275 * math.cos(a)))) for a in np.linspace(0, math.tau, 44, False)], 0.0085, 1, True),
        0.005)
FEELERS = {"feelerA": [(-0.070, -0.010, 0.120, 0.0150), (-0.085, -0.012, 0.215, 0.0125), (-0.125, -0.016, 0.320, 0.0105), (-0.205, -0.022, 0.385, 0.0090),
                       (-0.290, -0.030, 0.375, 0.0078), (-0.335, -0.034, 0.315, 0.0070)],
           "feelerB": [(0.045, 0.005, 0.110, 0.0140), (0.066, 0.004, 0.200, 0.0115), (0.060, 0.006, 0.275, 0.0100), (0.120, 0.008, 0.345, 0.0085),
                       (0.190, 0.010, 0.330, 0.0074)]}
for line in FEELERS.values():                                                    # the felt is torn where they come out
    x, y, z = line[1][:3]
    for a in np.linspace(0, math.tau, 7, False):
        hat.add(rope([(x + math.cos(a) * 0.016, y + math.sin(a) * 0.016, z - 0.040), (x + math.cos(a) * 0.022, y + math.sin(a) * 0.022, z - 0.020),
                      (x + math.cos(a) * 0.033, y + math.sin(a) * 0.030, z - 0.012 + 0.006 * math.sin(a * 3))], 0.0048, 3), 0.003)
hollow = dome.copy()
hollow.d = dome.d + 0.0105
deep = int((0.030 - dome.low[2]) / dome.voxel)
hollow.d[:, :, :deep] = hollow.d[:, :, deep:deep + 1]                           # open below
hat.without(hollow, 0.0, 0.003)
band = Clay((-0.21, -0.10, 0.0), (0.21, 0.10, 0.08), 0.0028).add(solid(dome, 0.006)).keep(block((0, 0, 0.040), (1, 1, 0.046), 0.003), 0.003)
band.cut(solid(dome, -0.004))
for piece in (Piece("Hat", hat, felt, 1500, bone="hat", thin=True), Piece("Band", band, silk, 190, bone="hat", thin=True)):
    put(piece, HAT)
who.bones["hat"] = Bone(HAT @ V((0, 0, 0)), HAT @ V((0, 0, 0.18)), "head", 0.2)
for name, line in FEELERS.items():
    line = [(-0.064, -0.004, 0.062, 0.0165) if name == "feelerA" else (0.022, 0.002, 0.060, 0.0150), *line]                                 # out of the brain
    path = [HAT @ V(p[:3]) for p in line]
    full = curve([(*p, q[3]) for p, q in zip(path, line)], 6)
    feeler = Clay(np.min(path, 0) - 0.04, np.max(path, 0) + 0.04, 0.0020).add(rope(full, 0, 1))
    for p in full[3::3]:
        feeler.add(ball(p[:3], float(p[3]) * 1.38), 0.003)                       # joint after joint
    bud = V(full[-1][:3])
    feeler.add(ball(bud + V((0, 0, -0.008)), (0.017, 0.015, 0.024)), 0.006)
    for a in np.linspace(0, math.tau, 6, False):
        feeler.add(limb(bud + V((0, 0, -0.022)), 0.0040, bud + V((math.cos(a) * 0.019, math.sin(a) * 0.016, -0.046)), 0.0024), 0.004)
    who.bones.update(chain(name, path[2:], "brain", 0.03))
    who.add(Piece(name.capitalize(), feeler, who.skin, 440, "Skin", {"flush": near((bud, 0.06)), "line": bruised, "wet": lambda p: np.ones(len(p))},
                  only=["brain", *[f"{name}{i}" for i in range(1, len(path) - 2)]], thin=True))

# -------------------------------------------------------- what lives under the hat

brain = Clay((-0.13, -0.06, 0.0), (0.09, 0.06, 0.13), 0.0021).add(ball((-0.030, 0, 0.056), (0.074, 0.036, 0.037)))
brain.add(ball((-0.066, -0.002, 0.060), (0.040, 0.035, 0.034)), 0.010).add(ball((0.012, 0.002, 0.058), (0.038, 0.033, 0.033)), 0.010)
brain.folds(40, 0.0075, 61, (1, 1, 1), 0.42).uneven(16, 0.003, 62)
c, r = V((-0.038, -0.029, 0.066)), 0.0170
brain.cut(ball(c, r * 1.02)).cut(limb(c, r * 0.9, c - V((0, 0.05, 0)), r * 1.3),
                                 0.002).cut(rope([(-0.068, -0.036, 0.040), (-0.034, -0.040, 0.035), (-0.002, -0.036, 0.041)], 0.003, 4),
                                                               0.003)
put(Piece("Brain", brain, grey, 340, "Skin", {"line": lambda p: smoothstep(0.35, 0.05, np.abs(noise(*p.T, 30, 63))) * 0.35,
                                              "wet": lambda p: np.ones(len(p)), "deep": near(((-0.034, -0.038, 0.037), 0.034))}, bone="brain", thin=True), HAT)
who.add(eye("4", HAT @ c, r, white="#f0e6c0", iris="#c9c23a", vein="#b8322f", look=(-0.1, -1, 0.05), iris_size=27, pupil_size=10, parent="brain", faces=70),
        shutter("Lid4", HAT @ c, r, 35, 120, 60, "brain"))
who.bones["brain"] = Bone(HAT @ V((-0.030, 0, 0.030)), HAT @ V((-0.030, 0, 0.095)), "head", 0.05)
fangs = sculpt.Clay((-0.08, -0.06, 0.02), (0.01, -0.02, 0.06), 0.0009)
for x, up, long in ((-0.058, 1, 0.012), (-0.047, -1, 0.015), (-0.033, 1, 0.010), (-0.022, -1, 0.011), (-0.012, 1, 0.013)):
    z = float(np.interp(x, (-0.068, -0.034, -0.002), (0.040, 0.035, 0.041)))
    fangs.add(limb((x, -0.0385, z - up * 0.003), 0.0026, (x + 0.002, -0.0425, z + up * long), 0.0007))
fangs.add(rope([(-0.060, -0.0365, 0.0385), (-0.034, -0.0385, 0.035), (-0.010, -0.0365, 0.0395)], 0.0016, 2))
TINY = HAT @ Matrix.Translation((-0.026, 0.002, 0.0905)) @ Matrix.Rotation(math.radians(10), 4, "Y")
tiny = sculpt.Clay((-0.045, -0.045, -0.012), (0.045, 0.045, 0.045), 0.0016).add(ball((0, 0, 0.004), (0.0240, 0.0230, 0.0300)))
tiny.cut(half_space((0, 0, 0), (0, 0, 1))).add(disc((0, 0, 0.001), (0, 0, 1), 0.0375, 0.0027, 0.0015),
                                               0.004).cut(ball((0.008, 0, 0.040), (0.016, 0.02, 0.012)), 0.01)
tape = sculpt.Clay((-0.035, -0.035, -0.01), (0.035, 0.035, 0.03), 0.0014).add(ring((0, 0, 0.0075), (0, 0, 1), 0.0233, 0.0036, 20))
for name, clay, mat, faces, where, bone in (("Fangs", fangs, needle, 60, HAT, "brain"), ("Tiny", tiny, felt, 130, TINY, "tiny"),
                                            ("Tape", tape, silk, 50, TINY, "tiny")):
    put(Piece(name, clay, mat, faces, "Skin" if name == "Fangs" else "Cloth", bone=bone, thin=True), where)
who.bones["tiny"] = Bone(TINY @ V((0, 0, 0)), TINY @ V((0, 0, 0.03)), "brain", 0.03)
for name, line in (("stubA", [(-0.092, -0.014, 0.060), (-0.118, -0.030, 0.082), (-0.072, -0.030, 0.0975)]),
                   ("stubB", [(0.034, -0.014, 0.058), (0.060, -0.032, 0.046), (0.028, -0.043, 0.030)])):
    a, b, c = (HAT @ V(q) for q in line)
    stub = sculpt.Clay(np.min((a, b, c), 0) - 0.025, np.max((a, b, c), 0) + 0.025, 0.0013)
    stub.add(rope([(*a, 0.0062), (*b, 0.0044), (*c, 0.0040)], 0, 3)).add(ball(c, 0.0072), 0.004)
    for n in (-1, 0, 1):
        stub.add(limb(c, 0.0034, c + (c - b).normalized() * 0.016 + V((0, -0.002, n * 0.008)), 0.0022), 0.002)
    who.bones.update(chain(name, [a, b, c], "brain", 0.02, soft=0.006))
    who.add(Piece(name.capitalize(), stub, grey, 90, "Skin", {"flush": near((c, 0.02)), "wet": lambda p: np.ones(len(p))},
                  only=["brain", name + "1", name + "2"], thin=True))

# ------------------------------------------------- monocle, teeth and what drips

c, r = who.eyes[".R"]
way = V((0.06, -1, 0.02)).normalized()
lens = c + way * r * 0.74
glass = Clay(c - V((0.17, 0.17, 0.17)), c + V((0.17, 0.04, 0.16)), 0.0022).add(ring(lens, way, r * 1.06, 0.0078, 44))
for a in (1.15, 3.45, 5.55):                                                     # hooked into the skin, or it would fall
    out = V((math.cos(a), 0, math.sin(a)))
    glass.add(rope([lens + out * r * 1.06, lens + out * r * 1.20 + V((0, 0.010, 0)),
                    V(drape(body, [(c.x + out.x * r * 1.30, c.z + out.z * r * 1.30)] * 2, -0.006)[0])], 0.0042, 5), 0.002)
loop = lens + V((r * 0.79, 0.004, -r * 0.79))
glass.add(ring(loop + V((0.006, 0, -0.006)), (0, -1, 0), 0.0085, 0.0030, 14), 0.001)
who.add(Piece("Monocle", glass, gold, 400, bone="monocle", thin=True))
who.bones["monocle"] = Bone(c, c + way * 0.12, "head", 0.1)
start, stop = loop + V((0.012, -0.001, -0.014)), V(drape(jacket, [(0.222, 1.055), (0.223, 1.055)], 0.003)[0])
hang = drape([body, collar, jacket], [(start.x + 0.022, start.z - 0.07), (0.075, 1.265), (0.135, 1.185), (0.190, 1.125), (0.212, 1.085)], 0.007, 8)
# it lies on top of the folds
hang = [V((p[0], min(q[1] for q in hang[max(0, n - 2):n + 3]), p[2])) for n, p in enumerate(hang)][::2]
cord = Clay((-0.10, -0.24, 1.02), (0.28, 0.02, 1.46), 0.0022).add(rope([start, *hang, stop], 0.0042, 2)).add(ball(stop, 0.0085), 0.002)
who.bones["cord"] = Bone(hang[6], hang[6] + V((0, 0, -0.1)), "head", 0.1)


def on_cord(p):
    first, end = smoothstep(start.z - 0.10, start.z, p[:, 2]), smoothstep(1.18, 1.10, p[:, 2])
    return {"monocle": first, "chest": end, "cord": 1 - first - end}


who.add(Piece("Cord", cord, cord_silk, 180, weights=on_cord, thin=True))

rng = np.random.default_rng(12)
# far too long for a mouth that is shut
for name, up, count, bone in (("NeedlesUp", 1, 12, "head"), ("NeedlesLow", -1, 11, "jaw")):
    teeth = sculpt.Clay((-0.36, -0.22, 1.08), (0.08, 0.04, 1.30), 0.0017)
    roots = []
    for i in range(count):
        at_ = 2.2 + (i + 0.5 * (up < 0)) * 10.6 / count + rng.uniform(-0.18, 0.18)
        x, z, w = (float(np.interp(at_, range(len(who.gap)), who.gap[:, j])) for j in range(3))
        y = float(who.surface(max(x, who.mouth_edge[0] + 0.02), z))
        long = rng.uniform(0.030, 0.062) * (1.35 if i % 4 == 1 else 0.85)
        root = V((x, y + 0.002, z + up * 0.008))
        teeth.add(rope([(*root, 0.0064), (*(root + V((rng.uniform(-0.004, 0.004), -0.019, -up * long * 0.45))), 0.0048),
                        (*(root + V((rng.uniform(-0.012, 0.012), -0.021, -up * long))), 0.0012)], 0, 4), 0.001)
        roots.append(root)
    teeth.add(rope(roots, 0.0048, 2), 0.002)
    who.add(Piece(name, teeth, needle, 360, "Skin", {"flush": lambda p, z0=np.array([q.z for q in roots]), x0=np.array([q.x for q in roots]),
                                                     up=up: smoothstep(-0.006, 0.006, up * (p[:, 2] - np.interp(p[:, 0], x0, z0)))}, bone=bone, thin=True))

lip = who.lip_lines["lower"]
drips = []
for i, long in ((2, 0.150), (6, 0.050), (11, 0.085)):
    x, z, w = lip[i]
    p = V((x, float(who.surface(max(x, who.mouth_edge[0] + 0.02), z)) - 0.016, z - 0.004))
    drips.append([p, p + V((0.003, -0.006, -long * 0.4)), p + V((-0.002, -0.006, -long * 0.8)), p + V((0, -0.005, -long))])
nose = on_board(-0.528, 1.246)
drips.append([nose + V((0, 0, 0.012)), nose + V((0.002, -0.002, -0.022)), nose + V((0, -0.002, -0.050))])
for n, line in enumerate(drips, 1):
    spit = sculpt.Clay(np.min(line, 0) - 0.03, np.max(line, 0) + 0.03, 0.0018)
    radii = [0.0085, 0.0034, 0.0028, 0.0040][:len(line) - 1] + [0.0040]
    spit.add(rope([(*p, rr) for p, rr in zip(line, radii)], 0, 4)).add(ball(line[-1] - V((0, 0, 0.004)), (0.0095, 0.0090, 0.0125)), 0.006)
    who.bones[f"drip{n}"] = Bone(line[0], line[-1], "jaw" if n < 4 else "nose2", 0.03)
    who.add(Piece(f"Drip{n}", spit, drool_mat, 65, "Skin", bone=f"drip{n}", thin=True))

# --------------------------------------------------------------- the briefcase

grip = who.bones["hand.R"].head + (who.bones["hand.R"].tail - who.bones["hand.R"].head).normalized() * 0.055 + V((0, -0.004, -0.050))
# the middle of its upper edge
CASE = Matrix.Translation(grip + V((0, 0, -0.056))) @ Matrix.Rotation(math.radians(5), 4, "Y")
w, h = 0.36, 0.235
case = Clay((-0.23, -0.05, -h - 0.03), (0.23, 0.05, 0.08), 0.0026)
case.add(plate([(-w / 2, 0.0), (w / 2, 0.0), (w / 2, -h), (-w / 2, -h)], 0, lambda x,
               z: 0.028 + 0.016 * np.cos(np.clip(x / w * 3, -1.5, 1.5)) * np.cos(np.clip((z + h / 2) / h * 3, -1.5, 1.5)), 0.009))
case.uneven(7, 0.007, 51)
point = -h * 0.64
on_case = lambda pts: [skin_point(case, (x, 0, z), (x, -1, z), 0, 0.2) for x, z in pts]
flap = case.copy().swell(0.006)
flap.keep(both(plate([(-w / 2 - 0.02, 0.02), (w / 2 + 0.02, 0.02), (w / 2 + 0.02, -0.006), (0.012, point), (-0.012, point), (-w / 2 - 0.02, -0.006)], 0, 9,
                     0.001), half_space((0, 0, 0), (0, 1, 0))), 0.003)
case.merge(flap, 0.001)
case_seams = [on_case(line) for line in ([(-w / 2 + 0.012, -h + 0.013), (w / 2 - 0.012, -h + 0.013)], [(-w / 2 + 0.012, -0.05), (-w / 2 + 0.012, -h + 0.013)],
                                         [(w / 2 - 0.012, -0.05), (w / 2 - 0.012, -h + 0.013)],
                                         [(-w / 2 + 0.018, -0.022), (-0.008, point + 0.014)], [(w / 2 - 0.018, -0.022), (0.008, point + 0.014)])]
case.add(rope([(-0.062, 0, -0.004, 0.010), (-0.057, 0, 0.038, 0.0095), (-0.03, 0, 0.056, 0.011), (0.03, 0, 0.056, 0.011), (0.057, 0, 0.038, 0.0095),
               (0.062, 0, -0.004, 0.010)], 0, 5), 0.003)
p = V(on_case([(0, point + 0.008)])[0])
seal = Clay(p - V((0.05, 0.03, 0.05)), p + V((0.05, 0.03, 0.05)), 0.0020)
seal.add(ball(p, (0.029, 0.009, 0.028))).add(ball(p + V((0.017, 0, -0.016)), (0.013, 0.007, 0.013)),
                                             0.008).cut(disc(p + V((0, -0.011, 0)), (0, -1, 0), 0.017, 0.006, 0.002), 0.003)
sheets = Clay((-0.25, -0.03, -0.19), (-0.08, 0.03, 0.05), 0.0026)
sheets.add(block((-0.150, 0.004, -0.060), (0.12, 0.006, 0.16), 0.002, (0, 8, 0))).add(block((-0.138, 0.012, -0.045), (0.12, 0.006, 0.16), 0.002, (0, -7, 0)))
LODGER = [(0.085, -0.004, -0.020, 0.015), (0.118, -0.026, -0.052, 0.0145), (0.134, -0.034, -0.105, 0.0125), (0.120, -0.034, -0.168, 0.0105),
          (0.082, -0.036, -0.205, 0.0088), (0.050, -0.038, -0.186, 0.0072), (0.060, -0.038, -0.158, 0.0056)]
lodger = Clay((0.03, -0.07, -0.24), (0.17, 0.02, 0.01), 0.0020).add(rope(LODGER, 0, 6))
for x, y, z, rr in curve(LODGER, 6)[6::3]:
    lodger.add(ring((x - rr * 0.35, y - rr * 0.95, z), (0, -1, 0), rr * 0.42, rr * 0.20, 8), 0.001)                                          # suckers
for name, clay, mat, faces, masks in (("Lodger", lodger, tenant, 300, {"flush": lambda p: smoothstep(-0.040, -0.048, p[:, 1])}),
                                      ("Case", case, leather, 680, {"thread": stitches(case_seams, 0.0032, 380)}), ("Seal", seal, silk, 90, None),
                                      ("Sheets", sheets, paper, 80, None)):
    piece = Piece(name, clay, mat, faces, "Skin" if name == "Lodger" else "Cloth", masks, thin=name == "Lodger",
                  **({"only": ["case", "lodger1", "lodger2", "lodger3"]} if name == "Lodger" else {"bone": "case"}))
    put(piece, CASE)
who.bones["case"] = Bone(CASE @ V((0, 0, 0.055)), CASE @ V((0, 0, -0.2)), "hand.R", 0.2)
who.bones.update(chain("lodger", [CASE @ V(q[:3]) for q in LODGER[1:5]], "case", 0.02))

who.bury(window, depth=0.0012, pieces=("Body", "Fin"))                           # skin that nobody sees
who.bury(jacket, trousers, collar, depth=0.006, pieces=("Body", "Fin", "Insides"))
who.bury(who.clays["sleeve.R"], who.clays["sleeve.L"], pieces=("Arm.R", "Arm.L"))
if "--bare" in sys.argv:                                                         # a look under the bowler
    who.swap("Hat").swap("Band")
who.face = ((-0.12, 0, 1.37), 0.80)
who.finish("slat_sole", more_views={"suit": ((0.25, -1, 0.05), (0.03, 0, 0.85), 0.72), "hat": ((0.35, -1, 0.25), HAT @ V((0, 0, 0.15)), 0.75),
                                    "brain": ((0.1, -1, 0.15), HAT @ V((-0.02, 0, 0.08)), 0.34),
                                    "feet": ((-0.35, -1, 0.2), (0.0, 0, 0.17), 0.62), "case": ((-0.3, -1, 0.1), CASE @ V((0, 0, -0.1)), 0.50),
                                    "behind": ((-0.15, 1, 0.1), (0.05, 0, 0.90), 0.80)})
