extends TestCase


func test_the_mix_follows_the_direction() -> void:
	assert_eq(Gait.stand_mix(Vector3.ZERO), Vector2.ZERO, "standing")
	assert_true(Gait.stand_mix(Vector3(0.0, 0.0, -Gait.WALK_SPEED)).is_equal_approx(Vector2(0.0, 1.0)), "ahead is -z")
	assert_true(Gait.stand_mix(Vector3(0.0, 0.0, -Gait.SPRINT_SPEED)).is_equal_approx(Vector2(0.0, 2.0)), "a sprint")
	assert_true(Gait.stand_mix(Vector3(0.0, 0.0, Gait.BACK_SPEED)).is_equal_approx(Vector2(0.0, -1.0)), "backwards")
	assert_true(Gait.stand_mix(Vector3(-Gait.STRAFE_SPEED, 0.0, 0.0)).is_equal_approx(Vector2(-1.0, 0.0)), "to the left")


func test_a_dodge_or_a_slide_stays_inside_the_mix() -> void:
	for angle: int in range(0, 360, 15):
		var velocity: Vector3 = Vector3.FORWARD.rotated(Vector3.UP, deg_to_rad(angle)) * 16.0
		var stand: Vector2 = Gait.stand_mix(velocity)
		assert_true(absf(stand.x) <= 1.0 and stand.y >= -1.0 and stand.y <= 2.0, "standing at %d degrees" % angle)
		assert_true(Gait.crouch_mix(velocity).length() <= 1.0001, "crouched at %d degrees" % angle)


func test_feet_keep_up_with_the_ground() -> void:
	assert_true(is_equal_approx(Gait.stand_pace(Gait.WALK_SPEED) * Gait.WALK_CYCLE, Gait.WALK_SPEED), "walk")
	assert_true(is_equal_approx(Gait.stand_pace(Gait.SPRINT_SPEED) * Gait.SPRINT_CYCLE, Gait.SPRINT_SPEED), "sprint")
	assert_true(is_equal_approx(Gait.stand_pace(16.0), Gait.stand_pace(Gait.SPRINT_SPEED)), "never faster than a sprint")


func test_only_a_fast_crouch_on_the_ground_is_a_slide() -> void:
	assert_true(Gait.sliding(Vector3(0.0, 0.0, -9.0), true, true), "a slide")
	assert_false(Gait.sliding(Vector3(0.0, 0.0, -Gait.CROUCH_SPEED), true, true), "crouched walking")
	assert_false(Gait.sliding(Vector3(0.0, 0.0, -9.0), false, true), "in the air")
	assert_false(Gait.sliding(Vector3(0.0, 0.0, -9.0), true, false), "upright")
