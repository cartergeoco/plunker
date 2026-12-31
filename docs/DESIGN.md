# The game

One idea: a throw that you feel. You hold, the mortar's charge rises and falls, you let go, and the apple takes its time to come down on something that has moved in the meantime.

A round takes 75 seconds. Buckets drift across the pond on lanes at different distances and speeds.

| Target | A catch | Apples to fill it | Notes |
| --- | --- | --- | --- |
| Oak bucket | 10 | 3 | Wide and slow |
| Tin pail | 25 | 2 | Smaller and quicker |
| Golden pail | 75 | 1 | Comes by at set times. Adds 5 seconds |
| Duck | -20 | | Ends the streak |

- Each catch in a row raises the multiplier, up to 5 times. A miss ends the streak.
- The catch that fills a bucket counts double.
- An apple that hits a rim bounces off it, and may still drop in.
- Medals at 250, 700 and 1300 points.

All numbers are in `src/core/tuning.gd`. The unit tests let a steady and a shaky player play whole rounds, so a change that makes the medals too easy or out of reach fails the checks.

## Look

Late afternoon, warm wood against teal water. Everything the player needs is brighter or more saturated than the scenery: apples are red, the golden pail shines, the duck is yellow. The palette is in `art/toolkit/plunker.py` and `src/ui/look.gd`.

## Speed

60 frames per second at 1080p on a computer with integrated graphics, with less than 200 draw calls. A computer without Vulkan, Metal or Direct3D 12 falls back to OpenGL.
