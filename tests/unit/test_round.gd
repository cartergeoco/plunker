extends TestCase

const TICK: float = 1.0 / 60.0


func _catch(game: Round, kind: FloaterKind.Id, times: int = 1) -> Floater:
	var floater: Floater = Floater.new(FloaterKind.of(kind), Vector2(0.0, -10.0))
	for _i: int in times:
		floater.apples += 1
		game.pond.caught.emit(floater, Apple.new(Vector3.ZERO, Vector3.ZERO))
	return floater


func test_a_streak_multiplies_and_a_full_bucket_doubles() -> void:
	var game: Round = Round.new(1)
	_catch(game, FloaterKind.Id.BUCKET, 3)
	assert_eq(game.score, 10 + 20 + 60)
	assert_eq(game.streak, 3)


func test_the_multiplier_has_a_limit() -> void:
	var game: Round = Round.new(1)
	for _i: int in 9:
		_catch(game, FloaterKind.Id.BUCKET)
	assert_eq(game.multiplier(), Tuning.MAX_MULTIPLIER)
	assert_eq(game.best_streak, 9)


func test_a_miss_ends_the_streak() -> void:
	var game: Round = Round.new(1)
	_catch(game, FloaterKind.Id.BUCKET, 2)
	game.pond.missed.emit(Apple.new(Vector3.ZERO, Vector3.ZERO), true)
	assert_eq(game.streak, 0)
	assert_eq(game.multiplier(), 1)
	assert_eq(game.best_streak, 2)


func test_the_duck_never_takes_more_than_there_is() -> void:
	var game: Round = Round.new(1)
	_catch(game, FloaterKind.Id.BUCKET)
	var duck: Floater = Floater.new(FloaterKind.of(FloaterKind.Id.DUCK), Vector2.ZERO)
	game.pond.duck_hit.emit(duck, Apple.new(Vector3.ZERO, Vector3.ZERO))
	assert_eq(game.score, 0)


func test_gold_adds_time() -> void:
	var game: Round = Round.new(1, 20.0)
	_catch(game, FloaterKind.Id.GOLD)
	assert_eq(game.time_left, 25.0)
	assert_eq(game.score, 75)


func test_the_round_waits_for_the_last_apple() -> void:
	var game: Round = Round.new(1, 1.0)
	assert_true(game.press(), "it charges")
	for _i: int in 50:
		game.step(TICK)
	assert_true(game.release(0.0) != null, "it throws")
	for _i: int in 15:
		game.step(TICK)
	assert_eq(game.time_left, 0.0)
	assert_false(game.finished, "the apple is still in the air")
	assert_false(game.press(), "but no new one can be thrown")
	for _i: int in 240:
		game.step(TICK)
	assert_true(game.finished, "now it is over")


func test_a_held_charge_is_dropped_at_the_end() -> void:
	var game: Round = Round.new(1, 0.5)
	game.press()
	for _i: int in 40:
		game.step(TICK)
	assert_true(game.finished, "over")
	assert_eq(game.release(0.0), null)
	assert_eq(game.throws, 0)


func test_the_trigger_reloads_and_swings() -> void:
	var trigger: Trigger = Trigger.new()
	assert_eq(trigger.release(), -1.0)
	assert_true(trigger.press(), "first press")
	assert_false(trigger.press(), "a second press does nothing")
	for _i: int in 600:
		trigger.step(TICK)
		if trigger.charge < 0.0 or trigger.charge > 1.0:
			assert_true(false, "charge out of range")
	trigger.release()
	assert_false(trigger.press(), "it reloads")
	trigger.step(Tuning.RELOAD_SECONDS)
	assert_true(trigger.press(), "ready again")


func test_medals() -> void:
	assert_eq(Round.medals_for(0), 0)
	assert_eq(Round.medals_for(Tuning.MEDALS[0]), 1)
	assert_eq(Round.medals_for(Tuning.MEDALS[2] + 1), 3)


## The game can be won: a steady hand gets every medal in nearly every round, a shaky one mostly the first.
func test_every_round_can_be_played() -> void:
	var shaky: int = 0
	var full: int = 0
	for seed_value: int in 6:
		var steady: int = _play(seed_value, 0.0, 0.0)
		assert_true(Round.medals_for(steady) >= 2, "seed %d: a steady hand got %d" % [seed_value, steady])
		full += int(Round.medals_for(steady) == 3)
		var weak: int = _play(seed_value, 0.05, 0.035)
		shaky += mini(1, Round.medals_for(weak))
		print("  seed %d: steady %d, shaky %d" % [seed_value, steady, weak])
	assert_true(full >= 5, "a steady hand gets everything in %d of 6 rounds" % full)
	assert_true(shaky >= 4, "a shaky hand gets a medal in %d of 6 rounds" % shaky)


func _play(seed_value: int, aim: float, charge: float) -> int:
	var game: Round = Round.new(seed_value)
	var player: AutoPlayer = AutoPlayer.new()
	var hand: RandomNumberGenerator = RandomNumberGenerator.new()
	hand.seed = seed_value
	game.pond.fill()
	for _i: int in 60 * 300:
		if game.finished:
			break
		player.step(game, hand.randfn(0.0, aim), hand.randfn(0.0, charge))
		game.step(TICK)
	assert_true(game.finished, "seed %d ends" % seed_value)
	return game.score
