class_name Creature
extends CharacterBody3D
## One of our aliens: stands about, turns to whoever comes near, greets once, talks, strolls around and has one trick.
## Put its scene from scenes/creatures into a level. The origin is on the ground, ahead is -Z.

signal greeted
signal trick_began
## Its trick is over, or something else has cut it short.
signal trick_done

const LOOPS: Array[StringName] = [&"idle", &"talk", &"walk"]
const ONCE: Array[StringName] = [&"greet", &"hit", &"trick"]
const BLEND: float = 0.3
## The same blow under a second name: a clip can only be mixed into another one, and a second blow comes before the first is over.
const HIT_AGAIN: StringName = &"hit_again"
## Radians a second: into the direction of a walk, and on the spot.
const TURN: float = 3.5
const TURN_ON_THE_SPOT: float = 1.5
## Whoever stands further round than this for so many seconds makes it turn its whole body, until they are nearly straight ahead.
const TOO_FAR_ROUND: float = deg_to_rad(50.0)
const NOTICES_AFTER: float = 0.5
const STRAIGHT_AHEAD: float = deg_to_rad(8.0)
## It greets straight to the face, so it first turns until whoever it greets is this nearly ahead.
const GREETS_WITHIN: float = deg_to_rad(25.0)
## How close it comes to its leader.
const KEEPS_OFF: float = 1.9
## Further away than it wanted to be by this much, it sets off again.
const LETS_GO: float = 0.8
## Pushed against something or somebody for so many seconds, it has arrived.
const GIVES_UP_AFTER: float = 0.5
## Slower than this, in metres a second, nobody lifts a foot.
const STANDS: float = 0.1

@export_group("Who it is")
@export var title: String = ""
@export var species: String = ""
@export var world: String = ""
@export_multiline var about: String = ""

@export_group("Looking")
## Whom it looks at. Without it, the camera.
@export var watched: Node3D
@export var notices_at: float = 9.0
@export var greets_at: float = 4.0
## Whoever has been further away than this is greeted again.
@export var forgets_at: float = 14.0
## Which bones turn towards somebody, and how much of the turn each of them does. One behind the other they make about 1.
@export var turning_bones: Dictionary[StringName, float] = {&"neck": 0.35, &"head": 0.65}
## These look at whoever it has noticed.
@export var eye_bones: Array[StringName] = [&"eye.R", &"eye.L"]
## These look about by themselves, and now and then at whoever it has noticed.
@export var roaming_eyes: Array[StringName] = []
@export_range(0.0, 90.0) var most_turn: float = 60.0
@export_range(0.0, 60.0) var most_nod: float = 24.0
@export_range(0.0, 30.0) var most_tilt: float = 7.0
@export_range(0.0, 45.0) var most_eye: float = 20.0

@export_group("Moving")
## Metres that one round of the walk clip covers.
@export var stride: float = 0.8
## How far it strolls away from where it was put. 0 stays there.
@export var strolls: float = 0.0
@export var pace: float = 0.8
## After greeting it talks for so long.
@export var mumbles_for: float = 4.0

@export_group("Carrying")
## Lights and other nodes of its scene that go along with a bone.
@export var carried: Dictionary[NodePath, StringName] = {}

## Walks after this one until it is taken away again.
var leader: Node3D:
	set(value):
		leader = value
		_talks_for = 0.0
		_near_enough = KEEPS_OFF
		if is_inside_tree():
			_home = global_position
var _rig: CharacterRig
var _gaze: CreatureGaze
var _home: Vector3
## Whoever adds it to a level often gives it its place a line later, so home is where its first step finds it.
var _has_home: bool = false
var _goal: Vector3
var _walking: bool = false
var _rests: float = 2.0
## How far away from its leader it stays. More than KEEPS_OFF where others are in the way.
var _near_enough: float = KEEPS_OFF
var _stuck_for: float = 0.0
## The yaw at which it would look straight at whoever it has noticed, and for how long they have been too far round.
var _faces: float = 0.0
var _behind_for: float = 0.0
var _turns_round: bool = false
var _has_greeted: bool = false
var _talks_for: float = 0.0
## The clip out of ONCE that plays just now.
var _performs: StringName = &""
var _dice: RandomNumberGenerator = RandomNumberGenerator.new()


func _enter_tree() -> void:
	_has_home = false


func _ready() -> void:
	# A slim capsule meets the edge of a low step at a steep angle. With less than this it would be a wall.
	floor_max_angle = deg_to_rad(60.0)
	floor_snap_length = 0.2
	_rig = CharacterRig.new($Model, LOOPS)
	var clips: AnimationLibrary = _rig.animations.get_animation_library(&"")
	if not clips.has_animation(HIT_AGAIN):
		clips.add_animation(HIT_AGAIN, clips.get_animation(&"hit"))
	_gaze = CreatureGaze.new()
	_gaze.bones = turning_bones
	_gaze.eyes = eye_bones
	_gaze.roaming_eyes = roaming_eyes
	_gaze.most_turn = deg_to_rad(most_turn)
	_gaze.most_nod = deg_to_rad(most_nod)
	_gaze.most_tilt = deg_to_rad(most_tilt)
	_gaze.most_eye = deg_to_rad(most_eye)
	_rig.skeleton.add_child(_gaze)
	_rig.animations.animation_finished.connect(_on_animation_finished)
	for path: NodePath in carried:
		_hang(get_node(path) as Node3D, carried[path])
	_rig.animations.play(&"idle")
	# So that three of a kind do not breathe in step.
	_rig.animations.seek(_dice.randf() * _rig.animations.current_animation_length, true)


func _physics_process(delta: float) -> void:
	if not _has_home:
		_has_home = true
		_home = global_position
		_goal = _home
	_look_around(delta)
	# What it says waits until a greeting, a blow or its trick is over.
	if _talks_for > 0.0 and _performs == &"":
		_talks_for -= delta
		if _talks_for <= 0.0:
			_play(&"idle")
	_choose_goal(delta)
	_go(delta)


func greet() -> void:
	_has_greeted = true
	_perform(&"greet")
	greeted.emit()


## Stops and moves its mouth for this many seconds. After that it goes on with whatever it did.
func talk(seconds: float) -> void:
	if not is_node_ready():
		await ready
	_talks_for = maxf(seconds, 0.01)
	_walking = false
	if _performs == &"":
		_play(&"talk")


func is_talking() -> bool:
	return _talks_for > 0.0


## Somebody or something hit it.
func hit() -> void:
	_perform(&"hit")


## The one thing that only this alien does.
func trick() -> void:
	_perform(&"trick")


func _look_around(delta: float) -> void:
	var other: Node3D = watched if is_instance_valid(watched) else get_viewport().get_camera_3d()
	if other == null:
		_gaze.watching = false
		return
	var way: Vector3 = other.global_position - global_position
	var away: float = way.length()
	_gaze.target = other.global_position
	# A trick and a blow have a look of their own.
	_gaze.watching = away < notices_at and _performs != &"trick" and _performs != &"hit"
	_faces = atan2(-way.x, -way.z)
	var round_by: float = absf(angle_difference(global_rotation.y, _faces))
	var wants_to_greet: bool = away < greets_at and not _has_greeted
	_behind_for = _behind_for + delta if _gaze.watching and round_by > (GREETS_WITHIN if wants_to_greet else TOO_FAR_ROUND) else 0.0
	# Whoever stands on its head is neither ahead nor behind.
	var beside: bool = Vector2(way.x, way.z).length() > 0.5
	_turns_round = beside and _gaze.watching and round_by > STRAIGHT_AHEAD and (_turns_round or _behind_for > NOTICES_AFTER)
	if away > forgets_at:
		_has_greeted = false
	elif wants_to_greet and round_by < GREETS_WITHIN and _performs == &"":
		greet()


func _choose_goal(delta: float) -> void:
	if _performs != &"" or is_talking():
		_goal = global_position
	elif is_instance_valid(leader):
		var after: Vector3 = leader.global_position - global_position
		after.y = 0.0
		if after.length() > (_near_enough if _walking else _near_enough + LETS_GO):
			_near_enough = KEEPS_OFF
			_goal = global_position + after - after.normalized() * (KEEPS_OFF - 0.3)
		else:
			_goal = global_position
	elif strolls <= 0.0 or _gaze.watching:
		_goal = global_position
	elif not _walking:
		_rests -= delta
		if _rests <= 0.0:
			_goal = _home + Vector3(_dice.randf_range(0.4, 1.0) * strolls, 0.0, 0.0).rotated(Vector3.UP, _dice.randf() * TAU)
			_rests = _dice.randf_range(2.0, 6.0)


## Walks to its goal, or turns on the spot. The feet only ever go as fast as the body really gets ahead.
func _go(delta: float) -> void:
	var way: Vector3 = _goal - global_position
	way.y = 0.0
	var wants: float = 0.0
	if way.length() > 0.15:
		# The further behind its leader, the faster.
		wants = pace * (clampf(way.length() / KEEPS_OFF, 1.0, 4.0) if is_instance_valid(leader) else 1.0)
	var turn: float = 0.0
	if wants > 0.0:
		turn = angle_difference(global_rotation.y, atan2(-way.x, -way.z))
		# First round, then off.
		way = way.normalized() * wants * clampf(1.0 - absf(turn) / 0.8, 0.0, 1.0)
		turn = clampf(turn, -TURN * delta, TURN * delta)
	else:
		way = Vector3.ZERO
		if _turns_round and _performs == &"":
			turn = clampf(angle_difference(global_rotation.y, _faces), -TURN_ON_THE_SPOT * delta, TURN_ON_THE_SPOT * delta)
	global_rotation.y += turn
	velocity.x = way.x
	velocity.z = way.z
	if not is_on_floor():
		velocity.y -= 21.0 * delta
	move_and_slide()
	var made: float = Vector2(get_real_velocity().x, get_real_velocity().z).length()
	_stuck_for = _stuck_for + delta if way.length() > STANDS and made < way.length() * 0.3 else 0.0
	if _stuck_for > GIVES_UP_AFTER:
		_stuck_for = 0.0
		_goal = global_position
		if is_instance_valid(leader):
			_near_enough = maxf(global_position.distance_to(leader.global_position), KEEPS_OFF)
	_step(maxf(made, absf(turn) / delta * 0.25))


## Lifts its feet for this many metres a second.
func _step(quick: float) -> void:
	var walks: bool = quick > STANDS and _performs == &"" and not is_talking()
	if walks != _walking and _performs == &"" and not is_talking():
		_play(&"walk" if walks else &"idle")
	_walking = walks
	_rig.animations.speed_scale = quick / stride * _rig.animations.get_animation(&"walk").length if walks else 1.0


func _play(clip: StringName) -> void:
	_rig.animations.play(clip, BLEND)


func _perform(clip: StringName) -> void:
	if not is_node_ready():
		await ready
	if _performs == clip and clip != &"hit":
		return
	var cut_short: bool = _performs == &"trick"
	_walking = false
	_rig.animations.speed_scale = 1.0
	if _performs == clip:
		_rig.animations.play(&"hit" if _rig.animations.current_animation == HIT_AGAIN else HIT_AGAIN, 0.08)
	else:
		_rig.animations.play(clip, BLEND * 0.6)
	_performs = clip
	if cut_short:
		trick_done.emit()
	elif clip == &"trick":
		trick_began.emit()


func _on_animation_finished(clip: StringName) -> void:
	if clip != _performs and clip != HIT_AGAIN:
		return
	_performs = &""
	if clip == &"greet":
		# Whoever follows somebody says hello and goes on.
		talk(maxf(_talks_for, 0.0 if is_instance_valid(leader) else mumbles_for))
	elif is_talking():
		_play(&"talk")
	else:
		_play(&"idle")
	if clip == &"trick":
		trick_done.emit()


## Keeps its place in the pose without any animation, and moves with the bone from there.
func _hang(thing: Node3D, bone: StringName) -> void:
	var skeleton: Skeleton3D = _rig.skeleton
	var index: int = skeleton.find_bone(bone)
	if thing == null or index < 0:
		return
	var place: Transform3D = skeleton.global_transform.affine_inverse() * thing.global_transform
	var hook: BoneAttachment3D = BoneAttachment3D.new()
	hook.bone_name = bone
	skeleton.add_child(hook)
	thing.reparent(hook, false)
	thing.transform = skeleton.get_bone_global_rest(index).affine_inverse() * place
