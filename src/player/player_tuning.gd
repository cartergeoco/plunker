class_name PlayerTuning
extends Resource
## Every number that decides how walking around feels, in metres, seconds and degrees.
## Open scenes/player.tscn and select the root to change them in the inspector.

@export_group("Body")
@export var radius: float = 0.35
@export var stand_height: float = 1.8
@export var crouch_height: float = 1.15
@export var stand_eyes: float = 1.65
@export var crouch_eyes: float = 1.0
## Edges up to this height are walked over without a jump.
@export var step_height: float = 0.35
@export var steepest_floor: float = 46.0

@export_group("Running")
@export var walk_speed: float = 5.0
@export var sprint_speed: float = 8.0
@export var crouch_speed: float = 2.6
@export var strafe_share: float = 0.9
@export var backward_share: float = 0.8
@export var ground_acceleration: float = 48.0
@export var ground_braking: float = 42.0

@export_group("Jumping")
@export var jump_height: float = 1.25
@export var gravity: float = 21.0
## Falling is faster than rising, so that a jump does not float.
@export var fall_gravity: float = 28.0
## Letting go of the button early ends the rise with this much gravity.
@export var cut_gravity: float = 48.0
@export var fastest_fall: float = 45.0
@export var air_acceleration: float = 16.0
## A jump still counts this long after running over an edge.
@export var coyote_seconds: float = 0.1
## A jump pressed this long before touching the ground is done on landing.
@export var buffer_seconds: float = 0.12
## Hitting the ground faster than this takes away some of the run.
@export var hard_landing: float = 15.0
@export_range(0.0, 1.0) var hard_landing_keeps: float = 0.45

@export_group("Sliding")
@export var slide_speed: float = 10.5
## Slower than this there is nothing to slide with.
@export var slide_needs: float = 6.0
@export var slide_ends: float = 3.4
@export var slide_friction: float = 6.5
@export var slide_fastest: float = 16.0
@export var slide_turn: float = 75.0
## The push at the start is only given again after this time. Sliding itself is always possible.
@export var slide_push_every: float = 1.0

@export_group("Dodging")
@export var dodge_speed: float = 13.0
@export var dodge_seconds: float = 0.22
@export var dodge_every: float = 0.75

@export_group("Climbing")
## How far above the feet a ledge can be and still be caught in the air.
@export var catch_height: float = 1.35
@export var catch_reach: float = 0.4
@export var climb_quick: float = 0.26
@export var climb_slow: float = 0.5

@export_group("Weight")
@export var mass: float = 75.0
@export var push_force: float = 900.0
## How much of the run goes into a loose thing at the first touch.
@export_range(0.0, 1.0) var impact_share: float = 0.12
