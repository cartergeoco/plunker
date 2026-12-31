class_name Mortar
extends Node3D
## The mortar on the dock: turns to the aim, leans back while it is charged and kicks when it fires.

const MODEL: PackedScene = preload("res://assets/models/mortar.glb")

@export var smoke: CPUParticles3D

var yaw: float = 0.0
var charge: float = 0.0
var _barrel: Node3D
var _barrel_rest: Vector3
var _kick: float = 0.0


func _ready() -> void:
	var model: Node3D = MODEL.instantiate()
	add_child(model)
	_barrel = model.find_child("Barrel", true, false) as Node3D
	_barrel_rest = _barrel.position


func _process(delta: float) -> void:
	_kick = lerpf(_kick, 0.0, 1.0 - exp(-7.0 * delta))
	rotation.y = -yaw
	_barrel.rotation.x = Tuning.ELEVATION + 0.05 * charge + 0.1 * _kick
	# A tense shiver near the full charge.
	var shiver: float = 0.004 * maxf(0.0, charge - 0.7) / 0.3 * sin(Time.get_ticks_msec() * 0.09)
	_barrel.position = _barrel_rest + _barrel.basis * Vector3(shiver, 0.0, 0.1 * charge * 0.5 + 0.16 * _kick)


func fire() -> void:
	_kick = 1.0
	charge = 0.0
	smoke.global_position = Ballistics.muzzle(yaw)
	smoke.direction = smoke.global_basis.inverse() * Ballistics.direction(yaw)
	smoke.restart()
