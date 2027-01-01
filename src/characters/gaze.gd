class_name Gaze
extends SkeletonModifier3D
## Turns the neck, the head and the eyes of a character towards something, on top of whatever animation plays.
## The bones are called neck, head, eye.R and eye.L, and the model looks along its +Z.

const NECK_SHARE: float = 0.35
const MOST_HEAD_YAW: float = deg_to_rad(62.0)
const MOST_HEAD_PITCH: float = deg_to_rad(26.0)
const MOST_EYE: float = deg_to_rad(20.0)
## The head only does this much of the turn, and the eyes do the rest.
const HEAD_DOES: float = 0.8
## Further round than this he would have to turn his feet, so he gives up.
const GIVES_UP: float = deg_to_rad(105.0)

## In the world. Only used while watching is on.
var target: Vector3 = Vector3.ZERO
var watching: bool = false

var _yaw: float = 0.0
var _pitch: float = 0.0
var _eyes: Vector2 = Vector2.ZERO


func _process_modification_with_delta(delta: float) -> void:
	var skeleton: Skeleton3D = get_skeleton()
	var neck: int = skeleton.find_bone("neck")
	var head: int = skeleton.find_bone("head")
	var yaw: float = 0.0
	var pitch: float = 0.0
	var eyes: Vector2 = Vector2.ZERO
	if watching:
		var face: Vector3 = (skeleton.get_bone_global_pose(skeleton.find_bone("eye.R")).origin
				+ skeleton.get_bone_global_pose(skeleton.find_bone("eye.L")).origin) * 0.5
		var way: Vector3 = skeleton.global_transform.affine_inverse() * target - face
		var to_side: float = atan2(way.x, way.z)
		if absf(to_side) < GIVES_UP and way.length() > 0.1:
			var up: float = atan2(way.y, Vector2(way.x, way.z).length())
			yaw = clampf(to_side * HEAD_DOES, -MOST_HEAD_YAW, MOST_HEAD_YAW)
			pitch = clampf(up * HEAD_DOES, -MOST_HEAD_PITCH, MOST_HEAD_PITCH)
			# What the head has not reached yet, so the eyes arrive first and settle as the head follows.
			eyes = Vector2(clampf(to_side - _yaw, -MOST_EYE, MOST_EYE), clampf(up - _pitch, -MOST_EYE, MOST_EYE))
	_yaw = lerpf(_yaw, yaw, CharacterRig.ease_in(5.0, delta))
	_pitch = lerpf(_pitch, pitch, CharacterRig.ease_in(5.0, delta))
	_eyes = _eyes.lerp(eyes, CharacterRig.ease_in(18.0, delta))
	_turn(skeleton, neck, _yaw * NECK_SHARE, _pitch * NECK_SHARE)
	_turn(skeleton, head, _yaw * (1.0 - NECK_SHARE), _pitch * (1.0 - NECK_SHARE))
	for eye: String in ["eye.R", "eye.L"]:
		_turn(skeleton, skeleton.find_bone(eye), _eyes.x, _eyes.y)


## Round the axes of the model, on top of the pose. The children of the bone come along.
func _turn(skeleton: Skeleton3D, bone: int, yaw: float, pitch: float) -> void:
	var pose: Transform3D = skeleton.get_bone_global_pose(bone)
	var side: Vector3 = Vector3(cos(_yaw), 0.0, -sin(_yaw))
	pose.basis = Basis(Vector3.UP, yaw) * Basis(side, -pitch) * pose.basis
	skeleton.set_bone_global_pose(bone, pose)
