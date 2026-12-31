class_name SmokeRun
extends Node
## Plays the real game by itself and quits: a round to its end, the pause, a new start and the title page.
##
##   <game> -- --smoke [--shots=<folder>]
##
## It prints SMOKE OK and exits with 0, or says what went wrong and exits with 1. GitHub runs it with the exported
## game on Windows and on a Mac. It keeps its hands off the player's own save file.

const SAVE: String = "user://smoke.json"
const LIMIT_SECONDS: float = 300.0

var game: Game
var _player: AutoPlayer = AutoPlayer.new()
var _shots: String = ""
var _errors: Errors = Errors.new()
var _began: int = Time.get_ticks_msec()


## Anything that the engine reports as an error fails the run.
class Errors extends Logger:
	var _lock: Mutex = Mutex.new()
	var _found: PackedStringArray = []

	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool,
			error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type == Logger.ERROR_TYPE_WARNING:
			return
		_lock.lock()
		_found.append("%s (%s:%d)" % [rationale if not rationale.is_empty() else code, file.get_file(), line])
		_lock.unlock()

	func found() -> PackedStringArray:
		_lock.lock()
		var copy: PackedStringArray = _found.duplicate()
		_lock.unlock()
		return copy


func _ready() -> void:
	OS.add_logger(_errors)
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("--shots="):
			_shots = argument.trim_prefix("--shots=")
			DirAccess.make_dir_recursive_absolute(_shots)
	game.save = SaveFile.new(SAVE)
	game.menu.use(game.save)
	_run()


func _exit_tree() -> void:
	OS.remove_logger(_errors)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))


func _process(_delta: float) -> void:
	if Time.get_ticks_msec() - _began > LIMIT_SECONDS * 1000.0:
		_end("it took longer than %d s" % LIMIT_SECONDS)


func _physics_process(_delta: float) -> void:
	if game.state != Game.State.PLAYING or game.game.finished:
		return
	# The same way as Game goes, so that sounds, kick and smoke are tried as well.
	if not game.game.trigger.held:
		_player.step(game.game)
		game.yaw = _player.yaw
	elif game.game.trigger.charge >= _player.wanted_charge():
		game.fire()


func _run() -> void:
	await _wait(1.0)
	await _shot("title")
	game.next_seed = 3
	game.round_seconds = 25.0
	game.start_round()
	await _wait(5.0)
	await _shot("round")
	await _wait(6.0)
	await _shot("gold")
	game.pause()
	var frozen: float = game.game.time_left
	await _wait(0.5)
	if game.game.time_left != frozen:
		return _end("the clock runs on in the pause")
	await _shot("pause")
	game.menu.show_settings(Menu.Page.PAUSE)
	await _wait(0.2)
	await _shot("settings")
	game.menu.back()
	game.resume()
	while game.state == Game.State.PLAYING:
		await get_tree().process_frame
	await _wait(0.4)
	await _shot("results")
	if game.state != Game.State.RESULTS or game.game.score <= 0:
		return _end("the round ended with %d points in state %d" % [game.game.score, game.state])
	var score: int = game.game.score
	if game.save.best != score:
		return _end("the best score was not kept")
	game.start_round()
	await _wait(1.0)
	if game.game.score != 0 or game.state != Game.State.PLAYING:
		return _end("a new round does not start fresh")
	game.show_title()
	await _wait(0.3)
	print("SMOKE: %d points, %d fps, %s, %s" % [score, roundi(Engine.get_frames_per_second()), RenderingServer.get_current_rendering_method(),
			RenderingServer.get_video_adapter_name()])
	_end("")


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true).timeout


func _shot(title: String) -> void:
	if _shots.is_empty() or DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var picture: Image = get_viewport().get_texture().get_image()
	picture.save_png(_shots.path_join(title + ".png"))
	if picture.get_pixel(0, 0) == picture.get_pixelv(picture.get_size() / 2) and picture.get_pixel(0, 0).get_luminance() < 0.01:
		push_error("the picture '%s' is black" % title)


func _end(problem: String) -> void:
	set_process(false)
	var problems: PackedStringArray = _errors.found()
	if not problem.is_empty():
		problems.append(problem)
	if problems.is_empty():
		print("SMOKE OK")
	else:
		printerr("SMOKE FAILED: ", "; ".join(problems))
	game.quit(0 if problems.is_empty() else 1)
