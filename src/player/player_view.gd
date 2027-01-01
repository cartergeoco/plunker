class_name PlayerView
extends Node3D
## The eyes of the player, and the hands and the body hanging on them. Nothing in here changes where the player goes.
##
## The body moves in fixed steps. This node is placed anew for every picture between two of them, and turns with the
## mouse directly, so that looking around never waits for a step.

## A foot touches the ground, just when the head is lowest.
signal foot_down(left: bool)

const ARMS: String = "res://scenes/characters/player_arms.tscn"
const BODY: String = "res://scenes/characters/player_body.tscn"

const EYE_FREQUENCY: float = 3.4
const STEP_SOFTNESS: float = 16.0
const FOV_SPRINT: float = 6.0
const FOV_SLIDE: float = 8.0
const FOV_DODGE: float = 5.0
const NEAREST_CEILING: float = 0.08

## Metres of one step while walking and while sprinting.
const STRIDE_WALK: float = 2.1
const STRIDE_SPRINT: float = 2.75
const BOB_EYES: Vector2 = Vector2(0.016, 0.026)
const BOB_HANDS: Vector2 = Vector2(0.011, 0.013)

const ROLL_STRAFE: float = 1.3
const ROLL_SLIDE: float = 3.5
const ROLL_DODGE: float = 2.6

const SWAY_LAG: float = 0.035
const SWAY_MOST: float = 0.09

@export var player: Player
@export var camera: Camera3D
@export var hands: Node3D
@export var body: Node3D

var fov: float = 68.0
## 0 keeps the picture as calm as possible, for those who get sick of a moving one.
var motion: float = 1.0

var _eyes: Spring = Spring.new(EYE_FREQUENCY, 1.0)
var _dip: Spring = Spring.new(2.6, 0.72)
var _roll: Spring = Spring.new(2.8, 0.85)
var _widen: Spring = Spring.new(2.2, 1.0)
var _lag_yaw: Spring = Spring.new(3.2, 0.7)
var _lag_pitch: Spring = Spring.new(3.2, 0.7)
var _hands_side: Spring = Spring.new(2.4, 0.8)
var _hands_height: Spring = Spring.new(2.6, 0.7)
var _hands_back: Spring = Spring.new(2.4, 0.8)
var _hands_tilt: Spring = Spring.new(2.6, 0.75)
var _step_now: float = 0.0
var _step_last: float = 0.0
var _step_before: float = 0.0
var _stride: float = 0.0
var _bob: float = 0.0
var _last_yaw: float = 0.0
var _last_pitch: float = 0.0
var _dressed: Array[Node] = []


func _ready() -> void:
	# After the controls, so that this picture already shows where the stick points.
	process_priority = 10
	player.stepped.connect(func(height: float) -> void: _step_now -= height)
	player.jumped.connect(func() -> void: _dip.kick(-0.35))
	player.landed.connect(func(speed: float) -> void: _dip.kick(-clampf(speed * 0.13, 0.0, 2.6)))
	player.dodged.connect(_on_dodged)
	player.climb_began.connect(func(height: float) -> void: _dip.kick(-0.5 * height))
	player.respawned.connect(settle)
	_dress(ARMS, hands)
	_dress(BODY, body)
	settle()


func _physics_process(delta: float) -> void:
	# The player has already moved in this tick and reported its step, so the value to blend from is the one of the tick before.
	_step_before = _step_last
	_step_now *= exp(-STEP_SOFTNESS * delta)
	_step_last = _step_now
	for part: Node in _dressed:
		part.call(&"set_motion", player.local_velocity(), player.on_ground(), player.crouched)


func _process(delta: float) -> void:
	var feet: Vector3 = player.get_global_transform_interpolated().origin
	var local: Vector3 = player.local_velocity()
	var sliding: bool = player.state == Player.State.SLIDE
	var tuning: PlayerTuning = player.tuning

	var eyes: float = _eyes.step(tuning.crouch_eyes if player.crouched else tuning.stand_eyes, delta)
	var step: float = lerpf(_step_before, _step_now, Engine.get_physics_interpolation_fraction())
	var dip: float = _dip.step(0.0, delta) * motion

	var share: float = player.speed() / tuning.sprint_speed
	var walking: bool = player.on_ground() and not sliding and player.state != Player.State.DODGE
	_bob = lerpf(_bob, minf(share, 1.0) if walking else 0.0, 1.0 - exp(-9.0 * delta))
	if walking:
		var stride: float = lerpf(STRIDE_WALK, STRIDE_SPRINT, clampf(inverse_lerp(tuning.walk_speed, tuning.sprint_speed, player.speed()), 0.0, 1.0))
		var before: float = _stride
		_stride += player.speed() / stride * delta
		if before < 0.5 and _stride >= 0.5:
			foot_down.emit(false)
		elif before < 1.5 and _stride >= 1.5:
			foot_down.emit(true)
		_stride = fposmod(_stride, 2.0)
	# Two steps are one swing from side to side and back, but the head sinks with each of them.
	var swing: Vector2 = Vector2(sin(PI * _stride), -absf(sin(PI * _stride)) + 0.5) * _bob

	var tilt: float = -clampf(local.x / tuning.walk_speed, -1.0, 1.0) * ROLL_STRAFE
	if sliding:
		tilt = ROLL_SLIDE
	var roll: float = _roll.step(tilt, delta) * motion

	var wide: float = 0.0
	if sliding:
		wide = FOV_SLIDE
	elif player.state == Player.State.DODGE:
		wide = FOV_DODGE
	elif player.sprinting:
		wide = FOV_SPRINT * clampf(inverse_lerp(tuning.walk_speed, tuning.sprint_speed, player.speed()), 0.0, 1.0)
	camera.fov = clampf(fov + _widen.step(wide, delta) * motion, 1.0, 120.0)

	# The eyes never leave the room that the body takes up, or they would see into the ceiling.
	var top: float = (tuning.crouch_height if player.crouched else tuning.stand_height) - NEAREST_CEILING
	var height: float = clampf(eyes + dip + swing.y * BOB_EYES.y * motion, 0.35, maxf(top, eyes))
	var facing: Basis = Basis(Vector3.UP, player.yaw)
	global_transform = Transform3D(facing, feet + Vector3.UP * (height + step) + facing.x * swing.x * BOB_EYES.x * motion)
	camera.rotation = Vector3(player.pitch, 0.0, deg_to_rad(roll))
	body.global_transform = Transform3D(facing, feet + Vector3.UP * step)
	_move_hands(delta, local, swing, sliding)


## The hands trail a little behind the look and the run, which gives them weight.
func _move_hands(delta: float, local: Vector3, swing: Vector2, sliding: bool) -> void:
	var turned: Vector2 = Vector2(angle_difference(_last_yaw, player.yaw), player.pitch - _last_pitch) / maxf(delta, 0.0001)
	_last_yaw = player.yaw
	_last_pitch = player.pitch
	var lag: Vector2 = Vector2(
			_lag_yaw.step(clampf(-turned.x * SWAY_LAG, -SWAY_MOST, SWAY_MOST), delta),
			_lag_pitch.step(clampf(-turned.y * SWAY_LAG, -SWAY_MOST, SWAY_MOST), delta))
	var side: float = _hands_side.step(clampf(-local.x * 0.0035, -0.03, 0.03), delta)
	var back: float = _hands_back.step(clampf(-local.z * 0.003, -0.03, 0.035), delta)
	var low: float = 0.0
	if player.state == Player.State.CLIMB:
		low = -0.12
	elif not player.on_ground():
		low = clampf(-local.y * 0.005, -0.04, 0.05)
	elif sliding:
		low = -0.03
	var height: float = _hands_height.step(low, delta) + _dip.value * 0.18
	var tilt: float = _hands_tilt.step(0.14 if sliding else clampf(-local.x * 0.008, -0.05, 0.05), delta)
	var share: float = lerpf(0.35, 1.0, motion)
	hands.position = Vector3(side + swing.x * BOB_HANDS.x, height + swing.y * BOB_HANDS.y, back) * share
	hands.rotation = Vector3(lag.y, lag.x, tilt) * share


## Comes to rest at once, after a jump to another place.
func settle() -> void:
	_eyes.reset(player.tuning.stand_eyes)
	for spring: Spring in [_dip, _roll, _widen, _lag_yaw, _lag_pitch, _hands_side, _hands_height, _hands_back, _hands_tilt]:
		spring.reset()
	_step_now = 0.0
	_step_last = 0.0
	_step_before = 0.0
	_stride = 0.0
	_bob = 0.0
	_last_yaw = player.yaw
	_last_pitch = player.pitch


func _on_dodged(direction: Vector3) -> void:
	var side: float = direction.dot(Basis(Vector3.UP, player.yaw).x)
	_roll.kick(-side * ROLL_DODGE * 14.0)
	_dip.kick(-0.45)


## The models are made elsewhere. Without them the player is just a pair of eyes.
func _dress(path: String, mount: Node3D) -> void:
	if not ResourceLoader.exists(path):
		return
	var scene: PackedScene = load(path) as PackedScene
	if scene == null:
		return
	var part: Node = scene.instantiate()
	mount.add_child(part)
	if part.has_method(&"set_motion"):
		_dressed.append(part)
