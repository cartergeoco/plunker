class_name MoveIntent
extends RefCounted
## What somebody wants the body to do. Keys, a controller or a test fill it in, and Player acts on it.

## Right and forward, at most 1 long.
var move: Vector2 = Vector2.ZERO
var sprint: bool = false
var crouch: bool = false
var jump_held: bool = false
## These two are single presses. Player takes them back after acting.
var jump: bool = false
var dodge: bool = false


func clear() -> void:
	move = Vector2.ZERO
	sprint = false
	crouch = false
	jump_held = false
	jump = false
	dodge = false
