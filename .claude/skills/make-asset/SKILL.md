---
name: make-asset
description: Make or change a 3D model or a sound for the game in its own style, from the script to the running game. Use for any new model, prop, plant, animal, texture or sound, and for fixes to existing ones.
---

Read `docs/STYLE.md` first. Build start to finish: a script that ran is not proof of a good model.

## A model

1. `./plunk lock assets/models/<name>.glb` if it exists already. `./plunk status` shows whether the other one works on it.
2. Write `art/source/<name>/build.py`. Copy the structure of the closest one that is there. Order: sizes, materials, large forms, small forms, details, `deform` or `jitter`, `finish("<name>", texture_size=..., max_tris=...)`.
3. `./plunk model <name> --draft` (seconds, does not touch the game).
4. Open `art/source/<name>/preview.png` and really look: front, side, back, wireframe. Silhouette, proportions, parts that float or cut through each other, shading, textures. `--large` shows details. Fix and repeat.
5. `./plunk model <name>` publishes to `assets/models/<name>.glb`. Look at the preview again and read `report.md`: Issues, loose, holes, flicker and pokes should all say none, or have a harmless reason that you can name.
6. `./plunk import`, use it in the game, and look at it there from the player's camera: `./plunk build --smoke --shots=screenshots`.
7. Commit `build.py`, the `.glb`, the pictures Godot took out of it and all `.import` files together.

## A character

Copy the structure of `art/source/gubb/build.py`. `art/toolkit/sculpt.py` is the clay and `art/toolkit/character.py` does everything after it. `worker.py` holds the hand, glove and sleeve that the player's arms and body share.

- Each thing with its own material is a `Piece` made from a `Clay`: add and cut `ball`, `limb`, `rope`, `block`, `disc` with a soft `melt`. Its masks are functions of the place and tell the material where to redden, spot or darken.
- `thin=True` for lips, lids and rims, which the even mesh would tear.
- Bones come as `Bone(...)`, `mirror_bones` makes the other side. A `Clip` is a function of time that moves a `Pose`.
- `python art/toolkit/make.py <name> --look` shows the clay alone and takes seconds. Get shape and face right there. Then `--draft` for textures and poses, then the full build, about three minutes.
- Look at `poses.png` too: elbows and knees bend the right way, nothing cuts through, feet touch the ground.
- Names of clips and bones are used by `src/characters`. `tests/unit/test_characters.gd` checks them.
- Feet: `src/characters/gait.gd` knows how many metres each clip covers. Change both together.

## A sound

1. Find a recording whose licence lets anyone pass the file on, because the repository is public: CC0, for example from freesound.org. Not ElevenLabs or most sound libraries, whose terms forbid handing out the single files. Put it into `art/source/<group>_sounds/` and its author into `docs/CREDITS.md`.
2. Add a function to `art/make_sounds.py` that cuts it out (`hit`, `piece`), softens it (`softened`, `band`), layers it (`mix`, `thump`) and brings it to a loudness (`level`), and add it to `SOUNDS`. Each `yield` is one variation.
3. `./plunk sounds <name>` writes only that one, `./plunk import` brings it into Godot. The player's sounds are listed in `VARIATIONS` in `src/audio/player_audio.gd`.
4. You cannot hear it. Look at waveform and spectrum, record the game with `--write-movie`, and ask the person to listen.

## The toolkit, `art/toolkit/kit.py`

Metres, Z is up, the front faces -Y, the origin is on the ground in the middle, `rot` is in degrees. Godot gets it with Y up and the front to +Z.

- Shapes: `box`, `prism` (outline in X/Z, pulled along Y), `lathe` (spun profile, `sides=6` is a hexagon), `tube` (path, `closed=True` for rings), `rivet`, `copy`, `arc` (points), `add` (any bmesh).
- Soft and thin things: `blob` (balls and capsules melted together), `sheet` (cloth and curved plates from a function), `shingles` (rows of feathers, straw, rags), `leaves`, `polygon_cells`.
- All of it at once: `deform(parts(), fn)`, `jitter(parts(), amount)`. Long boxes need `cuts=` to bend.
- Materials: `wood`, `metal`, `stone`, `leather`, `plain`, `paint`, `glow`, `glass`. For others, `Shader`. The grain runs along the longest side, `grain=0/1/2` changes it.
- `finish` joins, removes hidden faces, unwraps, bakes, exports, imports again, checks and takes the pictures. `cull=False` keeps an inside that will be seen. `below=` for parts that reach under the ground on purpose. `bleed=8` for plants that are seen from far away.

Helpers that a second model could use belong into `kit.py`, and an existing model has to be rebuilt to see that nothing broke. If a build fails, the whole log is in `art/source/<name>/build.log`. The first build takes a few minutes longer, while Blender prepares the graphics card. If it hangs for more than ten, put `KIT_CPU=1` in front of the command to build without the card.
