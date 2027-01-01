class_name CreatureWind
extends Node3D
## The storm of Blusteria. It holds its breath for the trick of the captain, and comes back with a bang.

## Seconds of the trick between which nothing blows.
const CALM: Vector2 = Vector2(0.2, 2.9)
## How quickly the flags fall, and how quickly they are torn up again.
const QUICK: float = 6.0

@export var captain: Creature
## Their material needs the shader flag.gdshader.
@export var flags: Array[MeshInstance3D] = []
@export var blown: Array[GPUParticles3D] = []

var _since: float = INF
var _calm: float = 0.0


func _ready() -> void:
	captain.trick_began.connect(func() -> void: _since = 0.0)
	captain.trick_done.connect(func() -> void: _since = INF)


func _process(delta: float) -> void:
	_since += delta
	var calm: bool = _since > CALM.x and _since < CALM.y
	if is_equal_approx(_calm, 1.0 if calm else 0.0):
		return
	_calm = move_toward(_calm, 1.0 if calm else 0.0, delta * QUICK)
	for flag: MeshInstance3D in flags:
		(flag.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter(&"calm", smoothstep(0.0, 1.0, _calm))
	for thing: GPUParticles3D in blown:
		thing.emitting = not calm
		# What is in the air stays there.
		thing.speed_scale = 0.06 if calm else 1.0
