# Style guide

A small, sunny, hand-made world: things a cooper, a carpenter and a painter would have built by a pond. Chunky and slightly crooked, never sleek, never dirty for its own sake.

## Shape

- True sizes in metres, but a little too thick: boards, rims, ropes and hoops are heavier than in life, so that they read from the dock 5 to 25 metres away.
- One clear silhouette per thing. A player has to tell bucket, pail, golden pail and duck apart by outline alone.
- Nothing is perfectly straight. Finish with `jitter(parts(), 0.003 to 0.005)`, and turn neighbours (staves, boards, apples) a little against each other.
- Every visible hard edge has a bevel. One segment is enough for most, two for thick round-shouldered parts.
- Parts touch or sink into each other by a few millimetres. Two faces never share a plane.
- Show how it is held together: hoops, rivets, nails, knots, lashings.

## Colours

The first palette is `art/toolkit/plunker.py`. Use its names (`wood("Oak", **OAK)`) instead of copying the numbers.

| What | Base | Light | Dark |
| --- | --- | --- | --- |
| Oak: buckets, mortar, posts | `#c08a52` | `#e0b47c` | `#6d4022` |
| Pale oak: slats, handles, poles | `#d3a467` | `#eccb93` | `#8a5a30` |
| Weathered boards: the dock | `#a88a66` | `#cbb592` | `#5f4a35` |
| Iron: hoops, nails | `#4d5157` | `#c4c8cc` | `#33261f` |
| Tin | `#aab2b8` | `#eef1f2` | `#6d6a66` |
| Gold | `#e2a932` | `#fff0b4` | `#8a5716` |
| Brass | `#c08f3a` | `#f4d998` | `#5a3d18` |
| Rope | `#c9ac78` | | |
| Apple red | `#c23a26` | `#e88a4c` | `#6d1511` |
| Needles | `#3f6b3c` | `#8fae5a` | `#173224` |
| Reeds and leaves | `#6b8f3c` | `#b6c766` | `#30501f` |
| Stone with moss | `#a9a397` | | `#66625b` |

- Shadows lean to brown and deep green, never to grey or black. Lights lean to yellow.
- Red and gold belong to what the player shoots, wins or must see. Scenery stays green, brown and grey.
- Two to four materials per model, and they contrast: rough wood with shiny iron, matt feathers with a glossy eye.

## Surface

- Painted-looking, with broad strokes rather than photo detail. `wood`, `metal` and `paint` already do that. No photo textures.
- Worn light on edges, dark in cracks. The kit bakes both.
- Roughness: plants, rope, bark and feathers 0.75 to 0.95, wood in between, metal and fruit 0.3 to 0.45.

## Budgets

| | Triangles | Textures |
| --- | --- | --- |
| Many at a time, or far away (pine, rocks, apple) | up to 1500 | 512 to 1024 |
| Floating targets and props | 2000 to 7500 | 1024 |
| Close to the camera all the time (mortar, dock) | up to 9000 | 2048 |

One model has one baked material: base colour, normal, and occlusion, roughness and metal in one picture.

## Pages and letters

`src/ui/look.gd` has the colours, boxes and letters. The font is Jost: 800 for titles and numbers, 500 for the rest. Cream on dark brown panels, gold for what is chosen or won, red only for loss. Letters straight on the picture get the dark outline (`Look.outlined`).

## Sound

Wood, water and a thumb piano. Short, dry and soft, no synthesizer leads, no voices. Loudness against the others: shot and catch 0.8, splash and thud 0.6, clicks 0.4. The music is in A, so melodic sounds use `note(step)`.
