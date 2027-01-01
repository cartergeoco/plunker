class_name CreatureFilm
extends Node
## Takes pictures of the aliens in the park, or films them, and quits. The park starts it when the command line asks for it:
##
##   <game> res://scenes/creatures/park.tscn -- --shots=<folder>     the five corners, seen from the middle, and each alien
##   ... --fixed-fps 20 ... -- --film=<folder>                       each of them standing, greeting, talking and doing its trick
##   ... --only=gob_mo,gob_gordo                                     with one of the two: only these. --only=place: only the corners
##
## With ffmpeg the pictures of a folder become a film: ffmpeg -framerate 20 -i <folder>/gob_mo/%04d.jpg gob_mo.mp4

const FILM_SIZE: Vector2i = Vector2i(480, 600)
const FILM_FPS: int = 20
const FILM_SECONDS: float = 16.0
const FILM_GREETS: float = 4.0
const FILM_TRICK: float = 9.5
## Something that flies further away from the body than this, such as a button, does not have to fit into the picture.
const FLIES_OFF: float = 0.8

var _park: CreatureRow
var _only: PackedStringArray = _asked_for("--only=").split(",", false)
var _camera: Camera3D = Camera3D.new()


func _init(park: CreatureRow) -> void:
	_park = park


static func is_wanted() -> bool:
	return _asked_for("--shots=") != "" or _asked_for("--film=") != ""


static func _asked_for(start: String) -> String:
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(start):
			return argument.trim_prefix(start)
	return ""


func _ready() -> void:
	_camera.fov = 36.0
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_camera)
	_camera.make_current()
	if _asked_for("--shots=") != "":
		await _take_pictures(_asked_for("--shots="))
	if _asked_for("--film=") != "":
		await _film(_asked_for("--film="))
	get_tree().quit()


func _take_pictures(folder: String) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	if _only.is_empty() or "place" in _only:
		var narrow: float = _camera.fov
		_camera.fov = _park.view.fov
		for corner: int in 5:
			_camera.global_position = _park.start.global_position + Vector3.UP * 1.5
			_camera.global_rotation = Vector3(0.0, -TAU * corner / 5.0, 0.0)
			(await _picture(5)).save_png(folder.path_join("place_%d.png" % corner))
		_camera.fov = narrow
	for creature: Creature in _wanted():
		_look_at(creature, [&"idle"])
		(await _picture(7)).save_png(folder.path_join(_file_name(creature) + ".png"))


func _film(folder: String) -> void:
	get_window().size = FILM_SIZE
	for creature: Creature in _wanted():
		var into: String = folder.path_join(_file_name(creature))
		DirAccess.make_dir_recursive_absolute(into)
		creature.greets_at = 0.0
		creature.mumbles_for = FILM_TRICK - FILM_GREETS
		_look_at(creature, [&"idle", &"talk", &"greet", &"trick"])
		await _picture(12)
		for number: int in int(FILM_SECONDS * FILM_FPS):
			if number == int(FILM_GREETS * FILM_FPS):
				creature.greet()
			elif number == int(FILM_TRICK * FILM_FPS):
				creature.trick()
			(await _picture(0)).save_jpg(into.path_join("%04d.jpg" % number), 0.92)


## What the camera sees after it has settled for so many frames.
func _picture(settles: int) -> Image:
	for _i: int in settles:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()


func _wanted() -> Array[Creature]:
	return _park.creatures().filter(func(creature: Creature) -> bool: return _only.is_empty() or _file_name(creature) in _only)


func _file_name(creature: Creature) -> String:
	return creature.name.to_snake_case()


## Puts the camera where all of this one fits into the picture while it plays these clips, half from the side. Everybody else is hidden.
func _look_at(creature: Creature, clips: Array[StringName]) -> void:
	for other: Creature in _park.creatures():
		(other.get_parent() as Node3D).visible = other.get_parent() == creature.get_parent()
		other.visible = other == creature
		other.process_mode = Node.PROCESS_MODE_INHERIT if other.visible else Node.PROCESS_MODE_DISABLED
	for board: Node in _park.find_children("Board", "Node3D", true, false):
		(board as Node3D).hide()
	var room: AABB = _room(creature, clips)
	var middle: Vector3 = creature.global_transform * room.get_center()
	var way: Vector3 = ((-creature.global_basis.z).rotated(Vector3.UP, 0.42) + Vector3.UP * 0.14).normalized()
	_camera.look_at_from_position(middle + way, middle)
	var tall: float = tan(deg_to_rad(_camera.fov * 0.5))
	var wide: float = tall * get_window().size.x / get_window().size.y
	var away: float = 0.0
	for index: int in 8:
		var corner: Vector3 = (creature.global_transform * room.get_endpoint(index) - middle) * _camera.global_basis
		away = maxf(away, corner.z + maxf(absf(corner.x) / wide, absf(corner.y) / tall))
	_camera.global_position = middle + way * away


## How much room it takes while it plays these clips, in its own axes. Afterwards it stands about again.
func _room(creature: Creature, clips: Array[StringName]) -> AABB:
	var rig: CharacterRig = CharacterRig.new(creature.get_node("Model"), Creature.LOOPS)
	var into: Transform3D = creature.global_transform.affine_inverse()
	var built: AABB = AABB()
	for mesh: MeshInstance3D in rig.meshes():
		var part: AABB = into * mesh.global_transform * mesh.get_aabb()
		built = part if built.size == Vector3.ZERO else built.merge(part)
	into *= rig.skeleton.global_transform
	var rest: AABB = AABB(into * rig.skeleton.get_bone_global_rest(0).origin, Vector3.ZERO)
	for bone: int in rig.skeleton.get_bone_count():
		rest = rest.expand(into * rig.skeleton.get_bone_global_rest(bone).origin)
	var moved: AABB = AABB(rest.get_center(), Vector3.ZERO)
	for clip: StringName in clips:
		rig.animations.play(clip, 0.0)
		for step: int in 16:
			rig.animations.seek(rig.animations.current_animation_length * step / 16.0, true)
			for bone: int in rig.skeleton.get_bone_count():
				var at: Vector3 = into * rig.skeleton.get_bone_global_pose(bone).origin
				if rest.grow(FLIES_OFF).has_point(at):
					moved = moved.expand(at)
	rig.animations.play(&"idle", 0.0)
	# There is as much flesh around the bones as when it was built.
	var low: Vector3 = moved.position - (rest.position - built.position).max(Vector3.ZERO)
	return AABB(low, moved.end + (built.end - rest.end).max(Vector3.ZERO) - low)
