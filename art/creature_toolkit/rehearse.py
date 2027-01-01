"""Shows the movements of a creature in seconds, without sculpting it again. Takes the rig that the last --draft or full build left behind.

    blender -b --python art/creature_toolkit/rehearse.py -- foggler_wendell walk talk [--from=side] [--shots=12] [--close]

Reads moves/<name>.py and writes art/source/<name>/moves_<clip>.png, one picture after the other from left to right.
--from: front side back three (the default, half from the side) low. --close: the face only. --start=1.0 --stop=2.0: a part of the clip."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from creature import *  # noqa: E402
import creature  # noqa: E402

words = sys.argv[sys.argv.index("--") + 1:]
flags = {a[2:].split("=")[0]: a.split("=", 1)[1] if "=" in a else "" for a in words if a.startswith("--")}
name, *wanted = [a for a in words if not a.startswith("--")]
if not (creature.RIGS / f"{name}.blend").is_file():
    raise SystemExit(f"{name} has no rig yet. Build it once with --draft.")
note = json.loads((creature.RIGS / f"{name}.json").read_text(encoding="utf-8"))
kit.reset()
with bpy.data.libraries.load(str(creature.RIGS / f"{name}.blend")) as (there, here):
    here.objects = there.objects
for ob in here.objects:
    bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.update()


def points(x):
    """Lists of three numbers become vectors again."""
    if isinstance(x, dict):
        return {k: points(v) for k, v in x.items()}
    if isinstance(x, list):
        return V(x) if len(x) == 3 and all(isinstance(v, (int, float)) for v in x) else [points(v) for v in x]
    return x


bones = {n: Bone(b["head"], b["tail"], b["parent"], b["radius"], b["up"], b["soft"]) for n, b in note["bones"].items()}
who = SimpleNamespace(at=points(note["at"]), bones=bones, face=note["face"], name=name)
clips = creature.clips_of(name, who)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bodies = [o for o in bpy.data.objects if o.type == "MESH"]
rest = {n: rig.data.bones[n].matrix_local.copy() for n in bones}
corners = np.concatenate([character._points(o.data) for o in bodies])
low, high = corners.min(0), corners.max(0)
middle, tall = V((low + high) / 2), float(np.max(high - low)) * 1.35
way = {"front": (0, -1, 0.05), "side": (1, 0, 0.05), "other": (-1, 0, 0.05), "back": (0, 1, 0.05), "three": (0.75, -1, 0.15),
       "low": (0.5, -1, -0.15)}[flags.get("from", "three")]
at, wide = (V(note["face"][0]), note["face"][1] * 1.2) if "close" in flags else (middle, tall)
print("KIT bones:", " ".join(bones))


def strike(clip, t):
    pose = Pose(bones, rest)
    clip.fn(pose, t)
    for n in bones:
        p = rig.pose.bones[n]
        p.rotation_quaternion, p.location, p.scale = pose.quat[n].normalized(), pose.loc[n], pose.size.get(n, V((1, 1, 1)))
    bpy.context.view_layer.update()
    return pose


for key, clip in clips.items():
    if wanted and key not in wanted:
        continue
    if clip.loop:
        a, b = strike(clip, 0.0), strike(clip, clip.seconds)
        worst = max((math.degrees(a.quat[n].rotation_difference(b.quat[n]).angle) + 180) % 360 - 180 for n in bones)
        if abs(worst) > 1 or max((a.loc[n] - b.loc[n]).length for n in bones) > 0.002:
            log(f"{key} does not end where it starts: {worst:.1f} degrees")
    count = int(flags.get("shots") or 12)
    begin, end = float(flags.get("start") or 0), float(flags.get("stop") or clip.seconds)
    times = [begin + (end - begin) * i / (count if clip.loop and "stop" not in flags else count - 1) for i in range(count)]
    out = kit.ROOT / "source" / name / f"moves_{key}.png"
    creature._few_bounces(bpy.context.scene)
    character.look(bodies, out, [(way, at, wide)] * count, 260, 5, ground=float(low[2]), columns=6, setup=lambda i: strike(clip, times[i]))
    log(f"{key}: {clip.seconds} s, pictures at {', '.join(f'{t:.2f}' for t in times)}: source/{name}/{out.name}")
