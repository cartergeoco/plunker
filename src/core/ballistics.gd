class_name Ballistics
extends RefCounted
## The flight of an apple without air: from an aim to a throw, and back from a distance to a charge.


static func direction(yaw: float) -> Vector3:
	var flat: float = cos(Tuning.ELEVATION)
	return Vector3(sin(yaw) * flat, sin(Tuning.ELEVATION), -cos(yaw) * flat)


static func muzzle(yaw: float) -> Vector3:
	return Tuning.PIVOT + direction(yaw) * Tuning.BARREL_LENGTH


static func speed(charge: float) -> float:
	return lerpf(Tuning.MIN_SPEED, Tuning.MAX_SPEED, clampf(charge, 0.0, 1.0))


static func position(from: Vector3, velocity: Vector3, seconds: float) -> Vector3:
	return from + velocity * seconds + Vector3.DOWN * (0.5 * Tuning.GRAVITY * seconds * seconds)


## Seconds until a thrown apple comes down to this height.
static func flight_time(charge: float, height: float) -> float:
	var up: float = speed(charge) * sin(Tuning.ELEVATION)
	var above: float = muzzle(0.0).y - height
	return (up + sqrt(maxf(0.0, up * up + 2.0 * Tuning.GRAVITY * above))) / Tuning.GRAVITY


## Metres over the water from the pivot to where a throw comes down to this height.
static func distance(charge: float, height: float) -> float:
	var flat: float = cos(Tuning.ELEVATION)
	return flat * (Tuning.BARREL_LENGTH + speed(charge) * flight_time(charge, height))


## The charge that carries this far. Distances out of reach give 0 or 1.
static func charge_for(metres: float, height: float) -> float:
	var low: float = 0.0
	var high: float = 1.0
	for _step: int in 24:
		var middle: float = (low + high) * 0.5
		if distance(middle, height) < metres:
			low = middle
		else:
			high = middle
	return (low + high) * 0.5
