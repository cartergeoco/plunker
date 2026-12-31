class_name PondShape
extends RefCounted
## Where water ends and land begins. The simulation, the ground, the water and the plants all ask here.

static var _hills: FastNoiseLite = _make_hills()


static func _make_hills() -> FastNoiseLite:
	var noise: FastNoiseLite = FastNoiseLite.new()
	noise.seed = 11
	noise.frequency = 0.035
	noise.fractal_octaves = 3
	return noise


## 0 in the middle of the pond, 1 on its shore, more on land.
static func reach(x: float, z: float) -> float:
	return Vector2((x - Tuning.POND_CENTRE.x) / Tuning.POND_RADII.x, (z - Tuning.POND_CENTRE.y) / Tuning.POND_RADII.y).length()


## Roughly the metres to the shore: negative in the water, positive on land.
static func from_shore(x: float, z: float) -> float:
	return (reach(x, z) - 1.0) * minf(Tuning.POND_RADII.x, Tuning.POND_RADII.y)


## Height of the ground. The surface of the water is 0.
static func height(x: float, z: float) -> float:
	var away: float = from_shore(x, z)
	if away < 0.0:
		return maxf(-2.2, away * 0.42)
	var bank: float = 0.4 * (1.0 - exp(-away * 1.05)) + away * 0.02
	var far: float = smoothstep(7.0, 45.0, away)
	return bank + far * (3.5 + 6.0 * (_hills.get_noise_2d(x, z) + 0.35))


## The same direction from the middle, but no farther out than this share of the way to the shore.
static func keep_inside(at: Vector2, share: float) -> Vector2:
	var out: float = reach(at.x, at.y)
	if out <= share:
		return at
	return Tuning.POND_CENTRE + (at - Tuning.POND_CENTRE) * (share / out)
