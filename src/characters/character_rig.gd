class_name CharacterRig
extends RefCounted
## What all characters from art/ have in common: finds the parts of an imported model and sets its animations up.

var animations: AnimationPlayer
var skeleton: Skeleton3D
var _model: Node


## loops: the clips that go on for ever.
func _init(model: Node, loops: Array[StringName]) -> void:
	_model = model
	animations = model.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	for clip: StringName in loops:
		animations.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	for mesh: MeshInstance3D in meshes():
		for surface: int in mesh.mesh.get_surface_count():
			var material: BaseMaterial3D = mesh.mesh.surface_get_material(surface) as BaseMaterial3D
			if material and material.resource_name.ends_with("Skin"):
				material.subsurf_scatter_enabled = true
				material.subsurf_scatter_skin_mode = true
				material.subsurf_scatter_strength = 0.2


func meshes() -> Array[MeshInstance3D]:
	var found: Array[MeshInstance3D] = []
	found.assign(_model.find_children("*", "MeshInstance3D", true, false))
	return found


## An AnimationTree beside the AnimationPlayer that plays this mix.
func play_tree(mix: AnimationNode) -> AnimationTree:
	var tree: AnimationTree = AnimationTree.new()
	tree.tree_root = mix
	animations.add_sibling(tree)
	tree.root_node = tree.get_path_to(animations.get_node(animations.root_node))
	tree.anim_player = tree.get_path_to(animations)
	tree.active = true
	return tree


static func clip(name: StringName) -> AnimationNodeAnimation:
	var node: AnimationNodeAnimation = AnimationNodeAnimation.new()
	node.animation = name
	return node


## Clips around a middle, mixed by direction. All of them keep running, so that the steps stay together.
static func directions(points: Dictionary[StringName, Vector2]) -> AnimationNodeBlendSpace2D:
	var space: AnimationNodeBlendSpace2D = AnimationNodeBlendSpace2D.new()
	space.min_space = Vector2(-2.0, -2.0)
	space.max_space = Vector2(2.0, 2.0)
	space.sync_mode = AnimationNodeBlendSpace2D.SYNC_MODE_INDEPENDENT
	for name: StringName in points:
		space.add_blend_point(clip(name), points[name], -1, name)
	return space


## How much of the way to a new value is gone after delta seconds, whatever the frame rate.
static func ease_in(quickness: float, delta: float) -> float:
	return 1.0 - exp(-quickness * delta)
