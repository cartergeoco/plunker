class_name AimDots
extends MultiMeshInstance3D
## The first part of the flight at this charge, as dots. The rest of the way is up to the player.

const DOTS: int = 12
const SECONDS: float = 0.72


func _ready() -> void:
	var dot: SphereMesh = SphereMesh.new()
	dot.radius = 0.055
	dot.height = 0.11
	dot.radial_segments = 8
	dot.rings = 4
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = Color(1.0, 0.93, 0.7)
	dot.material = material
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = dot
	multimesh.instance_count = DOTS
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# The dots move, but the bounds of a MultiMesh are only worked out now and then.
	custom_aabb = AABB(Vector3(-15.0, 0.0, -15.0), Vector3(30.0, 12.0, 30.0))


func aim(yaw: float, charge: float) -> void:
	var from: Vector3 = Ballistics.muzzle(yaw)
	var velocity: Vector3 = Ballistics.direction(yaw) * Ballistics.speed(charge)
	for i: int in DOTS:
		var share: float = (i + 1.0) / DOTS
		var at: Vector3 = Ballistics.position(from, velocity, share * SECONDS)
		multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * (1.15 - share * 0.85)), at))
