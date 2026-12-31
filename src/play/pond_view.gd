class_name PondView
extends Node3D
## Shows a PondSim: makes a node for everything in it and keeps them in step.

const APPLE: PackedScene = preload("res://assets/models/apple.glb")

@export var water: Water
@export var splashes: Splashes

var _pond: PondSim
var _floaters: Dictionary[Floater, FloaterView] = {}
var _apples: Dictionary[Apple, Node3D] = {}


func show_pond(pond: PondSim) -> void:
	clear()
	_pond = pond
	pond.surfaced.connect(_on_surfaced)
	pond.caught.connect(_on_caught)
	pond.clonked.connect(_on_clonked)
	pond.duck_hit.connect(_on_clonked)
	pond.sinking.connect(_on_sinking)
	pond.gone.connect(_on_gone)
	pond.missed.connect(_on_missed)


func clear() -> void:
	for view: FloaterView in _floaters.values():
		view.queue_free()
	for apple: Node3D in _apples.values():
		apple.queue_free()
	_floaters.clear()
	_apples.clear()
	_pond = null


func _process(_delta: float) -> void:
	var circles: Array[Vector3] = []
	for view: FloaterView in _floaters.values():
		var circle: Vector3 = view.hole()
		if circle.z > 0.0:
			circles.append(circle)
	water.set_holes(circles)


## Call after each step of the simulation.
func follow(delta: float) -> void:
	if _pond == null:
		return
	for apple: Apple in _pond.apples:
		var view: Node3D = _apples.get(apple)
		if view == null:
			view = APPLE.instantiate()
			add_child(view)
			_apples[apple] = view
			view.global_position = apple.at
			view.reset_physics_interpolation()
		# The origin of the model is under the apple, and it should turn about its middle.
		view.rotate(Vector3(0.8, 0.0, 0.6).normalized(), 6.5 * delta)
		view.global_position = apple.at - view.global_basis * (Vector3.UP * Tuning.APPLE_RADIUS)


func _drop_apple(apple: Apple) -> void:
	var view: Node3D = _apples.get(apple)
	if view != null:
		view.queue_free()
		_apples.erase(apple)


func _on_surfaced(floater: Floater) -> void:
	var view: FloaterView = FloaterView.new()
	add_child(view)
	view.show_floater(floater)
	_floaters[floater] = view
	water.ring(floater.at, 0.8)


func _on_caught(floater: Floater, apple: Apple) -> void:
	_drop_apple(apple)
	var view: FloaterView = _floaters[floater]
	view.add_apple(floater.apples - 1)
	view.knock(_side(floater, apple), 1.0)
	water.ring(floater.at, 0.9)
	splashes.burst(Vector3(floater.at.x, floater.kind.rim, floater.at.y), 0.45)


func _on_clonked(floater: Floater, apple: Apple) -> void:
	_floaters[floater].knock(_side(floater, apple), 0.7)
	water.ring(floater.at, 0.6)


func _on_sinking(floater: Floater) -> void:
	water.ring(floater.at, 1.0)


func _on_gone(floater: Floater) -> void:
	water.ring(floater.at, 0.7)
	_floaters[floater].queue_free()
	_floaters.erase(floater)


func _on_missed(apple: Apple, in_water: bool) -> void:
	_drop_apple(apple)
	if in_water:
		water.ring(Vector2(apple.at.x, apple.at.z), 1.0)
		splashes.burst(Vector3(apple.at.x, 0.02, apple.at.z), 1.0)


static func _side(floater: Floater, apple: Apple) -> Vector2:
	return (Vector2(apple.at.x, apple.at.z) - floater.at).limit_length(1.0)
