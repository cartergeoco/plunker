class_name CreatureClubLight
extends OmniLight3D
## A lamp in a club. Two of them take turns: each one flashes on every second beat and fades until the next.

@export var beats_a_minute: float = 120.0
## Which of the two beats is its own, 0 or 1.
@export_range(0, 1) var turn: int = 0
## So much of its light is left just before its next flash.
@export_range(0.0, 1.0) var least: float = 0.15

var _beat: float = 0.0
@onready var _bright: float = light_energy


func _process(delta: float) -> void:
	_beat = fposmod(_beat + delta * beats_a_minute / 60.0, 2.0)
	var since: float = fposmod(_beat - turn, 2.0) * 0.5
	light_energy = _bright * lerpf(1.0, least, since)
