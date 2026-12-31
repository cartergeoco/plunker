class_name CameraRig
extends Camera3D
## Stands behind the mortar and looks a little into the aim. On the title page it sways slowly over the pond.

const BEHIND: Vector3 = Vector3(0.0, 4.1, 5.0)
const LOOK_AT: Vector3 = Vector3(0.0, 0.1, -9.5)
const FOLLOW: float = 0.42

var yaw: float = 0.0
var idle: bool = true
var _turn: float = 0.0
var _kick: float = 0.0
var _now: float = 0.0


func _process(delta: float) -> void:
	_now += delta
	var wanted: float = 0.16 * sin(_now * 0.17) if idle else yaw * FOLLOW
	_turn = lerpf(_turn, wanted, 1.0 - exp(-(1.2 if idle else 9.0) * delta))
	_kick = lerpf(_kick, 0.0, 1.0 - exp(-8.0 * delta))
	var turn: Basis = Basis(Vector3.UP, -_turn)
	position = turn * BEHIND
	look_at(turn * LOOK_AT + Vector3.UP * 0.28 * _kick)


func kick(strength: float) -> void:
	_kick = strength
