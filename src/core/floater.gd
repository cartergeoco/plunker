class_name Floater
extends RefCounted
## One thing on the pond: a bucket, a pail or the duck.

enum State { SURFACING, AFLOAT, SINKING, GONE }

var kind: FloaterKind
var state: State = State.SURFACING
## x and z on the water.
var at: Vector2
var velocity: Vector2 = Vector2.ZERO
var goal: Vector2
var apples: int = 0
## Seconds in this state.
var age: float = 0.0
## Seconds afloat after which it sinks by itself. 0: it stays.
var stays: float = 0.0


func _init(what: FloaterKind, where: Vector2) -> void:
	kind = what
	at = where
	goal = where


func enter(next: State) -> void:
	state = next
	age = 0.0


## 0 below the surface, 1 afloat. For the view, and for how large its hole in the water is.
func risen() -> float:
	match state:
		State.SURFACING:
			return smoothstep(0.0, 1.0, age / Tuning.SURFACE_SECONDS)
		State.AFLOAT:
			return 1.0
		State.SINKING:
			return 1.0 - smoothstep(0.0, 1.0, age / Tuning.SINK_SECONDS)
	return 0.0
