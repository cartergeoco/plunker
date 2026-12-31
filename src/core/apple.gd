class_name Apple
extends RefCounted
## An apple in the air.

var at: Vector3
var velocity: Vector3
## It has already touched a rim or a duck, so a duck cannot be hit twice by it.
var hit_duck: bool = false
## It came off a rim, which makes a catch worth a cheer.
var bounced: bool = false


func _init(from: Vector3, thrown: Vector3) -> void:
	at = from
	velocity = thrown
