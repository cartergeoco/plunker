extends TestCase
## The models come out of scripts in art/. These names are what the scripts in src/characters look for in them.

const BODY_CLIPS: Array[StringName] = PlayerBody.LOOPS
const ARMS_CLIPS: Array[StringName] = [&"idle", &"walk", &"sprint", &"crouch", &"air", &"fidget"]
const GUBB_CLIPS: Array[StringName] = [&"idle", &"talk", &"greet"]


func test_the_models_have_what_the_scripts_need() -> void:
	_has("player_body", BODY_CLIPS, [], ["Body", "Head", "Arms"])
	_has("player_arms", ARMS_CLIPS, [], [])
	_has("gubb", GUBB_CLIPS, ["neck", "head", "eye.R", "eye.L", "lure3"], [])


func _has(name: String, clips: Array[StringName], bones: Array[String], parts: Array[String]) -> void:
	var model: Node = (load("res://assets/models/%s.glb" % name) as PackedScene).instantiate()
	var rig: CharacterRig = CharacterRig.new(model, [])
	for clip: StringName in clips:
		assert_true(rig.animations.has_animation(clip), "%s has the animation %s" % [name, clip])
	for bone: String in bones:
		assert_true(rig.skeleton.find_bone(bone) >= 0, "%s has the bone %s" % [name, bone])
	for part: String in parts:
		assert_true(model.find_child(part, true, false) is MeshInstance3D, "%s has the part %s" % [name, part])
	model.free()
