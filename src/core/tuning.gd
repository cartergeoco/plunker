class_name Tuning
extends RefCounted
## Every number that decides how the game plays, in metres, seconds and radians. Balance the game here.

const ROUND_SECONDS: float = 75.0
const GRAVITY: float = 9.8

# The mortar. Its pivot is the point the barrel turns about; the water is at height 0.
const DECK_HEIGHT: float = 0.75
const PIVOT: Vector3 = Vector3(0.0, 1.47, 0.0)
const BARREL_LENGTH: float = 1.0
const ELEVATION: float = deg_to_rad(50.0)
const MAX_YAW: float = deg_to_rad(48.0)
const MIN_SPEED: float = 5.5
const MAX_SPEED: float = 15.0
const CHARGE_SECONDS: float = 1.15
const RELOAD_SECONDS: float = 0.4

const APPLE_RADIUS: float = 0.16
const RIM_BOUNCE: float = 0.42
const APPLES_MAX: int = 12

# The pond is an ellipse. Things float in the inner part of it.
const POND_CENTRE: Vector2 = Vector2(0.0, -12.0)
const POND_RADII: Vector2 = Vector2(13.0, 12.6)
const FLOAT_AREA: float = 0.8
const NEAREST_FLOATER: float = 5.0

const BUCKETS: int = 3
const PAILS: int = 2
const DUCKS: int = 1
const SURFACE_SECONDS: float = 0.9
const SINK_SECONDS: float = 1.5
const RESPAWN_SECONDS: float = 1.0
const GOLD_FIRST: float = 9.0
const GOLD_EVERY: float = 15.0
const GOLD_STAYS: float = 10.0

const MAX_MULTIPLIER: int = 5
const FULL_BONUS: int = 2
## Scores from which on a round earns one, two and three apples on the results page.
const MEDALS: Array[int] = [250, 700, 1300]
