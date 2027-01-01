"""Bertha, a Gob in a headscarf that is far too tight, with smeared make-up, and Mrs. Crumb, the parasite in her mouth:
she has four arms, a wasps' nest for a bun, curtains that drip, flowers with teeth, and knits something that never ends."""
import gc
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
from gobs import *
import creature
import layout  # noqa: F401, lays the textures out in fewer, larger pieces
import rescue

kit.reset()

# ------------------------------------------------------------------- colours

RED, BILE, BRUISE, BONE, MOULD, MUD = "#8e2f2a", "#c99a22", "#7a4a96", "#dccfa0", "#66763a", "#4a3022"


def cloth(name, color, rough=0.86, dab=45, contrast=1.5, relief=0.0008, weave=1500, wear=0.4, dirt=0.8, **prints):
    """Like fabric(), but each mask in prints paints a colour of its own, "mould" and "mud" make it dirty, and "wet" makes it dark and shiny."""
    s = Shader(name)
    broad, fine = s.dabs(dab, (0.45, 1, 1), 0.3), s.dabs(dab * 2.6, (0.4, 1, 1), 0.25)
    mottle = s.noise(dab * 0.25, 4, 0.55)
    up = s.node("ShaderNodeSeparateXYZ", [s.node("ShaderNodeNewGeometry", output="Normal")], output=2) * 0.5 + 0.5
    tone = (broad * 0.32 + fine * 0.2 + mottle * 0.6 - 0.52) * contrast + 0.5 + (up - 0.5) * 0.3

    def shades(c):
        return s.mix(s.mix(rgb(shift(c, -0.50)), rgb(c), tone.step(0.0, 0.5)), rgb(shift(c, 0.28)), tone.step(0.5, 1.0) * 0.7)
    c = shades(color)
    for key, other in {**prints, "mould": MOULD, "mud": MUD}.items():
        c = s.mix(c, shades(other), s.mask(key))
    hollow, wet = s.cavity(0.014), s.mask("wet")
    c = s.mix(c, rgb(shift(color, 0.45)), s.edges(0.004) * fine.step(0.05, 0.6) * wear)
    c = s.mix(c, rgb(shift(color, -0.75)), hollow * dirt)
    c = s.mix(c, rgb(shift(color, -0.80)), wet * 0.22)
    height = broad * 0.5 + fine * 0.35
    if weave:
        thread = s.node("ShaderNodeTexWave", {"Vector": s.coords(), "Scale": weave / 20, "Distortion": 1.5, "Detail": 1.0}, bands_direction="DIAGONAL")
        height = height * 0.7 + thread * 0.3
    return s.done(c, rough=fine * 0.14 + rough - 0.07 + hollow * 0.08 - wet * (rough - 0.16), height=height, depth=relief)


scarf_cloth = cloth("Scarf", RED, dab=16, weave=700, contrast=1.0, border=BILE, dots="#ecdc96", pus="#b9b23a", pores_="#4a1014")
lace = cloth("Lace", BONE, dab=22, rough=0.7, contrast=1.1, holes="#3d2026", vein="#a04f52")
wool = cloth("Wool", BRUISE, dab=60, rough=0.95, relief=0.0010, weave=0, contrast=0.8, second=BONE, third=BILE, rows="#1f1626")
rust = cloth("Rust", "#7a4327", rough=0.6, dab=40, weave=0, contrast=2.0, wear=0.9, raw="#a89a86")
rotten = cloth("Rotten", "#94714a", rough=0.75, dab=20, weave=0, contrast=1.7, flakes="#6fa3a0")
mat_hair = cloth("MatHair", "#7c5a30", rough=0.9, dab=70, weave=400, contrast=1.8, relief=0.0022, letters="#2b120e")
earth = cloth("Earth", "#35261b", rough=0.9, dab=60, weave=0, contrast=1.6, relief=0.0015)
stalk_skin = flesh("StalkSkin", "#5d6b3c", light="#9aa45a", dark="#2b2a2c", flush="#8a3f63", rough=0.35, dab=40, contrast=1.5)
gum = flesh("Gum", "#c45474", light="#eaa3a4", dark="#4a1328", flush="#6d1a3a", rough=0.22, dab=50, contrast=1.5)
fang = flesh("Fang", "#dfd09a", light="#f6ecc4", dark="#8a6a34", flush="#8a5a26", rough=0.3, dab=60, contrast=1.2, pores=0.0002)
slime = flesh("Slime", "#a9b23c", light="#dfe38a", dark="#5d6a1c", flush="#a9b23c", rough=0.06, dab=18, contrast=0.9, pores=0.0001)
worm = flesh("Worm", "#c98a86", light="#ecc0b0", dark="#6d3038", flush="#a9485c", rough=0.2, dab=60)
cap = flesh("Cap", "#b9a98a", light="#e6dcc0", dark="#54402c", flush="#7a4a5e", rough=0.3, dab=50, contrast=1.5)
nest = cloth("Nest", "#d3d1c6", rough=0.9, dab=36, weave=0, contrast=1.0, relief=0.0016, dirt=0.35, band="#98968e", hole="#140f0d")
dress_cloth = cloth("Dress", "#6ba096", dab=50, contrast=1.3, flowers="#c9577a")
apron_cloth = cloth("Apron", "#dfae14", dab=40, contrast=1.2)
frame = cloth("Frame", "#4a1d1f", rough=0.25, dab=60, weave=0, wear=0.8)
lash = cloth("Lash", "#1b1016", rough=0.3, dab=40, weave=0, wear=0.3)

# -------------------------------------------------------------------- helpers


def around(points, pad, voxel):
    """An empty block of clay with room for points."""
    p = np.concatenate([np.asarray(q, "f4").reshape(-1, 3) for q in points]) if isinstance(points, list) else np.asarray(points, "f4").reshape(-1, 3)
    return Clay(p.min(0) - pad, p.max(0) + pad, voxel)


def many(clay):
    """Lets several things that do not touch share a Piece."""
    clay.mesh = lambda name, smooth=0, biggest=False: Clay.mesh(clay, name, smooth, False)
    return clay


def sheet(clay, grid, thick, melt=0.002):
    """Cloth: rows of points become a skin, thick metres to each side. Puts in more threads where the rows are too far apart for it."""
    thick = thick * (1.45 if QUICK else 1.0)
    grid = np.array(grid, "f4")
    more = min(5, math.ceil(float(np.percentile(np.linalg.norm(np.diff(grid, axis=1), axis=2), 98)) / thick))
    if more > 1:
        last = grid.shape[1] - 1
        between = np.linspace(0, last, last * more + 1)
        low = np.minimum(between.astype(int), last - 1)
        part_ = (between - low)[None, :, None]
        grid = (grid[:, low] * (1 - part_) + grid[:, low + 1] * part_).astype("f4")
    for one, two in zip(grid, grid[1:]):
        for a, b in zip(one, two):
            if np.linalg.norm(a - b) > 1e-5:
                clay.add(limb(a, thick, b, thick), melt)
    return clay


def clear(points, clays, gap):
    """Pushes points away from the middle of Bertha until they lie gap metres above all of the clays."""
    p = np.array(points, "f4")
    shape, p = p.shape, p.reshape(-1, 3)
    way = np.stack((p[:, 0] * 0.75, p[:, 1] - 0.12, np.zeros(len(p))), 1)
    way /= np.linalg.norm(way, axis=1)[:, None]
    for _ in range(9):
        p = p + way * np.maximum(gap - np.min([c.distance(p) for c in clays], 0), 0)[:, None]
    return p.reshape(shape)


def even(points, step):
    """The smooth line through points, in steps of the same length."""
    line = curve(points, 10)
    far = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line[:, :3], axis=0), axis=1))))
    at_ = np.linspace(0, far[-1], max(2, int(far[-1] / step)))
    return np.stack([np.interp(at_, far, line[:, i]) for i in range(line.shape[1])], 1)


def skin_of(clay):
    """All the cubes at the surface of a clay, as points."""
    return (np.argwhere(np.abs(clay.d) < clay.voxel * 0.6) * clay.voxel + clay.low).astype("f4")


def spread_out(candidates, gap, seed=0, most=6000):
    """Points that keep their distance."""
    out = []
    for p in candidates[np.random.default_rng(seed).permutation(len(candidates))][:most]:
        if not out or np.min(np.linalg.norm(np.array(out) - p, axis=1)) > gap:
            out.append(p)
    return out


def resampled(clay, block_):
    """A clay in the block of another one."""
    new = block_.blank()
    x, y, z = (np.broadcast_to(a, new.d.shape).reshape(-1) for a in new.grid())
    inside = np.ones(len(x), bool)
    for a, low, high in zip((x, y, z), clay.low, clay.low + clay.voxel * (clay.count - 1)):
        inside &= (a > low) & (a < high)
    flat = new.d.reshape(-1)
    flat[inside] = clay.distance(np.stack((x[inside], y[inside], z[inside]), 1))
    return new


def dots(points, radius, soft=0.2):
    """Mask of round dots. radius: one for all, or one for each."""
    sizes = np.broadcast_to(radius, len(points))

    def fn(p):
        best = np.full(len(p), 1e9, "f4")
        for q, r in zip(points, sizes):
            best = np.minimum(best, np.linalg.norm(p - np.asarray(q, "f4"), axis=1) / r)
        return 1 - smoothstep(1 - soft, 1 + soft, best)
    return fn


def blotches(scale, amount, seed=0, where=None):
    """Mask of stains with ragged edges. amount: about how much of the surface they cover. where: function of points -> 0..1 that helps or hinders."""
    def fn(p):
        n = fbm(p[:, 0], p[:, 1], p[:, 2], scale, 4, seed) * 1.6 + 0.5
        return smoothstep(0.96, 1.10, n + amount * (where(p) if where else 1.0))
    return fn


def most(*masks):
    return lambda p: np.max([m(p) for m in masks], 0)


def paint(piece, key, fn):
    """Adds to a mask of a piece that exists already."""
    me = piece.high.data
    points = character._points(me)
    old = np.zeros(len(points), "f4")
    if key in me.attributes:
        me.attributes[key].data.foreach_get("value", old)
    piece._write(key, np.maximum(old, np.clip(fn(points), 0, 1)))


def drips(points, length, size, seed=0):
    """Strings of slime: from each point straight down, with a drop at the end."""
    dice = np.random.default_rng(seed)
    ends_ = [(V(p), float(length * dice.uniform(0.35, 1.25)), float(size * dice.uniform(0.7, 1.25))) for p in points]
    clay = many(around([[p for p, _, _ in ends_], [p - V((0, 0, l)) for p, l, _ in ends_]], 0.03, 0.0020))
    for p, l, r in ends_:
        bend = dice.uniform(-0.006, 0.006)
        clay.add(ball(p, (r * 2.0, r * 1.7, r * 1.5)))
        clay.add(rope([(*p, r * 1.3), (p.x + bend * 0.3, p.y, p.z - l * 0.3, r * 0.62), (p.x + bend, p.y, p.z - l * 0.75, r * 0.48),
                       (p.x + bend, p.y, p.z - l, r * 1.15)], 0, 4), r)
        clay.add(ball((p.x + bend, p.y, p.z - l - r * 0.5), (r * 1.35, r * 1.35, r * 1.7)), r * 0.6)
    return clay


# --------------------------------------------------------------------- Bertha

who = Gob(width=1.40, height=1.55, sag=0.8, eyes=(0.120, 0.116), lids=(0.0, 0.1), tone="#a08f3e", seed=2, gaps=(4, 5, 7), drool=0.6, feelers=2,
          clear=(0.07, 0.33))
body, k, h = who.clays["body"], who.k, who.h
GAP_X = 0.37 * who.half                                                             # where the fence is open for the knitting
rng = np.random.default_rng(12)
front = lambda x, z, lift=0.0: V(skin_point([body], (x * 0.5, 0.05, z), (x, -1, z), lift))


def ground(x, y, lift=0.0):
    """who.floor(), also just before the edge of the tongue."""
    for _ in range(12):
        p = who.floor(x, y)
        if p.z < 0.60:
            return V((p.x, p.y, p.z + lift))
        y += 0.015
    return V((x, y, 0.5 + lift))


for side, (c, r) in who.eyes.items():                                               # a toad's pupil: a wide slot
    ball_ = next(p for p in who.pieces if p.name == "Eye" + side)
    q = (ball_._points - np.array(c, "f4")) / r
    wide, high = q[:, 0] - (0.03 if side == ".R" else 0.0), q[:, 2] + 0.20
    ball_._write("pupil", (1 - smoothstep(-0.010, 0.030, np.abs(high)
                                          - 0.085 * (1 - 0.16 * np.exp(-(wide / 0.10) ** 2)) * np.sqrt(np.maximum(1 - (wide / 0.36) ** 2, 0))
                                          + 0.2 * (np.abs(wide) > 0.36))) * (q[:, 1] < 0))

# Make-up, put on in the dark: rouge, blue eyelids, lipstick beyond the lips, and mascara that runs
for key, color, much in (("rouge", "#dc2450", 0.92), ("shadow", "#46508c", 0.8), ("lipstick", "#8f0f26", 0.9), ("mascara", "#160d14", 0.92)):
    tinted(who.skin, key, color, much)
tinted(who.lid_skin, "shadow", "#46508c", 0.8)
skin_piece = who.pieces[0]
E = {side: who.at["eye" + side] for side in (".R", ".L")}
R = {side: who.eyes[side][1] for side in (".R", ".L")}
runs = []
for side, s in ((".R", -1), (".L", 1)):
    for i, (dx, long) in enumerate(((-0.066, 0.17), (-0.020, 0.36), (0.030, 0.21), (0.078, 0.42))):
        x0, z0 = E[side].x + dx, E[side].z - R[side] * 0.9
        line = [front(x0 * (1 - 0.06 * q) + 0.007 * math.sin(q * 7 + i * 2 + s), z0 - long * q) for q in np.linspace(0, 1, 9)]
        runs.append([p for p in line if p.y > -1.0])
runs = [r for r in runs if len(r) > 2]
edge_line = [[who._rim(u, up)[:3] for u in np.linspace(-0.97, 0.97, 25)] for up in (True, False)]
smear = [[front(s * who.half * a, z) for a, z in ((0.86, 0.60), (1.02, 0.63), (1.15, 0.69))] for s in (1,)]
wobble = lambda p, n, seed: fbm(p[:, 0], p[:, 1], p[:, 2], n, 3, seed)
cheek = lambda x, z: V(skin_point([body], (x, 0.30, z), (x, -1, z)))
paint(skin_piece, "rouge", lambda p: near(*[(cheek(s * x * k, z), r) for s in (-1, 1)
                                            for x, z, r in ((0.58, 0.80, 0.125), (0.63, 0.86, 0.100), (0.53, 0.745, 0.085))])(p)
                                            * (1.05 + 1.3 * wobble(p * (1, 1, 2.4), 24, 3)))
paint(skin_piece, "shadow", lambda p: near(*[(E[e] + V((0, -0.03, R[e] * 0.5)), R[e] * 2.1) for e in E])(p) * 1.3 * smoothstep(-0.35, 0.15, wobble(p, 11, 5)))
for lid_ in [p for p in who.pieces if p.name.startswith("Lid")]:
    paint(lid_, "shadow", lambda p: 0.55 + 0.6 * wobble(p, 22, 6))
paint(skin_piece, "lipstick", lambda p: np.maximum(along(edge_line, 0.105)(p + wobble(p, 16, 7)[:, None] * 0.05),
                                                   along([s for s in smear if s], 0.060)(p) * 0.8) * smoothstep(-0.5, 0.0, wobble(p, 30, 8)))
tails = [(r[-1], 0.021) for r in runs]
bags = [(front(E[e].x + dx, E[e].z - R[e] * 0.98), 0.040) for e in E for dx in np.linspace(-0.085, 0.085, 6)]
paint(skin_piece, "mascara", lambda p: np.maximum(np.maximum(along(runs, 0.020)(p + wobble(p, 22, 9)[:, None] * 0.007), near(*tails)(p)),
                                                  near(*bags)(p) * 0.75) * smoothstep(-0.95, -0.15, wobble(p, 26, 10)))

# The headscarf: a skin of cloth over her head, from behind the eyes past the corners of the mouth to under the chin
CORNER, TOP = who.at["corner.R"], max(E[".R"].z, E[".L"].z)
EYE_Y = max(E[".R"].y, E[".L"].y)
CHIN = front(-0.05, CORNER.z - 0.075)
cy, cz, bz = CORNER.y, CORNER.z, CHIN.z
OUTLINE = [(EYE_Y + 0.11, TOP + 0.5), (EYE_Y + 0.11, TOP - 0.20), (cy + 0.075, (TOP + cz) / 2 + 0.10), (cy + 0.065, cz + 0.24), (cy + 0.085, cz + 0.10),
           (cy + 0.04, cz + 0.0), (cy - 0.06, cz - 0.05), (cy - 0.16, bz + 0.048), (-0.9, bz + 0.042),
           (-0.9, bz - 0.040), (cy - 0.16, bz - 0.050), (cy - 0.03, cz - 0.14), (cy + 0.09, cz - 0.11), (cy + 0.22, cz - 0.03), (0.22, cz + 0.08),
           (0.45, cz + 0.06), (1.2, cz + 0.02), (1.2, TOP + 0.5)]
STALK = limb((0.345 * k, 0.04, 1.06 * h + 0.13), 0.21, E[".L"] + V((0, 0.10, 0)), R[".L"] * 1.6)[2]
THORNS = [np.array(p, "f4") for p, r in who.wart_spots[-13:]]
POKES = [(c, r * 1.5) for c, r, _ in who.small_eyes] + [(p, r * 1.22) for p, r, _ in who.sac_spots]      # extra eyes, eggs and thorns have made holes


def scarf_edge(x, y, z, holes=True):
    """How far a point is from the hem of the scarf, negative on the cloth. Forward between the eyes, and with a tip down her back.
    holes: extra eyes and eggs have eaten their way through the cloth."""
    a = np.abs(x) / k
    ahead = 0.20 * (1 - smoothstep(0.10, 0.27, a)) * smoothstep(TOP - 0.47, TOP - 0.30, z)
    flat = plate(OUTLINE, 0, 20, 0.0)[2](y + ahead, np.zeros(1, "f4"), z - 0.42 * np.abs(x) * smoothstep(0.10, 0.60, y))
    flat = flat + 0.014 * noise(x, y, z, 7, 71)
    for c, r in [(E[".R"], R[".R"] * 1.32), *(POKES if holes else ())]:
        flat = np.maximum(flat, r - np.sqrt((x - c.x) ** 2 + (y - c.y) ** 2 + (z - c.z) ** 2))
    flat = np.maximum(flat, 0.055 - who.clays["mouth"].distance(np.stack(np.broadcast_arrays(x, y, z), 1)))      # nothing of it inside the mouth
    return np.maximum(flat, -STALK(x, y, z))


def ironed(d, voxel, reach):
    """A clay without its small bumps: every cube becomes the mean of its neighbourhood."""
    out, n = np.clip(d, -0.10, 0.10), max(1, round(reach / voxel))
    for axis in (0, 1, 2, 0, 1, 2):
        sums = np.cumsum(np.pad(out, [(n + 1, n) if a == axis else (0, 0) for a in range(3)], mode="edge"), axis, dtype="f8")
        many_ = sums.shape[axis]
        out = ((np.take(sums, range(2 * n + 1, many_), axis) - np.take(sums, range(many_ - 2 * n - 1), axis)) / (2 * n + 1)).astype("f4")
    return out


head_shape = body.copy()
THICK = 0.046                                                                       # without the thorns, they stick out of the cloth
low_, high_ = np.min(THORNS, 0) - 0.20, np.max(THORNS, 0) + 0.14
part = tuple(slice(max(0, int(a)), int(b)) for a, b in zip((low_ - body.low) / body.voxel, (high_ - body.low) / body.voxel))
smooth_ = body.d[part] + THICK
for axis in range(3):
    steps_ = round(THICK / body.voxel)
    wide_ = np.pad(smooth_, [(steps_, steps_) if n == axis else (0, 0) for n in range(3)], mode="edge")
    smooth_ = np.min([np.take(wide_, range(n, n + smooth_.shape[axis]), axis) for n in range(2 * steps_ + 1)], 0)
gx, gy, gz = body.grid(part)
near_thorn = np.max([1 - smoothstep(0.11, 0.19, np.sqrt((gx - p[0]) ** 2 + (gy - p[1]) ** 2 + (gz - p[2]) ** 2)) for p in THORNS], 0)
head_shape.d[part] = body.d[part] * (1 - near_thorn) + np.maximum(smooth_, body.d[part]) * near_thorn
at = np.nonzero(np.abs(head_shape.d) < 0.06)
px, py, pz = (axis.reshape(-1)[i] for axis, i in zip(head_shape.grid(), at))
d, edge = head_shape.d[at], scarf_edge(px, py, pz)
ironed_ = ironed(head_shape.d, body.voxel, 0.020)[at]
taut = sculpt._melt(ironed_ - 0.007, d - 0.004, 0.035)                              # cloth spans what is hollow, and a wart only lifts it a little
ray, away = np.arctan2(pz - CHIN.z + 0.10, py - CHIN.y + 0.04), np.hypot(pz - CHIN.z, py - CHIN.y)
taut -= 0.017 * ((0.5 + 0.5 * np.cos(math.tau * (ray / 0.16 + 0.45 * noise(px, py, pz, 3, 51)))) ** 3 * smoothstep(0.12, 0.42, away)
                 * (0.60 + 0.40 * noise(px, py, pz, 5, 52)))                        # far too tight: folds run from the knot under the chin over the head
taut -= np.exp(-((edge + 0.013) / 0.011) ** 2) * 0.009                              # the hem is rolled up
there = np.nonzero((np.abs(taut) < 0.030) & (edge < 0.0))[0]
spots = np.stack((px[there], py[there], pz[there]), 1)
polka = spread_out(spots[(np.abs(taut[there]) < body.voxel * 0.6) & (edge[there] < -0.078)], 0.112, 5, 9000)          # its dots are blisters
sizes = np.random.default_rng(6).uniform(0.027, 0.037, len(polka))
lift = np.zeros(len(there), "f4")
for i, (p, r) in enumerate(zip(polka, sizes)):
    q = np.sum((spots - p) ** 2, 1) / r ** 2
    lift = np.maximum(lift, 0.010 * np.maximum(1 - q / 1.25, 0) ** 1.5)
    if i % 3 == 0:                                                                  # some have burst
        lift -= 0.012 * np.maximum(1 - q / 0.16, 0)
taut[there] -= lift
scarf = body.blank()
scarf.d[at] = -sculpt._melt(-np.maximum(taut, -(ironed_ + 0.016)), -edge, 0.008)


def seen_side(clay, inside, depth):
    """Nobody sees the side of the cloth that lies on her head, so it is not even made. All its faces go to the other side."""
    def mesh(name, smooth=0, biggest=True):
        ob = Clay.mesh(clay, name, smooth, biggest)
        deep = inside.distance(character._points(ob.data)) < -depth
        bm = character.bmesh.new()
        bm.from_mesh(ob.data)
        character.bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(deep[v.index] for v in f.verts)], context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
        return ob
    clay.mesh = mesh
    return clay


trails = []
for p, r in list(zip(polka, sizes))[::3]:                                           # and what was in them runs down
    line, q = [], V(p)
    for _ in range(6):
        q = q - outward(scarf, q, 0.012) * float(scarf.distance(np.array([q], "f4"))[0])
        line.append(q.copy())
        q = q + V((0, 0, -r * 0.55))
    trails.append(line)
hem_line = lambda p: scarf_edge(*p.T, holes=False)
who.add(Piece("Headscarf", seen_side(scarf, head_shape, 0.004), scarf_cloth, 3300, masks={
    "border": lambda p: (lambda e: smoothstep(-0.068, -0.063, e) * (1 - smoothstep(-0.039, -0.034, e)))(hem_line(p)), "dots": dots(polka, sizes, 0.09),
    "pus": lambda p: 0.9 * along(trails, 0.011)(p + 0.004 * wobble(p, 40, 9)[:, None]), "pores_": dots(polka[::3], sizes[::3] * 0.36, 0.25),
    "mud": most(lambda p: 0.7 * blotches(5, 0.10, 21)(p), lambda p: 0.5 * smoothstep(-0.032, -0.004, hem_line(p) + 0.02 * wobble(p, 18, 4))),
    "mould": lambda p: 0.7 * blotches(9, 0.06, 22)(p),
    "wet": lambda p: np.maximum(0.15 + 0.6 * blotches(4, 0.28, 23)(p), along(trails, 0.014)(p))}, weights=who.weights, thin=True, grain=0))
ridge = skin_of(body)                                                               # it is too tight: the skin swells out along its hem
ridge = ridge[np.abs(scarf_edge(*ridge.T, holes=False) - 0.020) < 0.006]
ridge = np.array(spread_out(ridge, 0.016, 8, 30000))
swollen = many(around([ridge], 0.06, 0.0052))
for p in ridge:
    swollen.add(ball(p, 0.0195 + 0.006 * float(noise(p[0], p[1], p[2], 7, 31))), 0.014)
who.add(Piece("Swelling", swollen, who.skin, 560, "Skin", {"flush": lambda p: 0.35 + 0.65 * smoothstep(0.030, 0.008, hem_line(p)),
                                                           "wet": lambda p: np.ones(len(p)) * 0.8}, under=[(body, 0.004)], weights=who.weights, thin=True))

# The knot under her chin, hard as a fist, and its two ends
KNOT = CHIN + V((0, -0.034, 0))
flaps, rows = [], 15
for s, tip, wide, seed in ((-1, (-0.205, -0.070, -0.135), 0.082, 1.0), (1, (0.075, -0.085, -0.185), 0.072, 2.6)):
    mid = KNOT + V((tip[0] * 0.55, tip[1] - 0.03, tip[2] * 0.30))
    way = curve([KNOT, mid, KNOT + V(tip), KNOT + V(tip) * 1.25], 10)[:20]
    grid = np.empty((rows, 13, 3), "f4")
    across = V((-tip[2], 0, tip[0])).normalized()                                   # each end is the corner of a cloth
    for j, c in enumerate(np.linspace(-1, 1, 13)):
        for i, q in enumerate(np.linspace(0, 1, rows)):
            p = way[min(int(q * (1.0 - 0.52 * abs(c - 0.15 * s) ** 1.3 + 0.05 * math.sin(c * 17 + seed)) * 19), 19)]
            width = 0.018 + wide * q ** 0.7
            grid[i, j] = p + np.array(across) * width * c + np.array((0, -0.006 - 0.022 * q * math.sin(c * 4.2 + seed), 0))
    grid = clear(grid, [body], 0.016)
    grid[..., 2] = np.maximum(grid[..., 2], 0.016)
    flaps.append(grid)
knot = around([*flaps, [KNOT]], 0.08, 0.0035)
for grid in flaps:
    sheet(knot, grid, 0.0068, 0.004)
knot.add(ball(KNOT, (0.080, 0.050, 0.060), (0, 14, 0)), 0.016)
knot.add(rope([KNOT + V((-0.014, -0.012, 0.060)), KNOT + V((0.012, -0.045, 0.020)), KNOT + V((0.006, -0.045, -0.022)), KNOT + V((-0.014, -0.010, -0.058))],
              0.0165, 4), 0.008)
for s in (-1, 1):
    knot.carve([[KNOT + V((s * 0.078, -0.022, z * 1.7)), KNOT + V((s * 0.052, -0.040, z)), KNOT + V((s * 0.028, -0.054, z * 0.6))]
                for z in (-0.020, -0.004, 0.012, 0.026)], 0.0040)
for g, i, j in ((0, 9, 4), (0, 12, 9), (1, 10, 7)):
    knot.cut(ball(flaps[g][i, j], 0.012), 0.002)
ends = np.concatenate([g.reshape(-1, 3) for g in flaps])
blisters = spread_out(ends[np.linalg.norm(ends - np.array(KNOT), axis=1) > 0.095], 0.060, 3)
for p in blisters:
    knot.add(ball(V(p) + V((0, 0.010, 0)), 0.024), 0.008)
hems = [[V(q) for q in line] for g in flaps for line in (g[:, 0], g[:, -1], g[-1])]
who.add(Piece("Knot", knot, scarf_cloth, 620, masks={"dots": dots(blisters, 0.0220, 0.09), "border": along(hems, 0.022),
                                                     "mud": lambda p: 0.8 * most(blotches(8, 0.12, 24), lambda q: smoothstep(KNOT.z - 0.13, KNOT.z - 0.23,
                                                                                                                             q[:, 2]))(p),
                                                     "wet": lambda p: 0.3 + 0.7 * smoothstep(KNOT.z - 0.08, KNOT.z - 0.18, p[:, 2])},
                                                     only=["jaw", "knot.R", "knot.L"], thin=True, grain=0))
who.bones["knot.R"] = Bone(KNOT + V((-0.02, 0, -0.01)), flaps[0][-1, 6], "jaw", 0.06, (0, -1, 0))
who.bones["knot.L"] = Bone(KNOT + V((0.02, 0, -0.01)), flaps[1][-1, 6], "jaw", 0.06, (0, -1, 0))

# Lashes, stuck together in clumps by old mascara
for side, (c, r) in who.eyes.items():
    lids_ = [p for p in who.pieces if p.name == "Lid" + side]
    if not lids_:
        continue
    s = -1 if side == ".R" else 1
    hairs = []
    for i, a in enumerate(np.linspace(-66, 62, 6)):
        a = math.radians(a + 5 * s)
        for up in np.linspace(-70, 80, 200):                                       # the lowest point of the lid in this direction
            b = math.radians(up)
            way = V((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
            if lids_[0].clay.distance(np.array([c + way * r * 1.08], "f4"))[0] < 0:
                break
        root, out = c + way * r * 1.10, V((way.x, way.y, 0)).normalized()
        size = r * (0.60 + 0.30 * abs(math.sin(a)) + (0.16 if i % 2 else -0.10))
        aim = V((out.x + 0.35 * math.sin(a), out.y, 0))
        tip = root + aim * size * (0.98 + 0.1 * math.sin(i * 5)) + V((0, 0, size * (0.34 if i not in (1, 4) else -0.20)))
        for w in (-1, 0, 1):                                                        # three hairs run together into one clump
            start = root + V((math.cos(a), math.sin(a), 0)) * w * r * 0.10
            hairs.append([(*(start - way * 0.006), 0.0068), (*(start.lerp(tip, 0.45) + V((0, 0, -size * 0.16))), 0.0062), (*tip, 0.0036),
                          (*(tip + aim * size * 0.12 + V((0, 0, size * 0.10 * (w + 0.4)))), 0.0018)])
    lashes = many(around([np.array(hairs)[:, :, :3]], 0.02, 0.0024))
    for n, hair_ in enumerate(hairs):
        lashes.add(rope(hair_, 0, 4), 0.004)
        if n % 3 == 1:
            lashes.add(ball(hair_[1 + n % 2][:3], 0.0095), 0.005)
    who.add(Piece("Lashes" + side, lashes, lash, 120, masks={"wet": lambda p: np.ones(len(p))}, bone="lid" + side, thin=True))

# ------------------------------------------------------- the front of the house

rail = lambda u: V(who.lip((u + 1) / 2, True, 0.024 + 0.007 * math.sin(u * 9 + 1), 20 + 5 * math.sin(u * 13)))
rod_line = [rail(u) for u in np.linspace(-0.90, 0.90, 31)]
rod = around([rod_line], 0.05, 0.0028)
rod.add(rope(rod_line, 0.0092, 1))
for u in (-0.90, 0.90):
    rod.add(ball(rail(u), 0.022), 0.006)
RINGS = (-0.62, -0.16, 0.20, 0.66)
for u in RINGS:                                                                     # rings through the lip hold it, and the lip minds
    p, along_ = rail(u), rail(u + 0.03) - rail(u - 0.03)
    rod.add(ring(p + V((0, 0.024, 0.004)), along_, 0.034, 0.0065, 22), 0.002)
rod.uneven(60, 0.0030, 41)
who.add(Piece("Rod", rod, rust, 180, masks={"raw": blotches(20, 0.20, 42), "wet": blotches(9, 0.40, 43)}, weights=who.weights, thin=True))
paint(skin_piece, "flush", near(*[(who.lip((u + 1) / 2, True, 0.0, 30), 0.075) for u in RINGS]))



def hung(p, side):
    """The hem at the top goes with the rod, wherever the lip pulls it, and the rest hangs on bones of its own."""
    held, names = share(p, who.bones, ["curtain1" + side, "curtain2" + side])
    near_ = 1 - smoothstep(0.02, 0.13, np.min([np.linalg.norm(p - np.array(q, "f4"), axis=1) for q in rod_line], 0))
    out = {n: held[:, i] * (1 - near_) for i, n in enumerate(names)}
    for n, w in who.weights(p).items():
        out[n] = out.get(n, 0) + w * near_
    return out


slimy = []
for side, s in ((".R", -1), (".L", 1)):
    from_, to = (0.26, 0.87) if s < 0 else (0.50, 0.88)
    tie = V(skin_point(body, (s * 0.35, 0.10, cz + 0.27), (s * 0.66 * k, -0.36, cz + 0.27), 0.034))
    tie.z += 0.02 * s
    across, pleats, top, tail = 46, 7, 22, 11
    grid, swing = np.empty((top + tail + 1, across, 3), "f4"), np.empty((top + tail + 1, across), "f4")
    for j, f in enumerate(np.linspace(0, 1, across)):                               # f: 0 outside, 1 towards the middle
        a = rail(s * (to + (from_ - to) * f))
        # some rings are gone, there it sags
        a.z -= (0.060 if s < 0 else 0.018) * abs(math.sin(f * math.pi * (1.5 if s < 0 else 2.0))) ** 2
        b = tie + V((-s * (f - 0.5) * 0.050, 0, (f - 0.5) * -0.012))
        m = V((a.x + (b.x - a.x) * 0.30, min(a.y, b.y) - 0.015, b.z + (a.z - b.z) * 0.20))
        torn = 0.030 * math.sin(f * 23 + s) + 0.026 * math.sin(f * 51) + (0.055 if 0.42 < f < 0.60 else 0)
        end = tie + V((-s * (f - 0.42) * 0.190, -0.01, -0.245 + torn))
        for i in range(top + tail + 1):
            if i == 0:
                p, much = a + V((0, 0, 0.022 + 0.006 * math.sin(f * 40))), 0.9
            elif i <= top:
                v = (i - 1) / (top - 1)
                p, much = a * (1 - v) ** 2 + m * 2 * v * (1 - v) + b * v * v, 1 - 0.72 * v
            else:
                v = (i - top) / tail
                p, much = b.lerp(end, v), 0.28 + 0.9 * v
            grid[i, j], swing[i, j] = p, much * (math.sin(math.tau * pleats * f + 0.9 * math.sin(i * 0.22)) + 0.35 * math.sin(f * 17 + i * 0.4)) * 0.0150
    grid = clear(grid, [body], 0.020)
    way = np.stack((grid[..., 0] * 0.75, grid[..., 1] - 0.12, np.zeros(grid.shape[:2])), -1)
    grid = grid + way / np.linalg.norm(way, axis=-1)[..., None] * swing[..., None]
    drape = around([grid], 0.03, 0.0032)
    sheet(drape, grid, 0.0040, 0.002)
    dice = np.random.default_rng(60 + s)
    for _ in range(13):                                                             # moths, or something worse
        i, j = int(dice.integers(3, top + tail - 1)), int(dice.integers(14, across - 2))
        hole = grid[i, j]
        drape.cut(ball(hole, (dice.uniform(0.008, 0.020), 0.03, dice.uniform(0.010, 0.026)), (0, float(dice.uniform(-40, 40)), 0)), 0.002)
    holes = [grid[i, j] for i in range(3, top + tail - 2, 3) for j in range(2 + (i // 3 % 2) * 3, across - 3, 6)]
    veins = [[grid[i, min(across - 1, max(0, int(j0 + 5 * math.sin(i * 0.35 + j0))))] for i in range(2, top + tail)] for j0 in (9, 20, 31, 41)]
    low = lambda p, z0=tie.z: smoothstep(z0 + 0.05, z0 - 0.20, p[:, 2])
    who.add(Piece("Curtain" + side, drape, lace, 620, masks={"holes": dots(holes, 0.0056), "vein": lambda p, v=veins: along(v, 0.0052)(p) * 0.8,
                                                             "mould": lambda p, f=low: blotches(12, 0.20, 44)(p) * 0.9 + 0.5 * blotches(16, 0.45, 47, f)(p),
                                                              "mud": lambda p, f=low: 0.8 * blotches(10, 0.45, 45, f)(p),
                                                              "wet": lambda p, f=low: np.maximum(f(p), blotches(7, 0.35, 46)(p)) * 0.9},
                  weights=lambda p, side=side: hung(p, side), thin=True, grain=2))
    who.bones["curtain1" + side] = Bone(rail(s * 0.7), tie, "head", 0.12, (0, -1, 0))
    who.bones["curtain2" + side] = Bone(tie, tie + V((0, -0.01, -0.22)), "curtain1" + side, 0.08, (0, -1, 0))
    slimy.append(Piece("CurtainSlime" + side, drips([grid[-1, j] for j in (3, 11, 18, 29, 37, 43)] + [grid[i, -1] for i in (7, 12, 17)], 0.105, 0.0058,
                                                    60 + s), slime, 80, "Skin",
                       masks={"wet": lambda p: np.ones(len(p))}, only=["curtain1" + side, "curtain2" + side], thin=True))
    band = around([[tie]], 0.085, 0.0026)                                           # a strip of something holds it
    band.add(ring(tie, (s * 0.25, 0, 1), (0.040, 0.030), 0.0115, 24)).add(ring(tie + V((0, 0, 0.012)), (s * 0.1, 0.2, 1), (0.039, 0.030), 0.0080, 24), 0.003)
    bow = tie + V((-s * 0.004, -0.044, 0.0))
    band.add(ball(bow, 0.016), 0.006)
    for q, l in ((-1, 0.075), (1, 0.050), (0.3, 0.095)):
        band.add(rope([(*bow, 0.0085), (*(bow + V((q * 0.018, -0.010, -l * 0.5))), 0.0075), (*(bow + V((q * 0.026, -0.002, -l))), 0.0040)], 0, 4), 0.004)
    who.add(Piece("Tie" + side, band, worm, 80, "Skin", masks={"wet": lambda p: np.ones(len(p)), "flush": blotches(30, 0.3, 48)}, bone="curtain1" + side,
                  thin=True))
who.add(*slimy)

# A rotten trough hangs on the lower lip, and in it grows what she calls daisies
t0 = 0.272
spot, ahead = V(who.lip(t0, False, 0.036, 20)), (who.lip(t0 + 0.05) - who.lip(t0 - 0.05)).normalized()
yaw = math.degrees(math.atan2(ahead.y, ahead.x))
turned = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(5), 3, "Y")
LONG, DEEP, TALL = 0.335, 0.090, 0.088
there = lambda x, y, z: spot + turned @ V((x, y, z))
back = np.array(turned.inverted())
in_box = lambda p: (p - np.array(spot, "f4")) @ back.T
box = around([[there(x, y, z) for x in (-0.19, 0.19) for y in (-0.06, 0.06) for z in (-0.08, 0.08)]], 0.02, 0.0028)
for z, shift_, lean in ((-0.026, 0.006, 1.5), (0.020, -0.008, -2.2)):                   # two boards that do not fit
    box.add(block(there(shift_, 0, z), (LONG, DEEP, TALL * 0.53), 0.005, (0, 5 + lean, yaw)), 0.001)
for x, lean in ((-0.118, 5), (0.112, -7)):
    box.add(block(there(x, -DEEP / 2 - 0.003, 0.002), (0.030, 0.016, TALL + 0.030), 0.004, (0, 5 + lean, yaw)), 0.001)
box.cut(block(there(0, 0, TALL / 2 + 0.006), (LONG - 0.026, DEEP - 0.026, 0.050), 0.006, (0, 5, yaw)), 0.002)
for x, r in ((-0.150, 0.020), (-0.035, 0.016), (0.060, 0.026), (0.155, 0.018)):          # gnawed
    box.cut(ball(there(x, -DEEP / 2, TALL / 2 + 0.006), (r, 0.03, r * 0.8)), 0.003)
box.folds(16, 0.0045, 9, (0.15, 1, 1.6)).uneven(18, 0.006, 10)
who.add(Piece("Trough", box, rotten, 170, masks={"flakes": blotches(13, 0.36, 50),
                                                 "mould": most(blotches(10, 0.30, 51), lambda p: 0.8 * smoothstep(-0.015, -0.045, in_box(p)[:, 2])),
                                                 "mud": blotches(14, 0.25, 53),
                                                 "wet": lambda p: 0.25 + 0.75 * blotches(6, 0.5, 52)(p)}, bone="trough", grain=0, thin=True))
who.bones["trough"] = Bone(there(0, DEEP / 2, TALL / 2), there(0, -DEEP / 2, TALL / 2), "jaw", 0.10)
soil = around([[there(x, 0, TALL / 2) for x in (-0.16, 0.16)]], 0.07, 0.0034)
for x in np.linspace(-0.145, 0.145, 15):
    soil.add(ball(there(x, rng.uniform(-0.012, 0.010), TALL / 2 - 0.006), (0.024, 0.032, rng.uniform(0.014, 0.024))), 0.008)
soil.uneven(45, 0.008, 54)
who.add(Piece("Soil", soil, earth, 100, masks={"wet": blotches(15, 0.45, 55)}, bone="trough", thin=True))
worms = many(around([[there(x, y, z) for x in (-0.16, 0.16) for y in (-0.09, 0.02) for z in (-0.10, 0.10)]], 0.03, 0.0022))
for x, l, q in ((-0.066, 0.085, 1), (0.078, 0.060, -1)):
    line = [(*there(x, -0.015, TALL / 2 + 0.008), 0.0058), (*there(x + 0.008 * q, -DEEP / 2 - 0.008, TALL / 2 + 0.010), 0.0070),
            (*there(x + 0.012 * q, -DEEP / 2 - 0.016, TALL / 2 - l * 0.5), 0.0066),
            (*there(x - 0.006 * q, -DEEP / 2 - 0.018, TALL / 2 - l), 0.0060), (*there(x + 0.010 * q, -DEEP / 2 - 0.034, TALL / 2 - l + 0.010), 0.0036)]
    worms.add(rope(line, 0, 7), 0.002)
    for p in curve(line, 5)[2:-2]:
        worms.add(ball(p[:3], float(p[3]) * 1.20), 0.001)
who.add(Piece("Worms", worms, worm, 110, "Skin", masks={"wet": lambda p: np.ones(len(p))}, bone="trough", thin=True))
caps = many(around([[there(x, -DEEP / 2, z) for x in (-0.19, 0.19) for z in (-0.06, 0.05)]], 0.06, 0.0024))
for x, z, r in ((0.140, -0.020, 0.022), (0.163, 0.004, 0.016), (0.118, -0.034, 0.013), (-0.165, 0.006, 0.019), (-0.148, -0.022, 0.012)):  # fungus on the wood
    q, out = there(x, -DEEP / 2 - 0.004, z), turned @ V((0.25 * (1 if x > 0 else -1), -1, 0.35)).normalized()
    caps.add(limb(q, r * 0.34, q + out * r * 1.1, r * 0.28))
    caps.add(ball(q + out * r * 1.15 + V((0, 0, r * 0.18)), (r, r * 0.9, r * 0.52), (18, 0, yaw)),
             0.003).cut(ball(q + out * r * 1.15 - V((0, 0, r * 0.45)), (r * 0.85, r * 0.75, r * 0.50), (18, 0, yaw)), 0.002)
who.add(Piece("Fungus", caps, cap, 100, "Skin", masks={"flush": blotches(40, 0.25, 56), "wet": lambda p: np.ones(len(p)) * 0.8}, bone="trough", thin=True))

PLANTS = ((-0.135, 0.120, 0.060, -0.6, "jaws"), (-0.080, 0.215, 0.066, -0.3, "eye"), (-0.020, 0.110, 0.052, 0.0, "jaws"), (0.030, 0.255, 0.078, 0.2, "jaws"),
          (0.082, 0.140, 0.058, 0.2, "eye"),
          (0.138, 0.085, 0.052, 1.0, "dead"))
flowers = []
for i, (x, high, size, lean, kind) in enumerate(PLANTS):
    foot = there(x, rng.uniform(-0.012, 0.012), TALL / 2 - 0.02)
    face = V((lean * 0.7, -1.0, 0.45 if kind != "dead" else -0.9)).normalized()
    flowers.append((foot, foot + V((lean * 0.07, -0.022 - 0.022 * (i % 2), high)), face, size, kind))
    who.bones[f"daisy{i + 1}"] = Bone(foot, flowers[-1][1], "trough", 0.02, (0, -1, 0))
area = [[f[0] for f in flowers] + [f[1] for f in flowers]]
green, flesh_, teeth_ = many(around(area, 0.07, 0.0024)), many(around(area, 0.12, 0.0024)), many(around(area, 0.13, 0.0024))
throats = []
for i, (foot, top, face, size, kind) in enumerate(flowers):
    bend = (foot + top) / 2 + V((0.020 * (-1) ** i, 0.010, 0))
    stem = [(*foot, 0.0080), (*(foot.lerp(bend, 0.5) + V((-0.008 * (-1) ** i, 0, 0))), 0.0062), (*bend, 0.0060),
            (*(top - face * 0.030 + V((0, 0, 0.006))), 0.0056), (*(top - face * 0.008), 0.0095)]
    green.add(rope(stem, 0, 5))
    for n, p in enumerate(curve(stem, 4)[1:-3]):                                    # thorns
        thorn = V((math.cos(n * 2.4), math.sin(n * 2.4) - 0.3, 0.35)).normalized()
        green.add(limb(p[:3], 0.0034, V(p[:3]) + thorn * 0.016, 0.0010), 0.002)
    leaf_ = foot.lerp(bend, 0.6)
    q = (-1) ** i
    green.add(rope([(*leaf_, 0.0040), (*(leaf_ + V((q * 0.022, -0.014, 0.008))), 0.0088), (*(leaf_ + V((q * 0.042, -0.024, -0.010))), 0.0070),
                    (*(leaf_ + V((q * 0.050, -0.026, -0.030))), 0.0022)], 0, 4), 0.004)
    side_ = face.cross(V((0, 0, 1))).normalized()
    over = side_.cross(face)
    flesh_.add(ball(top - face * size * 0.10, size * 0.46)).add(ring(top + face * size * 0.10, face, size * 0.40, size * 0.155, 18), 0.006)
    if kind == "jaws":
        flesh_.cut(ball(top + face * size * 0.25, size * 0.33), 0.004)
        flesh_.add(rope([(*(top + face * size * 0.05), 0.0070), (*(top + face * size * 0.75 - over * size * 0.15), 0.0065),
                         (*(top + face * size * 1.05 - over * size * 0.75), 0.0050), (*(top + face * size * 1.10 - over * size * 1.25), 0.0020)], 0, 5), 0.003)
        throats.append(top + face * size * 0.10)
    elif kind == "eye":
        flesh_.cut(ball(top + face * size * 0.16, size * 0.40), 0.002)
        who.add(eye(f"Daisy{i + 1}", top + face * size * 0.14, size * 0.38, white="#dccf9c", iris=("#7a9a2e", "#a33a2a")[i % 2], look=(face.x * 0.3, -1, 0.15),
                    iris_size=34, pupil_size=15,
                                                  slit=0.3, parent=f"daisy{i + 1}", faces=60))
    count = (9, 11, 8, 12, 10, 7)[i]
    for n in range(count):                                                          # petals that are teeth
        if (n * 7 + i) % 10 == 3:
            continue
        a = math.tau * (n + 0.35 * rng.random()) / count
        out = side_ * math.cos(a) + over * math.sin(a)
        far, curl_ = size * rng.uniform(0.80, 1.35), face * (size * (rng.uniform(0.05, 0.50) if kind != "dead" else -0.6))
        teeth_.add(rope([(*(top + out * size * 0.36 + face * size * 0.06), size * 0.150),
                         (*(top + out * (size * 0.36 + far * 0.45) + curl_ * 0.25), size * 0.120),
                         (*(top + out * (size * 0.30 + far * 0.85) + curl_), size * 0.022)], 0, 4), 0.002)


def blown(p):
    """The stems bend, and each flower goes with its own."""
    gap = np.stack([np.min([np.linalg.norm(p - np.array(f[0] * (1 - q) + f[1] * q), axis=1) for q in np.linspace(0, 1, 6)], 0) for f in flowers], 1)
    mine = gap.argmin(1)
    grown = np.array([smoothstep(0, 0.06, (p[:, 2] - f[0].z)) for f in flowers]).T[np.arange(len(p)), mine]
    return {"trough": 1 - grown, **{f"daisy{i + 1}": grown * (mine == i) for i in range(len(flowers))}}


who.add(Piece("Stems", green, stalk_skin, 200, "Skin", masks={"flush": blotches(25, 0.35, 57), "wet": lambda p: np.ones(len(p)) * 0.7}, weights=blown,
              thin=True),
        Piece("Blossoms", flesh_, gum, 290, "Skin", masks={"deep": dots(throats, 0.014, 0.5), "wet": lambda p: np.ones(len(p))}, weights=blown, thin=True),
        Piece("Petals", teeth_, fang, 380, "Skin", masks={"flush": lambda p: 1
                                                          - smoothstep(0.7, 1.15, np.min([np.linalg.norm(p - np.array(f[1]), axis=1) / f[3] for f in flowers],
                                                                                         0))}, weights=blown, thin=True),
        Piece("TroughSlime", drips([there(x, -DEEP / 2 - 0.010, z) for x, z in ((-0.13, -0.045), (-0.02, -0.045), (0.11, -0.045))]
                                   + [f[1] + f[2] * f[3] * 0.4 - V((0, 0, f[3] * 0.35)) for f in flowers if f[4] == "jaws"], 0.085, 0.0055, 9), slime, 80,
                                   "Skin", masks={"wet": lambda p: np.ones(len(p))}, bone="trough", thin=True))

# ------------------------------------------------------------------- the room

mat_points = np.array([[ground(x + 0.006 * math.sin(y * 90), y, 0.008 + 0.006 * (math.sin(x * 31 + 1) * math.sin(y * 40)))
                        for x in np.linspace(-0.185, 0.145, 30)] for y in np.linspace(-0.405, -0.215, 16)], "f4")
mat = around([mat_points], 0.05, 0.0034)
sheet(mat, mat_points, 0.0095, 0.004)
edge_points = [*mat_points[0], *mat_points[-1], *mat_points[:, 0], *mat_points[:, -1]]
centre = mat_points.mean((0, 1))
for p in edge_points:                                                               # matted hair
    way = (p - centre) * (1, 1, 0)
    way = V(way / np.linalg.norm(way)) + V((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0))
    mat.add(rope([(*p, 0.0062), (*(V(p) + way * 0.014 + V((0, 0, 0.003))), 0.0046), (*(V(p) + way * 0.030 + V((0, 0, -0.008))), 0.0020)], 0, 2), 0.003)
mat.folds(45, 0.0040, 58, (0.4, 1.0, 0.4))
letter = lambda x, pts: [(-0.150 + x + a * 0.050, -0.355 + b * 0.090, 0) for a, b in pts]
LETTERS = [letter(0.000, [(0, 0), (0, 1)]), letter(0.000, [(0, 0.5), (1, 0.5)]), letter(0.000, [(1, 0), (1, 1)]),
           letter(0.070, [(0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)) for a in np.linspace(0, math.tau, 13)]),
           letter(0.140, [(0, 0), (0.1, 1), (0.5, 0.35), (0.9, 1), (1, 0)]), letter(0.210, [(0.9, 1), (0, 1), (0, 0), (0.9, 0)]),
           letter(0.210, [(0, 0.5), (0.75, 0.5)])]
flat_letters = along(LETTERS, 0.0090)
who.add(Piece("Doormat", mat, mat_hair, 140, masks={"letters": lambda p: flat_letters(p * (1, 1, 0)), "mould": blotches(14, 0.28, 59),
                                                    "wet": lambda p: 0.3 + 0.7 * blotches(9, 0.5, 60)(p)}, bone="doormat", thin=True))
who.bones["doormat"] = Bone(V(centre), V(centre) + V((0, -0.10, 0)), "tongue", 0.12)

# ----------------------------------------------------------------- Mrs. Crumb

SEAT = ground(GAP_X - 0.012, -0.235, 0.086)
molar = around([[SEAT]], 0.16, 0.0026)                                              # she sits on a tooth that Bertha misses
molar.add(block(SEAT + V((0, 0, -0.030)), (0.142, 0.124, 0.056), 0.022, (0, 3, 20)))
for dx, dy in ((-0.040, -0.034), (0.042, -0.030), (-0.038, 0.034), (0.040, 0.036)):
    molar.add(ball(SEAT + V((dx, dy, -0.012)), (0.030, 0.028, 0.018)), 0.014)
for dx, dy, r in ((-0.040, -0.034, 0.026), (0.046, -0.022, 0.030), (0.004, 0.044, 0.028)):
    foot = ground(SEAT.x + dx * 1.35, SEAT.y + dy * 1.35, -0.006)
    molar.add(rope([(SEAT.x + dx * 0.7, SEAT.y + dy * 0.7, SEAT.z - 0.045, r), (SEAT.x + dx * 1.25, SEAT.y + dy * 1.25, SEAT.z - 0.070, r * 0.62),
                    (*foot, r * 0.26)], 0, 4), 0.012)
molar.cut(ball(SEAT + V((-0.052, -0.050, -0.020)), (0.020, 0.018, 0.022)), 0.006)
molar.uneven(24, 0.005, 61).folds(40, 0.0020, 62, (1, 1, 0.3))
who.add(Piece("Molar", molar, fang, 140, "Skin", masks={"flush": most(blotches(16, 0.25, 63), lambda p: smoothstep(SEAT.z - 0.050, SEAT.z - 0.085, p[:, 2])),
                                                        "deep": dots([SEAT + V((-0.052, -0.052, -0.020))], 0.021, 0.3),
                                                        "wet": lambda p: np.ones(len(p)) * 0.6}, bone="tongue", thin=True))

crumb = Lodger(SEAT, turn=-16, sit=True, scale=1.12, seed=3, ears=0, tone="#d0d9bc", mood=-0.35, hands=((-0.040, -0.100, 0.118), (0.044, -0.096, 0.126)),
               look=(-0.05, -0.15))
who.add(crumb.pieces)
who.bones.update(crumb.bones)
P, z_, small = crumb.point, crumb.scale, crumb.clays["body"]
local = lambda x, y, z: crumb.spin @ V((x, y, z)) * z_
chest, crown, mouth = crumb.at["chest"], crumb.at["crown"], crumb.at["mouth"]


def own(clay):
    """Her own x, y and z for each cube of a clay."""
    x, y, z = clay.grid()
    m = np.array(crumb.spin.inverted(), "f4") / z_
    x, y, z = x - crumb.origin.x, y - crumb.origin.y, z - crumb.origin.z
    return m[0, 0] * x + m[0, 1] * y, m[1, 0] * x + m[1, 1] * y, m[2, 2] * z


neck = chest.lerp(mouth, 0.42)                                                      # an old dress with sleeves that end in holes, and an apron on top
dress = small.copy().swell(0.0065).folds(40, 0.0045, 64, (1.0, 1.0, 0.35)).uneven(60, 0.003, 65)
dress.cut(half_space(neck, local(0, 0.25, -1)), 0.003)
for side in (".R", ".L"):
    dress.cut(ball(crumb.at["hand" + side], 0.050 * z_), 0.004).cut(ball(crumb.at["foot" + side], 0.062 * z_), 0.004)
dice = np.random.default_rng(66)
for p in spread_out(skin_of(dress), 0.045, 67)[:9]:
    dress.cut(ball(p, float(dice.uniform(0.006, 0.011))), 0.002)
apron = dress.copy().swell(0.0060)
lx, ly, lz = own(apron)
apron.d = np.maximum(np.maximum(apron.d, (np.abs(lx) - 0.022 - 0.022 * smoothstep(0.100, 0.082, lz)) * z_), (ly + 0.014) * z_)
apron.d = np.maximum(apron.d, (0.012 + 0.008 * np.sin(lx * 260) - lz) * z_)
stains = most(blotches(22, 0.42, 68), dots(spread_out(skin_of(apron), 0.05, 69)[:7], 0.014, 0.5))
who.add(Piece("Dress", dress, dress_cloth, 380, masks={"flowers": dots(spread_out(skin_of(dress), 0.030, 73), 0.0075, 0.3), "mud": blotches(18, 0.26, 70),
                                                       "mould": blotches(26, 0.14, 71), "wet": blotches(12, 0.12, 72)}, under=[(apron, 0.004), (small, 0.002)],
              only=[b for b in crumb.bones if "eye" not in b and "lid" not in b], thin=True),
        Piece("Apron", apron, apron_cloth, 150, masks={"mud": stains, "mould": blotches(24, 0.22, 73), "wet": lambda p: stains(p) * 0.8},
              under=[(dress, 0.004)], only=["lodger_hips", "lodger_chest", "lodger_leg1.R", "lodger_leg1.L"], thin=True))

knob = crown + local(0.006, 0.022, 0.026)                                           # greasy hair, and a wasps' nest where others have a bun
bun = around([[knob + V((0, 0, 0.06)), crown + local(0.06, 0.07, -0.13), crown + local(-0.06, -0.06, -0.13)]], 0.06, 0.0021)
scalp = resampled(small, bun).swell(0.0060 * z_)
scalp.keep(half_space(crown + local(0, -0.014, -0.030), local(0, -0.70, -0.72)), 0.004)
bun.merge(scalp)
bun.add(ball(knob + local(0, -0.004, -0.024), (0.034 * z_, 0.032 * z_, 0.022 * z_)), 0.010).add(ball(knob + local(0, 0, 0.006), 0.0385 * z_), 0.006)
for i, dz in enumerate(np.linspace(-0.022, 0.042, 7)):                              # one thin shell of paper over the other
    r = math.sqrt(0.0445 ** 2 - (dz - 0.006) ** 2) * z_
    bun.add(ball(knob + local(0.003 * math.sin(i * 2.1), 0.003 * math.cos(i * 1.7), dz), (r, r * 0.96, 0.0080 * z_),
                 (5 * math.sin(i * 1.9), 6 * math.cos(i * 2.3), 0)), 0.0035)
cells = [knob + local(0.043 * math.cos(e) * math.sin(a), -0.043 * math.cos(e) * math.cos(a), 0.006 + 0.043 * math.sin(e))
         for a, e in ((-0.62, -0.20), (-0.05, -0.42), (0.50, -0.16), (-0.28, 0.20), (0.18, 0.12), (0.78, 0.30), (-0.05, 0.66))]
for i, p in enumerate(cells):
    bun.cut(ball(p, 0.0080 if i != 4 else 0.0125), 0.002)
for a in np.linspace(-2.6, 2.6, 15):                                                # strands
    base = crown + local(0.050 * math.sin(a), 0.006 - 0.046 * math.cos(a), -0.022 - 0.022 * abs(a) / 2.6)
    if abs(a) < 0.7:
        continue
    l = float(dice.uniform(0.045, 0.110))
    bun.add(rope([(*base, 0.0050), (*(base + local(0.016 * math.sin(a), -0.010 * math.cos(a), -l * 0.35)), 0.0036),
                  (*(base + local(0.010 * math.sin(a + 0.3), -0.006 * math.cos(a), -l * 0.75)), 0.0028),
                  (*(base + local(0.022 * math.sin(a), -0.012 * math.cos(a), -l)), 0.0014)], 0, 4), 0.002)
bun.folds(70, 0.0018, 74, (1, 1, 0.35))
who.bones["bun"] = Bone(knob - local(0, 0, 0.034), knob + local(0, 0, 0.046), "lodger_head", 0.05, (0, -1, 0))
who.bones["grubs"] = Bone(knob + local(0, 0, 0.006), knob + local(0, -0.04, 0.006), "bun", 0.05)


def piled(p):
    """The nest wobbles on its own, the hair below it stays on the head."""
    high = smoothstep(knob.z - 0.034 * z_, knob.z - 0.008 * z_, p[:, 2])
    return {"lodger_head": 1 - high, "bun": high}


who.add(Piece("Bun", bun, nest, 300, masks={"band": lambda p: 0.8
                                            * smoothstep(0.1, 0.8, np.sin((p[:, 2] - knob.z + 0.006 * wobble(p, 40, 79)) * math.tau / 0.013))
                                            * smoothstep(knob.z - 0.03, knob.z - 0.015, p[:, 2]), "hole": dots(cells, 0.0092, 0.3),
                                            "wet": lambda p: smoothstep(knob.z - 0.02, knob.z - 0.04, p[:, 2]) * 0.8}, under=[(small, 0.003)], weights=piled,
                                            thin=True))
grubs = many(around([cells], 0.03, 0.0016))
for i in (0, 2, 4, 6):
    out = (cells[i] - knob - V((0, 0, (cells[i] - knob).z * 0.7))).normalized()
    grubs.add(limb(cells[i] - out * 0.006, 0.0062, cells[i] + out * 0.007 + V((0, 0, 0.002 * (-1) ** i)),
                   0.0068)).add(ball(cells[i] + out * 0.014 + V((0, 0, 0.003 * (-1) ** i)), 0.0060), 0.001)
who.add(Piece("Grubs", grubs, worm, 50, "Skin", masks={"wet": lambda p: np.ones(len(p))}, bone="grubs", thin=True))

eyes_, sizes_ = {s: crumb.at["eye" + s] for s in (".R", ".L")}, {s: crumb.bones["lodger_eye" + s].radius for s in (".R", ".L")}
glasses = around([list(eyes_.values())], 0.09, 0.0015)                              # crooked glasses, mended with a plaster
rims = {}
for side, s, wide in ((".R", -1, 1.34), (".L", 1, 1.20)):
    c, r = eyes_[side], sizes_[side]
    rims[side] = [c + crumb.spin @ V((r * wide * math.cos(a), -r * 1.18, r * wide * 0.94 * math.sin(a) - s * 0.0045 + 0.10 * r * wide * math.cos(a)))
                  for a in np.linspace(0, math.tau, 20, False)]
    glasses.add(rope(rims[side], 0.0046, 2, True))
    hinge = rims[side][10 if s < 0 else 0]
    glasses.add(rope([hinge, hinge + local(s * 0.014, 0.030, 0.004 + 0.004 * s), hinge + local(s * 0.010, 0.060, 0.010)], 0.0034, 3), 0.002)
bridge = (rims[".R"][0] + rims[".L"][10]) / 2 + local(0, -0.002, 0.004)
glasses.add(rope([rims[".R"][0], bridge, rims[".L"][10]], 0.0050, 4), 0.002)
who.bones["glasses"] = Bone(bridge, bridge + local(0, -0.04, 0), "lodger_head", 0.04)
who.add(Piece("Glasses", glasses, frame, 180, masks={"wet": blotches(30, 0.4, 75)}, bone="glasses", thin=True))
plaster = around([[bridge]], 0.03, 0.0015)
plaster.add(ball(bridge, (0.0095, 0.0085, 0.0080))).uneven(90, 0.003, 76)
who.add(Piece("Plaster", plaster, apron_cloth, 20, masks={"mud": blotches(60, 0.4, 77)}, bone="glasses", thin=True))

arms = around([[chest]], 0.19, 0.0021)                                              # a second pair of arms, folded like the legs of a spider
HANDS = {".R": P(-0.062, -0.128, 0.060), ".L": P(0.066, -0.122, 0.070)}
knuckles = []
for side, s in ((".R", -1), (".L", 1)):
    hand = HANDS[side]
    shoulder, elbow = chest + local(s * 0.040, 0.030, -0.010), chest + local(s * (0.118 if s < 0 else 0.108), 0.010, 0.050 - 0.012 * s)
    arms.add(rope([(*shoulder, 0.0120 * z_), (*shoulder.lerp(elbow, 0.5), 0.0078 * z_), (*elbow, 0.0100 * z_)], 0,
                  4)).add(rope([(*elbow, 0.0100 * z_), (*(elbow.lerp(hand, 0.5) + local(s * 0.008, 0, 0)), 0.0068 * z_), (*hand, 0.0078 * z_)], 0, 4), 0.003)
    for n, (dx, dz) in enumerate(((-0.016, 0.010), (-0.004, 0.002), (0.008, -0.006), (0.020, -0.010))):                                   # long fingers
        a = hand + local(-s * 0.010 + dx * 0.4, -0.012, dz * 0.4)
        b, c = a + local(-s * 0.018 + dx * 0.3, -0.012, 0.008), a + local(-s * 0.034 + dx * 0.3, -0.006, -0.010)
        arms.add(rope([(*hand, 0.0050), (*a, 0.0046), (*b, 0.0044), (*c, 0.0024)], 0, 3), 0.002)
        knuckles += [(a, 0.010), (b, 0.010)]
    knuckles.append((elbow, 0.024))
    who.bones["lodger_arm3" + side] = Bone(shoulder, elbow, "lodger_chest", 0.018, (0, -1, 0), soft=0.012)
    who.bones["lodger_arm4" + side] = Bone(elbow, hand + local(-s * 0.03, -0.01, 0), "lodger_arm3" + side, 0.024, (0, -1, 0), soft=0.010)
arms.uneven(40, 0.0035, 78).folds(80, 0.0014, 79, (1, 1, 1))
who.add(Piece("MoreArms", many(arms), crumb.skin, 340, "Skin", masks={"flush": near(*knuckles)},
              only=["lodger_arm3.R", "lodger_arm4.R", "lodger_arm3.L", "lodger_arm4.L"], thin=True))

f = crumb.at["foot.L"] + local(0.003, -0.018, 0.004)                                # she has lost the other slipper
slipper = around([[f]], 0.07, 0.0024)
slipper.add(ball(f, tuple(v * z_ for v in (0.0250, 0.040, 0.0190)), (0, 0, crumb.turn + 10))).cut(ball(f + local(0.002, -0.046, 0.002), 0.012),
                                                                                                  0.003).uneven(50, 0.006, 80)
who.add(Piece("Slipper", slipper, mat_hair, 80, masks={"mould": blotches(30, 0.35, 81), "wet": blotches(20, 0.5, 82)}, bone="lodger_leg2.L", thin=True))

# ------------------------------------------------- the knitting and the washing

for name, a, b, bone_ in (("Needle.R", P(-0.088, -0.074, 0.172), P(0.034, -0.136, 0.072), "lodger_arm2.R"),
                          ("Needle.L", P(0.094, -0.068, 0.176), P(-0.030, -0.138, 0.076), "lodger_arm2.L"),
                          ("NeedleLow.R", HANDS[".R"] + local(-0.040, 0.020, 0.018), P(0.030, -0.140, 0.040), "lodger_arm4.R"),
                          ("NeedleLow.L", HANDS[".L"] + local(0.044, 0.022, 0.014), P(-0.028, -0.142, 0.046), "lodger_arm4.L")):
    needle = around([[a, b]], 0.02, 0.0016)                                         # needles of bone
    needle.add(limb(a, 0.0052, b, 0.0026)).add(ball(a, 0.0085), 0.003).uneven(70, 0.002, 83)
    who.add(Piece(name, needle, fang, 25, "Skin", masks={"flush": blotches(40, 0.3, 84)}, bone=bone_, thin=True))

lip_t = 0.5 + 0.5 * GAP_X / who.half
over = [V(who.lip(lip_t, False, 0.010, a)) for a in (110, 75, 40, 5, -35)]


def hang(x, z, out=0.014):
    """Cloth hangs straight down from the lip, or lies on what sticks out further."""
    p = V(skin_point([body, scarf, swollen], (x * 0.5, 0.05, z), (x, -1, z), out))
    return V((x, min(p.y if p.y > -1.0 else 0.0, over[3].y + 0.012), z))


LINE = [P(0, -0.128, 0.086), P(0, -0.136, 0.056), P(0.004, -0.138, 0.015), P(0.006, -0.140, -0.030), ground(GAP_X, -0.402, 0.018), *over,
        *(hang(GAP_X + 0.007 * math.sin(z * 40), z, 0.021) for z in (0.31, 0.28, 0.25, 0.22, 0.18, 0.14, 0.08))]
floor_y = LINE[-1].y
LINE += [V((GAP_X + x, floor_y + y, z)) for x, y, z in ((0.005, -0.050, 0.018), (0.025, -0.120, 0.016), (0.040, -0.160, 0.024), (0.040, -0.140, 0.048),
                                                        (0.022, -0.080, 0.046), (0.010, -0.052, 0.052), (0.0, -0.062, 0.076),
                                                        (-0.015, -0.120, 0.072), (-0.050, -0.190, 0.032), (-0.085, -0.250, 0.016))]
path = even(LINE, 0.0085 if QUICK else 0.0050)
length = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))))
way = np.gradient(path, axis=0)
way /= np.linalg.norm(way, axis=1)[:, None]
knit, across, wides = np.empty((len(path), 23, 3), "f4"), np.empty((len(path), 3), "f4"), np.empty(len(path), "f4")
for i, (p, t_, far) in enumerate(zip(path, way, length)):
    side_ = np.array(crumb.spin @ V((1, 0, 0))) * (1 - ease(far, 0.05, 0.25)) + np.array((1, 0.06 * math.sin(far * 9), 0)) * ease(far, 0.05, 0.25)
    side_ = side_ - t_ * (side_ @ t_)
    side_ /= np.linalg.norm(side_)
    out = np.cross(t_, side_)
    wide = (0.034 + 0.036 * ease(far, 0.0, 0.26)) * (1 + 0.07 * math.sin(far * 37) + 0.10 * math.sin(far * 11))
    across[i], wides[i] = side_, wide
    for j, c in enumerate(np.linspace(-1, 1, 23)):
        knit[i, j] = p + side_ * wide * c + out * (0.009 * abs(c) ** 4 + 0.005 * math.sin(c * 5 + far * 11))
long_one = around([knit], 0.04, 0.0027)
sheet(long_one, knit, 0.0060, 0.002)
ROW, COLUMNS, seen = 0.018, 6, {}                                                   # metres from stitch to stitch, and how many lie side by side


def stitch(p):
    """Which row a point of the knitting belongs to, and how high the wool is there: 1 in the middle of a thread, 0 between two."""
    if seen.get("points") is not p:
        best, nearest = np.full(len(p), 1e9, "f4"), np.zeros(len(p), "i4")
        for i, q in enumerate(path):
            gap = np.sum((p - q) ** 2, 1)
            closer = gap < best
            best[closer], nearest[closer] = gap[closer], i
        off = p - path[nearest]
        leg = np.abs((np.sum(off * across[nearest], 1) / wides[nearest] * 0.5 + 0.5) * COLUMNS % 1 - 0.5)      # every stitch is a V of two threads
        row = (length[nearest] + np.sum(off * way[nearest], 1)) / ROW + 1.1 * leg
        seen.update(points=p, row=np.floor(row), far=length[nearest], high=(1 - np.abs(row % 1 * 2 - 1) ** 3) * (1 - np.abs(leg * 4 - 1) ** 3))
    return seen["row"], seen["high"]


cloth_at = np.nonzero(np.abs(long_one.d) < 0.009)
long_one.d[cloth_at] -= 0.0052 * stitch(np.stack([axis.reshape(-1)[i] for axis, i in zip(long_one.grid(), cloth_at)], 1))[1] - 0.0024
for _ in range(7):                                                                  # dropped stitches
    i, j = int(dice.integers(len(path) // 4, len(path) - 4)), int(dice.integers(3, 20))
    long_one.cut(ball(knit[i, j], float(dice.uniform(0.008, 0.015))), 0.003)
for c in np.linspace(1, 21, 9).astype(int):                                         # the loose end
    p, q = V(knit[-1, c]), V(way[-1])
    long_one.add(rope([(*p, 0.0052), (*(p + q * 0.03 + V((0, 0, 0.004))), 0.0044),
                       (*(p + q * float(dice.uniform(0.05, 0.10)) + V((float(dice.uniform(-0.02, 0.02)), 0, -0.004))), 0.0026)], 0, 3), 0.002)
STRIPES = "..." "bb" "yy" "bb"                                                      # bruise, bone, bile, bone


def stripe(letter):
    return lambda p: np.array([x == letter for x in STRIPES], "f4")[(stitch(p)[0] % len(STRIPES)).astype(int)]


TO = ground(GAP_X, -0.402, 0.018)
knit_bones = {"knit1": Bone(P(0, -0.120, 0.10), TO, "tongue", 0.07, (0, -1, 0)), "knit2": Bone(TO, over[2], "tongue", 0.07),
              "knit3": Bone(over[3], hang(GAP_X, 0.16), "jaw", 0.07, (0, -1, 0)),
              "knit4": Bone(hang(GAP_X, 0.16), (GAP_X, floor_y - 0.05, 0.02), "knit3", 0.07, (0, -1, 0)),
              "knit5": Bone((GAP_X, floor_y - 0.05, 0.02), (GAP_X - 0.07, floor_y - 0.23, 0.02), "root", 0.10)}
who.bones.update(knit_bones)
sodden = lambda p: smoothstep(0.55, 0.95, (stitch(p), seen["far"])[1] / length[-1])
who.add(Piece("Knitting", long_one, wool, 1150, masks={
    "second": stripe("b"), "third": stripe("y"), "rows": lambda p: 0.85 * (1 - smoothstep(0.05, 0.50, stitch(p)[1])),
    "mud": lambda p: 0.85 * blotches(11, 0.34, 85, sodden)(p), "mould": lambda p: 0.8 * blotches(15, 0.08, 86)(p),
    "wet": lambda p: np.maximum(sodden(p), blotches(8, 0.2, 87)(p))}, only=list(knit_bones), thin=True))
pool = around([[(GAP_X, floor_y - 0.12, 0.0)]], 0.24, 0.0042)                       # it drips into a puddle
for dx, dy, r in ((0, 0, 0.13), (0.08, 0.03, 0.08), (-0.09, -0.06, 0.09), (0.02, -0.12, 0.07)):
    pool.add(ball((GAP_X + dx, floor_y - 0.12 + dy, 0.0), (r, r * 0.8, 0.011)), 0.03)
pool.cut(half_space((0, 0, 0.0), (0, 0, 1))).uneven(20, 0.004, 88)
who.add(Piece("Puddle", pool, slime, 50, "Skin", masks={"wet": lambda p: np.ones(len(p))}, bone="knit5", thin=True))

# balls of hair, not of wool
BALLS = ((ground(GAP_X + 0.145, -0.235, 0.044), 0.048), (ground(GAP_X + 0.108, -0.335, 0.028), 0.033))
balls = many(around([[c for c, r in BALLS]], 0.09, 0.0022))
for c, r in BALLS:
    balls.add(ball(c, (r, r * 0.95, r * 0.86)))
    for n in range(11):
        axis = V(rng.normal(size=3)).normalized()
        balls.add(ring(c + axis * r * rng.uniform(-0.35, 0.35), axis, r * rng.uniform(0.90, 0.98), 0.0038, 24), 0.0015)
    for n in range(9):
        axis = V(rng.normal(size=3)).normalized()
        balls.add(rope([(*(c + axis * r * 0.9), 0.0032), (*(c + axis * r * 1.25 + V((0, 0, 0.006))), 0.0024),
                        (*(c + axis * r * 1.5 + V((0, 0, -0.006))), 0.0012)], 0, 3), 0.001)
who.bones.update({f"ball{i}": Bone(c, c + V((0, -r, 0)), "tongue", r) for i, (c, r) in enumerate(BALLS, 1)})


def rolled(p):
    """Each ball of hair rolls by itself."""
    first = np.linalg.norm(p - np.array(BALLS[0][0], "f4"), axis=1) / BALLS[0][1] < np.linalg.norm(p - np.array(BALLS[1][0], "f4"), axis=1) / BALLS[1][1]
    return {"ball1": first * 1.0, "ball2": ~first * 1.0}


who.add(Piece("HairBalls", balls, mat_hair, 120, masks={"wet": blotches(25, 0.6, 89), "mould": blotches(25, 0.3, 90)}, weights=rolled, thin=True))

# the washing hangs between two teeth
one = max((q for q, _ in who.teeth if q.x < 0), key=lambda q: q.x) if any(q.x < 0 for q, _ in who.teeth) else V(who.lip(0.40, False, 0.06, 90))
two = min((q for q, _ in who.teeth if q.x > 0), key=lambda q: q.x) if any(q.x > 0 for q, _ in who.teeth) else V(who.lip(0.60, False, 0.06, 90))
one, two = V(one), V(two)
sag = lambda q: one.lerp(two, q) + V((0, -0.022, -0.006 - 0.07 * q * (1 - q)))
string = around([[one, two]], 0.06, 0.0018)
string.add(rope([sag(q) for q in np.linspace(0, 1, 9)], 0.0032, 3))
for tooth in (one, two):
    string.add(ring(tooth + V((0, 0.002, -0.012)), (0, 0.1, 1), (0.026, 0.021), 0.0040, 20),
               0.001).add(ring(tooth + V((0, 0.002, -0.020)), (0.2, 0, 1), (0.027, 0.022), 0.0036, 20), 0.001)
socks = many(around([[one, two]], 0.12, 0.0020))
SOCKS, toes = [], []
for i, (q, l) in enumerate(((0.19, 0.078), (0.47, 0.050), (0.75, 0.066))):
    p = sag(q) + V((0, -0.003, 0.002))
    string.add(block(p + V((0, -0.002, 0)), (0.0080, 0.015, 0.028), 0.002, (0, 9 * (i - 1), 0)), 0.001)
    heel = p + V((0.002, 0, -l))
    socks.add(rope([(*(p + V((0, 0, -0.006))), 0.0150), (*(p.lerp(heel, 0.5) + V((0.004, 0, 0))), 0.0128), (*heel, 0.0138)], 0,
                   4)).add(ring(p + V((0, 0, -0.006)), (0.1, 0, 1), (0.0140, 0.0115), 0.0046, 16), 0.002)
    for s in ((1,), (1, -1), (1,))[i]:                                              # one of them is for somebody with two feet on one leg
        toe = heel + V((s * 0.028, -0.008, -0.020 - 0.006 * i))
        socks.add(limb(heel, 0.0130, toe, 0.0125), 0.004)
        for n in range(4 if i != 2 else 1):
            tip = toe + V((s * 0.011, -0.010 + n * 0.006, -0.006 + 0.002 * n))
            socks.add(limb(toe, 0.0062, tip, 0.0042), 0.002)
        toes.append(toe + V((0, 0, -0.010)))
    if i == 2:
        socks.cut(ball(heel + V((-0.006, -0.012, 0)), 0.009), 0.002)
    SOCKS.append(p)
    who.bones[f"sock{i + 1}"] = Bone(p, p + V((0, 0, -0.05)), "jaw", 0.02, (0, -1, 0))


def sock_weights(p):
    nearest = np.array([np.abs(p[:, 0] - q.x - 0.008) for q in SOCKS]).argmin(0)
    return {f"sock{i + 1}": (nearest == i) * 1.0 for i in range(3)}


bands = lambda p: np.sin((p[:, 2] - SOCKS[1].z) * math.tau / 0.024) > 0.1
who.add(Piece("Line", string, rust, 80, bone="jaw", thin=True),
        Piece("Socks", socks, wool, 180, masks={"second": lambda p: bands(p) * 1.0, "third": lambda p: sock_weights(p)["sock2"] * ~bands(p),
                                                "mud": blotches(30, 0.42, 91), "mould": blotches(30, 0.25, 92), "wet": lambda p: np.ones(len(p)) * 0.5},
              weights=sock_weights, thin=True),
        Piece("SockSlime", drips(toes, 0.035, 0.0038, 11), slime, 40, "Skin", masks={"wet": lambda p: np.ones(len(p))}, weights=sock_weights, thin=True))

# ---------------------------------------------------------------- the lamplight

for p in who.pieces:                                                                # the game has one strength for all that glows
    glow_ = p.high.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    glow_.default_value = min(glow_.default_value, 1.0)


def lamplight(things, source, reach, much):
    """Painted light, like Mo's: what faces the source shines a little by itself. So nobody in there sits in the dark, whatever the sun does.
    much: how bright, one number for all or {name: number}."""
    for thing in things:
        way = np.array(source, "f4") - thing._points
        far = np.linalg.norm(way, axis=1)
        facing = smoothstep(-0.30, 0.95, (thing._normals * way).sum(1) / np.maximum(far, 1e-6))
        light = facing * (1 - smoothstep(reach * 0.5, reach, far)) * (1 - 0.6 * thing._hollow) * (much.get(thing.name, 0.34) if isinstance(much, dict)
                                                                                                  else much)
        thing.lit = np.maximum(getattr(thing, "lit", 0.0), light)
        thing._write("lamp", thing.lit)
        mat = thing.high.data.materials[0]
        s = Shader.__new__(Shader)
        s.mat, s.nt, s.bsdf = mat, mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
        if s.bsdf.inputs["Emission Strength"].default_value == 0:
            color = kit.Value(s, s.bsdf.inputs["Base Color"].links[0].from_socket)
            s.plug(s.tint(s.mix(color, rgb("#ffe0a0"), 0.14), s.mask("lamp")), s.bsdf.inputs["Emission Color"])
            s.bsdf.inputs["Emission Strength"].default_value = 1.0
            mat.cycles.emission_sampling = "NONE"


HERS = {"MoreArms": 0.34, "Bun": 0.40, "Dress": 0.20, "Apron": 0.15, "Grubs": 0.15, "Glasses": 0.10}
lamplight([*crumb.pieces, *(p for p in who.pieces if p.name in HERS)], crumb.at["head"] + local(-0.16, -0.50, 0.12), 0.95, HERS)
ROOM = {"Body": 0.42, "Tongue": 0.36, "Teeth": 0.20, "TeethTop": 0.20, "Stalk": 0.5, "Molar": 0.18, "Curtain.R": 0.16, "Curtain.L": 0.12, "Doormat": 0.25}
lamplight([p for p in who.pieces if p.name in ROOM], who.at["uvula"] - V((0, 0, 0.02)), 0.62, ROOM)

# ---------------------------------------- the texture layout, and the pictures

SHARP = {"EyeLodger": 3.2, "Lodger": 2.6, "LidLodger": 2.6, "Glasses": 2.4, "Plaster": 2.4, "Bun": 2.2, "Grubs": 2.4, "MoreArms": 2.2, "Dress": 2.0,
         "Apron": 2.2, "Needle": 1.8, "Slipper": 1.6,
         "EyeDaisy": 2.8, "Eye": 2.2, "Lid": 1.6, "Lashes": 1.4, "Blossoms": 1.8, "Petals": 1.6, "Stems": 1.3, "Worms": 1.6, "Fungus": 1.4, "Socks": 1.7,
         "Knitting": 2.4, "Headscarf": 1.5, "Knot": 1.8, "Swelling": 1.2, "Doormat": 1.6, "Molar": 1.3,
         "HairBalls": 1.3, "Teeth": 1.4, "Curtain": 1.3, "Tie": 1.3, "Rod": 1.3, "Lamp": 0.7, "Frontleg": 0.9, "Backleg": 0.7, "Puddle": 0.7}
sharp = [SHARP[max((n for n in SHARP if p.name.startswith(n)), key=len, default="")] if any(p.name.startswith(n) for n in SHARP) else 1.0 for p in who.pieces
         if not hasattr(p, "mirror_of")]


def lay_flat(ob, size, angle):
    """As in creature.py, but everything gets as many picture points as people look at it: Mrs. Crumb more than the back of a toad."""
    charts, me = kit._mark_charts(ob.data, angle), ob.data
    for o in bpy.context.view_layer.objects:
        o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    owner, corners, uv = np.empty(len(me.polygons), "i4"), np.empty(len(me.polygons), "i4"), np.empty(len(me.loops) * 2, "f4")
    me.attributes["piece"].data.foreach_get("value", owner)
    me.polygons.foreach_get("loop_total", corners)
    me.uv_layers.active.data.foreach_get("uv", uv)
    me.uv_layers.active.data.foreach_set("uv", uv * np.repeat(np.array(sharp, "f4")[owner], corners * 2))
    log(f"  {rescue.mend(me)} faces had no picture points, they are laid flat once more")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=4 / size, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    for clay in [c for c in gc.get_objects() if isinstance(c, creature.sculpt.Clay)]:       # all clay has done its work, and the baking needs the memory
        clay.d = np.zeros((1, 1, 1), "f4")
    return charts


creature._lay_flat = lay_flat
creature.ONLY = creature.ONLY or ["front", "room"]                                  # the bench is full, two pictures are enough
who.face = ((0, -0.30, 0.90), 1.50)
who.finish("gob_bertha", widest=57, card_from=(-0.38, -1, 0.12), more_views={"room": ((-0.10, -1, 0.20), (0, -0.25, 0.68), 1.15),
                                                                             "small": ((-0.15, -1, 0.12), crumb.at["head"] + V((0, -0.05, -0.04)), 0.52)})
