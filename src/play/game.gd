class_name Game
extends Node
## The whole game: title, round, pause and results. It carries input to the round and what happens to the eyes and ears.

enum State { TITLE, PLAYING, PAUSED, RESULTS }

const MOUSE_TURN: float = 0.0021
const KEY_TURN: float = 0.95

@export var pond_view: PondView
@export var mortar: Mortar
@export var dots: AimDots
@export var camera: CameraRig
@export var popups: Popups
@export var sounds: Sounds
@export var hud: Hud
@export var menu: Menu

var state: State = State.TITLE
var game: Round
var yaw: float = 0.0
## The tests and the smoke run set these.
var next_seed: int = 0
var round_seconds: float = Tuning.ROUND_SECONDS
var save: SaveFile = SaveFile.new()
var _last_second: int = 0
var _taught: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	save.read()
	menu.use(save)
	_apply_settings()
	menu.play_pressed.connect(start_round)
	menu.resume_pressed.connect(resume)
	menu.title_pressed.connect(show_title)
	menu.quit_pressed.connect(quit)
	menu.settings_changed.connect(_apply_settings)
	menu.clicked.connect(func() -> void: sounds.play(&"click"))
	get_tree().auto_accept_quit = false
	show_title()
	if "--smoke" in OS.get_cmdline_user_args():
		var smoke: SmokeRun = SmokeRun.new()
		smoke.game = self
		add_child(smoke)


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_WM_CLOSE_REQUEST:
			quit()
		NOTIFICATION_APPLICATION_FOCUS_OUT:
			if state == State.PLAYING and not "--smoke" in OS.get_cmdline_user_args():
				pause()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"pause"):
		if state == State.PLAYING:
			pause()
		else:
			menu.back()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed(&"fullscreen"):
		save.fullscreen = not save.fullscreen
		_apply_settings()
		return
	if state != State.PLAYING:
		return
	var motion: InputEventMouseMotion = event as InputEventMouseMotion
	if motion != null:
		turn(motion.screen_relative.x * MOUSE_TURN * save.sensitivity)
	elif event.is_action_pressed(&"fire"):
		game.press()
	elif event.is_action_released(&"fire"):
		fire()


func _process(delta: float) -> void:
	if state != State.PLAYING:
		return
	turn(Input.get_axis(&"aim_left", &"aim_right") * KEY_TURN * save.sensitivity * delta)
	mortar.yaw = yaw
	mortar.charge = game.trigger.charge if game.trigger.held else 0.0
	camera.yaw = yaw
	dots.visible = game.open()
	dots.aim(yaw, game.trigger.charge if game.trigger.held else 0.0)
	hud.set_charge(game.trigger.charge, game.trigger.held)
	hud.set_time(game.time_left)


func _physics_process(delta: float) -> void:
	if state != State.PLAYING:
		return
	game.step(delta)
	pond_view.follow(delta)
	var second: int = ceili(game.time_left)
	if second != _last_second and second <= int(Hud.WARN_SECONDS) and second > 0:
		sounds.play(&"tick", 1.0 if second > 3 else 1.3)
	_last_second = second


func turn(by: float) -> void:
	yaw = clampf(yaw + by, -Tuning.MAX_YAW, Tuning.MAX_YAW)


func fire() -> void:
	if state != State.PLAYING:
		return
	var charge: float = game.trigger.charge
	if game.release(yaw) == null:
		return
	mortar.fire()
	camera.kick(0.4 + 0.6 * charge)
	sounds.play(&"launch", 1.12 - 0.25 * charge)
	_taught = true
	hud.set_hint("")


func start_round() -> void:
	game = Round.new(next_seed if next_seed != 0 else randi(), round_seconds)
	next_seed = 0
	yaw = 0.0
	_last_second = 0
	pond_view.show_pond(game.pond)
	game.pond.fill()
	game.scored.connect(_on_scored)
	game.streak_changed.connect(_on_streak_changed)
	game.time_added.connect(hud.add_time)
	game.over.connect(_on_over, CONNECT_DEFERRED)
	game.pond.surfaced.connect(_on_surfaced)
	game.pond.clonked.connect(func(_floater: Floater, _apple: Apple) -> void: sounds.play(&"clonk", randf_range(0.92, 1.08)))
	game.pond.sinking.connect(func(_floater: Floater) -> void: sounds.play(&"gurgle", randf_range(0.9, 1.1), -4.0))
	game.pond.missed.connect(_on_missed)
	hud.reset()
	hud.set_hint("" if _taught else "Move the mouse to aim. Hold the left button or Space to charge, let go to throw.")
	sounds.play(&"start")
	_enter(State.PLAYING)


func pause() -> void:
	if state != State.PLAYING:
		return
	game.trigger.cancel()
	_enter(State.PAUSED)
	menu.show_pause()


func resume() -> void:
	if state == State.PAUSED:
		_enter(State.PLAYING)


func show_title() -> void:
	game = null
	pond_view.clear()
	_enter(State.TITLE)
	menu.show_title()


func quit(code: int = 0) -> void:
	save.write()
	await sounds.fall_silent()
	get_tree().quit(code)


## Every change of state goes through here, so the pointer, the pause and the pages always fit together.
func _enter(next: State) -> void:
	state = next
	var playing: bool = next == State.PLAYING
	get_tree().paused = next == State.PAUSED
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if playing else Input.MOUSE_MODE_VISIBLE
	camera.idle = next == State.TITLE
	hud.visible = playing or next == State.PAUSED
	dots.visible = playing
	mortar.charge = 0.0
	if playing:
		menu.close()


func _apply_settings() -> void:
	Sounds.set_volume(save.volume)
	if DisplayServer.get_name() != "headless":
		var mode: DisplayServer.WindowMode = DisplayServer.WINDOW_MODE_FULLSCREEN if save.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
		var now: DisplayServer.WindowMode = DisplayServer.window_get_mode()
		# A maximized window is left as it is unless full screen is really switched.
		if (now == DisplayServer.WINDOW_MODE_FULLSCREEN) != save.fullscreen:
			DisplayServer.window_set_mode(mode)
	save.write()


func _on_surfaced(floater: Floater) -> void:
	if floater.kind.id == FloaterKind.Id.GOLD:
		sounds.play(&"gold", 0.75, -5.0)


func _on_scored(floater: Floater, gained: int, full: bool, bounced: bool) -> void:
	hud.set_score(game.score)
	var at: Vector3 = Vector3(floater.at.x, floater.kind.rim + 0.5, floater.at.y)
	if floater.kind.id == FloaterKind.Id.DUCK:
		sounds.play(&"quack")
		popups.show_at(at, str(gained) if gained < 0 else "Quack!", Look.RED)
		return
	# Each apple in a row sounds a little higher.
	sounds.play(&"plunk", pow(2.0, mini(game.streak - 1, 7) / 12.0))
	var text: String = "+%d" % gained
	if floater.kind.id == FloaterKind.Id.GOLD:
		sounds.play(&"gold")
		text = "GOLD  " + text
	elif full:
		sounds.play(&"full")
		text = "FULL  " + text
	elif bounced:
		text = "Off the rim  " + text
	popups.show_at(at, text, Look.GOLD if full else Look.CREAM)


func _on_streak_changed(streak: int) -> void:
	hud.set_streak(streak)
	if streak == Tuning.MAX_MULTIPLIER:
		sounds.play(&"streak")


func _on_missed(apple: Apple, in_water: bool) -> void:
	sounds.play(&"splash" if in_water else &"thud", randf_range(0.9, 1.1), -clampf(Vector2(apple.at.x, apple.at.z).length() * 0.25, 0.0, 6.0))


func _on_over() -> void:
	# The round may have been left in the same moment.
	if state != State.PLAYING or not game.finished:
		return
	var new_best: bool = game.score > save.best
	if new_best:
		save.best = game.score
		save.write()
	sounds.play(&"over")
	_enter(State.RESULTS)
	menu.show_results(game, new_best)
