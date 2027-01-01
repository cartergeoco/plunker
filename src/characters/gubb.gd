class_name Gubb
extends StaticBody3D
## Gubb, the swamp plumber. Stands about, looks at whoever comes near, waves once and mumbles something.
## The origin is on the ground between his boots, ahead is -Z.

signal greeted

const LOOPS: Array[StringName] = [&"idle", &"talk"]
const BLEND: float = 0.35
const NOTICES_AT: float = 9.0
const GREETS_AT: float = 4.0
## Whoever has been further away than this is greeted again.
const FORGETS_AT: float = 14.0
const MUMBLES_FOR: float = 4.0

## Whom he looks at. Without it, the camera.
@export var watched: Node3D

var _rig: CharacterRig
var _gaze: Gaze = Gaze.new()
var _has_greeted: bool = false
var _talks_for: float = 0.0


func _ready() -> void:
	_rig = CharacterRig.new($Model, LOOPS)
	_rig.skeleton.add_child(_gaze)
	_rig.animations.animation_finished.connect(_on_animation_finished)
	_rig.animations.play(&"idle")
	_hang_light()


func _physics_process(delta: float) -> void:
	var other: Node3D = watched if is_instance_valid(watched) else get_viewport().get_camera_3d()
	if other:
		var away: float = global_position.distance_to(other.global_position)
		_gaze.target = other.global_position
		_gaze.watching = away < NOTICES_AT
		if away > FORGETS_AT:
			_has_greeted = false
		elif away < GREETS_AT and not _has_greeted:
			greet()
	else:
		_gaze.watching = false
	if _talks_for > 0.0:
		_talks_for -= delta
		if _talks_for <= 0.0:
			_rig.animations.play(&"idle", BLEND)


func greet() -> void:
	_has_greeted = true
	_talks_for = 0.0
	_rig.animations.play(&"greet", BLEND)
	greeted.emit()


## Moves his mouth and his right hand for this many seconds.
func talk(seconds: float) -> void:
	_talks_for = maxf(seconds, 0.01)
	_rig.animations.play(&"talk", BLEND)


func is_talking() -> bool:
	return _talks_for > 0.0


func _on_animation_finished(clip: StringName) -> void:
	if clip == &"greet":
		talk(MUMBLES_FOR)


## The lamp on his forehead lights up his face a little.
func _hang_light() -> void:
	var hook: BoneAttachment3D = BoneAttachment3D.new()
	hook.bone_name = "lure3"
	_rig.skeleton.add_child(hook)
	var lamp: OmniLight3D = OmniLight3D.new()
	lamp.light_color = Color(1.0, 0.82, 0.48)
	lamp.light_energy = 0.5
	lamp.omni_range = 1.4
	lamp.position = Vector3(0.0, 0.10, 0.0)
	hook.add_child(lamp)
