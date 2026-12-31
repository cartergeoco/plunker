class_name FloaterView
extends Node3D
## Shows one Floater: the model, how it bobs, tips and sinks, and the apples in it.

const MODELS: Dictionary[FloaterKind.Id, PackedScene] = {
	FloaterKind.Id.BUCKET: preload("res://assets/models/bucket.glb"),
	FloaterKind.Id.PAIL: preload("res://assets/models/pail.glb"),
	FloaterKind.Id.GOLD: preload("res://assets/models/gold_pail.glb"),
	FloaterKind.Id.DUCK: preload("res://assets/models/duck.glb"),
}
const APPLE: PackedScene = preload("res://assets/models/apple.glb")
## How deep each model sits in the water. With the height of the model this gives FloaterKind.rim.
const DRAFT: Dictionary[FloaterKind.Id, float] = {
	FloaterKind.Id.BUCKET: 0.30, FloaterKind.Id.PAIL: 0.24, FloaterKind.Id.GOLD: 0.26, FloaterKind.Id.DUCK: 0.12,
}
## Radius of the hole in the water, in the middle of the wall of the bucket.
const HOLE: Dictionary[FloaterKind.Id, float] = {
	FloaterKind.Id.BUCKET: 0.595, FloaterKind.Id.PAIL: 0.4, FloaterKind.Id.GOLD: 0.46, FloaterKind.Id.DUCK: 0.0,
}
const DEEP: float = 1.5
## Where the apples lie, as shares of the radius, and their heights over the floor.
const HEAP: Array[Vector3] = [Vector3(-0.32, 0.0, 0.2), Vector3(0.36, 0.03, 0.12), Vector3(0.0, 0.05, -0.36)]

var floater: Floater
var _model: Node3D
var _phase: float
var _now: float = 0.0
## Tilt of the bucket and how fast it changes: a spring that a hit sets swinging.
var _tilt: Vector2 = Vector2.ZERO
var _tilt_speed: Vector2 = Vector2.ZERO
var _dip: float = 0.0
var _dip_speed: float = 0.0
var _heading: float = 0.0


func show_floater(what: Floater) -> void:
	floater = what
	_phase = fmod(what.at.x * 3.1 + what.at.y * 1.7, TAU)
	_heading = _phase
	_model = MODELS[what.kind.id].instantiate()
	add_child(_model)
	_place(0.0)
	reset_physics_interpolation()


func _physics_process(delta: float) -> void:
	_place(delta)


## Something hit it, from this side and this hard.
func knock(from: Vector2, strength: float) -> void:
	_tilt_speed += from * strength * 3.2
	_dip_speed -= strength * 1.5


func add_apple(index: int) -> void:
	var apple: Node3D = APPLE.instantiate()
	var spot: Vector3 = HEAP[index % HEAP.size()] if floater.kind.capacity > 1 else Vector3.ZERO
	var rest: Vector3 = Vector3(spot.x * floater.kind.radius, 0.1 + spot.y, spot.z * floater.kind.radius)
	apple.rotation = Vector3(0.35 * index, _phase * index, 0.25)
	apple.position = rest + Vector3.UP * (floater.kind.rim + DRAFT[floater.kind.id] - 0.2)
	_model.add_child(apple)
	apple.reset_physics_interpolation()
	var fall: Tween = apple.create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	fall.tween_property(apple, "position", rest, 0.22).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)


## The circle without water: x, z, radius.
func hole() -> Vector3:
	var at: Vector3 = get_global_transform_interpolated().origin
	# Once the rim goes under, the water closes over it.
	var open: float = smoothstep(-DEEP * 0.42, -DEEP * 0.22, at.y + DRAFT[floater.kind.id])
	return Vector3(at.x, at.z, HOLE[floater.kind.id] * open)


func _place(delta: float) -> void:
	_now += delta
	_tilt_speed += (-_tilt * 46.0 - _tilt_speed * 3.4) * delta
	_tilt += _tilt_speed * delta
	_dip_speed += (-_dip * 60.0 - _dip_speed * 4.5) * delta
	_dip = clampf(_dip + _dip_speed * delta, -0.2, 0.2)
	var load_dip: float = -0.025 * floater.apples
	var bob: float = 0.022 * sin(_now * 1.7 + _phase) + 0.012 * sin(_now * 2.9 + _phase * 2.0)
	var risen: float = floater.risen()
	position = Vector3(floater.at.x, -DRAFT[floater.kind.id] - DEEP * (1.0 - risen) + bob + _dip + load_dip, floater.at.y)
	if floater.kind.id == FloaterKind.Id.DUCK:
		if floater.velocity.length() > 0.05:
			_heading = lerp_angle(_heading, atan2(floater.velocity.x, floater.velocity.y), 1.0 - exp(-2.5 * delta))
	else:
		_heading += delta * 0.14
	var sway: Vector2 = _tilt + Vector2(sin(_now * 1.3 + _phase), cos(_now * 1.1 + _phase)) * 0.035
	# A sinking bucket goes down over its side.
	if floater.state == Floater.State.SINKING:
		sway.x += 0.45 * (1.0 - risen)
	basis = Basis(Vector3.RIGHT, sway.y) * Basis(Vector3.BACK, -sway.x) * Basis(Vector3.UP, _heading)
