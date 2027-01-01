"""Shows the movements of a creature in seconds, without sculpting it again. Takes the rig that the last --draft or full build left behind.

    blender -b --python art/creature_toolkit/rehearse.py -- foggler_wendell walk talk [--from=side] [--shots=12] [--close]

Reads moves/<name>.py and writes art/source/<name>/moves_<clip>.png, one picture after the other from left to right.
--from: front side back three (the default, half from the side) low. --close: the face only. --start=1.0 --stop=2.0: a part of the clip."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import last_rig  # noqa: E402
from creature import *  # noqa: E402
import creature  # noqa: E402

(name, *wanted), flags = last_rig.arguments()
who, rig, bodies = last_rig.load(name)
bones = who.bones
clips = creature.clips_of(name, who)
rest = {n: rig.data.bones[n].matrix_local.copy() for n in bones}
corners = np.concatenate([character._points(o.data) for o in bodies])
low, high = corners.min(0), corners.max(0)
middle, tall = V((low + high) / 2), float(np.max(high - low)) * 1.35
way = {"front": (0, -1, 0.05), "side": (1, 0, 0.05), "other": (-1, 0, 0.05), "back": (0, 1, 0.05), "three": (0.75, -1, 0.15),
       "low": (0.5, -1, -0.15)}[flags.get("from", "three")]
at, wide = (V(who.face[0]), who.face[1] * 1.2) if "close" in flags else (middle, tall)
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
