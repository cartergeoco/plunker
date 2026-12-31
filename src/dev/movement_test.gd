class_name MovementTest
extends Node3D
## The test course for the player: starts, pauses and resets it, and shows how fast the player is.
##
##   <game> -- --check [--shots=<folder>]    runs through all moves by itself, see MovementCheck

const FALLEN: float = -12.0
const HELP: String = "WASD move    Mouse look    Shift sprint    Space jump    C crouch    Ctrl dodge    Shift + Ctrl or C slide\nRun and jump at a ledge to climb it    R start again    Esc pause"

@export var player: Player
@export var view: PlayerView
@export var controls: PlayerControls
@export var audio: PlayerAudio
@export var start: Marker3D

var save: SaveFile = SaveFile.new()
var _readout: Label
var _page: Control
var _first: Button
var _top_speed: float = 0.0
var _checking: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().auto_accept_quit = false
	_checking = "--check" in OS.get_cmdline_user_args()
	if _checking:
		save = SaveFile.new(MovementCheck.SAVE)
	save.read()
	_build_pages()
	_apply_settings()
	restart()
	if _checking:
		_page.hide()
		add_child(MovementCheck.new(self))
	else:
		resume()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready() and not _checking:
		pause()
	elif what == NOTIFICATION_WM_CLOSE_REQUEST:
		_quit()


func _unhandled_input(event: InputEvent) -> void:
	if _checking:
		return
	if event.is_action_pressed(&"pause"):
		if _page.visible:
			resume()
		else:
			pause()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed(&"respawn") and not _page.visible:
		restart()
	elif event.is_action_pressed(&"fullscreen"):
		save.fullscreen = not save.fullscreen
		_apply_settings()


func _physics_process(_delta: float) -> void:
	if get_tree().paused:
		return
	if player.global_position.y < FALLEN and not _checking:
		_put_at_start()
	_top_speed = maxf(_top_speed, player.speed())


func _process(_delta: float) -> void:
	var move: String = Player.State.find_key(player.state)
	if player.state == Player.State.GROUND:
		move = "crouch" if player.crouched else ("sprint" if player.sprinting else "ground")
	_readout.text = "%4.1f m/s   %s\nfastest %.1f" % [player.speed(), move.to_lower(), _top_speed]


## Back to the start, with everything loose where it was.
func restart() -> void:
	_put_at_start()
	_top_speed = 0.0
	for crate: Node in get_tree().get_nodes_in_group(&"crates"):
		(crate as TestCrate).put_back()


func _put_at_start() -> void:
	player.respawn(start.global_position, start.global_rotation.y)


func pause() -> void:
	get_tree().paused = true
	controls.active = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_page.show()
	_first.grab_focus()


func resume() -> void:
	save.write()
	_page.hide()
	get_tree().paused = false
	if _checking:
		return
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	controls.active = true


func _quit() -> void:
	save.write()
	await audio.fall_silent()
	get_tree().quit()


func _apply_settings() -> void:
	controls.sensitivity = save.sensitivity
	view.fov = save.fov
	view.motion = save.view_motion
	AudioServer.set_bus_mute(0, save.volume <= 0.001)
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(save.volume, 0.001)))
	if DisplayServer.get_name() == "headless" or _checking:
		return
	if (DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN) != save.fullscreen:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if save.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)


func _build_pages() -> void:
	var layer: CanvasLayer = CanvasLayer.new()
	add_child(layer)
	var dot: Panel = Panel.new()
	dot.add_theme_stylebox_override("panel", Look.box(Look.PALE, 3, Vector2.ZERO, Look.INK, 1))
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(dot)
	dot.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	dot.offset_left = -3.0
	dot.offset_top = -3.0
	dot.offset_right = 3.0
	dot.offset_bottom = 3.0
	_readout = Look.outlined(Look.label("", 22), 6)
	_readout.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_readout.position = Vector2(24.0, 18.0)
	layer.add_child(_readout)
	var help: Label = Look.outlined(Look.label(HELP, 18), 6)
	layer.add_child(help)
	help.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 18)
	help.grow_horizontal = Control.GROW_DIRECTION_BOTH

	_page = ColorRect.new()
	(_page as ColorRect).color = Color(0.0, 0.0, 0.0, 0.45)
	_page.theme = Look.theme()
	layer.add_child(_page)
	_page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var middle: CenterContainer = CenterContainer.new()
	_page.add_child(middle)
	middle.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel: PanelContainer = PanelContainer.new()
	middle.add_child(panel)
	var rows: VBoxContainer = VBoxContainer.new()
	rows.add_theme_constant_override("separation", 14)
	rows.custom_minimum_size.x = 420.0
	panel.add_child(rows)
	rows.add_child(Look.label("Paused", 40, Look.PALE, 800))
	_first = _button(rows, "Resume", resume)
	_button(rows, "Start again", func() -> void:
		restart()
		resume())
	_slider(rows, "Volume", 0.0, 1.0, 0.05, save.volume, func(to: float) -> void: save.volume = to)
	_slider(rows, "Look speed", 0.25, 3.0, 0.05, save.sensitivity, func(to: float) -> void: save.sensitivity = to)
	_slider(rows, "Field of view", 55.0, 85.0, 1.0, save.fov, func(to: float) -> void: save.fov = to)
	_slider(rows, "Camera movement", 0.0, 1.0, 0.05, save.view_motion, func(to: float) -> void: save.view_motion = to)
	_button(rows, "Quit", _quit)


func _button(into: Control, text: String, action: Callable) -> Button:
	var made: Button = Button.new()
	made.text = text
	made.pressed.connect(action)
	into.add_child(made)
	return made


func _slider(into: Control, text: String, least: float, most: float, step: float, now: float, change: Callable) -> void:
	var name_label: Label = Look.label(text, 20)
	into.add_child(name_label)
	var slider: HSlider = HSlider.new()
	slider.min_value = least
	slider.max_value = most
	slider.step = step
	slider.value = now
	into.add_child(slider)
	slider.value_changed.connect(func(to: float) -> void:
		change.call(to)
		_apply_settings())
