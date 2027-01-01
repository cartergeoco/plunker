# Style guide

The look of High On Life and Rick and Morty, with characters of our own: odd, funny shapes in soft, brushed, high-quality materials.

## Shape

- True sizes in metres. One clear silhouette per thing.
- Soft edges everywhere. Every visible hard edge has a bevel.
- Parts touch or sink into each other by a few millimetres. Two faces never share a plane.

## Surface

- Painted-looking, with broad strokes rather than photo detail.
- Worn light on edges, dark in cracks. The kit bakes both.
- One model has one baked material: base colour, normal, and occlusion, roughness and metal in one picture.

## Characters

- Real bodies with cartoon ideas: believable skin, cloth and weight, but one or two proportions pushed too far. Gubb has eyes like tennis balls, a mouth as wide as his head and a belly that arrives before he does.
- A face reads from ten metres away: large eyes, heavy lids, a clear mouth. The look says who it is before anything is said.
- Everything is worn: clothes are patched, creased and a little dirty, but never black or torn to rags.
- Colours are clean and few. Skin in one loud colour with a second one where the blood shows, clothes in two or three quieter ones, one small accent. The player is mustard, olive and teal with orange accents, Gubb is pink and moss green with a red plunger.
- They are never quite still. Idle clips breathe, shift their weight and blink.
- Characters are ours. High On Life sets the level and the mood, nobody from it is copied.

![Gubb and the player in the test course](pictures/characters.png)

## Pages and letters

`src/ui/look.gd` has the colours, boxes and letters. The font is Jost: 800 for titles and numbers, 500 for the rest. Pale letters on dark blue panels, green for what is chosen. Letters straight on the picture get the dark outline (`Look.outlined`).

## Sound

Real recordings, close and dry, softened like the models: no sharp clicks, little hiss, a bit of weight at the bottom. No music or voices yet.

- What is heard often is quiet and comes in many variations (eight per kind of footstep), so that running never sounds like a machine.
- Loudness of the player, from quiet to loud: crouched steps, steps, clothes, jump and dodge, landings. Speed and height of the fall change it in the game, in `src/audio/player_audio.gd`.
- A sound starts within 5 ms of its file, so that it answers the button.
- Echo belongs to the place, not into the file.
