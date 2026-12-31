"""The player's right hand, glove and sleeve. The first-person arms and the body share them.

Built at the origin: the wrist is at 0, the fingers point to -Y, the back of the hand is up, the thumb is at +X.
"""
from character import *

SIZE = 1.12          # against the base mesh: big hands read better on screen

SKIN = "#d59b74"
GLOVE = "#2f8f8d"
PAD = "#e0702f"
CANVAS = "#d59a2c"
LEATHER = "#6e4028"
STEEL = "#8d959b"


def at(x, y, z):
    """From the base mesh (fingers down) to a hand that lies flat."""
    return (x * SIZE, z * SIZE, -y * SIZE)


# The joints of each finger, from the knuckle to the tip.
FINGERS = {
    "index": [at(0.032, -0.004, -0.119), at(0.035, -0.001, -0.171), at(0.037, 0.004, -0.198), at(0.039, 0.008, -0.222)],
    "middle": [at(0.009, -0.007, -0.122), at(0.010, -0.006, -0.177), at(0.0105, -0.001, -0.208), at(0.011, 0.003, -0.233)],
    "ring": [at(-0.013, -0.006, -0.116), at(-0.015, -0.005, -0.171), at(-0.016, -0.001, -0.200), at(-0.0165, 0.003, -0.224)],
    "pinky": [at(-0.034, -0.003, -0.110), at(-0.038, -0.003, -0.155), at(-0.0395, 0.000, -0.177), at(-0.0405, 0.002, -0.197)],
    "thumb": [at(0.017, 0.004, -0.042), at(0.046, 0.019, -0.084), at(0.066, 0.029, -0.116), at(0.079, 0.040, -0.141)],
}
FIRM = {"index": 0.0125, "middle": 0.013, "ring": 0.0125, "pinky": 0.011, "thumb": 0.0155}   # finger radius


def mid(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def hand_bones(side=".R", parent="forearm.R", wrist=(0, 0, 0)):
    """Bones for the right hand. Bending one by a negative angle curls the finger."""
    shift_by = Vector(wrist)
    bones = {"hand" + side: Bone(shift_by, shift_by + Vector(at(0.004, -0.004, -0.112)), parent, 0.045, (0, 0, 1), soft=0.022)}
    for finger, joints in FINGERS.items():
        up = (0, 0, 1) if finger != "thumb" else (0.55, -0.35, 0.76)
        for i in range(3):
            bones[f"{finger}{i + 1}{side}"] = Bone(shift_by + Vector(joints[i]), shift_by + Vector(joints[i + 1]),
                                                   f"{finger}{i}{side}" if i else "hand" + side, FIRM[finger], up,
                                                   soft=0.011 if i == 0 else 0.0075)
    return bones


def _cut_point(finger):
    """Where the glove ends on each finger, and the way the finger goes there."""
    a, b = FINGERS[finger][:2] if finger != "thumb" else FINGERS[finger][1:3]
    where = np.array(mid(a, b, 0.62 if finger != "thumb" else 0.35), "f4")
    way = np.array(b, "f4") - np.array(a, "f4")
    return where, way / np.linalg.norm(way)


def arm_clay(voxel=0.0008, back=0.2):
    """Bare hand and forearm."""
    ob = base_mesh("BaseHand")
    ob.data.transform(Matrix(((SIZE, 0, 0, 0), (0, 0, SIZE, 0), (0, -SIZE, 0, 0), (0, 0, 0, 1))))
    bpy.context.view_layer.update()
    clay = Clay((-0.075, -0.275, -0.066), (0.105, back, 0.058), voxel)
    clay.add_mesh(ob)
    bpy.data.objects.remove(ob)
    for finger, joints in FINGERS.items():                      # plumper fingers with soft pads
        r = FIRM[finger]
        for a, b in zip(joints[0 if finger != "thumb" else 1:], joints[1 if finger != "thumb" else 2:]):
            clay.add(limb(mid(a, b, 0.15), r * 0.9, mid(a, b, 0.75), r * 0.9), 0.006)
        clay.add(ball(mid(joints[2], joints[3], 0.6), (r * 0.95, r * 1.25, r * 0.86)), 0.006)
    for i in range(6):                                          # the forearm swells towards the elbow
        y0, y1 = back * i / 5 - 0.012, back * (i + 1) / 5 - 0.012
        r = [0.027, 0.0285, 0.0315, 0.0345, 0.0365, 0.038, 0.039]
        clay.add(limb((-0.004, y0, 0.001), r[i], (-0.004, y1, 0.0015), r[i + 1]), 0.012)
        clay.add(limb((0.007, y0, 0.0), r[i] * 0.9, (0.007, y1, 0.0), r[i + 1] * 0.92), 0.012)
    clay.add(ball((-0.021, 0.0, 0.017), 0.0115), 0.012)          # the wrist bone
    for start in ("index", "middle", "ring", "pinky"):          # sinews
        p = FINGERS[start][0]
        clay.add(limb((p[0] * 0.3, -0.03, 0.020), 0.0035, (p[0], p[1] + 0.012, p[2] + 0.0115), 0.004), 0.009)
    return clay


def _nails(clay):
    """Carves the beds and returns the nails as their own clay."""
    nails = Clay(clay.low, clay.low + clay.voxel * (clay.count - 1), clay.voxel)
    spots = []
    for finger, joints in FINGERS.items():
        a, tip = np.array(joints[2], "f4"), np.array(joints[3], "f4")
        way = (tip - a) / np.linalg.norm(tip - a)
        up = np.array((0, 0, 1.0) if finger != "thumb" else (0.42, -0.30, 0.86), "f4")
        up -= way * (up @ way)
        up /= np.linalg.norm(up)
        middle = a + (tip - a) * 0.66
        ray = middle + up * np.linspace(0, 0.03, 300)[:, None]
        top = middle + up * np.interp(0, clay.distance(ray), np.linspace(0, 0.03, 300))
        side = np.cross(way, up)
        turned = Matrix((side, way, up)).transposed().to_euler()
        rot = [math.degrees(v) for v in turned]
        r = FIRM[finger]
        clay.cut(ball(top + up * 0.0005, (r * 0.74, r * 0.98, 0.0030), rot), 0.0015)
        nails.add(ball(top - up * 0.0010 + way * 0.0008, (r * 0.66, r * 0.92, 0.0032), rot))
        spots.append((middle, r * 1.6))
    return nails, spots


def skin_piece(clay, name, faces, under=(), front=True):
    nails, tips = _nails(clay)
    creases = []
    for finger, joints in FINGERS.items():
        r = FIRM[finger]
        for j in (1, 2) if finger != "thumb" else (2,):
            c = np.array(joints[j], "f4")
            way = np.array(joints[j + 1], "f4") - np.array(joints[j - 1], "f4")
            way /= np.linalg.norm(way)
            up = np.array((0, 0, 1.0) if finger != "thumb" else (0.55, -0.35, 0.76), "f4")
            up -= way * (up @ way)
            up /= np.linalg.norm(up)
            side = np.cross(way, up)
            clay.add(ball(c + up * r * 0.35, (r * 0.92, r * 0.85, r * 0.82)), 0.006)     # knuckle
            for k, wide in ((-0.32, 0.6), (0.0, 0.75), (0.32, 0.6)):
                def on_top(angle):
                    ray = c + way * r * k + (up * math.cos(angle) + side * math.sin(angle)) * np.linspace(r * 0.4, r * 2, 80)[:, None]
                    return ray[int(np.argmin(np.abs(clay.distance(ray))))]
                creases.append([on_top(a * wide) for a in (-1.0, -0.5, 0.0, 0.5, 1.0)])
    for line in creases:
        clay.cut(rope(line, 0.0006, steps=3), 0.0022)
    knuckles = [(j, FIRM[f] * 1.7) for f, js in FINGERS.items() for j in js[1:3]]
    forearm = near(((-0.02, 0.0, 0.02), 0.028))
    flush = near(*knuckles, *tips)
    skin = flesh("Skin", SKIN, light="#efbf93", dark="#a3613c", flush="#bf4a30", rough=0.5, dab=60, contrast=1.35, spots="#a4633f",
                 spot_size=0.012)
    masks = {"flush": lambda p: np.maximum(flush(p), forearm(p) * 0.6) * 0.75, "line": along(creases, 0.0014),
             "spots": lambda p: smoothstep(-0.02, 0.08, p[:, 1]) * 0.35}
    pieces = [Piece(name, clay, skin, faces, "Skin", masks, under, grain=1)]
    if front:
        nail = flesh("Nail", "#cf8c6c", light="#e3b093", dark="#a05c42", rough=0.3, dab=90, contrast=0.4, pores=0.00005)
        for i, (finger, joints) in enumerate(FINGERS.items()):
            one = Clay(np.array(joints[3], "f4") - 0.03, np.array(joints[3], "f4") + 0.03, 0.0005)
            x, y, z = one.grid()
            p = np.stack(np.broadcast_arrays(x, y, z), -1).reshape(-1, 3)
            one.d = nails.distance(p).reshape(one.count).astype("f4")
            pieces.append(Piece(f"{name}Nail{finger}", one, nail, max(60, faces // 45), "Skin", bone=f"{finger}3.R"))
    return pieces


def glove_clay(arm):
    """Thick work glove without fingertips, as a solid body over the hand."""
    glove = arm.copy().swell(0.0030)
    x, y, z = glove.grid()
    beyond, nearest = None, None
    hems = []
    for finger, joints in FINGERS.items():                      # every cube belongs to its nearest finger, which cuts it
        where, way = _cut_point(finger)
        own = rope([joints[0 if finger != "thumb" else 1], *joints[2:]], 0.0, 1)[2](x, y, z)
        past = (x - where[0]) * way[0] + (y - where[1]) * way[1] + (z - where[2]) * way[2]
        beyond = past if beyond is None else np.where(own < nearest, past, beyond)
        nearest = own if nearest is None else np.minimum(own, nearest)
        r = FIRM[finger]
        hems.append(ring(where - way * 0.0032, way, (r + 0.0034, r + 0.0026), 0.0028, 24))
    glove.d = np.maximum(glove.d, beyond)
    del beyond, nearest
    glove.cut(half_space((0, 0.052, 0), (0, -1, 0)))
    for hem in hems:
        glove.add(hem, 0.003)
    x, y, z = glove.grid()                                      # slack cloth: soft folds across the palm and the wrist
    folds = noise(x, y * 1.0, z, 60, 3) * 0.0011 + noise(x * 0.35, y, z * 0.35, 130, 5) * 0.0010 * smoothstep(-0.07, 0.02, y)
    glove.d = glove.d + folds
    for y0, r in ((0.049, 0.0032), (0.037, 0.0026)):            # the cuff
        glove.add(rope([(0.0415 * math.cos(a) + 0.001, y0, 0.0338 * math.sin(a) + 0.001) for a in np.linspace(0, math.tau, 24, False)],
                       r, 1, True), 0.005)
    return glove


def glove_pieces(arm, faces, prefix="Glove"):
    glove = glove_clay(arm)
    detail = glove.copy()
    stitch_lines, threads = [], []

    def surface(x, y, top=True):
        z = np.linspace(0.055, -0.01, 260) if top else np.linspace(-0.06, 0.01, 260)
        d = glove.distance(np.stack((np.full(260, x), np.full(260, y), z), 1))
        return (x, y, float(z[int(np.argmax(d < 0))]))

    for f0, f1 in (("index", "middle"), ("middle", "ring"), ("ring", "pinky")):   # seams between the fingers
        a, b = FINGERS[f0][0], FINGERS[f1][0]
        x = (a[0] + b[0]) / 2
        stitch_lines.append([surface(x * (0.55 + 0.45 * t), -0.035 - 0.075 * t) for t in np.linspace(0, 1, 30)])
    stitch_lines.append([surface(0.041 * math.cos(a), -0.028 + 0.010 * math.sin(a)) for a in np.linspace(0.35, math.pi - 0.35, 30)])
    for line in stitch_lines:
        path = curve(line, 3)
        detail.cut(rope(line, 0.0012, 1), 0.004)
        for i in range(2, len(path) - 3, 5):
            a, b = path[i][:3], path[i + 3][:3]
            detail.add(limb(a, 0.0010, b, 0.0010), 0.0003)
            threads.append([a, b])
    teal = fabric("GloveCloth", GLOVE, light="#63bdb2", dark="#15494f", accent="#1b5257", rough=0.82, dab=60, contrast=1.8)
    pieces = [Piece(prefix, glove, teal, faces, "Cloth", {"thread": along(threads, 0.0014)}, fine=detail, smooth=1, grain=1)]
    rubber = fabric("KnucklePad", PAD, light="#f5a45c", dark="#8f3a19", rough=0.6, dab=70, weave=0, relief=0.0004)
    for finger in ("index", "middle", "ring", "pinky"):
        k = np.array(FINGERS[finger][0], "f4")
        top = np.array(surface(k[0], k[1] + 0.004), "f4")
        pad = Clay(top - 0.022, top + 0.022, 0.0005)
        r = FIRM[finger]
        pad.add(ball(top - (0, 0, 0.0012), (r * 0.78, r * 1.12, 0.0062)))
        fine = pad.copy()
        for dy in (-0.0045, 0.0, 0.0045):
            fine.cut(block(top + np.array((0, dy, 0.0055)), (0.03, 0.0013, 0.004), 0.0005), 0.0010)
        pieces.append(Piece(f"{prefix}Pad{finger}", pad, rubber, max(70, faces // 24), "Cloth", fine=fine, bone="hand.R"))
    # The strap that holds it on the wrist
    strap = Clay((-0.055, 0.0, -0.05), (0.058, 0.04, 0.052), 0.0007)
    shell = arm.copy().swell(0.0062)
    x, y, z = strap.grid()
    p = np.stack(np.broadcast_arrays(x, y, z), -1).reshape(-1, 3)
    strap.d = np.maximum(shell.distance(p).reshape(strap.count), np.abs(y - 0.019) - 0.0085).astype("f4")
    inner = -(arm.distance(p).reshape(strap.count) - 0.0015)
    strap.d = np.maximum(strap.d, inner).astype("f4")
    fine = strap.copy()
    for dy in (-0.0062, 0.0062):
        for i in range(0, 64):
            a = math.tau * i / 64
            ray = np.array((0.003, 0.019 + dy, 0.0)) + np.array((math.cos(a), 0, math.sin(a))) * np.linspace(0.02, 0.055, 120)[:, None]
            d = strap.distance(ray)
            edge = ray[len(ray) - 1 - int(np.argmax(d[::-1] < 0))]
            fine.add(ball(edge, (0.0011, 0.0006, 0.0011)), 0.0003)
    leather = fabric("Strap", LEATHER, light="#a9713f", dark="#2f1810", rough=0.62, dab=60, weave=0, wear=0.8)
    pieces.append(Piece(prefix + "Strap", strap, leather, faces // 5, "Cloth", fine=fine, only=["hand.R", "forearm.R"], grain=0))
    top = np.array((0.004, 0.019, 0.0), "f4")
    ray = top + np.array((0, 0, 1.0)) * np.linspace(0.01, 0.05, 200)[:, None]
    d = strap.distance(ray)
    top = ray[len(ray) - 1 - int(np.argmax(d[::-1] < 0))]
    buckle = Clay(top - 0.024, top + 0.024, 0.0005)
    buckle.add(block(top + (0, 0, 0.0008), (0.026, 0.022, 0.0052), 0.0022))
    buckle.cut(block(top + (0, 0, 0.003), (0.0165, 0.0125, 0.012), 0.002), 0.001)
    buckle.add(limb(top + np.array((-0.010, 0, 0.0014)), 0.0016, top + np.array((0.011, 0, 0.0022)), 0.0014), 0.001)
    steel = fabric("Buckle", STEEL, light="#d8dde0", dark="#3f4144", accent="#7a4b2c", rough=0.36, dab=90, weave=0, wear=0.9,
                   metal=0.85, relief=0.0002)
    pieces.append(Piece(prefix + "Buckle", buckle, steel, faces // 12, "Cloth", bone="hand.R"))
    return glove, pieces


def sleeve_pieces(arm, faces, start=0.105, end=0.42, prefix="Sleeve"):
    """A canvas sleeve, rolled up twice, open at the wrist."""
    clay = Clay((-0.092, start - 0.02, -0.092), (0.092, end, 0.092), 0.0011)
    radii = [(start, 0.047), (start + 0.05, 0.052), (start + 0.11, 0.058), (start + 0.18, 0.062), (end + 0.05, 0.068)]
    for (y0, r0), (y1, r1) in zip(radii, radii[1:]):
        clay.add(limb((0.001, y0 + 0.03, 0), r0, (0.001, y1 + 0.03, 0), r1), 0.01)
    x, y, z = clay.grid()
    angle = np.arctan2(z, x)
    round_x, round_z = np.cos(angle), np.sin(angle)
    slack = smoothstep(start + 0.03, start + 0.09, y)
    lean = y + round_x * 0.016 + noise(round_x, y * 6, round_z, 1.3, 8) * 0.022
    long_folds = np.exp(-(noise(round_x * 0.8, lean * 24, round_z * 0.8, 1, 11) / 0.26) ** 2)     # soft rolls with valleys between
    small_folds = np.exp(-(noise(round_x * 1.3 + 5, (y - round_z * 0.03) * 38, round_z * 1.3, 1, 4) / 0.3) ** 2)
    clay.d = clay.d - ((long_folds - 0.5) * 0.0085 + (small_folds - 0.5) * 0.0030) * slack
    clay.cut(half_space((0, start + 0.012, 0), (0, 1, 0)))
    for y0, r, thick in ((start + 0.012, 0.0465, 0.0085), (start + 0.030, 0.0478, 0.0092)):   # the two rolls
        wobble = [(r + 0.0012 * math.sin(3 * a + y0 * 90), a) for a in np.linspace(0, math.tau, 28, False)]
        clay.add(rope([(q * math.cos(a) + 0.001, y0 + 0.002 * math.sin(2 * a + 1), q * math.sin(a)) for q, a in wobble], thick, 1, True), 0.003)
    hollow = Clay(clay.low, clay.low + clay.voxel * (clay.count - 1), clay.voxel)
    hollow.add(limb((0.001, start - 0.05, 0), 0.0415, (0.001, start + 0.045, 0), 0.0405))
    clay.without(hollow, 0, 0.003)
    clay.keep(half_space((0, end - 0.004, 0), (0, 1, 0)))
    fine = clay.copy()
    x, y, z = fine.grid()
    fine.d = fine.d + np.abs(noise(x, y, z, 150, 9)) * 0.0010
    canvas = fabric("Canvas", CANVAS, light="#efc566", dark="#7d4d17", accent="#8f5a22", rough=0.9, dab=42, amount=0.18, contrast=1.7)
    return clay, [Piece(prefix, clay, canvas, faces, "Cloth", fine=fine, only=["forearm.R", "upperarm.R"], grain=1)]


def curl(pose, side, amount, thumb=None, spread=0.0, lead=0.0):
    """Closes the hand: 0 is flat, 1 a fist. lead: how much the little finger is ahead of the index finger."""
    way = 1 if side == ".R" else -1
    for i, finger in enumerate(("index", "middle", "ring", "pinky")):
        a = amount + lead * (i - 1.5) / 3
        pose.bend(f"{finger}1{side}", -78 * a, side=way * spread * (1.5 - i) * 5)
        pose.bend(f"{finger}2{side}", -98 * a)
        pose.bend(f"{finger}3{side}", -62 * a)
    a = amount if thumb is None else thumb
    pose.bend(f"thumb1{side}", -26 * a, side=way * -14 * a)
    pose.bend(f"thumb2{side}", -38 * a)
    pose.bend(f"thumb3{side}", -48 * a)
