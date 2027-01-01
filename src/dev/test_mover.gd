class_name TestMover
extends AnimatableBody3D
## A platform that goes back and forth, slowing down at both ends.

@export var size: Vector3 = Vector3(3.0, 0.4, 3.0)
@export var tint: Color = Color(0.85, 0.6, 0.25)
@export var travel: Vector3 = Vector3(8.0, 0.0, 0.0)
@export var seconds: float = 6.0

var _start: Vector3
var _time: float = 0.0


func _ready() -> void:
	TestBlock.dress(self, size, tint)
	_start = position


func _physics_process(delta: float) -> void:
	_time = fmod(_time + delta, seconds)
	position = _start + travel * (0.5 - 0.5 * cos(TAU * _time / seconds))
