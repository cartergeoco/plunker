class_name PlayerBody
extends Node3D
## The body that the player sees when looking down, and that throws the shadow. The origin is on the ground below the
## eyes, ahead is -Z. PlayerView loads it and calls set_motion() once per physics tick.

const LOOPS: Array[StringName] = [&"idle", &"walk", &"walk_back", &"walk_left", &"walk_right", &"sprint", &"crouch", &"crouch_walk",
		&"crouch_back", &"crouch_left", &"crouch_right", &"air", &"slide"]
## Steps and small ledges take the feet off the ground for a moment, which is not a jump yet.
const AIR_AFTER: float = 0.07

## Hides the head and the arms from the camera, which sits in the head and has arms of its own. Their shadow stays.
@export var first_person: bool = true:
	set(value):
		first_person = value
		if is_node_ready():
			_show_parts()

var _rig: CharacterRig
var _tree: AnimationTree
var _velocity: Vector3 = Vector3.ZERO
var _on_floor: bool = true
var _crouching: bool = false
var _off_floor_for: float = 0.0
var _stand: Vector2 = Vector2.ZERO
var _crouch: Vector2 = Vector2.ZERO
var _crouched: float = 0.0
var _slide: float = 0.0
var _air: float = 0.0


func _ready() -> void:
	_rig = CharacterRig.new($Model, LOOPS)
	_tree = _rig.play_tree(_mix())
	_show_parts()


## local_velocity: metres per second as the body sees it, x to the right and -z ahead.
func set_motion(local_velocity: Vector3, on_floor: bool, crouching: bool) -> void:
	_velocity = local_velocity
	_on_floor = on_floor
	_crouching = crouching


func _process(delta: float) -> void:
	_off_floor_for = 0.0 if _on_floor else _off_floor_for + delta
	var sliding: bool = Gait.sliding(_velocity, _on_floor, _crouching)
	var quick: float = CharacterRig.ease_in(14.0, delta)
	_stand = _stand.lerp(Gait.stand_mix(_velocity), quick)
	_crouch = _crouch.lerp(Gait.crouch_mix(_velocity), quick)
	_crouched = lerpf(_crouched, 1.0 if _crouching else 0.0, quick)
	_slide = lerpf(_slide, 1.0 if sliding else 0.0, quick)
	_air = lerpf(_air, 1.0 if _off_floor_for > AIR_AFTER else 0.0, CharacterRig.ease_in(10.0, delta))
	_tree[&"parameters/stand/blend_position"] = _stand
	_tree[&"parameters/crouch/blend_position"] = _crouch
	_tree[&"parameters/stand_pace/scale"] = Gait.stand_pace(Vector2(_velocity.x, _velocity.z).length())
	_tree[&"parameters/crouch_pace/scale"] = Gait.crouch_pace()
	_tree[&"parameters/crouched/blend_amount"] = _crouched
	_tree[&"parameters/slide_in/blend_amount"] = _slide
	_tree[&"parameters/air_in/blend_amount"] = _air


func _mix() -> AnimationNodeBlendTree:
	var tree: AnimationNodeBlendTree = AnimationNodeBlendTree.new()
	tree.add_node(&"stand", CharacterRig.directions({&"idle": Vector2.ZERO, &"walk": Vector2(0, 1), &"walk_back": Vector2(0, -1),
			&"walk_left": Vector2(-1, 0), &"walk_right": Vector2(1, 0), &"sprint": Vector2(0, 2)}))
	tree.add_node(&"crouch", CharacterRig.directions({&"crouch": Vector2.ZERO, &"crouch_walk": Vector2(0, 1), &"crouch_back": Vector2(0, -1),
			&"crouch_left": Vector2(-1, 0), &"crouch_right": Vector2(1, 0)}))
	tree.add_node(&"slide", CharacterRig.clip(&"slide"))
	tree.add_node(&"air", CharacterRig.clip(&"air"))
	tree.add_node(&"stand_pace", AnimationNodeTimeScale.new())
	tree.add_node(&"crouch_pace", AnimationNodeTimeScale.new())
	for name: StringName in [&"crouched", &"slide_in", &"air_in"]:
		tree.add_node(name, AnimationNodeBlend2.new())
	tree.connect_node(&"stand_pace", 0, &"stand")
	tree.connect_node(&"crouch_pace", 0, &"crouch")
	tree.connect_node(&"crouched", 0, &"stand_pace")
	tree.connect_node(&"crouched", 1, &"crouch_pace")
	tree.connect_node(&"slide_in", 0, &"crouched")
	tree.connect_node(&"slide_in", 1, &"slide")
	tree.connect_node(&"air_in", 0, &"slide_in")
	tree.connect_node(&"air_in", 1, &"air")
	tree.connect_node(&"output", 0, &"air_in")
	return tree


func _show_parts() -> void:
	for mesh: MeshInstance3D in _rig.meshes():
		var hidden: bool = first_person and mesh.name != &"Body"
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if hidden else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
