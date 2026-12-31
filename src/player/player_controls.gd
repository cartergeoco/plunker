class_name PlayerControls
extends Node
## Turns keys, mouse and controller into what the player wants. The mouse looks around at once, not on the next tick.

const MOUSE_TURN: float = 0.0021
const STICK_TURN: Vector2 = Vector2(3.6, 2.4)
## The stick turns gently near the middle and quickly at the edge.
const STICK_CURVE: float = 1.8

@export var player: Player

var sensitivity: float = 1.0
## Off while a page is open.
var active: bool = false:
	set(on):
		active = on
		_sprint_latched = false
		_crouch_latched = false
		if not on:
			player.intent.clear()
var _sprint_latched: bool = false
var _crouch_latched: bool = false


func _unhandled_input(event: InputEvent) -> void:
	if not active:
		return
	var motion: InputEventMouseMotion = event as InputEventMouseMotion
	if motion != null and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		player.look(-motion.screen_relative * MOUSE_TURN * sensitivity)


func _process(delta: float) -> void:
	if not active:
		return
	var stick: Vector2 = Input.get_vector(&"look_left", &"look_right", &"look_up", &"look_down")
	if not stick.is_zero_approx():
		stick *= pow(stick.length(), STICK_CURVE - 1.0)
		player.look(-stick * STICK_TURN * sensitivity * delta)


## Called by Player once per physics tick.
func fill(intent: MoveIntent) -> void:
	if not active:
		return
	intent.move = Input.get_vector(&"move_left", &"move_right", &"move_back", &"move_forward")
	# On a controller sprint and crouch are clicks on the sticks, which nobody wants to hold down.
	if Input.is_action_just_pressed(&"sprint_toggle"):
		_sprint_latched = not _sprint_latched
		_crouch_latched = false
	if intent.move.y <= 0.5:
		_sprint_latched = false
	if Input.is_action_just_pressed(&"crouch_toggle"):
		_crouch_latched = not _crouch_latched
		_sprint_latched = false
	intent.jump = Input.is_action_just_pressed(&"jump")
	if intent.jump:
		_crouch_latched = false
	intent.jump_held = Input.is_action_pressed(&"jump")
	intent.dodge = Input.is_action_just_pressed(&"dodge")
	intent.sprint = _sprint_latched or Input.is_action_pressed(&"sprint")
	intent.crouch = _crouch_latched or Input.is_action_pressed(&"crouch")
