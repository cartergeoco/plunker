class_name MovementCheck
extends Node
## Goes through every move on the test course by itself, measures it and quits: with 0 if all is as PlayerTuning says.
## `plunk check` runs it without a window, GitHub also with the exported game on Windows and on a Mac. With
## --shots=<folder> and a window it takes pictures instead of wandering about at random.

## Its own settings, so that the player's stay as they are.
const SAVE: String = "user://check.json"
const TICK: float = 1.0 / 60.0
const WANDER_SEEDS: Array[int] = [1, 2, 3, 4, 5, 6]
const WANDER_SECONDS: float = 40.0

var _course: MovementTest
var _player: Player
var _want: MoveIntent
var _tuning: PlayerTuning
var _problems: PackedStringArray = []
var _shots: String = ""
var _errors: ErrorLog = ErrorLog.new()


func _init(course: MovementTest) -> void:
	_course = course


func _ready() -> void:
	OS.add_logger(_errors)
	_player = _course.player
	_want = _player.intent
	_tuning = _player.tuning
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("--shots="):
			_shots = argument.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(_shots)
	_run()


func _exit_tree() -> void:
	OS.remove_logger(_errors)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))


func _run() -> void:
	await _ticks(30)
	await _shot("start")
	await _running()
	await _jumping()
	await _late_and_early_jumps()
	await _stairs()
	await _stairs_at_every_pace()
	await _ramps()
	await _ledges()
	await _low_passages()
	await _sliding()
	await _dodging()
	await _riding()
	await _loose_things()
	await _walls()
	await _pausing()
	await _sounding()
	# The pictures are of the moves above.
	if _shots.is_empty():
		await _wandering()
	_problems.append_array(_errors.found())
	if _problems.is_empty():
		print("MOVEMENT OK  %s, %s" % [RenderingServer.get_current_rendering_method(), RenderingServer.get_video_adapter_name()])
	else:
		printerr("MOVEMENT FAILED:\n  ", "\n  ".join(_problems))
	await _course.audio.fall_silent()
	get_tree().quit(0 if _problems.is_empty() else 1)


func _running() -> void:
	await _place(Vector3(0.0, 0.0, 30.0))
	_want.move = Vector2(0.0, 1.0)
	await _ticks(9)
	_near(_player.speed(), _tuning.walk_speed, 0.3, "walking speed after 0.15 s")
	_want.sprint = true
	await _ticks(20)
	_near(_player.speed(), _tuning.sprint_speed, 0.05, "sprinting speed")
	_want.clear()
	await _ticks(15)
	_near(_player.speed(), 0.0, 0.01, "speed 0.25 s after letting go")
	_want.move = Vector2(0.0, -1.0)
	_want.sprint = true
	await _ticks(20)
	_near(_player.speed(), _tuning.walk_speed * _tuning.backward_share, 0.05, "backwards, where nobody sprints")
	_want.clear()


func _jumping() -> void:
	var full: Vector2 = await _jump_from(Vector3(0.0, 0.0, 25.0), 60)
	_near(full.x, _tuning.jump_height, 0.03, "height of a full jump")
	_near(full.y, 0.65, 0.05, "seconds in the air")
	var hop: Vector2 = await _jump_from(Vector3(0.0, 0.0, 25.0), 3)
	_is(hop.x > 0.3 and hop.x < _tuning.jump_height * 0.75, "a tapped jump is lower: %.2f m" % hop.x)


## Height and seconds of a jump with the button held for some ticks.
func _jump_from(at: Vector3, held: int) -> Vector2:
	await _place(at)
	var ground: float = _player.global_position.y
	var highest: float = 0.0
	_want.jump = true
	_want.jump_held = true
	for tick: int in 120:
		if tick == held:
			_want.jump_held = false
		await _ticks(1)
		highest = maxf(highest, _player.global_position.y - ground)
		if _player.on_ground():
			_want.clear()
			return Vector2(highest, (tick + 1) * TICK)
	_want.clear()
	return Vector2(highest, INF)


func _late_and_early_jumps() -> void:
	await _place(Vector3(20.5, 2.0, -4.0), PI)
	_want.move = Vector2(0.0, 1.0)
	await _until(func() -> bool: return not _player.on_ground(), 90)
	await _ticks(4)
	_want.jump = true
	_want.jump_held = true
	await _ticks(2)
	_is(_player.velocity.y > 3.0, "a jump just after the edge counts")
	_want.clear()
	await _until(_player.on_ground, 120)
	await _place(Vector3(20.5, 2.0, -4.0), PI)
	_want.move = Vector2(0.0, 1.0)
	await _until(func() -> bool: return not _player.on_ground(), 90)
	await _ticks(10)
	_want.jump = true
	await _ticks(2)
	_is(_player.velocity.y < 0.0, "a jump long after the edge does not count")
	_want.move = Vector2.ZERO
	await _until(func() -> bool: return _player.global_position.y < 0.45, 120)
	_want.jump = true
	_want.jump_held = true
	await _ticks(8)
	_is(_player.velocity.y > 2.0, "a jump just before landing is kept")
	_want.clear()


func _stairs() -> void:
	for x: float in [-12.0, -17.0]:
		await _place(Vector3(x, 0.0, 6.0))
		_want.move = Vector2(0.0, 1.0)
		_want.sprint = true
		await _until(func() -> bool: return _player.global_position.z < 0.8, 120)
		var slowest: float = INF
		var flew: int = 0
		for _i: int in 50:
			await _ticks(1)
			slowest = minf(slowest, _player.speed())
			flew += 0 if _player.on_ground() else 1
			if _player.global_position.z < -4.0:
				break
		_near(_player.global_position.y, 2.0, 0.05, "top of the stairs at %s" % x)
		_is(flew == 0, "never in the air on the way up, but %d ticks at %s" % [flew, x])
		_is(slowest > 7.0, "stairs do not slow down, but %.1f at %s" % [slowest, x])
		if x == -12.0:
			await _shot("stairs")
		await _place(Vector3(x, 2.0, -4.0), PI)
		_want.move = Vector2(0.0, 1.0)
		flew = 0
		for _i: int in 90:
			await _ticks(1)
			flew += 0 if _player.on_ground() else 1
		_near(_player.global_position.y, 0.0, 0.05, "foot of the stairs at %s" % x)
		_is(flew == 0, "walking down stays on the steps, but %d ticks in the air at %s" % [flew, x])
	_want.clear()


## Where on a tread the feet land decides whether an edge holds them, so the stairs are climbed from many starts.
func _stairs_at_every_pace() -> void:
	for x: float in [-12.0, -17.0]:
		for pace: String in ["walking", "sprinting", "crouching", "half"]:
			var failed: int = 0
			for start: int in 8:
				await _place(Vector3(x, 0.0, 2.0 + start * 0.037), 0.0 if start % 2 == 0 else 0.2)
				_want.move = Vector2(0.0, 0.5 if pace == "half" else 1.0)
				_want.sprint = pace == "sprinting"
				_want.crouch = pace == "crouching"
				var flew: bool = false
				for _i: int in 260:
					await _ticks(1)
					flew = flew or not _player.on_ground()
					if flew or _player.global_position.z < -4.0:
						break
				failed += 1 if flew or absf(_player.global_position.y - 2.0) > 0.05 else 0
				_want.clear()
			_is(failed == 0, "%s up the stairs at %s fails from %d of 8 starts" % [pace, x, failed])


func _ramps() -> void:
	var x: float = -24.0
	for degrees: int in [15, 30, 44, 55]:
		await _place(Vector3(x, 0.0, 3.0))
		_want.move = Vector2(0.0, 1.0)
		var top: float = -3.0 / tan(deg_to_rad(degrees)) - 1.5
		await _until(func() -> bool: return _player.global_position.z < top, 260)
		var height: float = _player.global_position.y
		if degrees < 50:
			_near(height, 3.0, 0.05, "top of the %d degree ramp" % degrees)
			await _place(Vector3(x, 0.0, 0.0) + Vector3(0.0, 1.5, -1.5 / tan(deg_to_rad(degrees))))
			await _ticks(30)
			var before: Vector3 = _player.global_position
			await _ticks(60)
			_near(_player.global_position.distance_to(before), 0.0, 0.01, "standing still on %d degrees" % degrees)
		else:
			_is(height < 1.0, "%d degrees are too steep, but the player got to %.1f m" % [degrees, height])
		x -= 5.0
	_want.clear()


func _ledges() -> void:
	var x: float = 7.0
	for height: float in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
		await _place(Vector3(x, 0.0, 3.0))
		_want.move = Vector2(0.0, 1.0)
		await _until(func() -> bool: return _player.global_position.z < 0.4, 90)
		_want.jump = true
		_want.jump_held = true
		await _ticks(24)
		if height == 2.0:
			await _shot("climb")
		await _ticks(46)
		var there: float = _player.global_position.y
		if height < 2.9:
			_near(there, height, 0.03, "standing on the %.1f m ledge" % height)
		else:
			_near(there, 0.0, 0.03, "back on the ground before the %.1f m ledge" % height)
		_want.clear()
		x += 4.5
	# A sprinting jump over the gaps, the widest one just catches the edge.
	for gap: Vector3 in [Vector3(4.0, 3.0, 0.0), Vector3(11.0, 4.5, 0.0), Vector3(19.5, 6.0, 0.0)]:
		await _place(Vector3(gap.x - 1.6, 2.4, -22.0), -PI * 0.5)
		_want.move = Vector2(0.0, 1.0)
		_want.sprint = true
		await _until(func() -> bool: return _player.global_position.x > gap.x + 1.75, 90)
		_want.jump = true
		_want.jump_held = true
		await _until(func() -> bool: return _player.global_position.x > gap.x + 2.6 + gap.y, 90)
		_want.clear()
		await _ticks(20)
		_near(_player.global_position.y, 2.4, 0.05, "across the gap of %.1f m" % gap.y)


func _low_passages() -> void:
	await _place(Vector3(-5.75, 0.0, -8.0))
	_want.move = Vector2(0.0, 1.0)
	await _ticks(90)
	_is(_player.global_position.z > -10.0, "nobody walks upright into the tunnel")
	_want.crouch = true
	await _ticks(60)
	_is(_player.global_position.z < -11.0, "crouching gets into the tunnel")
	_near(_player.speed(), _tuning.crouch_speed, 0.05, "crouching speed")
	await _shot("tunnel")
	_want.crouch = false
	_want.jump = true
	await _ticks(20)
	_is(_player.crouched and _player.on_ground(), "there is no room to stand up or jump in the tunnel")
	await _ticks(200)
	_is(not _player.crouched and _player.global_position.z < -18.0, "behind the tunnel the player stands up again")
	_want.clear()
	await _place(Vector3(-18.0, 0.0, -12.0))
	_want.move = Vector2(0.0, 1.0)
	_want.sprint = true
	await _ticks(60)
	_is(_player.global_position.z < -18.0, "the door is wide enough")
	await _shot("room")
	_want.clear()


func _sliding() -> void:
	await _place(Vector3(0.0, 0.0, 10.0))
	_want.move = Vector2(0.0, 1.0)
	_want.sprint = true
	await _until(func() -> bool: return _player.global_position.z < 4.0, 90)
	var from: float = _player.global_position.z
	_want.dodge = true
	await _ticks(2)
	_is(_player.state == Player.State.SLIDE, "dodging in a sprint slides")
	_near(_player.speed(), _tuning.slide_speed, 0.4, "speed at the start of a slide")
	await _ticks(16)
	await _shot("slide")
	await _until(func() -> bool: return _player.state != Player.State.SLIDE, 150)
	var length: float = from - _player.global_position.z
	_is(length > 6.0 and length < 9.0, "a slide on even ground is 6 to 9 m long: %.1f" % length)
	_want.clear()
	# Down the hill the slope keeps it going.
	await _place(Vector3(-6.0, 8.0, -55.0), PI)
	_want.move = Vector2(0.0, 1.0)
	_want.sprint = true
	await _until(func() -> bool: return _player.global_position.z > -52.2, 90)
	_want.crouch = true
	var flew: int = 0
	await _ticks(75)
	flew = 0 if _player.on_ground() else 1
	_is(_player.state == Player.State.SLIDE and flew == 0, "still sliding on the slope")
	_is(_player.speed() > _tuning.slide_speed - 1.0, "the slope keeps up the speed: %.1f" % _player.speed())
	await _shot("hill")
	var fast: float = _player.speed()
	_want.jump = true
	_want.jump_held = true
	await _ticks(5)
	_is(_player.state == Player.State.AIR and _player.speed() > fast - 0.5, "a jump out of a slide keeps the speed")
	_want.clear()


func _dodging() -> void:
	for move: Vector2 in [Vector2(1.0, 0.0), Vector2(0.0, -1.0), Vector2.ZERO]:
		await _place(Vector3(0.0, 0.0, 25.0))
		_want.move = move
		_want.dodge = true
		await _ticks(1)
		_want.move = Vector2.ZERO
		await _ticks(5)
		_want.dodge = true
		await _ticks(40)
		var moved: Vector3 = _player.global_position - Vector3(0.0, 0.0, 25.0)
		_is(moved.length() > 2.2 and moved.length() < 3.2, "one dodge is 2.2 to 3.2 m: %.2f" % moved.length())
		var way: Vector2 = move if move != Vector2.ZERO else Vector2(0.0, 1.0)
		_is(Vector2(moved.x, -moved.z).normalized().dot(way) > 0.99, "a dodge goes where it is pointed: %s" % way)
	await _place(Vector3(0.0, 0.0, 25.0))
	_want.jump = true
	_want.jump_held = true
	await _ticks(15)
	_want.dodge = true
	await _ticks(2)
	_is(_player.state == Player.State.DODGE, "one dodge in the air")
	await _until(_player.on_ground, 90)
	_want.clear()


func _riding() -> void:
	var ferry: TestMover = _course.get_node("Movers/Ferry")
	await _place(ferry.global_position + Vector3(0.0, 0.25, 0.0))
	await _ticks(20)
	var offset: Vector3 = _player.global_position - ferry.global_position
	await _ticks(500)
	var drift: float = (_player.global_position - ferry.global_position).distance_to(offset)
	_is(drift < 0.15, "standing still on the ferry, but moved by %.2f m" % drift)
	var lift: TestMover = _course.get_node("Movers/Lift")
	await _place(lift.global_position + Vector3(0.0, 0.25, 0.0))
	var flew: int = 0
	await _ticks(20)
	for _i: int in 720:
		await _ticks(1)
		flew += 0 if _player.on_ground() else 1
	_is(flew < 3, "the lift does not lose the player, but %d ticks in the air" % flew)


func _loose_things() -> void:
	_course.restart()
	await _ticks(60)
	var heavy: TestCrate = _course.get_node("Loose/Heavy")
	var light: TestCrate = _course.get_node("Loose/Crate1")
	var heavy_from: Vector3 = heavy.global_position
	var light_from: Vector3 = light.global_position
	_is(light_from.distance_to(Vector3(-9.86, 0.4, 10.0)) < 0.05, "the crates stand still by themselves")
	await _place(Vector3(-13.0, 0.0, 14.0))
	_want.move = Vector2(0.0, 1.0)
	await _ticks(120)
	var heavy_moved: float = heavy.global_position.distance_to(heavy_from)
	await _place(Vector3(-9.86, 0.0, 14.0))
	_want.move = Vector2(0.0, 1.0)
	_want.sprint = true
	await _ticks(45)
	await _shot("crates")
	await _ticks(75)
	var light_moved: float = light.global_position.distance_to(light_from)
	_is(light_moved > 1.0 and light_moved < 15.0, "a light crate is shoved away: %.2f m" % light_moved)
	_is(heavy_moved < light_moved and heavy_moved < 5.0, "a heavy one resists: %.2f m" % heavy_moved)
	_want.clear()
	await _place(Vector3(-18.0, 0.7, 12.0))
	await _ticks(60)
	var plank: TestCrate = _course.get_node("Loose/Plank")
	_is(absf(plank.global_rotation.x) > 0.08, "the seesaw tips under the player: %.2f" % plank.global_rotation.x)
	_course.restart()


## Straight at walls with everything that is fast.
func _walls() -> void:
	for x: float in [-20.0, -16.0]:
		await _place(Vector3(x, 0.0, -19.0), 0.0 if x < -18.0 else PI * -0.5)
		_want.move = Vector2(0.0, 1.0)
		_want.sprint = true
		for _i: int in 5:
			_want.dodge = true
			await _ticks(50)
		var at: Vector3 = _player.global_position
		_is(at.z > -23.0 and at.x < -13.9 and at.y < 0.1, "thin walls hold: %s" % at)
	_want.clear()
	await _place(Vector3(-54.0, 0.0, 34.0), PI * 0.75)
	_want.move = Vector2(0.0, 1.0)
	_want.sprint = true
	_want.dodge = true
	await _ticks(60)
	_is(absf(_player.global_position.x) < 55.0 and _player.global_position.z < 35.0, "the corner holds")
	_want.clear()


## Everything stands still in the pause and goes on after it, and starting again starts afresh.
func _pausing() -> void:
	await _place(Vector3(0.0, 0.0, 25.0))
	_want.move = Vector2(0.0, 1.0)
	await _ticks(20)
	_course.pause()
	var ferry: TestMover = _course.get_node("Movers/Ferry")
	var before: Array[Vector3] = [_player.global_position, ferry.global_position]
	await _ticks(20)
	_is(before == [_player.global_position, ferry.global_position], "nothing moves in the pause")
	await _shot("pause")
	_course.resume()
	_want.move = Vector2(0.0, 1.0)
	await _ticks(20)
	_is(_player.global_position.distance_to(before[0]) > 1.0, "the player goes on after the pause")
	_course.restart()
	await _ticks(2)
	_is(_player.global_position.distance_to(_course.start.global_position) < 0.1 and _player.speed() < 0.1, "starting again starts at the start")
	_want.clear()


## Every move is heard, once, and on the right ground.
func _sounding() -> void:
	var audio: PlayerAudio = _course.audio
	var heard: Array[StringName] = []
	var loudness: Dictionary[StringName, float] = {}
	var listen: Callable = func(sound: StringName, volume: float) -> void:
		heard.append(sound)
		loudness[sound] = volume
	audio.played.connect(listen)

	await _place(Vector3(0.0, 0.0, 30.0))
	heard.clear()
	_want.move = Vector2(0.0, 1.0)
	await _ticks(120)
	_heard(heard, {&"step_hard": 5}, "two seconds of walking")
	var walking: float = loudness.get(&"step_hard", 0.0)
	_want.sprint = true
	await _ticks(60)
	_is(loudness.get(&"step_hard", 0.0) > walking + 2.0, "sprinting is louder than walking")
	_want.clear()
	await _ticks(30)
	heard.clear()
	await _ticks(60)
	_heard(heard, {}, "standing still")
	_want.crouch = true
	_want.move = Vector2(0.0, 1.0)
	await _ticks(120)
	_is(loudness.get(&"step_hard", 0.0) < walking - 4.0, "crouching is quieter than walking")
	_want.clear()
	await _ticks(20)
	_is(heard.count(&"crouch") == 1 and heard.count(&"stand") == 1, "going down and up again are heard once: %s" % [heard])

	await _place(Vector3(0.0, 0.0, 25.0))
	heard.clear()
	_want.jump = true
	_want.jump_held = true
	await _ticks(60)
	_heard(heard, {&"step_hard": 1, &"jump": 1, &"land_hard": 1}, "a jump")
	_want.clear()
	heard.clear()
	_want.dodge = true
	await _ticks(40)
	_heard(heard, {&"dodge": 1}, "a dodge")
	_want.clear()

	await _place(Vector3(0.0, 0.0, 10.0))
	_want.move = Vector2(0.0, 1.0)
	_want.sprint = true
	await _until(func() -> bool: return _player.global_position.z < 4.0, 90)
	heard.clear()
	_want.dodge = true
	await _ticks(12)
	_heard(heard, {&"slide_start": 1}, "a slide")
	_is(audio.is_scraping(), "the sole scrapes during the slide")
	_want.clear()
	await _until(func() -> bool: return _player.state != Player.State.SLIDE, 150)
	await _ticks(15)
	_is(not audio.is_scraping(), "the scraping ends with the slide")

	# The 1.5 m ledge.
	await _place(Vector3(16.0, 0.0, 3.0))
	_want.move = Vector2(0.0, 1.0)
	await _until(func() -> bool: return _player.global_position.z < 0.4, 90)
	heard.clear()
	_want.jump = true
	_want.jump_held = true
	await _until(func() -> bool: return _player.state == Player.State.CLIMB, 60)
	_want.move = Vector2.ZERO
	await _ticks(50)
	_heard(heard, {&"step_hard": 2, &"jump": 1, &"climb": 1}, "a climb")
	_want.clear()

	for place: Vector3 in [Vector3(-12.0, 2.0, -3.5), Vector3(-17.0, 2.0, -3.5)]:
		var ground: String = "wood" if place.x > -15.0 else "metal"
		await _place(place)
		heard.clear()
		_want.jump = true
		await _ticks(50)
		_heard(heard, {StringName("step_" + ground): 1, &"jump": 1, StringName("land_" + ground): 1}, "a jump on " + ground)
		_want.clear()
	audio.played.disconnect(listen)


func _heard(sounds: Array[StringName], wanted: Dictionary[StringName, int], what: String) -> void:
	var counts: Dictionary[StringName, int] = {}
	for sound: StringName in sounds:
		counts[sound] = counts.get(sound, 0) + 1
	_is(counts == wanted, "%s sounds like %s instead of %s" % [what, counts, wanted])


## Random presses for a few minutes. Whatever happens, the player stays in the world and out of the walls.
func _wandering() -> void:
	var space: PhysicsDirectSpaceState3D = _player.get_world_3d().direct_space_state
	var core: SphereShape3D = SphereShape3D.new()
	core.radius = 0.2
	var query: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	query.shape = core
	query.exclude = [_player.get_rid()]
	var moves: Dictionary[int, int] = {}
	for number: int in WANDER_SEEDS:
		var dice: RandomNumberGenerator = RandomNumberGenerator.new()
		dice.seed = number
		_course.restart()
		await _place(Vector3(dice.randf_range(-20.0, 20.0), 0.0, 14.0), dice.randf_range(-PI, PI))
		var inside: int = 0
		for tick: int in int(WANDER_SECONDS / TICK):
			if tick % 12 == 0:
				_want.move = Vector2(dice.randf_range(-0.6, 0.6), dice.randf_range(-0.3, 1.0)).limit_length(1.0)
				_want.sprint = dice.randf() < 0.6
				_want.crouch = dice.randf() < 0.2
				_want.jump_held = dice.randf() < 0.6
				_want.jump = _want.jump_held
				_want.dodge = dice.randf() < 0.2
				_player.look(Vector2(dice.randf_range(-0.5, 0.5), dice.randf_range(-0.2, 0.2)))
			await _ticks(1)
			moves[_player.state] = moves.get(_player.state, 0) + 1
			var at: Vector3 = _player.global_position
			if not at.is_finite() or at.y < -0.1 or absf(at.x) > 55.0 or at.z > 35.0 or at.z < -65.0:
				_problems.append("wander %d left the world at %s after %d ticks" % [number, at, tick])
				return
			query.transform = Transform3D(Basis.IDENTITY, at + Vector3.UP * 0.6)
			inside = inside + 1 if not space.intersect_shape(query, 1).is_empty() else 0
			if inside > 10:
				_problems.append("wander %d is stuck inside something at %s after %d ticks" % [number, at, tick])
				return
	_want.clear()
	for each: String in Player.State:
		_is(moves.get(Player.State[each], 0) > 0, "wandering came across %s" % each)


func _place(at: Vector3, yaw: float = 0.0) -> void:
	_player.respawn(at + Vector3.UP * 0.01, yaw)
	await _ticks(4)


func _ticks(count: int) -> void:
	for _i: int in count:
		await get_tree().physics_frame
	# physics_frame comes before the nodes move. What was asked for last is done with the tick after it.


func _until(done: Callable, most: int) -> void:
	for _i: int in most:
		if done.call():
			return
		await _ticks(1)


func _near(value: float, wanted: float, within: float, what: String) -> void:
	_is(absf(value - wanted) <= within, "%s: %.2f instead of %.2f" % [what, value, wanted])


func _is(right: bool, what: String) -> void:
	if not right:
		_problems.append(what)


func _shot(title: String) -> void:
	if _shots.is_empty() or DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var picture: Image = get_viewport().get_texture().get_image()
	_is(picture.save_png(_shots.path_join(title + ".png")) == OK, "the picture '%s' can be written" % title)
	_is(picture.get_pixel(0, 0).get_luminance() > 0.01, "the picture '%s' is not black" % title)
