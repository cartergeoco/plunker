"""Gordo and DJ Molar: a Gob who has not slept since he let his mouth to a nightclub, and the man who runs it.
Gordo faces -Y, is 1.5 m wide and 1.4 m tall. The club stands on his tongue, its lights hang on his teeth and his upper lip."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
import rescue
from gobs import *

kit.reset()

# ------------------------------------------------------------------- colours

case = fabric("Cases", "#4a3552", light="#7d6078", dark="#170e1a", accent="#66791f", rough=0.34, dab=26, weave=0, wear=0.9, amount=0.75, contrast=1.9,
              relief=0.0018)
rubber = fabric("Rubber", "#2f2a30", light="#6b6168", dark="#120e14", accent="#5f6d2b", rough=0.34, dab=50, weave=0, wear=0.8, amount=0.5)
rust = fabric("Rust", "#8b6a52", light="#d8b995", dark="#3a1f16", accent="#b04c17", rough=0.42, dab=60, weave=0, wear=1.0, metal=0.35, amount=0.8,
              contrast=1.8, relief=0.0008)
vinyl = fabric("Vinyl", "#231c26", light="#5d5063", dark="#0b080d", accent="#5d6a2c", rough=0.20, dab=40, weave=0, relief=0.0004)
wire = fabric("Wire", "#3b2a2f", light="#7d5b57", dark="#150d12", rough=0.35, dab=60, weave=0)
cork = fabric("Cork", "#a77c48", light="#d9b583", dark="#54351a", accent="#4c3a1c", rough=0.85, dab=90, weave=0, amount=0.7, contrast=2.0)
band_aid = fabric("Plaster", "#cf8858", light="#efbb8a", dark="#7a3d27", accent="#8c7a2c", rough=0.6, dab=40, weave=0, wear=0.9, amount=0.5, contrast=1.5)
puffy = fabric("Vest", "#b8481a", light="#ee9a3f", dark="#4a1408", accent="#5d6a1c", rough=0.38, dab=44, weave=0, wear=1.0, amount=0.6, contrast=1.8,
               relief=0.0010)
capcloth = fabric("Cap", "#a8892e", light="#dcc978", dark="#4c3413", accent="#4b3a1f", rough=0.8, dab=60, weave=1200, amount=0.7, contrast=1.9)
plastic = fabric("Headset", "#c9b98a", light="#efe6c4", dark="#6b5731", accent="#8a6a2a", rough=0.34, dab=50, weave=0, wear=0.5, amount=0.6, contrast=1.6)
shade = fabric("Shades", "#1e1426", light="#6b4a86", dark="#09060c", rough=0.07, dab=20, weave=0, wear=0.0, relief=0.0001)
satin = fabric("Mask", "#6c4f7c", light="#a487a6", dark="#2c1a35", accent="#7d6d22", rough=0.5, dab=24, weave=0, contrast=1.7, thread="#1f1220", amount=0.8)
tonsil = flesh("Tonsil", "#b23a58", light="#ec8f86", dark="#431029", flush="#6d2160", spots="#e0c255", spot_size=0.035, rough=0.20, dab=26, contrast=1.7,
               pores=0.0009)
membrane = flesh("Membrane", "#c39a45", light="#f2dd97", dark="#5f3316", flush="#9c2440", rough=0.18, dab=40, contrast=1.6)
gut = flesh("Gut", "#b04f66", light="#eba89c", dark="#4c1730", flush="#6d2160", rough=0.16, dab=44, contrast=1.6)
old_bone = flesh("OldBone", "#cdbd84", light="#f3e9c0", dark="#5e4520", flush="#8a5a2c", rough=0.32, dab=44, contrast=1.7)
grub = flesh("Grub", "#c2a25c", light="#ecdca0", dark="#5d3f20", flush="#a8324e", rough=0.14, dab=60, contrast=1.3)
slime = flesh("Slime", "#8db30c", light="#dcf23f", dark="#3c5606", flush="#b89a12", rough=0.05, dab=30, contrast=1.4)
wax = flesh("Wax", "#b9811f", light="#f0c95e", dark="#5c330c", rough=0.14, dab=40, contrast=1.5)


GLOW = 0.6


def sac(name, color, light, dark):
    """Something between a light bulb and frog spawn: it glows, veins run through it, and where the mask "core" is, something dark sits inside."""
    s = Shader(name)
    n = s.noise(95, 4, 0.6, distort=2.2)
    veins = (1 - (n - 0.5).step(0.0, 0.05) - (0.5 - n).step(0.0, 0.05)).step(0.0, 1.0)
    c = s.mix(rgb(color), rgb(light), s.noise(38, 2).step(0.45, 0.75) * 0.7)
    c = s.mix(c, rgb(dark), veins * 0.6)
    c = s.mix(c, rgb(dark), s.mask("rim") * 0.8)
    c = s.mix(c, rgb("#120a0c"), s.mask("core") * 0.95)
    return s.done(c, rough=0.10, emit=c, strength=GLOW)


LIGHTS = {"Pink": sac("Pink", "#761c6e", "#8556ab", "#230a2b"), "Cyan": sac("Cyan", "#9f9802", "#c1e018", "#353000"),      # bruise, bile and amber
          "Yellow": sac("Yellow", "#e27600", "#ffbd33", "#572300")}
NEON = sac("Neon", "#e3044c", "#ff4f76", "#43021d")                   # only his glasses and the tooth, so that one looks at him first


def mirrors(name):
    """Small mirrors stuck into flesh: the mask "tile" is another number for each of them."""
    s = Shader(name)
    c = s.mix(rgb("#77829a"), rgb("#f4f8f2"), s.mask("tile"))
    for key, color in (("pink", "#854a9c"), ("green", "#cde018"), ("dark", "#39324a"), ("gap", "#4a1226"), ("raw", "#c23a55")):
        c = s.mix(c, rgb(color), s.mask(key))
    return s.done(c, rough=0.12, metal=0.1)


def in_the_club(mat, much=0.7, own=0.0):
    """Paints the light of the club onto a material: pink and cyan from the sides, warm from the front. own: how much it shines by itself,
    because the mouth of a toad is a dark place."""
    for key, color, k in (("club_warm", "#ffe9b8", 0.40), ("club_pink", "#ff4aa5", 1.0), ("club_cyan", "#48cdf5", 0.9)):
        tinted(mat, key, color, much * k)
    if own:
        s = Shader.__new__(Shader)
        s.mat, s.nt, s.bsdf = mat, mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
        s.plug(s.tint(kit.Value(s, s.bsdf.inputs["Base Color"].links[0].from_socket), own), s.bsdf.inputs["Emission Color"])
        s.plug(GLOW, s.bsdf.inputs["Emission Strength"])
        mat.cycles.emission_sampling = "NONE"
    return mat


for lit, much, own in ((case, 0.22, 0.04), (rust, 0.25, 0.0), (rubber, 0.35, 0.0), (tonsil, 0.18, 0.10), (membrane, 0.20, 0.12), (puffy, 0.12, 0.16),
                       (capcloth, 0.25, 0.24), (plastic, 0.30, 0.24),
                       (old_bone, 0.20, 0.10), (slime, 0.10, 0.30), (grub, 0.15, 0.08)):
    in_the_club(lit, much, own)

# ------------------------------------------------------- the texture layout

def sharper(pieces, times):
    """The player looks into his mouth and not at his back, so the club gets more of the picture than its size. times: {start of a name: how much larger
    its pieces are laid out}. Otherwise as in creature.py, only closer together."""
    own = [p for p in pieces if not hasattr(p, "mirror_of")]
    factor = np.array([max((k for start, k in times.items() if p.name.startswith(start)), default=1.0) for p in own], "f4")

    def lay_flat(ob, size, angle):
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
        me.uv_layers.active.data.foreach_set("uv", uv * np.repeat(factor[owner], corners * 2))
        log(f"  {rescue.mend(me)} faces had no picture points, they are laid flat once more")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=4 / size, shape_method="CONCAVE")
        bpy.ops.object.mode_set(mode="OBJECT")
        return charts

    def unwrap(ob, size, widest):
        """The first layout in which next to nothing overlaps, or the best of three."""
        tried = {}
        for angle in (widest, widest - 12, widest - 24):
            charts = lay_flat(ob, size, angle)
            tried[angle] = kit._uv_coverage(ob.data)[1]
            log(f"  {tried[angle]:.2%} overlap with charts of {angle} degrees")
            if tried[angle] < 0.0019:
                return charts
        best = min(tried, key=tried.get)
        return charts if best == angle else lay_flat(ob, size, best)
    character._unwrap = unwrap


# ------------------------------------------------------------------- helpers

class Loose(Clay):
    """Clay for several things in one piece that do not touch each other."""

    def mesh(self, name, smooth=0, biggest=False):
        return super().mesh(name, smooth, False)


def club_light(pieces, warm=(-0.05, -1.10, 0.95), pink=(0.60, -0.25, 1.00), green=(-0.64, -0.25, 0.95)):
    """Where the three lights of the club fall onto these pieces."""
    for piece in pieces:
        for key, lamp, low in (("club_warm", warm, 0.15), ("club_pink", pink, 0.45), ("club_cyan", green, 0.45)):
            way = np.array(lamp, "f4") - piece._points
            way /= np.linalg.norm(way, axis=1)[:, None]
            piece._write(key, smoothstep(low, 1.0, (way * piece._normals).sum(1)) * (1 - 0.6 * piece._hollow))


class Spot:
    """A place with its own directions. Things are built round (0, 0, 0), facing -Y, and land there."""

    def __init__(self, at, rot=(0, 0, 0)):
        self.at, self.spin = V(at), Matrix(turn(rot).tolist())

    def __call__(self, x=0.0, y=0.0, z=0.0):
        return self.at + self.spin @ V((x, y, z))

    def line(self, points):
        return [(*self(*p[:3]), *p[3:]) for p in points]

    def clay(self, half, voxel, centre=(0, 0, 0), kind=Clay):
        reach = np.abs(np.array(self.spin)) @ np.array(half)
        return kind(np.array(self(*centre)) - reach, np.array(self(*centre)) + reach, voxel)

    def block(self, centre, size, rounding=0.004, rot=(0, 0, 0)):
        both_ = (self.spin @ Matrix(turn(rot).tolist())).to_euler("XYZ")
        return block(self(*centre), size, rounding, tuple(math.degrees(a) for a in both_))

    def disc(self, centre, axis, radius, half, rounding=0.002):
        return disc(self(*centre), self.spin @ V(axis), radius, half, rounding)

    def ball(self, centre, radius):
        return ball(self(*centre), radius, tuple(math.degrees(a) for a in self.spin.to_euler("XYZ")))

    def limb(self, a, ra, b, rb):
        return limb(self(*a), ra, self(*b), rb)


def frame(way, up=(0, 0, 1)):
    """Degrees that turn something facing -Y so that it faces this way."""
    back = -V(way).normalized()
    side = back.cross(V(up)).normalized()
    return tuple(math.degrees(a) for a in Matrix((side, back, side.cross(back))).transposed().to_euler("XYZ"))


# ----------------------------------------------------------- lights of the club

def mirror_ball(at, radius, roof, rows=12):
    """A ball of flat mirrors on a chain, with a few that flash. Turns with the bone "ball"."""
    step = math.pi / rows
    around = np.array([max(5, round(math.tau * math.cos((i + 0.5) * step - math.pi / 2) / step)) for i in range(rows)])
    dice = np.random.default_rng(8).random(4096)
    c = np.array(at, "f4")

    def tile(x, y, z):
        """Which mirror is in front of a point, where its middle is, and how far (as an angle) the next gap."""
        lat = np.arcsin(np.clip(z / np.maximum(np.sqrt(x * x + y * y + z * z), 1e-6), -1, 1))
        row = np.clip(((lat + math.pi / 2) / step).astype(int), 0, rows - 1)
        wide = math.tau / around[row]
        lon = (np.arctan2(y, x) + row * 0.7) % math.tau
        col = np.minimum((lon / wide).astype(int), around[row] - 1)
        high, across = (row + 0.5) * step - math.pi / 2, (col + 0.5) * wide
        gap = np.minimum(step / 2 - np.abs(lat - high), (wide / 2 - np.abs(lon - across)) * np.cos(high))
        return dice[(row * 131 + col * 17) % 4096], high, across - row * 0.7, gap

    def distance(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        which, high, across, gap = tile(x, y, z)
        flat = (x * np.cos(across) + y * np.sin(across)) * np.cos(high) + z * np.sin(high)
        lost = (which > 0.37) & (which < 0.56)
        return flat - radius * 0.985 + np.where(lost, 0.0075 * smoothstep(0.0, 0.05, gap) + 0.002 * np.sin(x * 900) * np.sin(z * 900),
                                                0.0030 * (1 - smoothstep(0.012, 0.045, gap)))
    clay = Clay(c - radius * 1.1, c + radius * 1.1, radius / 50)
    clay.add((c - radius, c + radius, distance))
    of = lambda p: tile(*(p - c).T)
    pick = lambda low, high: lambda p: ((of(p)[0] >= low) & (of(p)[0] < high)).astype("f4")
    masks = {"tile": lambda p: (of(p)[0] * 7.3) % 1.0, "pink": pick(0.0, 0.14), "green": pick(0.14, 0.28), "dark": pick(0.30, 0.37),
             "gap": lambda p: 1 - smoothstep(0.010, 0.030, of(p)[3]), "raw": pick(0.37, 0.56)}
    parts = [Piece("Ball", clay, mirrors("Mirrors"), 300, "Cloth", masks, bone="ball", thin=True)]
    flash = {"Pink": Loose(clay.low, clay.low + clay.voxel * (clay.count - 1), clay.voxel), "Cyan": None, "Yellow": None}
    for key in ("Cyan", "Yellow"):
        flash[key] = Loose(clay.low, clay.low + clay.voxel * (clay.count - 1), clay.voxel)
    for k, (row, turned) in enumerate(((rows // 2 + 2, -2.0), (rows // 2, -1.2), (rows // 2 - 2, -2.3), (rows // 2 + 1, -0.4), (rows // 2 - 3, -1.3),
                                       (rows // 2 + 3, -1.0),
                                           (rows // 2 - 1, -1.75), (rows // 2 + 1, -2.5), (rows // 2 - 2, -0.7))):
        wide = math.tau / around[row]
        col = int(((turned + row * 0.7) % math.tau) / wide)
        high, across = (row + 0.5) * step - math.pi / 2, (col + 0.5) * wide - row * 0.7
        way = V((math.cos(high) * math.cos(across), math.cos(high) * math.sin(across), math.sin(high)))
        spot = Spot(V(at) + way * radius * 0.992, frame(way))
        list(flash.values())[k % 3].add(spot.block((0, 0, 0), (wide * math.cos(high) * radius * 0.78, 0.006, step * radius * 0.78), 0.002))
    parts += [Piece("Flash" + key, clay, LIGHTS[key], 24, "Glow", bone="ball", thin=True) for key, clay in flash.items()]
    top, hook = V(at) + V((0, 0, radius * 0.96)), V(roof)
    chain_ = Clay(np.minimum(top, hook) - 0.045, np.maximum(top, hook) + 0.03, 0.0018)
    chain_.add(disc(top, (0, 0, 1), radius * 0.30, 0.007)).add(limb(top, 0.0048, hook + V((0, 0, 0.02)), 0.0048), 0.004)
    for k in range(int((hook - top).length / 0.016)):
        chain_.add(ball(top + (hook - top).normalized() * (0.014 + 0.016 * k), 0.0075), 0.002)
    parts.append(Piece("BallChain", chain_, rust, 120, bone="ball", thin=True))
    return parts, {"ball": Bone(hook, V(at), "uvula", radius)}


def light_spots(clay, skin, at, count=46, seed=3):
    """The ball throws spots of light onto the walls of the mouth: thin patches that follow the skin, whose weights they take."""
    rng = np.random.default_rng(seed)
    low, high = (-0.62, -0.36, 0.44), (0.62, 0.34, 1.20)
    patches = {key: Loose(low, high, 0.0046) for key in LIGHTS}
    hits = []
    for k in range(count * 4):
        h = 1 - 2 * (k + 0.5) / (count * 4)                                                                       # evenly all round
        a = k * 2.39996 + rng.uniform(-0.2, 0.2)
        way = V((math.sqrt(1 - h * h) * math.cos(a), math.sqrt(1 - h * h) * math.sin(a), h))
        ray = np.array(at, "f4") + np.array(way, "f4") * np.linspace(0.10, 1.2, 500)[:, None]
        solid = clay.distance(ray) < 0
        p = ray[int(np.argmax(solid))]
        if not solid.any() or p[1] < -0.30 or p[2] < 0.56 or any(np.linalg.norm(p - q) < 0.115 for q in hits):
            continue
        hits.append(p)
        new = list(patches.values())[len(hits) % 3]
        size = rng.uniform(0.013, 0.024)
        window = new._window(p - size * 3, p + size * 3, 0.0)
        grid = np.stack(np.broadcast_arrays(*new.grid(window)), -1)
        shape_ = grid.shape[:3]
        grid = grid.reshape(-1, 3)
        across = np.linalg.norm(np.cross(grid - p, np.array(way, "f4")), axis=1) - size
        new.d[window] = np.minimum(new.d[window], np.maximum(np.abs(clay.distance(grid) - 0.001) - 0.0052, across).reshape(shape_))
    return [Piece("Spots" + key, new, LIGHTS[key], 80, "Glow", weights=skin, thin=True) for key, new in patches.items()]


def boils(name, spots, ways, size, bone, sag=0.02, seed=1, order=("Pink", "Cyan", "Yellow"), skin=None):
    """The string of lights: glowing sacs of all sizes, grown onto a gut. spots: where they sit, ways: where they point to.
    Each one throbs with a bone of its own, name1, name2 and so on. skin: the weights of the skin they sit on, if it stretches."""
    rng = np.random.default_rng(seed)
    spots, ways = [V(p) for p in spots], [V(w).normalized() for w in ways]
    sizes = size * rng.choice((0.62, 0.8, 1.0, 1.15, 1.42), len(spots))
    low, high = np.min(spots, 0) - size * 6 - sag, np.max(spots, 0) + size * 6
    path = []
    for a, b, wa, wb in zip(spots, spots[1:], ways, ways[1:]):
        path += [a + wa * size * 0.2, (a + b) / 2 + (wa + wb) * size * 0.1 - V((0, 0, sag * rng.uniform(0.3, 1.8)))]
    path += [spots[-1] + ways[-1] * size * 0.2]
    path = [(*p, rng.uniform(0.0048, 0.0085)) for p in path]
    cord = Clay(np.minimum(low, np.min(path, 0)[:3] - 0.02), np.maximum(high, np.max(path, 0)[:3] + 0.02), 0.0026)
    cord.add(rope(path, 0, 5))
    for p, w, r in zip(spots, ways, sizes):
        cord.add(limb(p - w * r * 0.4, r * 0.85, p + w * r * 0.55, r * 0.95), 0.008)
    parts = [Piece(name + "Gut", cord, gut, 22 * len(spots), "Skin", {"flush": lambda p: smoothstep(0.2, 0.8, noise(*p.T, 30, seed) + 0.3)},
                   bone=None if skin else bone, weights=skin, thin=True)]
    feet = skin(np.array(spots, "f4")) if skin else {bone: np.ones(len(spots), "f4")}
    # the bone that holds the skin there most of all
    below = [max(feet, key=lambda b: feet[b][k]) for k in range(len(spots))]
    bones = {f"{name.lower()}{k + 1}": Bone(p, p + w * r * 2, below[k], r) for k, (p, w, r) in enumerate(zip(spots, ways, sizes))}
    for k, key in enumerate(order):
        bag_, mine = Loose(low, high, size / 8), list(zip(spots, ways, sizes))[k::len(order)]
        yolk = [(np.array(p + w * r * 1.35 + V((rng.uniform(-0.2, 0.2), -0.95, rng.uniform(-0.15, 0.35))) * r, "f4"), r) for p, w, r in mine]
        for p, w, r in mine:
            hang = (w + V((0, 0, -0.35))).normalized()
            bag_.add(ball(p + w * r * 1.15, r)).add(ball(p + w * r * 1.2 + hang * r * 0.75, r * 0.80), r * 0.7)
        bag_.uneven(0.55 / size, size * 0.30, seed + k)

        def held(p, mine=mine, k=k):
            """A sac goes where the skin at its foot goes, and the share of the bone below is its own bone's."""
            which = k + len(order) * np.argmin([np.linalg.norm(p - np.array(q + w * r * 1.3, "f4"), axis=1) for q, w, r in mine], axis=0)
            own = {n: feet[below[i]][i] * (which == i) for i, n in enumerate(bones) if i % len(order) == k}
            return {**{b: np.where(np.array([b == one for one in below])[which], 0, v[which]) for b, v in feet.items()}, **own}
        parts.append(Piece(name + key, bag_, LIGHTS[key], 18 * len(mine), "Glow", {
            "core": lambda p, yolk=yolk: np.max([1 - smoothstep(r * 0.34, r * 0.66, np.linalg.norm((p - c) * (1, 1, 1.3), axis=1)) for c, r in yolk], axis=0),
            "rim": lambda p, mine=mine: np.max([1 - smoothstep(r * 0.55, r * 1.05, np.linalg.norm(p - np.array(q + w * r * 0.35, "f4"), axis=1))
                                                for q, w, r in mine], axis=0)},
            weights=held, thin=True))
    return parts, bones


def drips(name, tops, longest, width, mat, bone, seed=1, faces=220):
    """Slime that creeps along an edge and runs down from it, with drops on threads."""
    rng = np.random.default_rng(seed)
    tops = [V(p) for p in tops]
    clay = Clay(np.min(tops, 0) - np.array((width * 3, width * 3, longest * 1.1 + width * 4)), np.max(tops, 0) + width * 3, max(0.0017, width / 4.2))
    clay.add(rope([(*p, width * rng.uniform(0.6, 1.25)) for p in tops], 0, 4))
    for p in tops:
        long = longest * rng.uniform(0.05, 1.0) ** 1.5
        q = p - V((rng.uniform(-0.08, 0.08) * long, rng.uniform(0, 0.1) * long, long))
        clay.add(rope([(*p, width * 0.95), (*(p * 0.55 + q * 0.45), width * 0.42), (*q, width * 0.36)], 0, 4), width)
        clay.add(ball(q, (width * 0.72, width * 0.72, width * 1.15)), width * 0.6)
    return Piece(name, clay, mat, faces, "Skin", {"flush": lambda p: np.full(len(p), 0.15, "f4"), "wet": lambda p: np.ones(len(p))}, bone=bone, thin=True)


def runs(name, clay, starts, long, width, mat, seed=1, faces=240, **more):
    """Something wet that runs down over the skin of a clay and ends in drops."""
    rng = np.random.default_rng(seed)
    lines = []
    for p in starts:
        p, line = V(p), []
        reach, r = long * rng.uniform(0.5, 1.0), width * rng.uniform(0.75, 1.2)
        for k in range(max(4, int(reach / 0.012))):
            out = outward(clay, p, 0.016)
            way = V((rng.uniform(-0.3, 0.3), 0, -1))
            way = way - out * way.dot(out)
            # nothing below: it drops, until it meets skin again
            hangs = out.z < -0.35 or way.length < 0.15
            p = p + (V((0, 0, -1)) if hangs else way.normalized()) * 0.012
            out, away = outward(clay, p, 0.016), float(clay.distance(np.array(p, "f4")[None])[0])
            p = p - out * max(-0.02, min(0.0 if hangs else 0.02, away))
            thick = r * (1.0 - 0.45 * min(1, k * 0.012 / reach))
            line.append((*(p + out * (thick * 0.45 + 0.0015)), thick))
        line[-1] = (*line[-1][:3], r * 1.35)
        lines.append(line)
    every = np.array([q[:3] for line in lines for q in line])
    wet = Loose(every.min(0) - width * 4, every.max(0) + width * 4, max(0.0018, width / 3.6))
    for line in lines:
        wet.add(rope(line, 0, 2), width * 0.3)
    return Piece(name, wet, mat, faces, "Skin", {"flush": lambda p: np.full(len(p), 0.2, "f4"), "wet": lambda p: np.ones(len(p))}, thin=True, **more)


def fungus(name, foot, way, count, size, bone, seed=1, key="Cyan"):
    """Mushrooms that glow. Nobody planted them."""
    rng = np.random.default_rng(seed)
    foot, way = V(foot), V(way).normalized()
    reach = size * 5
    stems, caps = Clay(np.array(foot) - reach, np.array(foot) + reach, size / 7), Loose(np.array(foot) - reach, np.array(foot) + reach, size / 8)
    stems.add(ball(foot, (size * 1.5, size * 1.1, size * 0.7)))
    for k in range(count):
        side = V((rng.uniform(-1.6, 1.6), rng.uniform(-1.0, 0.6), 0)) * size
        high, r = size * rng.uniform(1.2, 3.2), size * rng.uniform(0.55, 1.15)
        top = foot + side * 1.5 + way * high
        stems.add(rope([(*(foot + side * 0.5), r * 0.42), (*(foot + side * 1.3 + way * high * 0.45), r * 0.24), (*top, r * 0.22)], 0, 4), size * 0.3)
        cap_ = ball(top + way * r * 0.10, (r, r, r * 0.72))
        caps.add(both(cap_, half_space(top - way * r * 0.06, -way)))
    caps.uneven(0.8 / size, size * 0.16, seed)
    return [Piece(name, stems, grub, 36 * count, "Skin", bone=bone, thin=True),
            Piece(name + "Caps", caps, LIGHTS[key], 20 * count, "Glow", bone=bone, thin=True)]


# --------------------------------------------------------------- the equipment

TOOTH = [(0.0, 0.030), (0.018, 0.038), (0.034, 0.028), (0.036, 0.008), (0.027, -0.010), (0.027, -0.034), (0.017, -0.050), (0.010, -0.028), (0.0, -0.012),
         (-0.010, -0.028), (-0.022, -0.044), (-0.026, -0.028), (-0.028, -0.008), (-0.037, 0.012), (-0.031, 0.031), (-0.018, 0.037)]     # a molar with roots


def booth(at, wide=0.46, deep=0.17, tall=0.17, rot=(0, 0, 0)):
    """The stand, swollen with damp, with the sign of the club, two record players and a mixer whose knobs are pulled teeth.
    Bones: booth, record.R .L, bar1 to bar6."""
    spot, rng = Spot(at, rot), np.random.default_rng(12)
    half = (wide / 2 + 0.04, deep / 2 + 0.04, tall / 2 + 0.04)
    box = spot.clay(half, 0.0027, (0, 0, tall / 2))
    box.add(spot.block((0, 0, tall / 2), (wide, deep, tall), 0.008))
    box.cut(spot.block((0, -deep / 2, tall / 2), (wide - 0.05, 0.022, tall - 0.045), 0.004), 0.003)
    box.uneven(6, 0.024, 5)
    for _ in range(9):                                                                                            # gnawed edges
        x, z = rng.choice((-1, 1)) * rng.uniform(0.25, 0.5) * wide, rng.choice((0.02, 1.0)) * tall
        box.cut(spot.ball((x, -deep / 2 + rng.uniform(-0.01, 0.03), z), rng.uniform(0.010, 0.022)), 0.006)
    box.uneven(24, 0.006, 6)
    parts = [Piece("Booth", box, case, 190, bone="booth", thin=True)]
    edge = spot.clay(half, 0.0022, (0, 0, tall / 2), Loose)
    for x, y, z in ((-1, -1, 1), (1, -1, 1), (1, -1, 0), (1, 1, 1), (-1, 1, 1)):
        edge.add(spot.block((x * (wide / 2 - 0.008), y * (deep / 2 - 0.008), z * (tall - 0.018) + 0.009), (0.036, 0.036, 0.036), 0.007, (4 * x, 7 * y, 5)))
    edge.uneven(20, 0.007, 8)
    parts.append(Piece("BoothCorners", edge, rust, 110, bone="booth", thin=True))
    sign = spot.clay((0.07, 0.03, 0.08), 0.0016, (0, -deep / 2 + 0.006, tall / 2))
    tube = [(x * 1.38 + 0.003 * math.sin(k * 2.1), -deep / 2 + 0.002 + 0.003 * math.cos(k * 1.7), tall / 2 + 0.010 + z * 1.34)
            for k, (x, z) in enumerate(TOOTH)]
    sign.add(rope(spot.line(tube[1:] + tube[:1]), 0.0066, 3))                                                     # one end has come loose
    parts.append(Piece("Sign", sign, NEON, 140, "Glow", bone="booth", thin=True))
    bones = {"booth": Bone(spot(), spot(0, 0, tall), "tongue", 0.2, (0, -1, 0))}
    for k, high in enumerate((0.50, 1.00, 0.66, 1.08, 0.42, 0.80)):                                               # bubbling tubes that follow the music
        x = (-0.196 + 0.048 * k if k < 3 else 0.100 + 0.048 * (k - 3)) * wide / 0.46
        full, foot = (tall - 0.060) * high, 0.024
        bar = spot.clay((0.03, 0.03, full / 2 + 0.03), 0.0019, (x, -deep / 2 + 0.002, foot + full / 2))
        for z in np.arange(0.0, full, 0.0125):
            r = 0.0125 * rng.uniform(0.72, 1.25)
            bar.add(spot.ball((x + 0.004 * math.sin(z * 90 + k), -deep / 2 + 0.002, foot + z + 0.007), (r, r, 0.0095)), 0.006)
        parts.append(Piece(f"Bar{k + 1}", bar, LIGHTS["Cyan" if k % 2 else "Yellow"], 36, "Glow", bone=f"bar{k + 1}", thin=True))
        bones[f"bar{k + 1}"] = Bone(spot(x, -deep / 2, foot), spot(x, -deep / 2, foot + 0.05), "booth", 0.02, (0, -1, 0))

    top = Spot(spot(0, -0.006, tall + 0.012), tuple(np.add(rot, (16, 0, 0))))                                     # leans to the guests
    for name, x, label, skew in ((".R", -0.148, "Yellow", -4), (".L", 0.150, "Pink", 5)):
        x *= wide / 0.46
        deck = top.clay((0.09, 0.09, 0.04), 0.0020, (x, 0, 0.008))
        deck.add(top.block((x, 0, 0), (0.152, 0.150, 0.036), 0.007, (0, 0, skew)))
        deck.cut(top.disc((x - 0.008, 0, 0.022), (0, 0, 1), 0.066, 0.009), 0.0015).uneven(16, 0.005, 4)
        parts.append(Piece("Deck" + name, deck, rust, 100, bone="booth", thin=True))
        record = top.clay((0.075, 0.075, 0.02), 0.0015, (x - 0.008, 0, 0.020))
        record.add(top.disc((x - 0.008, 0, 0.019), (0, 0, 1), 0.063, 0.0045, 0.0015))
        for r in (0.030, 0.040, 0.050):
            record.cut(ring(top(x - 0.008, 0, 0.0242), top.spin @ V((0, 0, 1)), r, 0.0014, 30), 0.001)
        record.cut(top.ball((x - 0.008 + 0.058 * math.cos(skew), 0.058 * math.sin(skew), 0.02), 0.011), 0.002).uneven(13, 0.006, 9)   # warped, and bitten
        parts.append(Piece("Record" + name, record, vinyl, 80, bone="record" + name, thin=True))
        middle = top.clay((0.03, 0.03, 0.014), 0.0015, (x - 0.008, 0, 0.024))
        middle.add(top.disc((x - 0.008, 0, 0.0235), (0, 0, 1), 0.021, 0.0035, 0.002)).uneven(40, 0.003, 2)
        parts.append(Piece("Label" + name, middle, LIGHTS[label], 20, "Glow", bone="record" + name, thin=True))
        bones["record" + name] = Bone(top(x - 0.008, 0, 0.015), top(x - 0.008, 0, 0.055), "booth", 0.06, (0, -1, 0))
        arm = top.clay((0.055, 0.09, 0.035), 0.0016, (x + 0.045, 0, 0.032))                                       # a finger, with its nail for a needle
        arm.add(top.ball((x + 0.064, 0.052, 0.026), (0.013, 0.013, 0.012)))
        arm.add(rope(top.line([(x + 0.064, 0.060, 0.034, 0.0068), (x + 0.065, 0.040, 0.040, 0.0042), (x + 0.064, 0.020, 0.043, 0.0068),
                               (x + 0.060, 0.000, 0.040, 0.0040),
                               (x + 0.054, -0.018, 0.038, 0.0062), (x + 0.044, -0.034, 0.031, 0.0036), (x + 0.036, -0.046, 0.022, 0.0012)]), 0, 4), 0.003)
        parts.append(Piece("Finger" + name, arm, old_bone, 64, "Skin", {"flush": lambda p, c=top(x + 0.064, 0.052, 0.026): 1 - smoothstep(0.01, 0.03,
                np.linalg.norm(p - np.array(c), axis=1))}, bone="booth", thin=True))
    mixer = top.clay((0.065, 0.09, 0.045), 0.0019, (0, 0, 0.010))
    mixer.add(top.block((0, 0, 0.002), (0.108, 0.150, 0.048), 0.007))
    for x in (-0.030, 0.030):
        mixer.cut(top.block((x, -0.030, 0.027), (0.007, 0.050, 0.012), 0.001))
    mixer.uneven(14, 0.006, 3)
    parts.append(Piece("Mixer", mixer, rubber, 80, bone="booth", thin=True))
    knobs = top.clay((0.065, 0.09, 0.04), 0.0015, (0, 0, 0.032), Loose)
    for x, y in ((-0.034, 0.024), (0.001, 0.021), (0.033, 0.026), (-0.032, 0.054), (0.002, 0.051), (0.036, 0.056), (-0.030, -0.046), (0.030, -0.020),
                 (0.0, -0.040)):
        r, lean = 0.0092 * rng.uniform(0.8, 1.2), rng.uniform(-0.004, 0.004, 2)
        high = rng.uniform(0.036, 0.047)
        knobs.add(top.limb((x, y, 0.018), r * 0.75, (x + lean[0], y + lean[1], high), r), 0.001)
        for s in (-1, 1):
            knobs.add(top.ball((x + lean[0] + s * r * 0.45, y + lean[1], high + r * 0.75), (r * 0.5, r * 0.75, r * 0.45)), 0.003)
    parts.append(Piece("Knobs", knobs, old_bone, 190, "Skin", {"flush": lambda p: (1 - smoothstep(0.0, 0.028,
            (p - np.array(top(0, 0, 0.018), "f4")) @ np.array(top.spin @ V((0, 0, 1)), "f4"))) * 1.4}, bone="booth", thin=True))
    parts.append(drips("BoothSlime", [spot(x, -deep / 2 - 0.004, tall + 0.004 - 0.02 * abs(x)) for x in np.linspace(-0.215, -0.085, 6)], 0.10, 0.0085, slime,
                       "booth", 3, 150))
    parts.append(drips("BoothSlime2", [spot(x, -deep / 2 - 0.004, tall + 0.002) for x in np.linspace(0.105, 0.215, 5)], 0.13, 0.0075, slime, "booth", 11, 110))
    parts += fungus("Mushrooms", spot(wide / 2 - 0.012, -deep / 2 + 0.01, 0.050), (0.55, -0.55, 0.8), 6, 0.017, "booth", 4)
    return parts, bones


def loudspeaker(name, at, rot, wide, tall):
    """One of his tonsils, swollen, with two loudspeakers screwed into it. The large one pumps with the bone woofer<name>."""
    spot, deep, seed = Spot(at, rot), wide * 0.80, 3 if name == ".R" else 8
    side = -1 if name == ".R" else 1
    lump = spot.clay((wide * 0.85, deep * 0.95, tall / 2 + 0.05), 0.0032, (0, 0.01, tall / 2))
    lump.add(spot.ball((side * 0.008, 0.012, tall * 0.30), (wide * 0.60, deep * 0.64, tall * 0.37))).add(spot.ball((-side * 0.012, 0.010, tall * 0.75),
            (wide * 0.43, deep * 0.56, tall * 0.28)), 0.05)
    lump.add(spot.ball((side * wide * 0.40, 0.02, tall * 0.56), (wide * 0.22, deep * 0.3, tall * 0.13)), 0.03)
    lump.uneven(9, 0.020, seed).folds(13, 0.010, seed + 1, (0.7, 0.7, 1.3))
    lump.warts(scatter(lump, 26, seed, lambda p: np.ones(len(p)), 0.026), (0.005, 0.013), seed)
    rows = ((tall * 0.33, wide * 0.385, "woofer"), (tall * 0.76, wide * 0.225, "tweeter"))
    face_ = -deep * 0.56
    bones = {"speaker" + name: Bone(spot(), spot(0, 0, tall), "tongue", wide * 0.5, (0, -1, 0))}
    parts, rims, rng = [], spot.clay((wide * 0.62, 0.05, tall / 2 + 0.02), 0.0021, (0, face_, tall / 2), Loose), np.random.default_rng(seed)
    for z, r, what in rows:
        lump.add(ring(spot(0, face_ + 0.016, z), spot.spin @ V((0, 1, 0)), r * 1.12, 0.020, 24), 0.018)                  # the flesh swells round the iron
        lump.cut(spot.disc((0, face_, z), (0, 1, 0), r, 0.030), 0.004)
        rims.add(ring(spot(0, face_ - 0.002, z), spot.spin @ V((0, 1, 0)), r * 1.01, 0.0090 * (r / 0.06) ** 0.5, 26))
        for a in np.arange(0, math.tau, math.tau / 6) + 0.3:
            rims.add(spot.ball((r * 1.05 * math.cos(a), face_ - 0.010, z + r * 1.05 * math.sin(a)), 0.0085 * (r / 0.06) ** 0.5), 0.002)
        cone = spot.clay((r * 1.15, 0.055, r * 1.15), 0.0021, (0, face_ + 0.005, z))
        cone.add(spot.disc((0, face_ + 0.012, z), (0, 1, 0), r * 0.98, 0.010))
        cone.cut(spot.ball((0, face_ - r * 0.42, z), (r * 0.84, r * 0.74, r * 0.84)), 0.004)
        cone.add(spot.ball((r * 0.06, face_ + 0.002, z - r * 0.05), (r * 0.44, r * 0.42, r * 0.40)), 0.006)              # a boil in the middle
        cone.uneven(1.3 / r, r * 0.07, seed)
        veins = [[spot(r * k * math.cos(a + 0.35 * k * math.sin(a * 3)), face_, z + r * k * math.sin(a + 0.35 * k * math.sin(a * 3)))
                  for k in (0.45, 0.65, 0.85, 1.0)] for a in np.arange(0, math.tau, math.tau / 9)]
        veins = [[skin_point(cone, spot(0, face_ + 0.02, z), V(q) + spot.spin @ V((0, -0.02, 0)), 0.0, 0.16) for q in line] for line in veins]
        parts.append(Piece(what.capitalize() + name, cone, membrane, 130 if what == "woofer" else 64, "Skin",
                           {"flush": lambda p, v=veins, c=spot(r * 0.06, face_ - r * 0.3, z - r * 0.05),
                            r=r: np.maximum(along(v, 0.0052)(p), 1 - smoothstep(r * 0.16, r * 0.42, np.linalg.norm(p - np.array(c), axis=1)))},
                           bone="woofer" + name if what == "woofer" else "speaker" + name, thin=True))
    rims.uneven(26, 0.005, seed)
    bones["woofer" + name] = Bone(spot(0, 0, tall * 0.33), spot(0, -deep * 0.5, tall * 0.33), "speaker" + name, wide * 0.3)
    parts.append(Piece("Rims" + name, rims, rust, 150, bone="speaker" + name, thin=True))
    parts.append(Piece("Speaker" + name, lump, tonsil, 290, "Skin", {"flush": lambda p: smoothstep(0.0, 0.9, noise(*p.T, 11, seed) + 0.25),
                                                                     "spots": lambda p: np.ones(len(p)) * 0.9,
                                                                    "wet": lambda p: np.ones(len(p)) * 0.5}, bone="speaker" + name, thin=True))
    parts.append(drips("SpeakerSlime" + name, [spot(x, face_ - 0.012, tall * 0.33 - wide * 0.36 * math.sqrt(max(0.05, 1 - (x / (wide * 0.40)) ** 2)))
                                               for x in np.linspace(-wide * 0.24, wide * 0.2, 5)], 0.055, 0.0070, slime,
                       "speaker" + name, seed, 80))
    return parts, bones


def cable(name, points, bone="tongue", thick=0.0062):
    line = curve([tuple(p) for p in points], 5)
    clay = Clay(np.min(line, 0) - 0.02, np.max(line, 0) + 0.02, 0.0024).add(rope(line, thick, 1))
    return Piece(name, clay, wire, 56, bone=bone, thin=True)


def entrance(a, b, high=0.13, sag=0.045):
    """Two old bones in the lip with a length of gut between them, that swings with rope1 and rope2."""
    parts, tops = [], []
    for name, p, lean in ((".R", V(a), V((-0.022, 0.004, 0))), (".L", V(b), V((0.016, -0.010, 0)))):
        top = p + V((0, 0, high)) + lean
        mid = (p + top) / 2 + V((0.006, 0, 0))
        post = Clay(np.minimum(p, top) - 0.05, np.maximum(p, top) + 0.04, 0.0019)
        post.add(rope([(*(p - V((0, 0, 0.02))), 0.013), (*(p * 0.75 + top * 0.25), 0.0088), (*mid, 0.0078), (*(p * 0.2 + top * 0.8), 0.0095), (*top, 0.012)],
                      0, 4))
        for s in (-1, 1):
            post.add(ball(top + V((s * 0.0115, 0, 0.008 + 0.002 * s)), (0.0135, 0.0125, 0.0125)), 0.007)
        parts.append(Piece("Post" + name, post.uneven(40, 0.003, 3), old_bone, 80, "Skin", {"flush": lambda q, z=p.z: 1 - smoothstep(0.0, 0.035, q[:, 2] - z)},
                           bone="jaw", thin=True))
        swell = Clay(np.array(p) - 0.05, np.array(p) + 0.05, 0.0024).add(ring(p + V((0, 0, 0.002)), (lean.x, lean.y, high), 0.016, 0.0085, 16))
        parts.append(Piece("Sore" + name, swell.uneven(30, 0.004, 5), gut, 36, "Skin", {"flush": lambda q: np.ones(len(q))}, bone="jaw", thin=True))
        tops.append(p * 0.2 + top * 0.8)
    line = [tops[0] * (1 - t) + tops[1] * t - V((0.01 * math.sin(t * 9), 0.014, sag * 4 * t * (1 - t))) for t in np.linspace(0.0, 1.0, 9)]
    cord = Clay(np.min(line, 0) - 0.05, np.max(line, 0) + 0.04, 0.0021)
    fine = curve(line, 8)
    # bulges like a gut, and is knotted round the bones
    for k, p in enumerate(fine):
        r = 0.0112 * (1 + 0.24 * math.sin(k * 0.95) + 0.10 * math.sin(k * 0.37))
        cord.add(ball(p, r), 0.005)
    for p in tops:
        cord.add(ring(p, (0, 0, 1), 0.0135, 0.0080, 14), 0.004)
    cord.add(rope([(*tops[1], 0.008), (*(tops[1] + V((0.016, -0.016, -0.03))), 0.0085), (*(tops[1] + V((0.012, -0.018, -0.068))), 0.005)], 0, 4), 0.006)
    parts.append(Piece("GutRope", cord, gut, 200, "Skin",
                       {"flush": lambda p: smoothstep(0.1, 0.7, noise(*p.T, 42, 4) + 0.2), "wet": lambda p: np.ones(len(p))},
                       only=["rope1", "rope2"], thin=True))
    bones = {"rope1": Bone(line[0], line[4], "jaw", 0.04, (0, -1, 0)), "rope2": Bone(line[8], line[4], "jaw", 0.04, (0, -1, 0))}
    return parts, bones


def guest(name, at, turned, long, thick, seed):
    """A maggot that queues: fat rings, what it ate shining through, a round mouth full of needles, and eyes wherever there was room."""
    rng, spot = np.random.default_rng(seed), Spot(at, (0, 0, turned))
    bend, lean = rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.5)
    spine = curve([(0, 0.01, -0.012), (bend * long * 0.5, -0.02, long * 0.28), (-bend * long * 0.35, 0.012, long * 0.62),
                   (lean * long * 0.5, -long * 0.20, long * 0.97)], 9)
    half = long * 0.8 + thick * 2
    body = spot.clay((half * 0.75, half * 0.75, half), 0.0018, (0, 0, long * 0.5))
    n = len(spine) - 1
    for k, p in enumerate(spine):
        t = k / n
        r = thick * (1.18 - 0.50 * t + 0.16 * math.sin(t * 7 + seed)) * (1.10 if k % 3 else 0.74)
        body.add(spot.ball(p, (r, r, thick * 0.42)), thick * 0.10)
    meal = [spot(p[0] * 0.9, p[1] - thick * 1.05, p[2]) for p in spine[2:-3]]
    head, ahead = V(spine[-1]), (V(spine[-1]) - V(spine[-4])).normalized()
    ahead = (ahead + V((0, -0.9, 0))).normalized()
    body.add(spot.ball(head, thick * 0.96), thick * 0.3)
    hole = body.blank().add(spot.ball(head + ahead * thick * 0.95, thick * 0.68))
    body.without(hole, 0, thick * 0.16).uneven(1.1 / thick, thick * 0.12, seed)
    parts = [Piece("Guest" + name, body, grub, 150, "Skin", {"deep": lambda p: 1 - smoothstep(0, thick * 0.10, hole.distance(p)),
                                                             "flush": lambda p: 1 - smoothstep(0, thick * 0.75, hole.distance(p)),
                                                            "line": lambda p: along([meal], thick * 0.60)(p) * 0.65, "wet": lambda p: np.ones(len(p))},
                   only=["guest" + name, "guest" + name + "b"], thin=True)]
    side = ahead.cross(V((0, 0, 1))).normalized()
    up = side.cross(ahead)
    fangs = spot.clay((thick * 2.2,) * 3, 0.0012, tuple(head + ahead * thick * 0.5), Loose)
    for a in np.arange(0, math.tau, math.tau / 9) + rng.uniform(0, 0.4):
        rim = side * math.cos(a) + up * math.sin(a)
        fangs.add(spot.limb(head + ahead * thick * 0.66 + rim * thick * 0.60, thick * 0.12,
                            head + ahead * thick * 0.92 + rim * thick * rng.uniform(0.16, 0.30), thick * 0.035))
    parts.append(Piece("Fangs" + name, fangs, old_bone, 40, "Skin", bone="guest" + name + "b", thin=True))
    beads = spot.clay((thick * 2.4,) * 3, 0.0012, tuple(head), Loose)
    for k in range(3):
        a, r = rng.uniform(0.3, 2.8), thick * rng.uniform(0.14, 0.30)
        q = (side * math.cos(a) + up * math.sin(a) * 1.0 + ahead * rng.uniform(-0.1, 0.45)).normalized()
        beads.add(spot.ball(head + q * thick * 0.94, r))
    parts.append(Piece("Beads" + name, beads, shade, 24, "Eye", bone="guest" + name + "b", thin=True))
    foot, waist = spot(*spine[0]), spot(*spine[n // 2])
    return parts, {"guest" + name: Bone(foot, waist, "jaw", thick, (0, -1, 0)),
                   "guest" + name + "b": Bone(waist, spot(*head), "guest" + name, thick, (0, -1, 0), soft=thick * 1.5)}


# ------------------------------------------------------------- what Gordo wears

def ear_cork(name, clay, hole, way, radius):
    """A cork hammered into an ear hole. The wax had nowhere else to go."""
    way, p = V(way).normalized(), V(hole)
    plug = Clay(np.array(p) - radius * 3.2, np.array(p) + radius * 3.2, 0.0024)
    plug.add(limb(p - way * radius * 0.8, radius * 0.72, p + way * radius * 0.7, radius * 0.92)).add(
        disc(p + way * radius * 1.35, way + V((0, 0.1, 0.15)), radius * 1.14, radius * 0.5, radius * 0.2), 0.008)
    rng = np.random.default_rng(5)
    for _ in range(40):
        q = V(rng.normal(0, 1, 3)).normalized()
        plug.cut(ball(p + way * radius * 0.95 + q * radius * 1.2, radius * rng.uniform(0.06, 0.20)), 0.003)
    plug.uneven(22, 0.006, 4)
    side = way.cross(V((0, 0, 1))).normalized()
    up = side.cross(way)
    oozing = Clay(np.array(p) - radius * 2.4, np.array(p) + radius * 2.4, 0.0026)
    oozing.add(rope([(*(p + way * radius * 0.16 + (side * math.cos(a) + up * math.sin(a)) * radius * 1.02), radius * rng.uniform(0.13, 0.34))
                     for a in np.linspace(0, math.tau, 12, False)], 0, 3, True))
    starts = [skin_point(clay, p - way * 0.06, p + way * 0.02 + (side * math.cos(a) + up * math.sin(a)) * radius * 1.0, 0.002, 0.25)
              for a in (-2.3, -1.7, -1.2)]
    return [Piece("Cork" + name, plug, cork, 110, bone="cork" + name, thin=True),
            Piece("Wax" + name, oozing.uneven(30, 0.004, 7), wax, 80, "Skin", bone="head", thin=True),
            runs("WaxRuns" + name, clay, starts, 0.17, 0.0115, wax, 6, 80, bone="head")], {
                "cork" + name: Bone(p - way * radius, p + way * radius * 2, "head", radius)}


def patch(name, clay, at, half, thick, outline, mat, faces, bone, turned=0.0, voxel=0.0032, rounding=0.004, masks=None, trim=None, slot="Cloth", step=None):
    """Something flat that lies on the skin of a clay. outline(u, v): how far a place is outside of it, in metres, thick(u, v): how thick it is."""
    way = outward(clay, at, step or 0.03)
    side = (-way).cross(V((0, 0, 1))).normalized()
    up = side.cross(-way)
    a = math.atan2(turned.dot(up), turned.dot(side)) if isinstance(turned, V) else math.radians(turned)            # degrees, or along a direction
    u_, v_ = side * math.cos(a) + up * math.sin(a), up * math.cos(a) - side * math.sin(a)
    reach = np.abs(np.array(u_)) * half[0] + np.abs(np.array(v_)) * half[1] + np.abs(np.array(way)) * max(half) * 0.45 + 0.02
    new = Clay(np.array(at) - reach, np.array(at) + reach, voxel)
    grid = np.stack(np.broadcast_arrays(*new.grid()), -1).reshape(-1, 3)
    u, v = (grid - np.array(at, "f4")) @ np.array(u_, "f4"), (grid - np.array(at, "f4")) @ np.array(v_, "f4")
    lift, t = clay.distance(grid), thick(u, v)
    flat, deep = outline(u, v) + rounding, np.abs(lift - t / 2 + 0.002) - t / 2 - 0.002 + rounding
    d = np.sqrt(np.maximum(flat, 0) ** 2 + np.maximum(deep, 0) ** 2) + np.minimum(np.maximum(flat, deep), 0) - rounding
    new.d = np.where(((grid - np.array(at, "f4")) @ np.array(way, "f4")) < -max(half) * 0.45, 0.05, d).reshape(new.count).astype("f4")
    flatly = lambda p: ((p - np.array(at, "f4")) @ np.array(u_, "f4"), (p - np.array(at, "f4")) @ np.array(v_, "f4"))
    masks = {key: (lambda p, fn=fn: fn(*flatly(p))) for key, fn in (masks or {}).items()}
    return Piece(name, new, mat, faces, slot, masks, bone=bone, thin=True)


def rounded(u, v, wide, high, r):
    a, b = np.abs(u) - wide / 2 + r, np.abs(v) - high / 2 + r
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r


def plaster(clay, at, turned, bone, long=0.20, wide=0.072):
    """A sticking plaster with a pad and little holes. It has been there for weeks."""
    holes = lambda u, v: smoothstep(0.0042, 0.0026, np.hypot((u + 0.1) % 0.019 - 0.0095,
                                                             (v + 0.1045) % 0.019 - 0.0095)) * (np.abs(u) > long * 0.23) * (np.abs(u) < long * 0.44)
    pad = lambda u, v: smoothstep(0.004, -0.010, rounded(u, v, long * 0.34, wide * 0.72, 0.01))
    loose = lambda u: 0.014 * smoothstep(long * 0.30, long * 0.52, u) ** 2                                       # one end comes off
    return patch("Plaster", clay, at, (long * 0.6, wide * 0.8), lambda u, v: 0.0085 + 0.0070 * pad(u, v) + loose(u),
                 lambda u, v: rounded(u, v, long, wide, wide * 0.45) + 0.0015 * np.sin(u * 160),
                 tinted(tinted(band_aid, "pus", "#8f8a10", 0.95), "holes", "#3a1a12", 0.9), 130, bone, turned, 0.0028,
                 masks={"holes": holes, "pus": lambda u, v: smoothstep(0.012, -0.02, rounded(u - 0.006, v + 0.004, long * 0.24, wide * 0.5, 0.01))})


def sleep_mask(c, r, wide=0.40, high=0.20):
    """A sleeping mask for somebody with one huge eye, pushed up. The eye that is sewn onto it is the only one that sleeps."""
    dome = Clay(np.array(c) - r * 1.6, np.array(c) + r * 1.6, 0.006).add(ball(c, r * 1.20))
    way = V((0.10, -0.62, 0.80)).normalized()
    outline = lambda u, v: (np.sqrt((u / (wide / 2)) ** 2 + ((v + 0.10 * np.abs(u)) / (high / 2)) ** 2) - 1) * high * 0.45 + 0.004 * np.sin(u * 95)

    def sewn(u, v):
        x, y = u / (wide * 0.25), (v - high * 0.10) / (high * 0.30)
        best = np.abs(np.sqrt(x * x + y * y) - 1) * high * 0.30 + np.where(y > 0.0, 0.05, 0)
        for a_ in (-2.75, -2.25, -1.80, -1.35, -0.90, -0.40):
            px, py = math.cos(a_), math.sin(a_)
            out = np.clip((x - px) * px + (y - py) * py, 0, 0.50)
            best = np.minimum(best, np.sqrt((x - px * (1 + out)) ** 2 + (y - py * (1 + out)) ** 2) * high * 0.30)
        return 1 - smoothstep(0.0042, 0.0070, best)
    thick = lambda u, v: 0.013 + 0.014 * smoothstep(0.0, -0.035, outline(u, v)) + 0.009 * np.exp(-((outline(u, v) + 0.008) / 0.007) ** 2)
    parts = [patch("SleepMask", dome, c + way * r * 1.20, (wide * 0.62, high * 0.75), thick, outline, satin, 240, "mask", 9, 0.0034, 0.005, {"thread": sewn},
                   step=0.05)]
    band = Clay(np.array(c) - r * 1.55, np.array(c) + r * 1.55, 0.0034)
    for lift in (-0.010, 0.0, 0.010):
        band.add(ring(c + V((0, 0, lift + r * 0.28)), (0.10, 0.42, 1), r * 1.20, 0.0062, 30), 0.003)
    band.cut(half_space(c + V((0, -r * 0.62, 0)), (0, 1, 0)))
    parts.append(Piece("MaskBand", band, rubber, 80, bone="mask", thin=True))
    return parts, {"mask": Bone(c, c + way * r * 1.3, "bump.L", r)}


# ------------------------------------------------------------ what DJ Molar wears

def cloth(spot, clay, low, high, voxel, thick, edge):
    """Clothes that lie on a body: thick and edge are functions of x, y, z seen from the spot. edge is below 0 where there is cloth."""
    new = spot.clay(np.subtract(high, low) / 2, voxel, np.add(low, high) / 2)
    grid = np.stack(np.broadcast_arrays(*new.grid()), -1).reshape(-1, 3)
    own = (grid - np.array(spot.at, "f4")) @ np.array(spot.spin, "f4")
    lift = clay.distance(grid)
    new.d = np.maximum(np.maximum(lift - thick(*own.T), -lift - 0.004), edge(*own.T)).reshape(new.count).astype("f4")
    return new


def dress(dj):
    """A cap nobody has washed, headphones that leak, sunglasses with one lens for two eyes, and a quilted vest that has been slept in.
    Bones: cap, glasses."""
    here, body, parts = Spot(dj.origin, (0, 0, dj.turn)), dj.clays["body"], []
    own = lambda p: here.spin.transposed() @ (V(p) - here.at)
    vest = cloth(here, body, (-0.110, -0.110, 0.100), (0.110, 0.110, 0.275), 0.0019,
                 lambda x, y, z: 0.0070 + 0.0105 * np.sqrt(np.abs(np.sin((z - 0.112 + 0.06 * x) * 116))) + 0.008 * smoothstep(0.16, 0.11, z),
                 lambda x, y, z: np.maximum(np.maximum(0.120 + 0.012 * np.sin(x * 210) + 0.008 * np.sin(x * 90 + 2) - z, z - 0.244 - 0.12 * np.maximum(y, 0)),
                                            np.where(y < 0, 0.020 + 0.006 * np.sin(z * 260) + 0.10 * np.maximum(z - 0.17, 0) - np.abs(x + 0.004), -0.05)))
    for side, s in ((".R", -1), (".L", 1)):
        shoulder = here(s * 0.044, 0.002, 0.227)
        way = (dj.at["elbow" + side] - shoulder).normalized()
        vest.cut(limb(shoulder + way * 0.046, 0.021, shoulder + way * 0.15, 0.042), 0.002)
    parts.append(Piece("Vest", vest, puffy, 320, only=["lodger_hips", "lodger_chest"], thin=True))
    hat = Spot(here(*(own(dj.at["crown"]) - V((0, 0, 0.356)))), (0, 0, dj.turn))                                  # everything on the head moves with the crown
    cap = hat.clay((0.13, 0.13, 0.07), 0.0019, (0.02, 0, 0.36))
    cap.add(hat.ball((0, 0.012, 0.332), (0.070, 0.068, 0.058)))
    cap.cut(half_space(hat(0, -0.050, 0.352), hat.spin @ V((0.10, 0.32, 1))), 0.003)
    cap.add(rope([hat(0.0705 * math.sin(a), 0.012 - 0.0685 * math.cos(a), 0.352 - 0.32 * (0.062 - 0.0685 * math.cos(a)) - 0.10 * 0.0705 * math.sin(a))
                  for a in np.linspace(0, math.tau, 30, False)], 0.0052, 1, True), 0.002)
    for w in np.linspace(-1, 1, 17):                                                                              # the brim, turned to his left
        a = math.radians(46 + 50 * w)
        out = 0.066 + 0.052 * math.sqrt(1 - w * w * 0.92) * (1 + 0.10 * math.sin(w * 9))
        foot, tip = (0.060 * math.sin(a), 0.012 - 0.060 * math.cos(a)), (
            out * math.sin(a), 0.012 - out * math.cos(a), 0.358 - 0.016 * w * w + 0.005 * math.sin(w * 7))
        cap.add(hat.limb((foot[0], foot[1], 0.350 - 0.006 * w * w), 0.0048, tip, 0.0042), 0.004)
    cap.cut(hat.ball((0.108, -0.045, 0.352), (0.017, 0.015, 0.02)), 0.002)                                        # something took a bite
    cap.uneven(22, 0.008, 4)
    fine = cap.copy()
    for a in np.linspace(0, math.pi, 3, False) + 0.5:
        fine.cut(rope([hat(0.0705 * math.cos(b) * math.sin(a), 0.012 - 0.0685 * math.cos(b) * math.cos(a), 0.332 + 0.0585 * math.sin(b))
                       for b in np.linspace(0.5, math.pi - 0.5, 12)], 0.0011, 2), 0.003)
    parts.append(Piece("Cap", cap, capcloth, 250, bone="cap", fine=fine, thin=True))

    shell = hat.clay((0.17, 0.055, 0.085), 0.0019, (0, 0.006, 0.345))
    for y in (-0.006, 0.0, 0.006):
        shell.add(rope(hat.line([(-0.118, 0.006 + y, 0.300), (-0.115, 0.006 + y, 0.352), (-0.070, 0.008 + y, 0.396), (0.004, 0.010 + y, 0.404),
                                 (0.072, 0.008 + y, 0.390), (0.113, 0.006 + y, 0.346), (0.118, 0.006 + y, 0.300)]), 0.0056, 5), 0.002)
    for s in (-1, 1):
        shell.add(hat.disc((s * 0.121, 0.004, 0.292), (1, 0.05, 0.10 * s), 0.0355, 0.013, 0.007), 0.003)
        shell.cut(hat.disc((s * 0.136, 0.004, 0.292), (1, 0.05, 0.10 * s), 0.021, 0.0045), 0.001)
    for x in (-0.052, -0.040, -0.028):                                                                            # mended with tape
        shell.add(ring(hat(x, 0.009, 0.4005 + x * 0.10), hat.spin @ V((1, 0, 0.35)), (0.0125, 0.0085), 0.0032, 14), 0.002)
    shell.uneven(26, 0.004, 2)
    parts.append(Piece("Headphones", shell, plastic, 240, bone="lodger_head", thin=True))
    pads, rings = (hat.clay((0.16, 0.055, 0.055), 0.0019, (0, 0.004, 0.292), Loose) for _ in range(2))
    for s in (-1, 1):
        pads.add(ring(hat(s * 0.103, 0.004, 0.292), hat.spin @ V((1, 0, 0)), 0.0245, 0.0110, 20))
        pads.add(hat.disc((s * 0.103, 0.004, 0.292), (1, 0, 0), 0.020, 0.006))
        rings.add(hat.ball((s * 0.133, 0.004, 0.292), (0.0095, 0.0195, 0.0195)))
    pads.uneven(30, 0.006, 3)
    parts.append(Piece("Cushions", pads, gut, 100, "Skin", bone="lodger_head", thin=True))
    parts.append(Piece("CupLights", rings, LIGHTS["Cyan"], 44, "Glow", bone="lodger_head", thin=True))
    for s, side in ((-1, ".R"), (1, ".L")):                                                                       # what comes out of his ears
        parts.append(drips("EarSlime" + side, [hat(s * 0.112, 0.004 + 0.022 * math.sin(a), 0.292 - 0.032 * math.cos(a)) for a in (-0.7, -0.25, 0.2, 0.65)],
                           0.075, 0.0058, slime, "lodger_head", 3 + s, 56))

    eyes_ = [own(dj.at["eye" + side]) for side in (".R", ".L")]
    mid = (eyes_[0] + eyes_[1]) / 2
    face = Spot(here(mid.x - 0.0013, mid.y + 0.045, mid.z - 0.317), (0, 0, dj.turn))
    frame_ = face.clay((0.09, 0.07, 0.050), 0.0014, (0, -0.045, 0.300))
    glass_ = face.clay((0.07, 0.03, 0.045), 0.0015, (0, -0.088, 0.298), Loose)
    for s in (-1, 1):
        shape_ = [(0.006, 0.011), (0.024, 0.018), (0.048, 0.015), (0.053, 0.000), (0.044, -0.018), (0.024, -0.022), (0.009, -0.012)]
        if s > 0:
            shape_ = [(x * 1.08, z * 1.28 + 0.006) for x, z in shape_]
        loop = [(s * x, -0.0945 + 6.5 * x * x, 0.2985 + z + 0.10 * s * x) for x, z in shape_]
        frame_.add(rope(face.line(loop), 0.0040, 4, True))
        frame_.add(rope(face.line([(s * 0.053, -0.077, 0.307 + 0.10 * s * 0.053), (s * 0.070, -0.040, 0.314), (s * 0.072, 0.0, 0.310)]), 0.0034, 4), 0.003)
        if s < 0:
            for x, z in ((0.018, 0.0), (0.029, -0.001), (0.040, 0.0)):
                glass_.add(face.ball((s * x, -0.0935 + 6.5 * x * x, 0.2970 + z + 0.10 * s * x), (0.0155, 0.0032, 0.0165)), 0.004)
    frame_.add(rope(face.line([(-0.008, -0.094, 0.306), (0, -0.0965, 0.311), (0.008, -0.094, 0.312)]), 0.0040, 4), 0.002)
    parts.append(Piece("Frames", frame_, NEON, 200, "Glow", bone="glasses", thin=True))
    parts.append(Piece("Shades", glass_, shade, 40, bone="glasses", thin=True))
    return parts, {"cap": Bone(hat(0, 0.030, 0.340), hat(0, 0.0, 0.390), "lodger_head", 0.06),
                   "glasses": Bone(face(0, -0.045, 0.300), face(0, -0.095, 0.300), "lodger_head", 0.05)}


# ------------------------------------------------------------------- together

class Gordo(Gob):
    """His uvula hangs further in front and to the side, where everybody can see the ball on it."""

    def _places(self, eyes):
        super()._places(eyes)
        self.at["uvula"] = V((0.190, -0.03, self.top_z - 0.130))


def more_veins(who, side, seed, color="#a80f1c"):
    """An eye that has been open for days: thick veins from all sides."""
    (c, r), piece = who.eyes[side], next(p for p in who.pieces if p.name == "Eye" + side)
    way = (who.bones["eye" + side].tail - who.bones["eye" + side].head).normalized()
    u = way.cross(V((0, 0, 1))).normalized()
    v, rng, veins = u.cross(way), np.random.default_rng(seed), []

    def vein(a, start, stop):
        line = []
        for deg in np.linspace(start, stop, 9):
            a += rng.normal(0, 0.06)
            t = math.radians(deg)
            line.append(c + (way * math.cos(t) + (u * math.cos(a) + v * math.sin(a)) * math.sin(t)) * r)
        return line
    for a in np.linspace(0, math.tau, 13, False) + rng.uniform(-0.15, 0.15, 13):
        veins += [vein(a, 90, rng.uniform(36, 46)), vein(a - 0.10, 62, rng.uniform(40, 50)), vein(a + 0.14, 72, rng.uniform(42, 54))]
    tinted(piece.high.data.materials[0], "veins", color, 0.95)
    q, lean = (piece._points - np.array(c, "f4")) / r, math.radians(13 if side == ".L" else -9)
    wide, high, ahead = q @ np.array(u, "f4"), q @ np.array(v, "f4"), q @ np.array(way, "f4") > 0
    wide, high = wide * math.cos(lean) + high * math.sin(lean), high * math.cos(lean) - wide * math.sin(lean)
    away = np.abs(high + 0.02) - 0.105 * np.maximum(1 - (wide / 0.40) ** 2, -1)                                  # a toad's pupil, and not even level
    piece._write("pupil", np.where(ahead, 1 - smoothstep(-0.012, 0.022, away), 0))
    far, a = np.hypot(wide, high), np.arctan2(high, wide)
    streaks = smoothstep(-0.1, 0.5, noise(np.cos(a) * 7, np.sin(a) * 7, far * 2.5, 1.0, seed)) * 0.75
    tinted(piece.high.data.materials[0], "streaks", "#8c2f08", 0.85)
    piece._write("streaks", np.where(ahead & (far < 0.47), np.maximum(streaks * smoothstep(0.08, 0.20, far), smoothstep(0.39, 0.46, far)),
                                     0) * (1 - smoothstep(-0.03, 0.0, -away)))


who = Gordo(width=1.55, height=1.45, gape=0.68, sag=0.35, eyes=(0.150, 0.170), lids=(0.75, 0.60), tone="#85822a", vein="#d2202f", seed=3, lamp=False,
            shine="#ff3f9f",
            drool=0.6, feelers=5, gaps=(4, 5), clear=(-0.24, 0.12), sac_colors=("#6a1a96", "#9b8e03"))
more_veins(who, ".R", 1)
more_veins(who, ".L", 2)
# the game has one strength for all
next(p for p in who.pieces if p.name == "Sacs").high.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = GLOW
body, skin = who.clays["body"], next(p for p in who.pieces if p.name == "Body").clay

dj = Lodger(who.floor(-0.05, -0.105, 0.050), turn=4, hands=((-0.165, -0.095, 0.400), (0.118, -0.140, 0.190)), lids=(0.0, 0.85), nose=1.15, mood=0.5, ears=0.13,
            seed=4)
who.add(dj.pieces, dress(dj))
in_the_club(dj.skin, 0.34, 0.26)
who.bones.update(dj.bones)
# cup: where his left hand holds the headphones
who.at.update({"lodger_" + key: place for key, place in dj.at.items()}, cup=dj.point(0.136, -0.006, 0.291))
crate = Clay(who.floor(-0.05, -0.095) - V((0.13, 0.11, 0.03)), who.floor(-0.05, -0.095) + V((0.13, 0.11, 0.07)), 0.003)
crate.add(block(who.floor(-0.05, -0.095, 0.022), (0.21, 0.16, 0.056), 0.006)).uneven(14, 0.010, 3)
who.add(Piece("Riser", crate, case, 40, bone="tongue", thin=True))
who.add(booth(who.floor(-0.05, -0.285, -0.004), deep=0.16, tall=0.150, rot=(0, 2.5, 2)))
left, right = who.floor(0.385, -0.140, -0.012), who.floor(-0.390, -0.150, -0.012)
who.add(loudspeaker(".R", right, (0, -4, 20), 0.190, 0.340), loudspeaker(".L", left, (0, 5, -17), 0.205, 0.385))
for name, a, s in (("Cable.R", right, -1), ("Cable.L", left, 1)):
    who.add(cable(name, [a + V((-s * 0.08, -0.05, 0.10)), who.floor(a.x - s * 0.13, -0.27, 0.008), who.floor(-0.05 + s * 0.25, -0.30, 0.030),
                         who.floor(-0.05 + s * 0.215, -0.26, 0.085)]))
ball_at = who.at["uvula"] - V((0, 0, 0.115))
who.add(mirror_ball(ball_at, 0.090, who.at["uvula"]))
who.add(drips("BallSlime", [ball_at + V((x, -0.02, -0.086 + abs(x) * 0.35)) for x in (-0.030, -0.008, 0.016, 0.034)], 0.11, 0.0062, slime, "ball", 8, 70))
who.add(*light_spots(body, who.weights, ball_at))
who.light(ball_at + V((-0.02, -0.16, 0.02)), "#ff5fb0", 1.6)
who.light(V((-0.30, -0.24, who.top_z - 0.20)), "#5fd8ff", 1.5)
who.light(V((-0.02, -0.40, who.top_z - 0.13)), "#ffdca6", 0.9)

tips = [tip for tip, _ in who.teeth]
who.add(boils("Fence", tips, [(0, -0.12, 1)] * len(tips), 0.0195, "jaw", 0.024, 3))
along_ = np.linspace(0.06, 0.94, 15)
shine = [who.lip(t, True, -0.002, -28) for t in along_]
who.add(boils("Arch", shine, [who.lip(t, True, 0.05, -28) - p for t, p in zip(along_, shine)], 0.0225, "head", 0.018, 4, ("Cyan", "Pink", "Yellow"),
              who.weights))
who.add(entrance(who.lip(0.350, angle=66), who.lip(0.620, angle=66), 0.125, 0.060))
for name, t, turned, long, thick, seed in (("1", 0.290, 48, 0.135, 0.0150, 2), ("2", 0.235, 20, 0.090, 0.0125, 5), ("3", 0.175, 52, 0.165, 0.0170, 7),
                                           ("4", 0.695, -32, 0.110, 0.0145, 9)):
    who.add(guest(name, who.lip(t, angle=72), turned, long, thick, seed))

for side in (".R", ".L"):
    who.add(ear_cork(side, body, who.at["ear" + side], outward(body, who.at["ear" + side], 0.03) + V((0, 0, 0.1)), 0.054))
for side, aim in ((".R", (-0.35, -0.55, 0.05, 0.45)), (".L", (-0.50, -0.10, 0.35))):
    c, r = who.eyes[side]
    starts = [skin_point(skin, c, c + V((x * r, -r * 0.80, -r * 0.85)), 0.001, r * 1.45) for x in aim]                # not as far as the lip
    who.add(runs("Tears" + side, skin, starts, 0.30, 0.0115, slime, 4, 100, weights=who.weights))
who.add(sleep_mask(*who.eyes[".L"]))
who.add(plaster(body, who.lip(0.775, angle=14), who.lip(0.83, angle=14) - who.lip(0.72, angle=14), "jaw"))
club_light([p for p in who.pieces if p.slot != "Glow" and p.name not in ("Body", "Eye.R", "Eye.L", "Lid.R", "Lid.L")])
sharper(who.pieces, {
    "Lodger": 2.6, "EyeLodger": 3.3, "LidLodger": 2.6, "Cap": 2.4, "Frames": 2.6, "Shades": 2.4, "Headphones": 2.2, "Vest": 2.2, "Cushions": 2.0,
    "CupLights": 1.6, "Booth": 1.5, "Sign": 1.6, "Deck": 1.8, "Record": 2.0, "Label": 1.6, "Finger": 1.8, "Mixer": 1.8, "Knobs": 1.8, "Bar": 1.4,
    "Ball": 1.7, "Flash": 1.5, "Speaker": 1.2, "Woofer": 1.5, "Tweeter": 1.5, "Arch": 1.4, "Fence": 1.4, "Guest": 2.0, "Fangs": 1.6, "Post": 1.4,
    "GutRope": 1.5, "Cork": 1.4, "SleepMask": 1.5, "Plaster": 1.8, "Eye": 2.2, "Lid": 1.4, "Backleg": 0.8, "Puddle": 0.7})
who.finish("gob_gordo", more_views={"room": ((0.20, -1, 0.22), (0, -0.1, 0.74), 1.15), "small": ((0.35, -1, 0.25), dj.at["head"] - V((0, 0, 0.05)), 0.50),
                                    "brow": ((0.10, -1, 0.15), (0, -0.3, who.top_z + 0.14), 1.0)},
           card_moment=("idle", 0.8))                                       # he has just breathed in, so his throat is off the floor and his hands are on it
