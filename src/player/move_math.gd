class_name MoveMath
extends RefCounted
## The arithmetic of moving, without any nodes, so that it can be tested by itself. Flat vectors are x and z.


static func flat(of: Vector3) -> Vector2:
	return Vector2(of.x, of.z)


static func upright(of: Vector2, y: float = 0.0) -> Vector3:
	return Vector3(of.x, y, of.y)


## Turns right and forward into a direction in the world. Yaw 0 looks along -Z.
static func heading(move: Vector2, yaw: float) -> Vector2:
	return Vector2(move.x, -move.y).limit_length(1.0).rotated(-yaw)


## Forward is the fastest way, sideways and backward are slower.
static func share(move: Vector2, strafe: float, backward: float) -> float:
	if move.is_zero_approx():
		return 1.0
	var way: Vector2 = move.normalized()
	var along: float = 1.0 if way.y >= 0.0 else backward
	return Vector2(way.x * strafe, way.y * along).length()


static func on_ground(velocity: Vector2, wanted: Vector2, acceleration: float, braking: float, delta: float) -> Vector2:
	var rate: float = braking if wanted.length_squared() < velocity.length_squared() else acceleration
	return velocity.move_toward(wanted, rate * delta)


## In the air the push can turn a jump, but never makes it faster than it was or than running is.
static func in_air(velocity: Vector2, wanted: Vector2, acceleration: float, delta: float) -> Vector2:
	if wanted.is_zero_approx():
		return velocity
	var limit: float = maxf(velocity.length(), wanted.length())
	return (velocity + wanted.normalized() * acceleration * delta).limit_length(limit)


static func jump_speed(height: float, gravity: float) -> float:
	return sqrt(2.0 * gravity * height)


## One step of a slide: the slope pulls, the ground brakes, and the player steers a little.
static func slide(velocity: Vector2, floor_normal: Vector3, wanted: Vector2, gravity: float, friction: float,
		turn: float, fastest: float, delta: float) -> Vector2:
	var pull: Vector2 = flat((Vector3.DOWN * gravity).slide(floor_normal))
	var next: Vector2 = (velocity + pull * delta).move_toward(Vector2.ZERO, friction * delta)
	if not wanted.is_zero_approx() and not next.is_zero_approx():
		next = next.rotated(clampf(next.angle_to(wanted), -turn * delta, turn * delta))
	return next.limit_length(fastest)


## How much of a change in height was a step and not the slope: 0 on any even ground.
static func step_in(moved: Vector3, normal_before: Vector3, normal_after: Vector3) -> float:
	var before: float = _slope_rise(moved, normal_before)
	var after: float = _slope_rise(moved, normal_after)
	var over: float = moved.y - maxf(before, after)
	var under: float = moved.y - minf(before, after)
	if over > 0.02:
		return over
	return under if under < -0.02 else 0.0


static func _slope_rise(moved: Vector3, normal: Vector3) -> float:
	return -(normal.x * moved.x + normal.z * moved.z) / maxf(normal.y, 0.1)
