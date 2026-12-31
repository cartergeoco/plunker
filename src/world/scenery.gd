class_name Scenery
extends Node3D
## Trees, reeds, rocks and grass round the pond. The same seed always plants the same wood.

const PINE: PackedScene = preload("res://assets/models/pine.glb")
const REEDS: PackedScene = preload("res://assets/models/reeds.glb")
const ROCKS: PackedScene = preload("res://assets/models/rocks.glb")
const GRASS_SHADER: Shader = preload("res://src/world/grass.gdshader")

@export var planting_seed: int = 4
@export var pines: int = 260
@export var reed_stands: int = 46
@export var rock_groups: int = 13
@export var grass_tufts: int = 9000

var _random: RandomNumberGenerator = RandomNumberGenerator.new()
var _grass: ShaderMaterial = ShaderMaterial.new()
var _now: float = 0.0


func _ready() -> void:
	_random.seed = planting_seed
	_plant(_mesh_of(PINE), pines, 4.5, 62.0, Vector2(0.75, 1.7), 0.0, 2.6)
	_plant(_mesh_of(REEDS), reed_stands, -0.75, 0.05, Vector2(0.65, 1.0), 0.0, 0.7)
	_plant(_mesh_of(ROCKS), rock_groups, -0.1, 2.5, Vector2(0.4, 0.95), 0.0, 2.5)
	_grass.shader = GRASS_SHADER
	var tufts: MultiMeshInstance3D = _plant(_tuft(), grass_tufts, 0.3, 17.0, Vector2(0.7, 1.5), 0.02, 0.0)
	tufts.material_override = _grass
	tufts.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _process(delta: float) -> void:
	_now += delta
	_grass.set_shader_parameter("now", _now)


static func _mesh_of(scene: PackedScene) -> Mesh:
	var root: Node = scene.instantiate()
	var found: Array[Node] = root.find_children("*", "MeshInstance3D", true, false)
	var mesh: Mesh = (found[0] as MeshInstance3D).mesh if not found.is_empty() else null
	root.free()
	return mesh


## Scatters copies between two distances from the shore, at least apart metres from each other.
func _plant(mesh: Mesh, count: int, nearest: float, farthest: float, sizes: Vector2, sunk: float, apart: float) -> MultiMeshInstance3D:
	var places: Array[Transform3D] = []
	var tries: int = 0
	while places.size() < count and tries < count * 12:
		tries += 1
		var angle: float = _random.randf() * TAU
		# The square makes it denser near the water, where the eye is.
		var away: float = lerpf(nearest, farthest, pow(_random.randf(), 1.6))
		var reach: float = 1.0 + away / minf(Tuning.POND_RADII.x, Tuning.POND_RADII.y)
		var x: float = Tuning.POND_CENTRE.x + cos(angle) * Tuning.POND_RADII.x * reach
		var z: float = Tuning.POND_CENTRE.y + sin(angle) * Tuning.POND_RADII.y * reach
		if _in_the_way(x, z) or (apart > 0.0 and _crowded(places, x, z, apart)):
			continue
		var turn: Basis = Basis(Vector3.UP, _random.randf() * TAU).scaled(Vector3.ONE * _random.randf_range(sizes.x, sizes.y))
		# Reeds stand in the water, so their roots follow the bed only a little way down.
		places.append(Transform3D(turn, Vector3(x, maxf(-0.25, PondShape.height(x, z)) - sunk, z)))
	var multi: MultiMesh = MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.mesh = mesh
	multi.instance_count = places.size()
	for i: int in places.size():
		multi.set_instance_transform(i, places[i])
	var instance: MultiMeshInstance3D = MultiMeshInstance3D.new()
	instance.multimesh = multi
	add_child(instance)
	return instance


## The dock, and all that would stand between the camera and the pond.
static func _in_the_way(x: float, z: float) -> bool:
	return z > -2.5 and absf(x) < 3.4 + maxf(0.0, 9.0 - absf(z)) * 0.35


static func _crowded(places: Array[Transform3D], x: float, z: float, apart: float) -> bool:
	for place: Transform3D in places:
		if Vector2(place.origin.x - x, place.origin.z - z).length_squared() < apart * apart:
			return true
	return false


## Five bent blades.
static func _tuft() -> Mesh:
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i: int in 5:
		var turn: Basis = Basis(Vector3.UP, i * 2.4)
		var root: Vector3 = turn * Vector3(0.0, 0.0, 0.05 + 0.012 * i)
		var tall: float = 0.2 + 0.045 * (i * 3 % 4)
		var points: Array[Vector3] = [Vector3(-0.014, 0.0, 0.0), Vector3(0.014, 0.0, 0.0), Vector3(-0.01, tall * 0.55, 0.025),
				Vector3(0.01, tall * 0.55, 0.025), Vector3(0.0, tall, 0.09)]
		var heights: Array[float] = [0.0, 0.0, 0.55, 0.55, 1.0]
		for corner: int in [0, 1, 2, 1, 3, 2, 2, 3, 4] as Array[int]:
			tool.set_color(Color(heights[corner], 0.0, 0.0))
			tool.set_normal(Vector3.UP)
			tool.add_vertex(root + turn * points[corner])
	return tool.commit()
