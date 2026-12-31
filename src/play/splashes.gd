class_name Splashes
extends Node3D
## Drops of water. A few emitters take turns, so nothing is made while the game runs.

const COUNT: int = 6

var _emitters: Array[CPUParticles3D] = []
var _next: int = 0


func _ready() -> void:
	var drop: SphereMesh = SphereMesh.new()
	drop.radius = 0.035
	drop.height = 0.09
	drop.radial_segments = 6
	drop.rings = 3
	var material: StandardMaterial3D = StandardMaterial3D.new()
	material.albedo_color = Color(0.8, 0.92, 0.92)
	material.roughness = 0.1
	drop.material = material
	var shrink: Curve = Curve.new()
	shrink.add_point(Vector2(0.0, 1.0))
	shrink.add_point(Vector2(1.0, 0.0))
	for _i: int in COUNT:
		var emitter: CPUParticles3D = CPUParticles3D.new()
		emitter.mesh = drop
		emitter.emitting = false
		emitter.one_shot = true
		emitter.explosiveness = 0.95
		emitter.amount = 26
		emitter.lifetime = 0.85
		emitter.direction = Vector3.UP
		emitter.spread = 32.0
		emitter.gravity = Vector3.DOWN * Tuning.GRAVITY
		emitter.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		emitter.emission_sphere_radius = 0.12
		emitter.scale_amount_min = 0.5
		emitter.scale_amount_max = 1.3
		emitter.scale_amount_curve = shrink
		emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		emitter.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(emitter)
		_emitters.append(emitter)


func burst(at: Vector3, strength: float) -> void:
	var emitter: CPUParticles3D = _emitters[_next]
	_next = (_next + 1) % COUNT
	emitter.global_position = at
	emitter.initial_velocity_min = 1.6 * strength
	emitter.initial_velocity_max = 4.6 * strength
	emitter.restart()
