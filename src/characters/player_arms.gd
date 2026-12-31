class_name PlayerArms
extends Node3D
## The arms that the player sees. The origin is the eye, ahead is -Z. PlayerView loads them, moves them with the look
## and the steps, and calls set_motion() once per physics tick.

const LOOPS: Array[StringName] = [&"idle", &"walk", &"sprint", &"crouch", &"air"]
## The arms are drawn as if they were this much closer, so that they do not poke into walls.
const CLOSER: float = 0.35
## They keep their size on screen, whatever field of view the player likes.
const FIELD_OF_VIEW: float = 68.0
const FIDGET_AFTER: Vector2 = Vector2(9.0, 18.0)

var _tree: AnimationTree
var _velocity: Vector3 = Vector3.ZERO
var _on_floor: bool = true
var _crouching: bool = false
var _run: float = 0.0
var _crouch: float = 0.0
var _air: float = 0.0
var _still_for: float = 0.0
var _fidget_at: float = FIDGET_AFTER.x


func _ready() -> void:
	var rig: CharacterRig = CharacterRig.new($Model, LOOPS)
	for mesh: MeshInstance3D in rig.meshes():
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for surface: int in mesh.mesh.get_surface_count():
			var material: BaseMaterial3D = mesh.mesh.surface_get_material(surface) as BaseMaterial3D
			material.use_z_clip_scale = true
			material.z_clip_scale = CLOSER
			material.use_fov_override = true
			material.fov_override = FIELD_OF_VIEW
	_tree = rig.play_tree(_mix())


## local_velocity: metres per second as the body sees it, x to the right and -z ahead.
func set_motion(local_velocity: Vector3, on_floor: bool, crouching: bool) -> void:
	_velocity = local_velocity
	_on_floor = on_floor
	_crouching = crouching


func _process(delta: float) -> void:
	var speed: float = Vector2(_velocity.x, _velocity.z).length()
	var run: float = speed / Gait.WALK_SPEED
	if speed > Gait.WALK_SPEED:
		run = minf(1.0 + (speed - Gait.WALK_SPEED) / (Gait.SPRINT_SPEED - Gait.WALK_SPEED), 2.0)
	_run = lerpf(_run, run, CharacterRig.ease_in(9.0, delta))
	_crouch = lerpf(_crouch, 1.0 if _crouching else 0.0, CharacterRig.ease_in(9.0, delta))
	_air = lerpf(_air, 0.0 if _on_floor else 1.0, CharacterRig.ease_in(8.0, delta))
	_tree[&"parameters/run/blend_position"] = _run
	_tree[&"parameters/pace/scale"] = Gait.stand_pace(speed)
	_tree[&"parameters/crouch_in/blend_amount"] = _crouch
	_tree[&"parameters/air_in/blend_amount"] = _air
	_fidget(delta, speed)


## Out of boredom the player looks at the gloves now and then, and stops at once when there is something to do.
func _fidget(delta: float, speed: float) -> void:
	if speed > 0.2 or not _on_floor or _crouching:
		_still_for = 0.0
		if _tree[&"parameters/fidget/active"]:
			_tree[&"parameters/fidget/request"] = AnimationNodeOneShot.ONE_SHOT_REQUEST_FADE_OUT
		return
	_still_for += delta
	if _still_for > _fidget_at:
		_still_for = 0.0
		_fidget_at = randf_range(FIDGET_AFTER.x, FIDGET_AFTER.y)
		_tree[&"parameters/fidget/request"] = AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE


func _mix() -> AnimationNodeBlendTree:
	var run: AnimationNodeBlendSpace1D = AnimationNodeBlendSpace1D.new()
	run.min_space = 0.0
	run.max_space = 2.0
	run.sync_mode = AnimationNodeBlendSpace1D.SYNC_MODE_INDEPENDENT
	run.add_blend_point(CharacterRig.clip(&"idle"), 0.0, -1, &"idle")
	run.add_blend_point(CharacterRig.clip(&"walk"), 1.0, -1, &"walk")
	run.add_blend_point(CharacterRig.clip(&"sprint"), 2.0, -1, &"sprint")
	var fidget: AnimationNodeOneShot = AnimationNodeOneShot.new()
	fidget.fadein_time = 0.2
	fidget.fadeout_time = 0.2
	var tree: AnimationNodeBlendTree = AnimationNodeBlendTree.new()
	tree.add_node(&"run", run)
	tree.add_node(&"pace", AnimationNodeTimeScale.new())
	tree.add_node(&"crouch", CharacterRig.clip(&"crouch"))
	tree.add_node(&"air", CharacterRig.clip(&"air"))
	tree.add_node(&"look_at_glove", CharacterRig.clip(&"fidget"))
	tree.add_node(&"crouch_in", AnimationNodeBlend2.new())
	tree.add_node(&"air_in", AnimationNodeBlend2.new())
	tree.add_node(&"fidget", fidget)
	tree.connect_node(&"pace", 0, &"run")
	tree.connect_node(&"crouch_in", 0, &"pace")
	tree.connect_node(&"crouch_in", 1, &"crouch")
	tree.connect_node(&"air_in", 0, &"crouch_in")
	tree.connect_node(&"air_in", 1, &"air")
	tree.connect_node(&"fidget", 0, &"air_in")
	tree.connect_node(&"fidget", 1, &"look_at_glove")
	tree.connect_node(&"output", 0, &"fidget")
	return tree
