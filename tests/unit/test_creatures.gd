extends TestCase
## The aliens come out of scripts in art/, and their scenes say which bones turn and which ones are eyes. If a model changes, both
## have to fit together again.

const NAMES: Array[String] = ["foggler_wendell", "foggler_mildew", "foggler_bix", "slat_sole", "slat_platessa", "slat_slab", "dribbling_gloopert",
		"dribbling_nan", "dribbling_wick", "gob_mo", "gob_bertha", "gob_gordo", "gustling_leeward", "gustling_gale", "gustling_puff"]
const MOST_TRIANGLES: int = 60000


func test_every_alien_has_what_its_scene_needs() -> void:
	for name: String in NAMES:
		var creature: Creature = _make(name)
		var rig: CharacterRig = CharacterRig.new(creature.get_node("Model"), [])
		for clip: StringName in Creature.LOOPS + Creature.ONCE:
			assert_true(rig.animations.has_animation(clip), "%s has the animation %s" % [name, clip])
		assert_false(creature.turning_bones.is_empty(), "%s turns towards somebody" % name)
		assert_false(creature.eye_bones.is_empty(), "%s has eyes" % name)
		for bone: StringName in creature.turning_bones.keys() + creature.eye_bones + creature.roaming_eyes + creature.carried.values():
			assert_true(rig.skeleton.find_bone(bone) >= 0, "%s has the bone %s" % [name, bone])
		for path: NodePath in creature.carried:
			assert_true(creature.get_node_or_null(path) is Node3D, "%s carries %s" % [name, path])
		for text: String in [creature.title, creature.species, creature.world, creature.about]:
			assert_true(text != "", "%s has something on its name plate" % name)
		assert_true(creature.stride > 0.0, "%s gets ahead when it walks" % name)
		creature.free()


func test_the_eyes_look_out_of_the_face() -> void:
	for name: String in NAMES:
		var creature: Creature = _make(name)
		var rig: CharacterRig = CharacterRig.new(creature.get_node("Model"), [])
		for eye: StringName in creature.eye_bones:
			var way: Vector3 = rig.skeleton.get_bone_global_rest(rig.skeleton.find_bone(eye)).basis.y.normalized()
			assert_true(way.z > 0.3, "%s looks ahead with %s, but it points to %s" % [name, eye, way])
		creature.free()


## Where a loop starts again nobody may see a jump.
func test_loops_end_as_they_begin() -> void:
	for name: String in NAMES:
		var creature: Creature = _make(name)
		var rig: CharacterRig = CharacterRig.new(creature.get_node("Model"), [])
		for clip: StringName in Creature.LOOPS:
			var animation: Animation = rig.animations.get_animation(clip)
			for track: int in animation.get_track_count():
				var bone: String = animation.track_get_path(track).get_concatenated_subnames()
				var last: float = animation.length
				match animation.track_get_type(track):
					Animation.TYPE_ROTATION_3D:
						var turned: float = animation.rotation_track_interpolate(track, 0.0).angle_to(animation.rotation_track_interpolate(track, last))
						assert_true(turned < deg_to_rad(4.0), "%s: %s jumps by %.0f degrees at the end of %s" % [name, bone, rad_to_deg(turned), clip])
					Animation.TYPE_POSITION_3D:
						var moved: float = animation.position_track_interpolate(track, 0.0).distance_to(animation.position_track_interpolate(track, last))
						assert_true(moved < 0.015, "%s: %s jumps by %.3f m at the end of %s" % [name, bone, moved, clip])
		creature.free()


func test_no_alien_is_too_heavy() -> void:
	for name: String in NAMES:
		var creature: Creature = _make(name)
		var triangles: int = 0
		for mesh: MeshInstance3D in CharacterRig.new(creature.get_node("Model"), []).meshes():
			for surface: int in mesh.mesh.get_surface_count():
				triangles += (mesh.mesh as ArrayMesh).surface_get_array_index_len(surface) / 3
		assert_true(triangles > 0 and triangles <= MOST_TRIANGLES, "%s has %d triangles, at most %d are allowed" % [name, triangles, MOST_TRIANGLES])
		creature.free()


func test_an_eye_never_turns_further_than_it_may() -> void:
	for angles: Vector2 in [Vector2(3.0, 0.0), Vector2(0.0, -2.0), Vector2(-1.2, 1.4), Vector2(0.1, 0.05)]:
		var kept: Vector2 = CreatureGaze._within(angles, 0.35)
		assert_true(kept.length() <= 0.3501, "%s becomes %s" % [angles, kept])
		assert_true(absf(kept.angle_to(angles)) < 0.001, "%s keeps its direction" % angles)


## The park itself runs on while it is paused, because of its page. Whoever lives there has to stand still.
func test_everybody_in_the_park_stops_with_it() -> void:
	var park: CreatureRow = (load("res://scenes/creatures/park.tscn") as PackedScene).instantiate() as CreatureRow
	var everybody: Array[Node] = park.find_children("*", "Creature", true, false)
	assert_eq(everybody.size(), NAMES.size(), "all of them live in the park")
	everybody.append(park.player)
	for somebody: Node in everybody:
		var decides: Node = somebody
		while decides != park and decides.process_mode == Node.PROCESS_MODE_INHERIT:
			decides = decides.get_parent()
		assert_eq(decides.process_mode, Node.PROCESS_MODE_PAUSABLE, "%s stops" % somebody.name)
	park.free()


func _make(name: String) -> Creature:
	return (load("res://scenes/creatures/%s.tscn" % name) as PackedScene).instantiate() as Creature
