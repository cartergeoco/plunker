class_name Trigger
extends RefCounted
## The hold-and-release of the mortar. The charge rises, falls and rises again while it is held.

var held: bool = false
var charge: float = 0.0
var _held_for: float = 0.0
var _reload: float = 0.0


func ready() -> bool:
	return _reload <= 0.0


func press() -> bool:
	if held or not ready():
		return false
	held = true
	_held_for = 0.0
	charge = 0.0
	return true


## The charge to fire with, or -1 if nothing was held.
func release() -> float:
	if not held:
		return -1.0
	held = false
	_reload = Tuning.RELOAD_SECONDS
	return charge


## Lets go without firing, when the game pauses or the round ends.
func cancel() -> void:
	held = false
	charge = 0.0


func step(delta: float) -> void:
	_reload = maxf(0.0, _reload - delta)
	if held:
		_held_for += delta
		charge = pingpong(_held_for / Tuning.CHARGE_SECONDS, 1.0)
