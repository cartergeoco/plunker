class_name CreatureGaze
extends SkeletonModifier3D
## Turns some bones of a creature and its eyes towards something, on top of whatever animation plays. Unlike Gaze it works
## for any number of bones and eyes, because some of our aliens have a neck like a snake and others have none at all.
## No eye is ever still: each one jumps about by itself, and the roaming ones look wherever they like.
## The model looks along its +Z, and the bone of an eye points where that eye looks.

## Further round than this it would have to turn its feet, so it gives up.
const GIVES_UP: float = deg_to_rad(110.0)
## The bones only do this much of the turn, and the eyes do the rest.
const BONES_DO: float = 0.8
## An eye jumps, it does not glide. This is how quickly it gets there, see CharacterRig.ease_in().
const JUMP: float = 50.0
## Roaming eyes may turn this much further than the others.
const ROAMING: float = 1.5


## One eyeball. All angles are to the side and up, seen from where it looks without any animation.
class Eye:
	extends RefCounted
	var bone: int
	var parent: int
	var rest: Transform3D
	var roams: bool
	## A roaming eye that has the target in view just now, and where that was when it last looked there.
	var follows: bool = false
	var seen: Vector2 = Vector2.ZERO
	## How far beside its aim it looks, and for how much longer.
	var beside: Vector2 = Vector2.ZERO
	var wait: float = 0.0
	var now: Vector2 = Vector2.ZERO


var bones: Dictionary[StringName, float] = {}
var eyes: Array[StringName] = []
var roaming_eyes: Array[StringName] = []
var most_turn: float = 1.0
var most_nod: float = 0.4
var most_tilt: float = 0.1
var most_eye: float = 0.35
## In the world. Only used while watching is on.
var target: Vector3 = Vector3.ZERO
var watching: bool = false

var _eyeballs: Array[Eye] = []
var _yaw: float = 0.0
var _pitch: float = 0.0
var _tilt: float = 0.0
var _tilts_to: float = 0.0
var _tilt_wait: float = 0.0
## 1 while it looks at the target, 0 while the animation decides alone.
var _sees: float = 0.0
var _dice: RandomNumberGenerator = RandomNumberGenerator.new()


func _process_modification_with_delta(delta: float) -> void:
	var skeleton: Skeleton3D = get_skeleton()
	if _eyeballs.is_empty():
		_find_eyes(skeleton)
	var there: Vector3 = skeleton.global_transform.affine_inverse() * target
	var yaw: float = 0.0
	var pitch: float = 0.0
	var sees: bool = false
	if watching:
		var way: Vector3 = there - _face(skeleton)
		var to_side: float = atan2(way.x, way.z)
		if absf(to_side) < GIVES_UP and way.length() > 0.1:
			sees = true
			yaw = clampf(to_side * BONES_DO, -most_turn, most_turn)
			pitch = clampf(atan2(way.y, Vector2(way.x, way.z).length()) * BONES_DO, -most_nod, most_nod)
	_sees = lerpf(_sees, 1.0 if sees else 0.0, CharacterRig.ease_in(14.0, delta))
	_yaw = lerpf(_yaw, yaw, CharacterRig.ease_in(5.0, delta))
	_pitch = lerpf(_pitch, pitch, CharacterRig.ease_in(5.0, delta))
	_cock_the_head(delta)
	for bone: StringName in bones:
		_turn(skeleton, skeleton.find_bone(bone), bones[bone])
	# The eyes come after the bones that carry them: they arrive first and settle as the rest follows.
	for eye: Eye in _eyeballs:
		_roll(skeleton, eye, there, delta)


func _find_eyes(skeleton: Skeleton3D) -> void:
	for eye_name: StringName in eyes + roaming_eyes:
		var bone: int = skeleton.find_bone(eye_name)
		if bone < 0:
			continue
		var eye: Eye = Eye.new()
		eye.bone = bone
		eye.parent = skeleton.get_bone_parent(bone)
		eye.rest = skeleton.get_bone_rest(bone)
		eye.roams = eye_name in roaming_eyes
		_eyeballs.append(eye)


func _face(skeleton: Skeleton3D) -> Vector3:
	var middle: Vector3 = Vector3.ZERO
	var count: int = 0
	for eye: Eye in _eyeballs:
		if not eye.roams:
			middle += skeleton.get_bone_global_pose(eye.bone).origin
			count += 1
	return middle / maxf(count, 1.0)


## Now and then it puts its head on one side, as quickly as a bird.
func _cock_the_head(delta: float) -> void:
	_tilt_wait -= delta
	if _tilt_wait <= 0.0:
		_tilt_wait = _dice.randf_range(1.0, 4.5)
		_tilts_to = _dice.randf_range(-most_tilt, most_tilt)
	_tilt = lerpf(_tilt, _tilts_to * _sees, CharacterRig.ease_in(11.0, delta))


## Round the axes of the model, on top of the pose. The children of the bone come along.
func _turn(skeleton: Skeleton3D, bone: int, share: float) -> void:
	if bone < 0:
		return
	var pose: Transform3D = skeleton.get_bone_global_pose(bone)
	var side: Vector3 = Vector3(cos(_yaw), 0.0, -sin(_yaw))
	var ahead: Vector3 = Vector3(sin(_yaw), 0.0, cos(_yaw))
	pose.basis = Basis(ahead, _tilt * share) * Basis(Vector3.UP, _yaw * share) * Basis(side, -_pitch * share) * pose.basis
	skeleton.set_bone_global_pose(bone, pose)


## Turns an eye from where the animation has it to where it wants to look, but never so far that the iris is lost behind the lid.
func _roll(skeleton: Skeleton3D, eye: Eye, there: Vector3, delta: float) -> void:
	var pose: Transform3D = skeleton.get_bone_global_pose(eye.bone)
	var carrier: Transform3D = skeleton.get_bone_global_pose(eye.parent) if eye.parent >= 0 else Transform3D.IDENTITY
	var ahead: Vector3 = (carrier.basis * eye.rest.basis.y).normalized()
	var side: Vector3 = Vector3.UP.cross(ahead).normalized() if absf(ahead.y) < 0.98 else Vector3.RIGHT
	var up: Vector3 = ahead.cross(side)
	var aim: Vector2 = _angles(there - pose.origin, ahead, side, up)
	eye.wait -= delta
	if eye.wait <= 0.0:
		_decide(eye, aim)
	var drawn: Vector2 = _angles(pose.basis.y, ahead, side, up)
	var wanted: Vector2 = drawn
	if not eye.roams:
		wanted = drawn.lerp(aim, _sees)
	elif eye.follows:
		wanted = drawn.lerp(eye.seen, _sees)
	var most: float = most_eye * (ROAMING if eye.roams else 1.0)
	# Also at the end of its reach it goes on trembling.
	wanted = _within(_within(wanted, most * 0.92) + eye.beside, most)
	eye.now = eye.now.lerp(wanted, CharacterRig.ease_in(JUMP, delta))
	var way: Vector3 = (ahead * cos(eye.now.x) + side * sin(eye.now.x)) * cos(eye.now.y) + up * sin(eye.now.y)
	pose.basis = Basis(Quaternion(pose.basis.y.normalized(), way.normalized())) * pose.basis
	skeleton.set_bone_global_pose(eye.bone, pose)


## The next jump of this eye, and how long it rests there.
func _decide(eye: Eye, aim: Vector2) -> void:
	var any_way: Vector2 = Vector2.from_angle(_dice.randf() * TAU)
	if eye.roams:
		eye.follows = _sees > 0.5 and _dice.randf() < 0.45
		eye.seen = aim
		eye.beside = any_way * (deg_to_rad(3.0) if eye.follows else most_eye * ROAMING) * _dice.randf()
		eye.wait = 0.2 + 2.6 * _dice.randf() * _dice.randf()
	elif _dice.randf() < 0.16:
		eye.beside = any_way * _dice.randf_range(0.4, 0.85) * most_eye
		eye.wait = _dice.randf_range(0.1, 0.32)
	else:
		eye.beside = any_way * deg_to_rad(4.0) * _dice.randf()
		eye.wait = _dice.randf_range(0.12, 1.0)


static func _angles(way: Vector3, ahead: Vector3, side: Vector3, up: Vector3) -> Vector2:
	var to: Vector3 = way.normalized()
	return Vector2(atan2(to.dot(side), to.dot(ahead)), asin(clampf(to.dot(up), -1.0, 1.0)))


## The lids leave less room up and down than to the sides.
static func _within(angles: Vector2, most: float) -> Vector2:
	var far: float = Vector2(angles.x, angles.y * 1.35).length()
	return angles if far <= most else angles * (most / far)
