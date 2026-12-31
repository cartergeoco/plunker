class_name Round
extends RefCounted
## One game from the first throw to the last splash: the clock, the score and the streak.

signal scored(floater: Floater, gained: int, full: bool, bounced: bool)
signal streak_changed(streak: int)
signal time_added(seconds: float)
signal over

var pond: PondSim
var trigger: Trigger = Trigger.new()
var time_left: float = Tuning.ROUND_SECONDS
var score: int = 0
## Catches in a row.
var streak: int = 0
var best_streak: int = 0
var throws: int = 0
var catches: int = 0
var finished: bool = false


func _init(seed_value: int, seconds: float = Tuning.ROUND_SECONDS) -> void:
	time_left = seconds
	pond = PondSim.new(seed_value)
	pond.caught.connect(_on_caught)
	pond.duck_hit.connect(_on_duck_hit)
	pond.missed.connect(_on_missed)


func multiplier() -> int:
	return clampi(streak, 1, Tuning.MAX_MULTIPLIER)


## Throws are open while the clock runs.
func open() -> bool:
	return time_left > 0.0 and not finished


func press() -> bool:
	return open() and trigger.press()


## The thrown apple, or null.
func release(yaw: float) -> Apple:
	var charge: float = trigger.release()
	if charge < 0.0 or not open():
		return null
	var apple: Apple = pond.throw_apple(clampf(yaw, -Tuning.MAX_YAW, Tuning.MAX_YAW), charge)
	if apple != null:
		throws += 1
	return apple


func step(delta: float) -> void:
	if finished:
		return
	time_left = maxf(0.0, time_left - delta)
	trigger.step(delta)
	if time_left <= 0.0:
		trigger.cancel()
	pond.step(delta)
	# What is in the air when the clock stops still counts, and a golden catch may even start the clock again.
	if time_left <= 0.0 and pond.apples.is_empty():
		finished = true
		over.emit()


## 0 to 3.
static func medals_for(points: int) -> int:
	var won: int = 0
	for needed: int in Tuning.MEDALS:
		if points >= needed:
			won += 1
	return won


func _on_caught(floater: Floater, apple: Apple) -> void:
	catches += 1
	_set_streak(streak + 1)
	var full: bool = floater.apples >= floater.kind.capacity
	var gained: int = floater.kind.points * multiplier()
	if full and floater.kind.capacity > 1:
		gained *= Tuning.FULL_BONUS
	score += gained
	if floater.kind.bonus_seconds > 0.0:
		time_left += floater.kind.bonus_seconds
		time_added.emit(floater.kind.bonus_seconds)
	scored.emit(floater, gained, full, apple.bounced)


func _on_duck_hit(floater: Floater, _apple: Apple) -> void:
	var lost: int = mini(score, -floater.kind.points)
	score -= lost
	_set_streak(0)
	scored.emit(floater, -lost, false, false)


func _on_missed(_apple: Apple, _in_water: bool) -> void:
	_set_streak(0)


func _set_streak(value: int) -> void:
	if value == streak:
		return
	streak = value
	best_streak = maxi(best_streak, streak)
	streak_changed.emit(streak)
