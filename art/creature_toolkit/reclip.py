"""Puts new movements and new paint into a finished creature, without sculpting it again. Takes less than a minute and little memory:

    blender -b --python art/creature_toolkit/reclip.py -- foggler_bix

Takes the rig that the last full build of it left behind on this computer, paints it as skins/<name>.py says, makes all clips of moves/<name>.py
again and writes assets/models/<name>.glb. If shape, bones, weights or materials have changed since, `./plunk model <name>` has to run again instead.
--test: writes into the folder for temporary files, and leaves assets/models as it is."""
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import last_rig  # noqa: E402
import paint  # noqa: E402
from creature import *  # noqa: E402
import creature  # noqa: E402

(name, *_), flags = last_rig.arguments()
who, rig, bodies = last_rig.load(name, full=True)
sharpest = max((i.size[0] for i in bpy.data.images), default=0)
if sharpest < 2048:
    raise SystemExit(f"The rig of {name} comes from a draft (pictures of {sharpest}). Build it once: ./plunk model {name}")
clips = creature.clips_of(name, who)
missing = [c for c in creature.Being.NEEDED if c not in clips]
if missing:
    raise SystemExit(f"{name} still needs the clips {', '.join(missing)}")
if rig.animation_data:
    rig.animation_data_clear()
paint.apply(name, rig, who.bones)
faults = creature._all_clips(rig, who.bones, clips)
kit._lap("animations")
glb = Path(tempfile.gettempdir()) / f"{name}.glb"
for o in bpy.context.view_layer.objects:
    o.select_set(o in bodies or o is rig)
bpy.context.view_layer.objects.active = rig
for track in rig.animation_data.nla_tracks:
    track.mute = False
bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True, export_apply=False, export_tangents=True,      # as in finish_character()
                          export_animations=True, export_animation_mode="NLA_TRACKS", export_influence_nb=4,
                          export_optimize_animation_size=True, export_force_sampling=True, export_frame_step=1)
kit._lap("export")
kit.reset()
bpy.ops.import_scene.gltf(filepath=str(glb))                                                                                       # does it hold what it should?
there = {a.name for a in bpy.data.actions}
faults += [f"{c} is missing" for c in clips if not any(n == c or n.startswith(c + "_") for n in there)]
skeleton = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
if len(skeleton.data.bones) != len(who.bones):
    faults.append(f"{len(skeleton.data.bones)} bones instead of {len(who.bones)}")
log(f"Animations: {', '.join(f'{n} {c.seconds:.1f} s' for n, c in clips.items())}")
log(f"Issues: {'; '.join(faults) or 'none'}")
creature.lighten(glb)
if "test" in flags:
    log(f"only a test: {glb}")
else:
    shutil.move(str(glb), str(kit.MODELS / glb.name))
    log(f"published with new movements: assets/models/{glb.name}")
