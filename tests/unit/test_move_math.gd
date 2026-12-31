extends TestCase

const DELTA: float = 1.0 / 60.0


func test_heading_follows_the_look() -> void:
	assert_true(MoveMath.heading(Vector2(0.0, 1.0), 0.0).is_equal_approx(Vector2(0.0, -1.0)), "forward is -z")
	assert_true(MoveMath.heading(Vector2(0.0, 1.0), PI * 0.5).is_equal_approx(Vector2(-1.0, 0.0)), "a quarter to the left is -x")
	assert_true(MoveMath.heading(Vector2(1.0, 1.0), 0.3).length() <= 1.0001, "a diagonal is not faster")
	var turned: Vector3 = Vector3.FORWARD.rotated(Vector3.UP, 0.7)
	assert_true(MoveMath.upright(MoveMath.heading(Vector2(0.0, 1.0), 0.7)).is_equal_approx(turned), "the same turn as the camera")


func test_share_lies_between_the_ways() -> void:
	assert_eq(MoveMath.share(Vector2(0.0, 1.0), 0.9, 0.8), 1.0)
	assert_eq(MoveMath.share(Vector2.ZERO, 0.9, 0.8), 1.0)
	assert_true(is_equal_approx(MoveMath.share(Vector2(0.0, -0.4), 0.9, 0.8), 0.8), "backwards")
	var diagonal: float = MoveMath.share(Vector2(1.0, 1.0), 0.9, 0.8)
	assert_true(diagonal > 0.9 and diagonal < 1.0, "forward and sideways")


func test_air_control_gains_no_speed() -> void:
	var velocity: Vector2 = Vector2(9.0, 0.0)
	for i: int in 200:
		velocity = MoveMath.in_air(velocity, Vector2(8.0, 0.0).rotated(i * 0.2), 16.0, DELTA)
		assert_true(velocity.length() <= 9.0001, "never faster than it began")
	assert_eq(MoveMath.in_air(velocity, Vector2.ZERO, 16.0, DELTA), velocity, "hands off keeps the flight")


func test_a_slide_brakes_on_even_ground_and_runs_downhill() -> void:
	var even: Vector2 = MoveMath.slide(Vector2(0.0, 10.0), Vector3.UP, Vector2.ZERO, 21.0, 6.5, 1.3, 16.0, DELTA)
	assert_true(even.y < 10.0, "even ground brakes")
	var down: Vector3 = Vector3(0.0, cos(0.5), sin(0.5))
	var steep: Vector2 = Vector2(0.0, 10.0)
	for _i: int in 600:
		steep = MoveMath.slide(steep, down, Vector2.ZERO, 21.0, 6.5, 1.3, 16.0, DELTA)
	assert_eq(steep, Vector2(0.0, 16.0), "a steep slope speeds up to the limit")
	assert_eq(MoveMath.slide(Vector2.ZERO, Vector3.UP, Vector2(1.0, 0.0), 21.0, 6.5, 1.3, 16.0, DELTA), Vector2.ZERO, "standing stays")


func test_slopes_are_not_steps() -> void:
	var normal: Vector3 = Vector3(0.0, cos(0.5), sin(0.5))
	var up: Vector3 = Vector3(0.0, 0.1 * tan(0.5), -0.1)
	assert_eq(MoveMath.step_in(up, normal, normal), 0.0, "up an even slope")
	assert_eq(MoveMath.step_in(up * 0.5, Vector3.UP, normal), 0.0, "onto a slope")
	assert_eq(MoveMath.step_in(Vector3(0.0, 0.2, -0.1), Vector3.UP, Vector3.UP), Vector3(0.0, 0.2, 0.0).y, "a step up")
	assert_true(MoveMath.step_in(Vector3(0.0, -0.2, -0.1), Vector3.UP, Vector3.UP) < -0.19, "a step down")


func test_a_spring_is_the_same_at_any_frame_rate() -> void:
	var ends: Array[float] = []
	for rate: int in [30, 60, 144, 500]:
		var spring: Spring = Spring.new(2.6, 0.7)
		spring.kick(3.0)
		for _i: int in roundi(rate * 0.2):
			spring.step(1.0, 1.0 / rate)
		ends.append(spring.value)
	for value: float in ends:
		assert_true(absf(value - ends[0]) < 0.02, "ends %s" % [ends])


func test_a_spring_survives_a_hitch() -> void:
	var spring: Spring = Spring.new(3.4, 1.0)
	spring.kick(50.0)
	spring.step(1.0, 8.0)
	assert_true(is_finite(spring.value) and absf(spring.value - 1.0) < 0.1, "at rest after a long picture")
	assert_true(is_finite(spring.step(1.0, 0.0)), "no time at all")
