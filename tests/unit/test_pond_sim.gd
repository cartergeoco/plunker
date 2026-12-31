extends TestCase

const TICK: float = 1.0 / 60.0

var _caught: int = 0
var _clonks: int = 0
var _missed: Array[bool] = []


## A pond with one still floater of this kind.
func _pond(kind: FloaterKind.Id, at: Vector2) -> PondSim:
	var pond: PondSim = PondSim.new(1)
	pond.caught.connect(func(_f: Floater, _a: Apple) -> void: _caught += 1)
	pond.clonked.connect(func(_f: Floater, _a: Apple) -> void: _clonks += 1)
	pond.missed.connect(func(_a: Apple, in_water: bool) -> void: _missed.append(in_water))
	var floater: Floater = pond.add(kind)
	floater.at = at
	floater.goal = at + Vector2(0.0, -0.61)
	floater.enter(Floater.State.AFLOAT)
	return pond


func _drop(pond: PondSim, at: Vector3, velocity: Vector3 = Vector3.DOWN) -> Apple:
	var apple: Apple = Apple.new(at, velocity)
	pond.apples.append(apple)
	return apple


func _run(pond: PondSim, steps: int) -> void:
	for _i: int in steps:
		pond.step(TICK)


func test_an_apple_in_the_middle_is_caught() -> void:
	var pond: PondSim = _pond(FloaterKind.Id.BUCKET, Vector2(0.0, -10.0))
	_drop(pond, Vector3(0.0, 1.2, -10.0))
	_run(pond, 40)
	assert_eq(_caught, 1)
	assert_eq(pond.apples.size(), 0)
	assert_eq(_missed.size(), 0)


func test_the_rim_bounces_it_off() -> void:
	var pond: PondSim = _pond(FloaterKind.Id.BUCKET, Vector2(0.0, -10.0))
	_drop(pond, Vector3(0.83, 1.0, -10.0))
	_run(pond, 120)
	assert_eq(_caught, 0)
	assert_true(_clonks >= 1 and _clonks <= 3, "%d clonks: it must not stick to the rim" % _clonks)
	assert_eq(_missed, [true] as Array[bool])


func test_the_side_stops_a_flat_throw() -> void:
	var pond: PondSim = _pond(FloaterKind.Id.BUCKET, Vector2(0.0, -10.0))
	_drop(pond, Vector3(0.0, 0.45, -8.0), Vector3(0.0, 1.0, -15.0))
	_run(pond, 60)
	assert_eq(_caught, 0)
	assert_true(_clonks >= 1, "it clonks")


func test_the_fastest_apple_does_not_pass_a_rim() -> void:
	for offset: float in [0.0, 0.03, 0.06, 0.09, 0.12]:
		_caught = 0
		var pond: PondSim = _pond(FloaterKind.Id.PAIL, Vector2(0.0, -10.0))
		_drop(pond, Vector3(0.0, 5.0 + offset, -10.0), Vector3.DOWN * 40.0)
		_run(pond, 20)
		assert_eq(_caught, 1, "offset %s" % offset)


func test_a_full_bucket_sinks_and_another_comes() -> void:
	var pond: PondSim = _pond(FloaterKind.Id.BUCKET, Vector2(0.0, -10.0))
	for _i: int in 3:
		var at: Vector2 = pond.floaters[0].at
		_drop(pond, Vector3(at.x, 1.0, at.y))
		_run(pond, 30)
	assert_eq(_caught, 3)
	assert_eq(pond.floaters[0].state, Floater.State.SINKING)
	_run(pond, int((Tuning.SINK_SECONDS + Tuning.RESPAWN_SECONDS + Tuning.SURFACE_SECONDS) * 60.0) + 5)
	assert_eq(pond.floaters.size(), 1)
	assert_eq(pond.floaters[0].state, Floater.State.AFLOAT)
	assert_eq(pond.floaters[0].apples, 0)


func test_water_and_land_are_told_apart() -> void:
	var pond: PondSim = PondSim.new(1)
	pond.missed.connect(func(_a: Apple, in_water: bool) -> void: _missed.append(in_water))
	_drop(pond, Vector3(0.0, 1.0, -12.0))
	_drop(pond, Vector3(20.0, 1.0, -12.0))
	_run(pond, 60)
	_missed.sort()
	assert_eq(_missed, [false, true] as Array[bool])


func test_ten_minutes_keep_everything_afloat_and_apart() -> void:
	for seed_value: int in 4:
		var pond: PondSim = PondSim.new(seed_value)
		pond.fill()
		var out: int = 0
		var most: int = 0
		for _i: int in 60 * 150:
			pond.step(TICK)
			most = maxi(most, pond.floaters.size())
			for floater: Floater in pond.floaters:
				if not floater.at.is_finite() or PondShape.reach(floater.at.x, floater.at.y) > Tuning.FLOAT_AREA + 0.05:
					out += 1
		assert_eq(out, 0, "seed %d: outside" % seed_value)
		assert_eq(most, Tuning.BUCKETS + Tuning.PAILS + Tuning.DUCKS + 1, "seed %d: how many" % seed_value)


func test_the_same_seed_gives_the_same_pond() -> void:
	var ponds: Array[PondSim] = [PondSim.new(42), PondSim.new(42), PondSim.new(43)]
	for pond: PondSim in ponds:
		pond.fill()
		_run(pond, 1200)
	assert_eq(ponds[0].floaters[0].at, ponds[1].floaters[0].at)
	assert_true(ponds[0].floaters[0].at != ponds[2].floaters[0].at, "another seed differs")
