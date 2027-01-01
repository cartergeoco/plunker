# The game

A first-person game that moves like High On Life: smooth, with some weight and physics, but direct and traditional. What the game is about is still open. So far there is the player and a course to try it on.

## Moving

| Move | How it behaves |
| --- | --- |
| Walk, sprint, crouch | 5, 8 and 2.6 m/s. Sprinting only goes forward |
| Jump | 1.25 m high, lower if the button is only tapped. It still counts just after an edge and just before landing |
| Slide | Out of a sprint, about 7 m on even ground and on and on downhill. Jumping out of it keeps the speed |
| Dodge | A short burst in any direction, once in the air |
| Climb | Run and jump at a ledge. It reaches up to 2.5 m |
| Loose things | Light ones are shoved away, heavy ones resist, and a plank tips under the player's weight |

Steps up to 0.35 m are walked over, slopes up to 46 degrees too. All numbers are in `src/player/player_tuning.gd` and can be changed in the inspector of `scenes/player.tscn`. The check walks the course and compares every move with them.

The player is 1.8 m tall, with the eyes at 1.65 m. The hands hang on `HandsMount` below the camera, the body on `BodyMount` at the feet.

## Characters

| Scene in `scenes/characters` | What it does |
| --- | --- |
| `player_arms.tscn` | The arms in front of the camera. They swing with the steps, and after a while of standing still the player looks at the gloves |
| `player_body.tscn` | The rest of the player: seen when looking down, and in the shadow. The steps fit the ground at every speed. With `first_person` off, the whole figure shows |
| `gubb.tscn` | Gubb, a swamp plumber. His head and eyes follow whoever is near, he waves once and then moves his mouth. `talk(seconds)` makes him speak, there is no voice yet |

## Look

Soft, brushed surfaces and round edges, strange creatures in realistic light. See [STYLE.md](STYLE.md).

## Speed

60 frames per second at 1080p on a computer with integrated graphics. A computer without Vulkan, Metal or Direct3D 12 falls back to OpenGL.
