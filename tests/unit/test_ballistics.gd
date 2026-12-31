extends TestCase


func test_charge_for_is_the_inverse_of_distance() -> void:
	for charge: float in [0.1, 0.35, 0.6, 0.9]:
		var metres: float = Ballistics.distance(charge, 0.5)
		assert_true(absf(Ballistics.charge_for(metres, 0.5) - charge) < 0.001, "charge %s comes back" % charge)


func test_flight_ends_at_the_asked_height() -> void:
	var seconds: float = Ballistics.flight_time(0.5, 0.4)
	var end: Vector3 = Ballistics.position(Ballistics.muzzle(0.3), Ballistics.direction(0.3) * Ballistics.speed(0.5), seconds)
	assert_true(absf(end.y - 0.4) < 0.001, "height at the end")
	assert_true(absf(Vector2(end.x, end.z).length() - Ballistics.distance(0.5, 0.4)) < 0.001, "distance at the end")
	assert_true(end.x > 0.0 and end.z < 0.0, "a positive yaw throws to the right and forwards")


func test_the_whole_floating_area_is_in_reach() -> void:
	assert_true(Ballistics.distance(0.0, 0.5) < Tuning.NEAREST_FLOATER, "the weakest throw is short enough")
	var farthest: float = -Tuning.POND_CENTRE.y + Tuning.POND_RADII.y * (Tuning.FLOAT_AREA + 0.04)
	assert_true(Ballistics.distance(1.0, 0.5) > farthest, "the strongest throw reaches the far side")
