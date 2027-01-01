class_name Ledge
extends RefCounted
## The top of something in front of the player that can be climbed, and whether there is room on it.

## How far in from the edge the middle of the body ends up, in radii.
const DEPTH: float = 0.75
const LOWEST: float = 0.2
const SKIN: float = 0.02

var crouched: bool = false
var _on: Node3D
var _spot: Vector3


## Where the feet go. It moves along with whatever the ledge belongs to.
func spot() -> Vector3:
	return _on.global_transform * _spot


func stands() -> bool:
	return is_instance_valid(_on) and _on.is_inside_tree()


## Looks for a ledge in the given direction. Returns null if there is none that can be reached and stood on.
static func find(body: CharacterBody3D, direction: Vector3, tuning: PlayerTuning) -> Ledge:
	var ahead: PhysicsTestMotionParameters3D = PhysicsTestMotionParameters3D.new()
	ahead.from = body.global_transform
	ahead.motion = direction * tuning.catch_reach
	var wall: PhysicsTestMotionResult3D = PhysicsTestMotionResult3D.new()
	if not PhysicsServer3D.body_test_motion(body.get_rid(), ahead, wall):
		return null
	var normal: Vector3 = wall.get_collision_normal()
	if absf(normal.y) > 0.35 or -normal.dot(direction) < 0.5:
		return null
	var inward: Vector3 = Vector3(-normal.x, 0.0, -normal.z).normalized()
	var feet: Vector3 = body.global_position
	var edge: Vector3 = feet + ahead.motion * wall.get_collision_safe_fraction() + inward * tuning.radius
	var space: PhysicsDirectSpaceState3D = body.get_world_3d().direct_space_state
	var above: Vector3 = edge + inward * 0.1 + Vector3.UP * tuning.catch_height
	var ray: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(above, above + Vector3.DOWN * (tuning.catch_height - LOWEST),
			body.collision_mask, [body.get_rid()])
	var top: Dictionary = space.intersect_ray(ray)
	if top.is_empty():
		return null
	var top_normal: Vector3 = top["normal"]
	if top_normal.y < cos(deg_to_rad(tuning.steepest_floor)) or top["collider"] is RigidBody3D:
		return null
	var point: Vector3 = top["position"]
	var on: Node3D = top["collider"]
	var feet_there: Vector3 = edge + inward * tuning.radius * DEPTH
	# On a sloping top the body rests higher than the point that was hit.
	feet_there.y = point.y + SKIN + tuning.radius * sqrt(maxf(0.0, 1.0 - top_normal.y * top_normal.y)) / top_normal.y * 2.0
	var ledge: Ledge = Ledge.new()
	if not _room(space, body, feet_there, tuning.stand_height, tuning.radius):
		if not _room(space, body, feet_there, tuning.crouch_height, tuning.radius):
			return null
		ledge.crouched = true
	ledge._on = on
	ledge._spot = on.global_transform.affine_inverse() * feet_there
	return ledge


static func _room(space: PhysicsDirectSpaceState3D, body: CharacterBody3D, feet: Vector3, height: float, radius: float) -> bool:
	var shape: CylinderShape3D = CylinderShape3D.new()
	shape.radius = radius - SKIN
	shape.height = height - SKIN
	var query: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	query.shape = shape
	query.transform = Transform3D(Basis.IDENTITY, feet + Vector3.UP * (height * 0.5 + SKIN))
	query.collision_mask = body.collision_mask
	query.exclude = [body.get_rid()]
	return space.intersect_shape(query, 1).is_empty()
