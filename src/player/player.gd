class_name Player
extends CharacterBody3D
## The body of the player: running, jumping, crouching, sliding, dodging and climbing. It only knows a MoveIntent and
## where the player looks, not where those come from. PlayerView shows it, PlayerControls steers it.

enum State { GROUND, AIR, SLIDE, DODGE, CLIMB }

signal jumped
signal landed(speed: float)
signal dodged(direction: Vector3)
signal slide_began
signal climb_began(height: float)
## The ground went up or down by a step at once. The eyes follow softly.
signal stepped(height: float)
signal respawned

@export var tuning: PlayerTuning
## Without controls, whoever sets the intent steers.
@export var controls: PlayerControls
@export var shape: CollisionShape3D

var state: State = State.AIR
var intent: MoveIntent = MoveIntent.new()
var yaw: float = 0.0
var pitch: float = 0.0
var crouched: bool = false
var sprinting: bool = false

var _cylinder: CylinderShape3D
var _was_crouching: bool = false
var _since_ground: float = INF
var _since_jump_press: float = INF
var _dodge_wait: float = 0.0
var _push_wait: float = 0.0
var _dodge_time: float = 0.0
var _dodge_way: Vector2 = Vector2.ZERO
var _dodge_exit: float = 0.0
var _air_dodge: bool = true
var _slide_held: bool = false
var _ledge: Ledge
var _climb_from: Vector3
var _climb_time: float = 0.0
var _climb_seconds: float = 0.0
var _climb_exit: float = 0.0
var _climb_stuck: int = 0
var _floor_normal: Vector3 = Vector3.UP


func _ready() -> void:
	# Each player changes the height of its own shape.
	_cylinder = CylinderShape3D.new()
	# A margin rounds the rim off, and the first centimetres on a step would count as a steep slope.
	_cylinder.margin = 0.0
	_cylinder.radius = tuning.radius
	shape.shape = _cylinder
	_set_crouched(false)
	floor_max_angle = deg_to_rad(tuning.steepest_floor)
	floor_snap_length = tuning.step_height
	floor_constant_speed = true


func _physics_process(delta: float) -> void:
	if controls != null:
		controls.fill(intent)
	_dodge_wait = maxf(0.0, _dodge_wait - delta)
	_push_wait = maxf(0.0, _push_wait - delta)
	_since_jump_press = 0.0 if intent.jump else _since_jump_press + delta
	var crouch_pressed: bool = intent.crouch and not _was_crouching
	_was_crouching = intent.crouch
	match state:
		State.GROUND:
			_run(delta, crouch_pressed)
		State.AIR:
			_fly(delta)
		State.SLIDE:
			_slide(delta)
		State.DODGE:
			_dodge(delta)
		State.CLIMB:
			_climb(delta)
	intent.jump = false
	intent.dodge = false


func look(by: Vector2) -> void:
	yaw = wrapf(yaw + by.x, -PI, PI)
	pitch = clampf(pitch + by.y, deg_to_rad(-88.0), deg_to_rad(88.0))


## Puts the player somewhere at rest, without a trace of what was going on.
func respawn(at: Vector3, facing: float) -> void:
	global_position = at
	velocity = Vector3.ZERO
	yaw = facing
	pitch = 0.0
	intent.clear()
	_since_jump_press = INF
	_since_ground = INF
	_dodge_wait = 0.0
	_push_wait = 0.0
	_air_dodge = true
	_ledge = null
	_set_crouched(false)
	sprinting = false
	state = State.AIR
	reset_physics_interpolation()
	respawned.emit()


func on_ground() -> bool:
	return state != State.CLIMB and is_on_floor()


func speed() -> float:
	return MoveMath.flat(velocity).length()


## The velocity as the body feels it: x to the right, -z forward.
func local_velocity() -> Vector3:
	return velocity.rotated(Vector3.UP, -yaw)


func _run(delta: float, crouch_pressed: bool) -> void:
	sprinting = intent.sprint and intent.move.y > 0.5 and not crouched
	if _try_jump():
		_fly(delta)
		return
	if speed() >= tuning.slide_needs and (crouch_pressed or (intent.dodge and sprinting)):
		_begin_slide(crouch_pressed)
		_slide(delta)
		return
	if intent.dodge and _begin_dodge():
		_dodge(delta)
		return
	if intent.crouch != crouched:
		_set_crouched(intent.crouch)
	velocity = MoveMath.upright(MoveMath.on_ground(MoveMath.flat(velocity), _wanted(), tuning.ground_acceleration,
			tuning.ground_braking, delta))
	_move_on_ground(delta)
	if not is_on_floor():
		_leave_ground()


func _fly(delta: float) -> void:
	_since_ground += delta
	if _since_ground <= tuning.coyote_seconds and _try_jump():
		pass
	elif intent.dodge and _air_dodge and _begin_dodge():
		_air_dodge = false
		_dodge(delta)
		return
	if intent.crouch != crouched:
		_set_crouched(intent.crouch)
	var wanted: Vector2 = _wanted()
	if _begin_climb(wanted):
		_climb(delta)
		return
	var pull: float = tuning.fall_gravity
	if velocity.y > 0.0:
		pull = tuning.gravity if intent.jump_held else tuning.cut_gravity
	var across: Vector2 = MoveMath.in_air(MoveMath.flat(velocity), wanted, tuning.air_acceleration, delta)
	# Half of the pull before the move and half after it hits the exact height of the jump.
	velocity = MoveMath.upright(across, maxf(velocity.y - pull * delta * 0.5, -tuning.fastest_fall))
	var before: Vector3 = velocity
	move_and_slide()
	_push(before, delta)
	if is_on_floor():
		_land(-before.y)
	else:
		velocity.y = maxf(velocity.y - pull * delta * 0.5, -tuning.fastest_fall)


func _land(impact: float) -> void:
	_since_ground = 0.0
	_air_dodge = true
	# From now on the velocity counts against the ground, which may move itself.
	var across: Vector2 = MoveMath.flat(velocity - get_platform_velocity())
	if impact > tuning.hard_landing:
		across *= tuning.hard_landing_keeps
	velocity = MoveMath.upright(across)
	_floor_normal = get_floor_normal()
	landed.emit(impact)
	if intent.crouch and speed() >= tuning.slide_needs:
		_begin_slide(true)
	else:
		state = State.GROUND


func _leave_ground() -> void:
	_since_ground = 0.0
	state = State.AIR


func _try_jump() -> bool:
	if _since_jump_press > tuning.buffer_seconds or not _headroom():
		return false
	_since_jump_press = INF
	_since_ground = INF
	velocity.y = MoveMath.jump_speed(tuning.jump_height, tuning.gravity)
	state = State.AIR
	jumped.emit()
	return true


func _begin_slide(held: bool) -> void:
	state = State.SLIDE
	_slide_held = held
	sprinting = false
	_set_crouched(true)
	if _push_wait <= 0.0:
		var across: Vector2 = MoveMath.flat(velocity)
		velocity = MoveMath.upright(across.normalized() * maxf(across.length(), tuning.slide_speed))
	_push_wait = tuning.slide_push_every
	slide_began.emit()


func _slide(delta: float) -> void:
	if _try_jump():
		_fly(delta)
		return
	velocity = MoveMath.upright(MoveMath.slide(MoveMath.flat(velocity), _floor_normal, _heading(), tuning.gravity,
			tuning.slide_friction, deg_to_rad(tuning.slide_turn), tuning.slide_fastest, delta))
	_move_on_ground(delta)
	if not is_on_floor():
		_leave_ground()
	elif speed() < tuning.slide_ends or (_slide_held and not intent.crouch):
		state = State.GROUND


func _begin_dodge() -> bool:
	if _dodge_wait > 0.0:
		return false
	_dodge_way = _heading().normalized()
	if _dodge_way.is_zero_approx():
		_dodge_way = MoveMath.heading(Vector2(0.0, 1.0), yaw)
	_dodge_exit = clampf(speed(), tuning.walk_speed, tuning.sprint_speed)
	_dodge_wait = tuning.dodge_every
	_dodge_time = 0.0
	state = State.DODGE
	dodged.emit(MoveMath.upright(_dodge_way))
	return true


func _dodge(delta: float) -> void:
	if is_on_floor() and _dodge_time > 0.0 and _try_jump():
		velocity = MoveMath.upright(_dodge_way * _dodge_exit, velocity.y)
		_fly(delta)
		return
	_dodge_time += delta
	var done: float = clampf(_dodge_time / tuning.dodge_seconds, 0.0, 1.0)
	velocity = MoveMath.upright(_dodge_way * lerpf(tuning.dodge_speed, _dodge_exit, done * done))
	var grounded: bool = is_on_floor()
	_move_on_ground(delta)
	if not grounded and is_on_floor():
		_air_dodge = true
	if done >= 1.0 or speed() < 1.0:
		if is_on_floor():
			state = State.GROUND
		else:
			_leave_ground()
			# A jump right after running over the edge in a dodge still counts, one after an air dodge does not.
			if not _air_dodge:
				_since_ground = INF


func _begin_climb(wanted: Vector2) -> bool:
	if intent.move.y < 0.3 or wanted.is_zero_approx():
		return false
	var ledge: Ledge = Ledge.find(self, MoveMath.upright(wanted.normalized()), tuning)
	if ledge == null:
		return false
	var rise: float = ledge.spot().y - global_position.y
	# If the jump gets there by itself, it may.
	if velocity.y > 0.0 and velocity.y * velocity.y / (2.0 * tuning.gravity) > rise + 0.05:
		return false
	_ledge = ledge
	_climb_from = global_position
	_climb_time = 0.0
	_climb_stuck = 0
	_climb_seconds = lerpf(tuning.climb_quick, tuning.climb_slow, clampf(rise / tuning.catch_height, 0.0, 1.0))
	_climb_exit = clampf(speed(), 0.0, tuning.walk_speed)
	sprinting = false
	if ledge.crouched:
		_set_crouched(true)
	state = State.CLIMB
	climb_began.emit(rise)
	return true


func _climb(delta: float) -> void:
	if not _ledge.stands():
		_drop_from_climb()
		return
	_climb_time += delta
	var done: float = clampf(_climb_time / _climb_seconds, 0.0, 1.0)
	var to: Vector3 = _ledge.spot()
	# First up along the wall, then over the edge.
	var up: float = ease(clampf(done / 0.7, 0.0, 1.0), -1.6)
	var over: float = ease(clampf((done - 0.45) / 0.55, 0.0, 1.0), -1.4)
	var next: Vector3 = Vector3(lerpf(_climb_from.x, to.x, over), lerpf(_climb_from.y, to.y, up), lerpf(_climb_from.z, to.z, over))
	var began: Vector3 = global_position
	var hit: KinematicCollision3D = move_and_collide(next - began)
	if hit != null:
		move_and_collide(hit.get_remainder().slide(hit.get_normal()))
	velocity = (global_position - began) / delta
	_climb_stuck = _climb_stuck + 1 if global_position.distance_to(next) > 0.15 else 0
	if _climb_stuck > 5:
		_drop_from_climb()
	elif done >= 1.0:
		var way: Vector2 = MoveMath.flat(to - _climb_from).normalized()
		velocity = MoveMath.upright(way * (_climb_exit if intent.move.y > 0.3 else 0.0))
		_ledge = null
		_air_dodge = true
		_floor_normal = Vector3.UP
		apply_floor_snap()
		state = State.GROUND


func _drop_from_climb() -> void:
	_ledge = null
	velocity = Vector3.ZERO
	_since_ground = INF
	state = State.AIR


func _move_on_ground(delta: float) -> void:
	var grounded: bool = is_on_floor()
	var from: Vector3 = global_position
	if grounded:
		_climb_step(delta)
	var before: Vector3 = velocity
	move_and_slide()
	_push(before, delta)
	velocity.y = 0.0
	if grounded and not is_on_floor() and before.length() > 0.1:
		# Balancing on the very last millimetres of an edge, the engine finds no clear floor and lets go. A little
		# further on there is one, or the edge was really the last.
		for _i: int in 3:
			move_and_collide(before.normalized() * 0.015)
			apply_floor_snap()
			if is_on_floor():
				break
	if not is_on_floor():
		return
	if grounded:
		var moved: Vector3 = global_position - from - get_platform_velocity() * delta
		var height: float = MoveMath.step_in(moved, _floor_normal, get_floor_normal())
		if height != 0.0:
			stepped.emit(height)
	_floor_normal = get_floor_normal()


## A low edge in the way is lifted over before the move, so that it costs no speed. Going down, the floor snap does it.
func _climb_step(delta: float) -> void:
	var across: Vector3 = Vector3(velocity.x, 0.0, velocity.z) * delta
	if across.length() < 0.001:
		return
	var test: PhysicsTestMotionParameters3D = PhysicsTestMotionParameters3D.new()
	var hit: PhysicsTestMotionResult3D = PhysicsTestMotionResult3D.new()
	test.from = global_transform
	test.motion = across
	if not PhysicsServer3D.body_test_motion(get_rid(), test, hit):
		return
	if hit.get_collision_normal().angle_to(Vector3.UP) <= floor_max_angle or hit.get_collider() is RigidBody3D:
		return
	test.motion = Vector3.UP * tuning.step_height
	PhysicsServer3D.body_test_motion(get_rid(), test, hit)
	var lift: float = hit.get_travel().y
	if lift < 0.02:
		return
	test.from.origin.y += lift
	test.motion = across.normalized() * maxf(across.length(), 0.02)
	PhysicsServer3D.body_test_motion(get_rid(), test, hit)
	if hit.get_travel().length() < 0.01:
		return
	test.from.origin += hit.get_travel()
	test.motion = Vector3.DOWN * lift
	if not PhysicsServer3D.body_test_motion(get_rid(), test, hit):
		return
	# With only the rim over the edge the test sinks in a little, so the height comes from the surface itself.
	var surface: float = _floor_height(hit.get_collision_point(), across.normalized())
	if is_nan(surface):
		return
	var rise: float = minf(surface + safe_margin - global_position.y, lift)
	if rise > 0.01:
		global_position.y += rise


## The edge that was touched has no clear normal, so the surface just behind it is asked. NAN if nobody can stand there.
func _floor_height(point: Vector3, direction: Vector3) -> float:
	var above: Vector3 = point + direction * 0.02 + Vector3.UP * 0.1
	var ray: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(above, above + Vector3.DOWN * 0.2, collision_mask, [get_rid()])
	var found: Dictionary = get_world_3d().direct_space_state.intersect_ray(ray)
	if found.is_empty():
		return NAN
	var normal: Vector3 = found["normal"]
	var at: Vector3 = found["position"]
	return at.y if normal.angle_to(Vector3.UP) <= floor_max_angle else NAN


## Loose things are shoved aside with limited strength, and carry the weight of whoever stands on them.
func _push(before: Vector3, delta: float) -> void:
	for i: int in get_slide_collision_count():
		var hit: KinematicCollision3D = get_slide_collision(i)
		var body: RigidBody3D = hit.get_collider() as RigidBody3D
		if body == null or body.freeze:
			continue
		var at: Vector3 = hit.get_position() - body.global_position
		if hit.get_normal().y > 0.7:
			body.apply_impulse(Vector3.DOWN * tuning.mass * 9.8 * delta, at)
			continue
		var way: Vector3 = -hit.get_normal()
		way.y = 0.0
		way = way.normalized()
		var closing: float = before.dot(way) - body.linear_velocity.dot(way)
		if closing <= 0.0:
			continue
		var impulse: float = minf(closing * body.mass, tuning.push_force * delta + tuning.impact_share * tuning.mass * closing)
		body.apply_impulse(way * impulse, at)
		# The engine stopped the player as if at a wall. What gives way only slows down to its own speed.
		var pace: float = maxf(0.0, body.linear_velocity.dot(way))
		velocity += way * maxf(0.0, minf(pace, before.dot(way)) - velocity.dot(way))


func _heading() -> Vector2:
	return MoveMath.heading(intent.move, yaw)


func _wanted() -> Vector2:
	var fastest: float = tuning.walk_speed
	if crouched:
		fastest = tuning.crouch_speed
	elif sprinting:
		fastest = tuning.sprint_speed
	return _heading() * fastest * MoveMath.share(intent.move, tuning.strafe_share, tuning.backward_share)


## Standing up waits until there is room for it.
func _set_crouched(on: bool) -> void:
	if not on and not _headroom():
		return
	crouched = on
	_cylinder.height = tuning.crouch_height if on else tuning.stand_height
	shape.position.y = _cylinder.height * 0.5


func _headroom() -> bool:
	return not crouched or not test_move(global_transform, Vector3.UP * (tuning.stand_height - tuning.crouch_height))
