class_name Gait
extends RefCounted
## Fits the legs to the ground. The clips are one second for two steps, and were made for the distances below, so the
## feet only stand still on the ground if the clips are mixed and sped up as this says.

## Metres that one cycle of two steps carries the player.
const WALK_CYCLE: float = 4.2
const SPRINT_CYCLE: float = 5.5
const CROUCH_CYCLE: float = 2.2

const WALK_SPEED: float = 5.0
const SPRINT_SPEED: float = 8.0
const CROUCH_SPEED: float = 2.6
const STRAFE_SPEED: float = 4.5
const BACK_SPEED: float = 4.0
## Nobody but a slide keeps this up while crouched.
const SLIDE_SPEED: float = 3.2


## Where the mix of the standing clips is: x to the right, y ahead. 1 is a full walk, 2 ahead is a full sprint.
static func stand_mix(local_velocity: Vector3) -> Vector2:
	var ahead: float = -local_velocity.z
	var mix: Vector2 = Vector2(clampf(local_velocity.x / STRAFE_SPEED, -1.0, 1.0), 0.0)
	if ahead > WALK_SPEED:
		mix.y = minf(1.0 + (ahead - WALK_SPEED) / (SPRINT_SPEED - WALK_SPEED), 2.0)
	else:
		mix.y = maxf(ahead / (WALK_SPEED if ahead > 0.0 else BACK_SPEED), -1.0)
	return mix


static func crouch_mix(local_velocity: Vector3) -> Vector2:
	return (Vector2(local_velocity.x, -local_velocity.z) / CROUCH_SPEED).limit_length(1.0)


## Cycles per second. Below a walk the steps get shorter instead of slower, and above a sprint the legs keep their pace.
static func stand_pace(speed: float) -> float:
	var share: float = clampf(inverse_lerp(WALK_SPEED, SPRINT_SPEED, speed), 0.0, 1.0)
	return lerpf(WALK_SPEED / WALK_CYCLE, SPRINT_SPEED / SPRINT_CYCLE, share)


static func crouch_pace() -> float:
	return CROUCH_SPEED / CROUCH_CYCLE


static func sliding(local_velocity: Vector3, on_floor: bool, crouching: bool) -> bool:
	return crouching and on_floor and Vector2(local_velocity.x, local_velocity.z).length() > SLIDE_SPEED
