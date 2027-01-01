"""The rig that the last build of a creature left behind on this computer, for rehearse.py and reclip.py."""
import json
import sys
from types import SimpleNamespace

import creature
import paint
from creature import Bone, V, bpy, character, kit


def arguments():
    """What stands behind the "--" of the command: the words, and the switches as {name: value}."""
    words = sys.argv[sys.argv.index("--") + 1:]
    flags = {a[2:].split("=")[0]: a.split("=", 1)[1] if "=" in a else "" for a in words if a.startswith("--")}
    return [a for a in words if not a.startswith("--")], flags


def load(name, full=False):
    """Fetches it into an empty scene and returns (who, rig, bodies). who is what clips(who) of the movements asks for.
    full: only the rig of a full build is good enough."""
    folder = creature.RIGS / "real" if (creature.RIGS / "real" / f"{name}.blend").is_file() and full else creature.RIGS
    if not (folder / f"{name}.blend").is_file():
        raise SystemExit(f"{name} has no rig on this computer yet. Build it once: ./plunk model {name}{'' if full else ' --draft'}")
    note = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    kit.reset()
    bpy.context.scene.render.fps = character.FPS
    with bpy.data.libraries.load(str(folder / f"{name}.blend")) as (there, here):
        here.objects = there.objects
        here.images = [i for i in there.images if i.startswith(paint.BARE)]          # nothing uses them, so they would stay behind
    for ob in here.objects:
        bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    bones = {n: Bone(b["head"], b["tail"], b["parent"], b["radius"], b["up"], b["soft"]) for n, b in note["bones"].items()}
    who = SimpleNamespace(at=_points(note["at"]), bones=bones, face=note["face"], name=name)
    return who, next(o for o in bpy.data.objects if o.type == "ARMATURE"), [o for o in bpy.data.objects if o.type == "MESH"]


def _points(x):
    """Lists of three numbers become vectors again."""
    if isinstance(x, dict):
        return {k: _points(v) for k, v in x.items()}
    if isinstance(x, list):
        return V(x) if len(x) == 3 and all(isinstance(v, (int, float)) for v in x) else [_points(v) for v in x]
    return x
