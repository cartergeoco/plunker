"""What our creatures share on top of art/toolkit: quick looks, eyes, teeth, wrinkles, long soft parts and lighter files.

A build script starts like this and then works as described in art/toolkit/character.py:

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "creature_toolkit"))
    from creature import *
    kit.reset()

Extra switches next to --look, --draft and --large of art/toolkit/make.py:
    --quick                 coarse clay and simple materials: seconds, for shape and proportions
    --views=front,face      only some of the pictures: front side back face cheek top, or names of your own
    --card                  also one large picture to show around, card.png
"""
import json
import runpy
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "toolkit"))
import character
import kit
import sculpt
from character import *

QUICK = "--quick" in sys.argv
CARD = "--card" in sys.argv
ONLY = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--views=")), None)
if QUICK:
    kit.LOOK = True
COARSE = 1.9 if QUICK else 1.2 if kit.LOOK or kit.DRAFT else 1.0      # how much larger the cubes of the clay are while trying things
V = Vector
_even_mesh, _slow_bake = character.retopo, kit._bake


def _retopo(high, faces, name=None):
    """QuadriFlow is slow with very detailed meshes, and gives up on some shapes, on different ones on each system.
    So it gets a lighter one, and if it fails, less even triangles have to do."""
    light = thin_out(high, 24000, high.name + "_light") if len(high.data.polygons) > 48000 else high
    try:
        low = _even_mesh(light, faces, name or high.name + "_low")
    except RuntimeError as fault:
        log(f"  {high.name}: no even mesh ({str(fault).strip().splitlines()[-1][:60]}), thinned out instead")
        for ob in [o for o in bpy.data.objects if o.name.split(".")[0] == (name or high.name + "_low") and o not in (high, light)]:
            bpy.data.objects.remove(ob)
        low = thin_out(light, faces, name)
    if light is not high:
        bpy.data.objects.remove(light)
    return low


def _bake(*args, **more):
    """Hollows and edges come from the clay here, so a handful of samples is enough."""
    before = kit._use_gpu
    kit._use_gpu = lambda scene, samples: before(scene, 2 if kit.DRAFT else 3)
    try:
        return _slow_bake(*args, **more)
    finally:
        kit._use_gpu = before


character.retopo = _retopo
kit._bake = _bake
_any_noise = sculpt.noise


def _axes(x, y, z):
    return all(np.ndim(a) == 3 for a in (x, y, z)) and x.size == x.shape[0] and y.size == y.shape[1] and z.size == z.shape[2]


def noise(x, y, z, scale, seed=0):
    """The bumps of sculpt.py. In a whole block of clay they are worked out at the corners of the pattern and filled in between,
    which gives the same numbers in a tenth of the time."""
    if not _axes(x, y, z):
        return _any_noise(x, y, z, scale, seed)
    table = np.random.default_rng(seed).uniform(-1, 1, 4096).astype("f4")
    corners, places, parts = [], [], []
    for a in (x, y, z):
        a = np.ravel(a) * scale
        whole = np.floor(a).astype("i4")
        part = (a - whole).astype("f4")
        corners.append(np.arange(whole.min(), whole.max() + 2, dtype="i4"))
        places.append(whole - whole.min())
        parts.append(part * part * (3 - 2 * part))
    a, b, c = corners
    out = table[(a[:, None, None] * 73856093 ^ b[None, :, None] * 19349663 ^ c[None, None, :] * 83492791) & 4095]
    for axis, (at, part) in enumerate(zip(places, parts)):
        low = np.take(out, at, axis)
        out = np.take(out, at + 1, axis)
        out -= low
        out *= part.reshape([-1 if i == axis else 1 for i in range(3)])
        out += low
    return out


sculpt.noise = noise
kit.Shader.cavity = lambda self, distance=0.03: self.mask("kit_hollow")
kit.Shader.edges = lambda self, radius=0.006: self.mask("kit_edge")


# ---------------------------------------------------------------------- clay

def _parts(count, quads):
    """Which connected part each point belongs to, as the number of one of its points."""
    root = np.arange(count)
    a, b = quads.ravel(), np.roll(quads, -1, 1).ravel()
    while True:
        low, high = np.minimum(root[a], root[b]), np.maximum(root[a], root[b])
        apart = low != high
        if not apart.any():
            return root
        a, b = a[apart], b[apart]
        np.minimum.at(root, high[apart], low[apart])
        while True:
            up = root[root]
            if np.array_equal(up, root):
                break
            root = up


class Clay(sculpt.Clay):
    """The clay of art/toolkit/sculpt.py. Its cubes are larger while trying things, above all with --quick."""

    def __init__(self, low, high, voxel):
        super().__init__(low, high, voxel * COARSE)

    def mesh(self, name, smooth=0, biggest=True):
        """The surface as a dense mesh object. Crumbs go: whatever has less than a tenth of the surface of the biggest part.
        So a row of separate teeth stays, and a loose drop next to an arm does not."""
        limit = self.voxel * 4
        d = np.clip(self.d, -limit, limit)
        for axis in range(3):                                                    # close it at the walls of the block
            edge = [slice(None)] * 3
            for end in (0, -1):
                edge[axis] = end
                d[tuple(edge)] = np.maximum(d[tuple(edge)], self.voxel)
        grid = sculpt.openvdb.FloatGrid(limit)
        grid.copyFromArray(d)
        points, quads = grid.convertToQuads(isovalue=0.0)
        points, quads = points.astype("f4") * self.voxel + self.low, quads.astype("i4")
        if biggest and len(quads):
            part = _parts(len(points), quads)
            sizes = np.bincount(part[quads[:, 0]], minlength=len(points))
            stays = (sizes >= max(sizes.max() * 0.1, 1))[part]
            quads = quads[stays[quads[:, 0]]]
            new = np.cumsum(stays) - 1
            points, quads = points[stays], new[quads].astype("i4")
        for _ in range(smooth):
            around, count = np.zeros_like(points, "f8"), np.zeros(len(points))
            for k in range(4):
                a, b = quads[:, k], quads[:, (k + 1) % 4]
                for here, there in ((a, b), (b, a)):
                    count += np.bincount(here, minlength=len(points))
                    for i in range(3):
                        around[:, i] += np.bincount(here, points[there, i], len(points))
            points = (points * 0.5 + around / np.maximum(count, 1)[:, None] * 0.5).astype("f4")
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(points))
        me.vertices.foreach_set("co", points.ravel())
        me.loops.add(quads.size)
        me.loops.foreach_set("vertex_index", quads.ravel())
        me.polygons.add(len(quads))
        me.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4, dtype="i4"))
        me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        return ob

    def blank(self):
        """Empty clay in the same block of space, for merge(), without() and within()."""
        new = self.copy()
        new.d = np.full(self.count, sculpt.FAR, "f4")
        return new

    def copy(self):
        new = object.__new__(Clay)
        new.low, new.voxel, new.count, new.d = self.low, self.voxel, self.count, self.d.copy()
        return new

    def uneven(self, scale, amount, seed=0, octaves=2, stretch=(1, 1, 1)):
        """Nothing alive is perfectly round: soft bumps about 1/scale metres wide and amount metres high."""
        x, y, z = self.grid()
        self.d = self.d + fbm(x * stretch[0], y * stretch[1], z * stretch[2], scale, octaves, seed) * amount
        return self

    def folds(self, scale, amount, seed=0, stretch=(1, 1, 1), sharp=0.28, where=None):
        """Long soft wrinkles that wander over the surface. stretch below 1 along the way they run.
        where: a function of x, y, z from 0 to 1 that says how strong they are."""
        x, y, z = self.grid()
        line = np.exp(-(noise(x * stretch[0], y * stretch[1], z * stretch[2], scale, seed) / sharp) ** 2) - 0.35
        self.d = self.d + line * amount * (where(x, y, z) if where else 1.0)
        return self

    def carve(self, lines, width, melt=None):
        """Cuts lines (lists of points) into the surface."""
        for line in lines:
            self.cut(rope(line, width, 1), width * 3.5 if melt is None else melt)
        return self

    def warts(self, spots, size, seed=0, melt=0.6):
        """Bumps at points on the surface, each of its own size: size is (smallest, largest)."""
        rng = np.random.default_rng(seed)
        for p in spots:
            r = float(rng.uniform(*size))
            self.add(ball(p, (r, r, r * rng.uniform(0.7, 1.0))), r * melt)
        return self


def plate(outline, middle, thick, rounding=0.01):
    """A flat shape standing upright: an outline of (x, z) points, as thick as a number or a function of x and z, around y = middle."""
    pts = np.array(outline, "f4")
    most = thick if not callable(thick) else float(np.max(thick(*np.meshgrid(np.linspace(*pts[:, 0][[pts[:, 0].argmin(), pts[:, 0].argmax()]], 40),
                                                                             np.linspace(*pts[:, 1][[pts[:, 1].argmin(), pts[:, 1].argmax()]], 40)))))

    def distance(x, y, z):
        best, inside = None, None
        for (ax, az), (bx, bz) in zip(pts, np.roll(pts, -1, axis=0)):
            ex, ez = bx - ax, bz - az
            wx, wz = x - ax, z - az
            t = np.clip((wx * ex + wz * ez) / max(float(ex * ex + ez * ez), 1e-12), 0, 1)
            d = (wx - ex * t) ** 2 + (wz - ez * t) ** 2
            best = d if best is None else np.minimum(best, d)
            crosses = ((az <= z) != (bz <= z)) & (x < ax + (z - az) * ex / (ez if abs(ez) > 1e-9 else 1e-9))
            inside = crosses if inside is None else inside ^ crosses
        flat = np.sqrt(best) * np.where(inside, -1.0, 1.0) + rounding
        deep = np.abs(y - middle) - (thick(x, z) if callable(thick) else thick) / 2 + rounding
        return np.sqrt(np.maximum(flat, 0) ** 2 + np.maximum(deep, 0) ** 2) + np.minimum(np.maximum(flat, deep), 0) - rounding
    low, high = pts.min(0), pts.max(0)
    return np.array((low[0], middle - most / 2, low[1]), "f4"), np.array((high[0], middle + most / 2, high[1]), "f4"), distance


def skin_point(clays, start, toward, lift=0.0, reach=3.0):
    """Where the way from a point inside through another point leaves the clays for the last time."""
    return outermost(clays if isinstance(clays, (list, tuple)) else [clays], start, toward, reach, lift)


def onto(clays, line, middle, lift=0.0, steps=5, closed=False):
    """Lays a line onto the surface. middle: a point inside, or a function that gives one for each point of the line."""
    return [skin_point(clays, middle(p) if callable(middle) else middle, p[:3], lift) for p in curve(line, steps, closed)]


def scatter(clay, count, seed=0, where=None, gap=0.0):
    """Points spread over the surface of a clay. where: function of points (n, 3) -> 0..1, how likely each place is.
    gap: no two closer than this."""
    rng = np.random.default_rng(seed)
    near_zero = np.argwhere(np.abs(clay.d) < clay.voxel * 0.6)
    if not len(near_zero):
        return []
    points = (near_zero[rng.permutation(len(near_zero))] * clay.voxel + clay.low).astype("f4")
    if where:
        points = points[rng.random(len(points)) < np.clip(where(points), 0, 1)]
    out = []
    for p in points:
        if len(out) >= count:
            break
        if not gap or all(np.linalg.norm(p - q) > gap for q in out):
            out.append(p)
    return out


def outward(clay, point, step=None):
    """The direction away from the surface at a point."""
    h = step or clay.voxel * 2
    p = np.asarray(point, "f4")
    g = np.array([float(clay.distance((p + np.eye(3, dtype="f4")[i] * h)[None])[0] - clay.distance((p - np.eye(3, dtype="f4")[i] * h)[None])[0])
                  for i in range(3)])
    return V(g / max(np.linalg.norm(g), 1e-9))


class Piece(character.Piece):
    """A Piece that also knows where it is hollow and where it has an edge, straight from its clay. That replaces the slow
    ray-traced shading of the materials in kit.py and character.py."""

    def __init__(self, name, clay, mat, faces, slot="Cloth", masks=None, under=(), fine=None, **more):
        super().__init__(name, clay, mat, faces, slot, masks, under, fine, **more)
        self.clay, self.faces = fine or clay, faces
        me = self.high.data
        points, normals = character._points(me), np.empty(len(me.vertices) * 3, "f4")
        me.vertices.foreach_get("normal", normals)
        normals = normals.reshape(-1, 3)
        self._points, self._normals = points, normals
        near_ = self.clay.voxel
        hollow, edge = 0.0, 0.0
        for h in (0.005, 0.010, 0.018):
            h = max(h, near_ * 1.5)
            hollow = hollow + np.clip((h - self.clay.distance(points + normals * h)) / h, 0, 1) / 3
            edge = edge + np.clip((h + self.clay.distance(points - normals * h)) / h, 0, 1) / 3
        self._hollow = smoothstep(0.06, 0.62, hollow)
        self._write("kit_edge", smoothstep(0.16, 0.62, edge))
        self._write("kit_hollow", self._hollow)

    def _write(self, key, values):
        me = self.high.data
        layer = me.attributes.get(key) or me.attributes.new(key, "FLOAT", "POINT")
        layer.data.foreach_set("value", np.asarray(values, "f4"))

    def touch(self, others, near=0.016):
        """Darker where another piece lies on it."""
        points = self._points + self._normals * near
        most = np.zeros(len(points), "f4")
        for other in others:
            clay = other.clay
            high = clay.low + clay.voxel * (clay.count - 1)
            inside = np.all((points > clay.low) & (points < high), axis=1)
            if inside.any():
                most[inside] = np.maximum(most[inside], np.clip((near - clay.distance(points[inside])) / near, 0, 1))
        if most.any():
            self._write("kit_hollow", np.maximum(self._hollow, smoothstep(0.1, 1.1, most)))


# ----------------------------------------------------------------- materials

def hide(name, color, light=None, dark=None, flush="#c4553f", belly=None, stripes=None, spots=None, spot_size=0.0, tips=None, rough=0.45,
         dab=26, contrast=1.2, pores=0.0005):
    """flesh() of character.py with more colours. Masks: "flush" reddens, "belly" goes over to a second skin colour, "stripes" and "tips"
    to a third and fourth, "spots" allows spots, "line" and "deep" darken, "wet" shines."""
    s = Shader(name)
    light, dark = light or shift(color, 0.3), dark or shift(color, -0.4)
    broad, fine = s.dabs(dab, (0.45, 1, 1), 0.3), s.dabs(dab * 2.4, (0.45, 1, 1), 0.25)
    mottle = s.noise(dab * 0.22, 3, 0.55)
    up = s.node("ShaderNodeSeparateXYZ", [s.node("ShaderNodeNewGeometry", output="Normal")], output=2) * 0.5 + 0.5
    tone = (broad * 0.34 + fine * 0.2 + mottle * 0.6 - 0.53) * contrast + 0.5 + (up - 0.5) * 0.28

    def shades(base, bright, deep):
        c = s.mix(rgb(deep), rgb(base), tone.step(-0.15, 0.5))
        return s.mix(c, rgb(bright), tone.step(0.45, 1.1) * 0.8)
    c = shades(color, light, dark)
    ragged = (broad - 0.5) * 0.35 + (mottle - 0.5) * 0.3                         # no colour ends in a clean line
    for key, other in (("belly", belly), ("stripes", stripes), ("tips", tips)):
        if other:
            c = s.mix(c, shades(other, shift(other, 0.35), shift(other, -0.3)), (s.mask(key) + ragged * s.mask(key).step(0.02, 0.3)).step(0.35, 0.65))
    c = s.mix(c, rgb(flush), s.mask("flush") * (mottle * 0.7 + 0.45))
    if spots:
        cell = s.cells(1 / spot_size) + (s.noise(3 / spot_size, 2) - 0.5) * 0.25
        c = s.mix(c, rgb(spots), cell.step(0.34, 0.24) * s.mask("spots"))
    hollow = s.cavity()
    c = s.mix(c, s.mix(rgb(shift(dark, -0.2)), rgb(shift(flush, -0.45)), 0.55), hollow * 0.6)
    c = s.mix(c, rgb(shift(dark, -0.35)), s.mask("line") * 0.75)
    c = s.mix(c, rgb(shift(shift(flush, -0.6), -0.3)), s.mask("deep") * 0.85)
    return s.done(c, rough=fine * 0.12 + rough - 0.06 + hollow * 0.15 - s.mask("wet") * 0.3, height=broad * 0.5 + s.cells(900) * 0.5, depth=pores)


# ---------------------------------------------------------------------- eyes

def eye(name, centre, radius, white="#f2ead6", iris="#e0b23c", vein="#c4584a", look=(0, -1, 0), iris_size=17.0, pupil_size=10.0,
        slit=1.0, parent="head", faces=420):
    """An eyeball with its bone. iris_size and pupil_size in degrees from the middle. slit: 1 is a round pupil, 0.35 a cat's,
    3 a goat's. Returns (list of pieces, dict of bones)."""
    c, way = V(centre), V(look).normalized()
    clay = sculpt.Clay(c - V((radius,) * 3) * 1.15, c + V((radius,) * 3) * 1.15, radius / 34)     # never coarse: the iris is painted on its points
    clay.add(ball(c, radius))
    side = way.cross(V((0, 0, 1))).normalized()
    up = side.cross(way)

    def angles(p):
        q = p - np.array(c, "f4")
        q = q / np.maximum(np.linalg.norm(q, axis=1), 1e-6)[:, None]
        ahead = np.clip(q @ np.array(way, "f4"), -1, 1)
        across, high = q @ np.array(side, "f4"), q @ np.array(up, "f4")
        return np.degrees(np.arccos(ahead)), np.degrees(np.sqrt(across ** 2 / slit + high ** 2 * slit) if slit != 1.0 else np.arccos(ahead)), ahead

    def pupil(p):
        round_, shaped, ahead = angles(p)
        return (1 - smoothstep(pupil_size, pupil_size + 1.5, np.where(ahead > 0, shaped, 180.0)))

    piece = Piece("Eye" + name, clay, eyeball("EyeMat" + name, white, iris, vein), faces, "Eye",
                  {"iris": lambda p: 1 - smoothstep(iris_size - 1.0, iris_size + 1.0, angles(p)[0]), "pupil": pupil,
                   "back": lambda p: smoothstep(38, 95, angles(p)[0])}, bone="eye" + name)
    return [piece], {"eye" + name: Bone(c, c + way * radius, parent, radius)}


def lid(name, centre, radius, mat, open_=0.3, tilt=(0.0, -0.2), thick=0.14, lower=False, parent="head", faces=520, masks=None, look=(0, -1, 0)):
    """A heavy eyelid, a bowl over the ball with its bone lid<name> (or low<name>). open_: height of its edge in radii,
    -1 is shut and 1 wide open. tilt: how much the edge leans to the side and to the front."""
    c, r = V(centre), radius
    t = max(r * thick, 0.004)
    clay = Clay(c - V((r, r, r)) * 1.45, c + V((r, r, r)) * 1.45, r / 34)
    clay.add(ball(c, r + t))
    down = V((tilt[0], tilt[1], -1)).normalized()
    clay.cut(half_space(c + V((0, 0, r * open_)), (-down.x, down.y, -1) if lower else -down), t * 0.8)
    clay.cut(ball(c, r * 1.02), 0)
    fine = clay.copy()
    for k in (0.45, 0.8):
        line = [c + V((math.cos(a) * math.cos(k), -math.sin(a) * math.cos(k), math.sin(k) * (-1 if lower else 1))) * (r + t * 1.02)
                for a in np.linspace(0.3, math.pi - 0.3, 14)]
        fine.cut(rope(line, r * 0.017, 2), r * 0.07)
    bone = ("low" if lower else "lid") + name
    edge = c.z + r * open_
    piece = Piece(("Low" if lower else "Lid") + name, clay, mat, faces, "Skin",
                  masks or {"flush": lambda p: (1 - smoothstep(0, r * 0.3, np.abs(p[:, 2] - edge))) * 0.6}, fine=fine, bone=bone, thin=True)
    return [piece], {bone: Bone(c, c + V(look).normalized() * r * 1.2, parent, r)}


def teeth_row(spots, height, width, seed=0, crooked=0.25, down=False, voxel=0.0016, pointed=0.72):
    """Uneven teeth along points on the gum, as clay. height and width of one tooth in metres; spots: (x, y, z)."""
    rng = np.random.default_rng(seed)
    spots = [np.array(p, "f4") for p in spots]
    pad = height * 1.6 + width * 2
    clay = Clay(np.min(spots, 0) - pad, np.max(spots, 0) + pad, voxel)
    for p in spots:
        h, w = height * rng.uniform(1 - crooked, 1 + crooked), width * rng.uniform(1 - crooked * 0.6, 1 + crooked * 0.6)
        lean = np.array([rng.normal(0, crooked * 0.25), rng.normal(0, crooked * 0.15), 0]) * h
        tip = p + lean + np.array([0, 0, -h if down else h])
        clay.add(limb(p, w, tip, w * pointed), w * 0.15)
    return clay


# --------------------------------------------------------- long, soft things

def chain(name, points, parent, radius, up=(0, -1, 0), soft=None):
    """Bones name1, name2, ... along points, for necks, tails, tentacles, scarves and drips. Returns a dict in that order."""
    bones = {}
    for i, (a, b) in enumerate(zip(points, points[1:]), 1):
        thick = radius[i - 1] if isinstance(radius, (list, tuple)) else radius
        bones[f"{name}{i}"] = Bone(a[:3], b[:3], parent if i == 1 else f"{name}{i - 1}", thick, up,
                                   soft=soft or (V(b[:3]) - V(a[:3])).length * 0.45)
    return bones


def sway(pose, name, count, t, seconds, degrees, late=0.09, axis="x", grow=1.25, shift=0.0):
    """Moves a chain like something soft: each bone a little later and a little further than the one before."""
    for i in range(1, count + 1):
        pose.turn(f"{name}{i}", **{axis: degrees * grow ** (i - 1) * wave(t, seconds, shift - late * i)})


def curl(pose, name, count, degrees, axis="x"):
    """Bends a whole chain by so many degrees from one end to the other."""
    for i in range(1, count + 1):
        pose.turn(f"{name}{i}", **{axis: degrees / count})


def blink(t, *moments, shut=0.05, hold=0.06):
    """1 while the eyes are shut, at these seconds."""
    return max([0.0] + [ease(t, m, m + shut) * (1 - ease(t, m + shut + hold, m + 2.6 * shut + hold)) for m in moments])


def hold(t, start, up, down, stop):
    """Rises from start to up, stays at 1, and sinks from down to stop."""
    return ease(t, start, up) * (1 - ease(t, down, stop))


def babble(t, seconds=4.0):
    """An open and shut mouth that does not repeat within a clip of this length. 0 to about 1."""
    n = lambda k: seconds / max(1, round(seconds * k))
    return max(0.0, 0.42 + 0.38 * wave(t, n(2.5)) + 0.30 * wave(t, n(4.0), 0.3) + 0.2 * wave(t, n(1.75), 0.1)) * (0.35 + 0.65 * abs(wave(t, seconds, 0.05)))


# ---------------------------------------------------------------- rehearsals

RIGS = Path(tempfile.gettempdir()) / "plunker-rigs"            # the last rig of everybody, for rehearse.py
_all_clips, _on_stage = character._animate, {}


def _plain(x):
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items()}
    if isinstance(x, (str, int, float, bool)) or x is None:
        return x
    try:
        return [_plain(v) for v in x]
    except TypeError:
        return float(x) if np.ndim(x) == 0 and np.issubdtype(np.asarray(x).dtype, np.number) else None


def _animate(rig, bones, clips):
    """Before the movements go in, the rig is put aside: light mesh, skeleton, weights and pictures."""
    if _on_stage:
        for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.parent is not rig]:
            bpy.data.objects.remove(ob)
        bpy.data.orphans_purge(do_recursive=True)
        bpy.ops.file.pack_all()
        RIGS.mkdir(exist_ok=True)
        where = RIGS / _on_stage["name"]
        bpy.ops.wm.save_as_mainfile(filepath=f"{where}.blend", copy=True, compress=False)
        note = {**_on_stage, "bones": {n: {"head": b.head, "tail": b.tail, "parent": b.parent, "radius": b.radius, "up": b.up, "soft": b.soft}
                                       for n, b in bones.items()}}
        where.with_suffix(".json").write_text(json.dumps(_plain(note)), encoding="utf-8")
    return _all_clips(rig, bones, clips)


character._animate = _animate


def clips_of(name, who):
    """Somebody's movements: what clips(who) in moves/<name>.py returns. who.at and who.bones are there to use."""
    path = Path(__file__).with_name("moves") / f"{name}.py"
    return runpy.run_path(str(path))["clips"](who) if path.is_file() else {}


# ------------------------------------------------------------- somebody whole

class Being:
    """Somebody in the making. Each species has its own kind of Being, and each of its people starts with one and adds clothes and things:

        who = Foggler(neck=1.4)              # sculpts the bare body, its eyes and mouth, and sets the bones
        who.clays["neck"], who.at["collar"]  # clay to lay things onto, and named places on it
        who.add(tie, *shorts)                # Pieces, or what eye() and lid() return
        who.bones.update(chain("tie", ...))
        who.finish("foggler_wendell")

    The movements are in moves/foggler_wendell.py, next to this file: def clips(who): return {"idle": Clip(8, idle), ...}"""

    NEEDED = ("idle", "walk", "talk", "greet", "hit", "trick")
    backdrop = "#6f8f8a"

    def __init__(self):
        self.pieces, self.clays, self.at, self.clips, self.moments = [], {}, {}, {}, []
        self.bones = {"root": Bone((0, 0, 0), (0, 0, 0.1), carries=False)}
        self.face = ((0, 0, 1.0), 0.6)

    def add(self, *things):
        for thing in things:
            if isinstance(thing, tuple):
                self.pieces += thing[0]
                self.bones.update(thing[1])
            elif isinstance(thing, list):
                self.add(*thing)
            else:
                self.pieces.append(thing)
        return self

    def swap(self, name, new=None):
        """Takes a piece out, or puts another in its place."""
        self.pieces = [new if p.name == name else p for p in self.pieces if p.name != name or new]
        return self

    def finish(self, name, size=2048, **options):
        if not kit.LOOK:
            self.clips = {**clips_of(name, self), **self.clips}
            _on_stage.update(name=name, at=self.at, face=self.face)
        missing = [c for c in self.NEEDED if c not in self.clips]
        if missing and not (kit.LOOK or kit.DRAFT):
            raise SystemExit(f"{name} still needs the clips {', '.join(missing)}")
        finish_creature(name, self.pieces, self.bones, self.clips, self.face, size, moments=self.moments or None,
                        **{"backdrop": self.backdrop, **options})


# -------------------------------------------------------------------- finish

def _bounds(pieces):
    lows, highs = [], []
    for p in pieces:
        pts = character._points(p.high.data)
        if hasattr(p, "mirror_of"):
            pts = pts * (-1, 1, 1) + (2 * p.across, 0, 0)
        lows.append(pts.min(0))
        highs.append(pts.max(0))
    return np.min(lows, 0), np.max(highs, 0)


def _in_order(bones):
    """Parents first, or the skeleton cannot be built."""
    out, left = {}, dict(bones)
    while left:
        ready = [n for n, b in left.items() if not b.parent or b.parent in out]
        if not ready:
            raise SystemExit("These bones hang on a bone that does not exist: " + ", ".join(f"{n} on {b.parent}" for n, b in left.items()))
        for n in ready:
            out[n] = left.pop(n)
    return out


def _check(pieces, bones):
    """Mistakes that would only show after minutes."""
    faults = []
    for p in pieces:
        names = [p.bone] if p.bone else list(p.only or [])
        if p.weights:
            names = list(p.weights(p._points[:50])) if hasattr(p, "_points") else []
        lost = sorted({n for n in names if n not in bones})
        if lost:
            faults.append(f"{p.name} hangs on {', '.join(lost)}, and there is no such bone")
    for fault in faults:
        log(f"FAULT: {fault}")
    if faults and not kit.LOOK:
        raise SystemExit("Stopped, see the faults above.")
    log(f"faces asked for: {sum(getattr(p, 'faces', 0) or 0 for p in pieces)} (four-sided ones, and 28000 are about the limit)")


def finish_creature(name, pieces, bones, clips, face, size=2048, max_tris=60000, more_views=None, moments=None, backdrop="#6f8f8a",
                    card_moment=("idle", 0.6), card_from=(0.45, -1, 0.10), **options):
    """finish_character() with the usual pictures, and lighter files.
    face: (point, metres that fit into the picture). more_views: {name: (direction, point, metres)}.
    moments: (clip, seconds) or (clip, seconds, (direction, point, metres)) for poses.png."""
    own = [p for p in pieces if not hasattr(p, "mirror_of")]
    bones = _in_order(bones)
    _check(own, bones)
    for p in own:
        p.touch([q for q in own if q is not p])
    low, high = _bounds(pieces)
    middle, tall = V((low + high) / 2), float(np.max(high - low)) * 1.12
    spot, wide = V(face[0]), face[1]
    views = {"front": ((0, -1, 0.03), middle, tall), "side": ((1, 0, 0.03), middle, tall), "back": ((-0.55, 1, 0.25), middle, tall),
             "face": ((0.42, -1, 0.06), spot, wide), "cheek": ((-1, -0.55, 0.10), spot, wide), "top": ((0.3, -0.8, 1.1), middle, tall)}
    views.update(more_views or {})
    chosen = [n for n in (ONLY or (["front", "side", "face", "back"] if QUICK else list(views))) if n in views]
    shown = [views[n] for n in chosen]
    poses = None
    if moments:
        poses = [(m[0], m[1], m[2] if len(m) > 2 else ((0.5, -1, 0.10), middle, tall * 1.08)) for m in moments]
    folder = kit.ROOT / "source" / name
    (folder / "views.txt").write_text(" ".join(chosen))
    finish_character(name, pieces, bones, clips, size, views=shown, pose_views=poses, max_tris=max_tris, **options)
    if CARD or not (kit.LOOK or kit.DRAFT):
        _card(folder / "card.png", backdrop, card_from, card_moment)
    if not (kit.LOOK or kit.DRAFT):
        lighten(kit.MODELS / f"{name}.glb")


def _card(path, backdrop, direction, moment):
    """One large picture on a plain coloured stage."""
    scene = bpy.context.scene
    wide, tall, samples = (800, 1000, 12) if kit.LOOK else (1000, 1250, 40)
    bodies = [o for o in scene.objects if o.type == "MESH" and not o.hide_render and not o.name.startswith("Icosphere")]
    skeleton = next((o for o in scene.objects if o.type == "ARMATURE"), None)
    if skeleton:
        skeleton.data.pose_position = "POSE"
        show(skeleton, *moment)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    points = []
    for o in bodies:
        me = o.evaluated_get(deps).to_mesh()
        points.append((character._points(me) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation))[::7])
    points = np.concatenate(points)
    low, high = points.min(0), points.max(0)
    middle = V((low + high) / 2)
    toward = V(direction).normalized()
    side = V((0, 0, 1)).cross(toward).normalized()
    up = toward.cross(side)
    flat = np.stack((points @ np.array(side), points @ np.array(up)), 1)
    lo, hi = flat.min(0), flat.max(0)
    target = middle + side * float((lo[0] + hi[0]) / 2 - middle.dot(side)) + up * float((lo[1] + hi[1]) / 2 - middle.dot(up))
    fits = max((hi[0] - lo[0]) * 1.14, (hi[1] - lo[1]) * 1.12 * wide / tall)
    scene.render.resolution_x, scene.render.resolution_y = wide, tall
    kit._use_gpu(scene, samples)
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("Card")
    scene.world = world
    world.use_nodes = True
    back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    back.inputs[0].default_value, back.inputs[1].default_value = rgb(shift(backdrop, 0.3)), 0.55
    stage = bpy.data.materials.new("Stage")
    stage.use_nodes = True
    stage.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgb(backdrop)
    stage.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    run, rise, bend = fits * 3.0, fits * 9, fits * 2.0                      # a floor that bends up into a wall behind
    away = V((-toward.x, -toward.y, 0)).normalized()
    across = V((away.y, -away.x, 0))
    line = [(-fits * 9, 0.0)] + [(run + bend * math.sin(a), bend - bend * math.cos(a)) for a in np.linspace(0, math.pi / 2, 14)] + [(run + bend, rise)]
    base = V((middle.x, middle.y, float(low[2])))
    verts = [tuple(base + away * d + across * s * fits * 12 + V((0, 0, h))) for d, h in line for s in (-1, 1)]
    me = bpy.data.meshes.new("Stage")
    me.from_pydata(verts, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(line) - 1)])
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.materials.append(stage)
    scene.collection.objects.link(bpy.data.objects.new("Stage", me))
    for where, energy, spread, color in (((-1.5, -2.0, 2.4), 210, 1.1, (1, 0.94, 0.85)), ((2.4, -1.4, 0.9), 60, 2.4, (0.78, 0.88, 1)),
                                         ((1.3, 2.0, 2.2), 230, 1.0, (0.9, 0.96, 1))):
        data = bpy.data.lights.new("CardLight", "AREA")
        data.color, data.energy, data.size = color, energy * (fits * 0.6) ** 2, spread * fits * 0.6
        lamp = bpy.data.objects.new("CardLight", data)
        spin = Matrix.Rotation(math.atan2(toward.x, -toward.y), 3, "Z")
        offset = spin @ V(where) * fits * 0.75
        lamp.location = target + offset
        lamp.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lamp)
    data = bpy.data.cameras.new("CardCamera")
    data.lens, data.sensor_width, data.sensor_fit, data.clip_start, data.clip_end = 65, 36, "HORIZONTAL", 0.01, 500
    camera = bpy.data.objects.new("CardCamera", data)
    scene.collection.objects.link(camera)
    camera.location = target + toward * fits * 65 / 36
    camera.rotation_euler = (-toward).to_track_quat("-Z", "Y").to_euler()
    scene.camera = camera
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log(f"card: source/{path.parent.name}/card.png")
    kit._lap("card")


def lighten(path, quality=92):
    """The pictures inside a .glb as JPEG instead of PNG: about a tenth of the size, and nobody can tell."""
    data = path.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    tree = json.loads(data[20:20 + size])
    blob = data[20 + size + 8:]
    views = tree["bufferViews"]
    parts = [blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in views]
    temp_png, temp_jpg = path.with_suffix(".tmp.png"), path.with_suffix(".tmp.jpg")
    for picture in tree.get("images", []):
        if picture.get("mimeType") != "image/png":
            continue
        temp_png.write_bytes(parts[picture["bufferView"]])
        img = bpy.data.images.load(str(temp_png), check_existing=False)
        img.file_format = "JPEG"
        img.filepath_raw = str(temp_jpg)
        img.save(quality=96 if "normal" in picture.get("name", "") else quality)
        parts[picture["bufferView"]] = temp_jpg.read_bytes()
        picture["mimeType"] = "image/jpeg"
        bpy.data.images.remove(img)
        temp_png.unlink()
        temp_jpg.unlink()
    whole = bytearray()
    for v, part in zip(views, parts):
        whole += b"\0" * (-len(whole) % 4)
        v["byteOffset"], v["byteLength"] = len(whole), len(part)
        whole += part
    whole += b"\0" * (-len(whole) % 4)
    tree["buffers"][0]["byteLength"] = len(whole)
    text = json.dumps(tree, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    out = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(text) + 8 + len(whole)) + struct.pack("<I4s", len(text), b"JSON") + text \
        + struct.pack("<I4s", len(whole), b"BIN\0") + bytes(whole)
    new = path.with_suffix(".glb.new")
    new.write_bytes(out)
    new.replace(path)
    log(f"lighter: {len(data) / 1e6:.1f} MB -> {len(out) / 1e6:.1f} MB")


# --------------------------------------------- pictures of the clay, in seconds

def _on_points(ob):
    """Works the painted materials out once for every point. Light that bounces about would do it again and again.
    The baking goes corner by corner, and a point has about four of them. So it gets a heap of loose triangles instead
    in which each point comes up once, with colour and roughness packed into one pass."""
    me = ob.data
    mats = list(me.materials)
    count = len(me.vertices)
    corners, sizes, index = np.empty(len(me.loops), "i4"), np.empty(len(me.polygons), "i4"), np.empty(len(me.polygons), "i4")
    me.loops.foreach_get("vertex_index", corners)
    me.polygons.foreach_get("loop_total", sizes)
    me.polygons.foreach_get("material_index", index)
    of_point = np.zeros(count, "i4")
    of_point[corners] = np.repeat(index, sizes)
    glows = [m is None or m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > 0 for m in mats]
    rng = np.random.default_rng(1)
    picks, kinds = [], []
    for k in range(len(mats)):
        mine = rng.permutation(np.nonzero(of_point == k)[0])
        if glows[k] or len(mine) < 3:
            continue
        mine = np.append(mine, mine[:-len(mine) % 3])
        picks.append(mine)
        kinds.append(np.full(len(mine) // 3, k, "i4"))
    color, rough = np.full((count, 4), 0.5, "f4"), np.full(count, 0.5, "f4")
    if picks:
        picks, kinds = np.concatenate(picks), np.concatenate(kinds)
        heap = bpy.data.meshes.new("Heap")
        heap.vertices.add(len(picks))
        heap.vertices.foreach_set("co", character._points(me)[picks].ravel())
        heap.loops.add(len(picks))
        heap.loops.foreach_set("vertex_index", np.arange(len(picks), dtype="i4"))
        heap.polygons.add(len(kinds))
        heap.polygons.foreach_set("loop_start", np.arange(0, len(picks), 3, dtype="i4"))
        for m in mats:
            heap.materials.append(m)
        heap.polygons.foreach_set("material_index", kinds)
        heap.update(calc_edges=True)
        heap.polygons.foreach_set("use_smooth", np.ones(len(kinds), bool))
        normals = np.empty(count * 3, "f4")
        me.vertices.foreach_get("normal", normals)
        heap.normals_split_custom_set_from_vertices(normals.reshape(-1, 3)[picks].tolist())
        for a in me.attributes:
            kind = {"FLOAT": ("value", 1), "FLOAT_VECTOR": ("vector", 3), "FLOAT_COLOR": ("color", 4)}.get(a.data_type)
            if a.domain == "POINT" and kind and a.name != "position":
                values = np.empty(count * kind[1], "f4")
                a.data.foreach_get(kind[0], values)
                heap.attributes.new(a.name, a.data_type, "POINT").data.foreach_set(kind[0], values.reshape(count, -1)[picks].ravel())
        layer = heap.attributes.new("look_packed", "FLOAT_COLOR", "POINT")
        heap.color_attributes.active_color = layer
        pile = bpy.data.objects.new("Heap", heap)
        bpy.context.scene.collection.objects.link(pile)
        undo = []
        for m in {m for m, g in zip(mats, glows) if not g}:
            nt = m.node_tree
            bsdf, out = nt.nodes["Principled BSDF"], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            made = []

            def node(kind, **settings):
                n = nt.nodes.new(kind)
                made.append(n)
                for key, value in settings.items():
                    setattr(n, key, value)
                return n

            def feed(key, target):
                if bsdf.inputs[key].is_linked:
                    nt.links.new(bsdf.inputs[key].links[0].from_socket, target)
                else:
                    target.default_value = bsdf.inputs[key].default_value

            def sums(operation, a, b=None):
                n = node("ShaderNodeMath", operation=operation)
                nt.links.new(a, n.inputs[0])
                if isinstance(b, float):
                    n.inputs[1].default_value = b
                elif b is not None:
                    nt.links.new(b, n.inputs[1])
                return n
            apart, pack, light = node("ShaderNodeSeparateColor"), node("ShaderNodeCombineColor"), node("ShaderNodeEmission")
            feed("Base Color", apart.inputs[0])
            matt = sums("MULTIPLY", apart.outputs[0], 0.9)
            feed("Roughness", matt.inputs[0])
            steps = sums("FLOOR", sums("MULTIPLY", sums("SQRT", apart.outputs[0]).outputs[0], 1023.0).outputs[0])
            nt.links.new(sums("ADD", steps.outputs[0], matt.outputs[0]).outputs[0], pack.inputs[0])
            nt.links.new(apart.outputs[1], pack.inputs[1])
            nt.links.new(apart.outputs[2], pack.inputs[2])
            nt.links.new(pack.outputs[0], light.inputs["Color"])
            nt.links.new(light.outputs[0], out.inputs["Surface"])
            undo.append((nt, bsdf, out, made))
        for o in bpy.context.view_layer.objects:
            o.select_set(o is pile)
        bpy.context.view_layer.objects.active = pile
        was, ob.hide_render = ob.hide_render, True
        bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS")
        ob.hide_render = was
        packed = np.empty(len(picks) * 4, "f4")
        heap.attributes["look_packed"].data.foreach_get("color", packed)
        packed = packed.reshape(-1, 4)
        steps = np.floor(packed[:, 0])
        color[picks] = np.stack(((steps / 1023) ** 2, packed[:, 1], packed[:, 2], np.ones(len(picks))), 1)
        rough[picks] = (packed[:, 0] - steps) / 0.9
        for nt, bsdf, out, made in undo:
            nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
            for n in made:
                nt.nodes.remove(n)
        bpy.data.objects.remove(pile)
        bpy.data.meshes.remove(heap)
    me.attributes.new("look_color", "FLOAT_COLOR", "POINT").data.foreach_set("color", color.ravel())
    me.attributes.new("look_rough", "FLOAT", "POINT").data.foreach_set("value", rough)
    for i, m in enumerate(mats):
        if glows[i]:
            continue
        simple = bpy.data.materials.new(m.name + "_points")
        simple.use_nodes = True
        new = simple.node_tree.nodes["Principled BSDF"]
        for key, attribute in (("Base Color", "look_color"), ("Roughness", "look_rough")):
            source = simple.node_tree.nodes.new("ShaderNodeAttribute")
            source.attribute_name = attribute
            simple.node_tree.links.new(source.outputs["Color" if key == "Base Color" else "Fac"], new.inputs[key])
        metal_ = m.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
        new.inputs["Metallic"].default_value = 0.85 if metal_.is_linked else metal_.default_value
        me.materials[i] = simple


def _simple_dabs(self, scale, stretch=(1, 1, 1), soft=0.4):
    cell = self.node("ShaderNodeTexVoronoi", {"Vector": self.coords(stretch), "Scale": scale}, output="Color", feature="F1")
    return self.node("ShaderNodeSeparateColor", [cell], output=0)


def _few_bounces(scene):
    """A look does not need light that has bounced twelve times."""
    c = scene.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 4, 2, 2, 3, 4
    scene.render.use_persistent_data = True


def _clay_look(objects, path, views, cell=640, samples=40, **more):
    if not QUICK:
        whole = objects[0]                                                       # one object, or each piece waits for all others
        if len(objects) > 1:
            with bpy.context.temp_override(active_object=whole, object=whole, selected_objects=objects, selected_editable_objects=objects):
                bpy.ops.object.join()
        objects = [whole]
        for ob in bpy.context.scene.collection.all_objects:
            ob.hide_render = ob is not whole
        kit._lap("clay")
        kit._use_gpu(bpy.context.scene, 1)
        _on_points(whole)
        kit._lap("colours")
    _few_bounces(bpy.context.scene)
    _slow_look(objects, path, views, 430 if QUICK else cell, 10 if QUICK else 18, **more)
    kit._lap("pictures")


if kit.LOOK:
    _slow_look, character.look = character.look, _clay_look
    kit.Shader.dabs = _simple_dabs
