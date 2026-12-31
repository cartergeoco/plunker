class_name Spring
extends RefCounted
## A damped spring, for everything that gives way and comes back. It moves the same at any frame rate.

const LONGEST_STEP: float = 1.0 / 240.0

var value: float = 0.0
var speed: float = 0.0
var _stiffness: float
var _drag: float


## Swings per second, and how much of the swinging is damped: 1 comes back without passing the middle.
func _init(frequency: float, damping: float) -> void:
	var omega: float = TAU * frequency
	_stiffness = omega * omega
	_drag = 2.0 * damping * omega


func step(target: float, delta: float) -> float:
	# After a hitch the spring has long come to rest.
	var steps: int = ceili(minf(delta, 0.5) / LONGEST_STEP)
	var part: float = minf(delta, 0.5) / maxi(steps, 1)
	for _i: int in steps:
		speed += (_stiffness * (target - value) - _drag * speed) * part
		value += speed * part
	return value


func kick(by: float) -> void:
	speed += by


func reset(to: float = 0.0) -> void:
	value = to
	speed = 0.0
