@tool
class_name TestBlock
extends StaticBody3D
## A solid box with a measuring grid, for building test courses in the editor: set the size and place it.

const GRID: Shader = preload("res://src/dev/grid.gdshader")

static var _paint: ShaderMaterial

@export var size: Vector3 = Vector3.ONE:
	set(to):
		size = to.max(Vector3.ONE * 0.01)
		_rebuild()
@export var tint: Color = Color(0.55, 0.57, 0.6):
	set(to):
		tint = to
		_rebuild()


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	if is_node_ready() or is_inside_tree():
		dress(self, size, tint)


## Gives any body the look and the shape of a box.
static func dress(onto: CollisionObject3D, box: Vector3, color: Color) -> void:
	for old: Node in onto.get_children(true):
		if old.has_meta(&"block"):
			onto.remove_child(old)
			old.free()
	if _paint == null:
		_paint = ShaderMaterial.new()
		_paint.shader = GRID
	var mesh: BoxMesh = BoxMesh.new()
	mesh.size = box
	mesh.material = _paint
	var look: MeshInstance3D = MeshInstance3D.new()
	look.mesh = mesh
	look.set_instance_shader_parameter(&"tint", color)
	look.set_instance_shader_parameter(&"box_size", box)
	look.set_meta(&"block", true)
	onto.add_child(look, false, Node.INTERNAL_MODE_BACK)
	var form: BoxShape3D = BoxShape3D.new()
	form.size = box
	var collider: CollisionShape3D = CollisionShape3D.new()
	collider.shape = form
	collider.set_meta(&"block", true)
	onto.add_child(collider, false, Node.INTERNAL_MODE_BACK)
