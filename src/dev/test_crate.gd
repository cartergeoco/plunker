class_name TestCrate
extends RigidBody3D
## A loose box to run into, stand on and shove around.

@export var size: Vector3 = Vector3.ONE
@export var tint: Color = Color(0.75, 0.38, 0.3)

var _start: Transform3D


func _ready() -> void:
	TestBlock.dress(self, size, tint)
	_start = global_transform


func put_back() -> void:
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	global_transform = _start
	reset_physics_interpolation()
	sleeping = false
