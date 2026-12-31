class_name Ground
extends MeshInstance3D
## The land round the pond and the bed under it, in rings that follow the shore: fine at the water, coarse far away.

const AROUND: int = 128
const SHADER: Shader = preload("res://src/world/ground.gdshader")


func _ready() -> void:
	mesh = _build()
	var material: ShaderMaterial = ShaderMaterial.new()
	material.shader = SHADER
	material_override = material
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


static func _reaches() -> PackedFloat32Array:
	var reaches: PackedFloat32Array = [0.25, 0.5, 0.7, 0.82, 0.9, 0.95, 0.98, 1.0, 1.02, 1.04, 1.07, 1.1, 1.15, 1.22, 1.32]
	while reaches[-1] < 9.0:
		reaches.append(reaches[-1] * 1.12)
	return reaches


static func _build() -> ArrayMesh:
	var tool: SurfaceTool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(0)
	tool.add_vertex(_point(0.0, 0.0))
	var reaches: PackedFloat32Array = _reaches()
	for reach: float in reaches:
		for i: int in AROUND:
			tool.add_vertex(_point(reach, TAU * i / AROUND))
	for i: int in AROUND:
		var next: int = (i + 1) % AROUND
		tool.add_index(0)
		tool.add_index(1 + i)
		tool.add_index(1 + next)
		for ring: int in reaches.size() - 1:
			var inner: int = 1 + ring * AROUND
			var outer: int = inner + AROUND
			for index: int in [inner + i, outer + i, outer + next, inner + i, outer + next, inner + next] as Array[int]:
				tool.add_index(index)
	tool.generate_normals()
	return tool.commit()


static func _point(reach: float, angle: float) -> Vector3:
	var x: float = Tuning.POND_CENTRE.x + cos(angle) * Tuning.POND_RADII.x * reach
	var z: float = Tuning.POND_CENTRE.y + sin(angle) * Tuning.POND_RADII.y * reach
	return Vector3(x, PondShape.height(x, z), z)
