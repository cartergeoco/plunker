class_name Water
extends MeshInstance3D
## The surface of the pond. Others tell it where something fell in and what floats.

const SHADER: Shader = preload("res://src/world/water.gdshader")
const RINGS: int = 16
const HOLES: int = 12

var _material: ShaderMaterial = ShaderMaterial.new()
var _now: float = 0.0
var _rings: PackedVector4Array = []
var _next_ring: int = 0


func _ready() -> void:
	var plane: PlaneMesh = PlaneMesh.new()
	# A little over the shore, where the ground covers the rest.
	plane.size = Tuning.POND_RADII * 2.1
	mesh = plane
	position = Vector3(Tuning.POND_CENTRE.x, 0.0, Tuning.POND_CENTRE.y)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_material.shader = SHADER
	_material.set_shader_parameter("centre", Tuning.POND_CENTRE)
	_material.set_shader_parameter("radii", Tuning.POND_RADII)
	material_override = _material
	_rings.resize(RINGS)
	_material.set_shader_parameter("rings", _rings)
	set_holes([])


func _process(delta: float) -> void:
	_now += delta
	_material.set_shader_parameter("now", _now)


func ring(at: Vector2, strength: float) -> void:
	_rings[_next_ring] = Vector4(at.x, at.y, _now, strength)
	_next_ring = (_next_ring + 1) % RINGS
	_material.set_shader_parameter("rings", _rings)


## Circles (x, z, radius) without water.
func set_holes(circles: Array[Vector3]) -> void:
	var holes: PackedVector4Array = []
	holes.resize(HOLES)
	for i: int in mini(HOLES, circles.size()):
		holes[i] = Vector4(circles[i].x, circles[i].y, circles[i].z, 0.0)
	_material.set_shader_parameter("holes", holes)
