class_name Menu
extends Control
## The pages over the game: title, pause, settings and results. It only asks; Game decides.

signal play_pressed
signal resume_pressed
signal title_pressed
signal quit_pressed
signal settings_changed
signal clicked

enum Page { NONE, TITLE, PAUSE, SETTINGS, RESULTS }

var page: Page = Page.NONE
var _save: SaveFile
var _back_to: Page = Page.TITLE
var _shade: ColorRect = ColorRect.new()
var _holder: CenterContainer = CenterContainer.new()


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	theme = Look.theme()
	_shade.color = Color(0.06, 0.04, 0.02, 0.45)
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_shade)
	_holder.set_anchors_preset(Control.PRESET_FULL_RECT)
	_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_holder)
	close()


func use(save: SaveFile) -> void:
	_save = save


func close() -> void:
	_clear()
	page = Page.NONE
	visible = false


## Esc, or B on a gamepad. True if a page took it.
func back() -> bool:
	match page:
		Page.SETTINGS:
			_leave_settings()
			return true
		Page.PAUSE:
			resume_pressed.emit()
			return true
	return false


func show_title() -> void:
	var column: VBoxContainer = _open(Page.TITLE, false)
	column.add_child(Look.outlined(Look.label("PLUNKER", 132, Look.CREAM, 900), 26))
	column.add_child(Look.outlined(Look.label("Apples. Buckets. A very small war.", 28, Look.CREAM, 600), 10))
	column.add_child(_gap(26))
	column.add_child(_button("Play", play_pressed.emit, true))
	column.add_child(_button("Settings", show_settings.bind(Page.TITLE)))
	column.add_child(_button("Quit", quit_pressed.emit))
	column.add_child(_gap(18))
	column.add_child(Look.outlined(Look.label("Best score  %d" % _save.best if _save.best > 0 else " ", 28, Look.GOLD, 700), 10))


func show_pause() -> void:
	var column: VBoxContainer = _open(Page.PAUSE)
	column.add_child(Look.label("Paused", 54, Look.CREAM, 800))
	column.add_child(_gap(8))
	column.add_child(_button("Resume", resume_pressed.emit, true))
	column.add_child(_button("Start again", play_pressed.emit))
	column.add_child(_button("Settings", show_settings.bind(Page.PAUSE)))
	column.add_child(_button("Title page", title_pressed.emit))


func show_settings(back_to: Page) -> void:
	_back_to = back_to
	var column: VBoxContainer = _open(Page.SETTINGS)
	column.add_child(Look.label("Settings", 54, Look.CREAM, 800))
	column.add_child(_gap(8))
	column.add_child(_slider("Volume", 0.0, 1.0, _save.volume, func(value: float) -> void: _save.volume = value))
	column.add_child(_slider("Aim speed", 0.25, 3.0, _save.sensitivity, func(value: float) -> void: _save.sensitivity = value))
	var full: CheckButton = CheckButton.new()
	full.text = "Full screen"
	full.button_pressed = _save.fullscreen
	full.toggled.connect(func(on: bool) -> void:
		_save.fullscreen = on
		settings_changed.emit())
	column.add_child(full)
	column.add_child(_gap(8))
	column.add_child(_button("Done", _leave_settings, true))


func show_results(game: Round, new_best: bool) -> void:
	var column: VBoxContainer = _open(Page.RESULTS)
	var medals: int = Round.medals_for(game.score)
	column.add_child(Look.label((["Soggy", "Not bad", "Fine plunking", "Master plunker"] as Array[String])[medals], 54, Look.CREAM, 800))
	var row: MedalRow = MedalRow.new()
	row.won = medals
	column.add_child(row)
	column.add_child(Look.label(str(game.score), 96, Look.GOLD, 900))
	column.add_child(Look.label("New best score!" if new_best else "Best score  %d" % _save.best, 28, Look.GOLD if new_best else Look.FADED, 700))
	var share: int = roundi(100.0 * game.catches / game.throws) if game.throws > 0 else 0
	column.add_child(Look.label("%d of %d apples landed (%d%%).  Longest streak %d." % [game.catches, game.throws, share, game.best_streak], 24, Look.CREAM))
	if medals < Tuning.MEDALS.size():
		column.add_child(Look.label("Next apple at %d points" % Tuning.MEDALS[medals], 22, Look.FADED))
	column.add_child(_gap(8))
	column.add_child(_button("Play again", play_pressed.emit, true))
	column.add_child(_button("Title page", title_pressed.emit))


func _leave_settings() -> void:
	settings_changed.emit()
	if _back_to == Page.PAUSE:
		show_pause()
	else:
		show_title()


func _clear() -> void:
	for child: Node in _holder.get_children():
		_holder.remove_child(child)
		child.queue_free()


func _open(which: Page, boxed: bool = true) -> VBoxContainer:
	_clear()
	page = which
	visible = true
	_shade.visible = boxed
	var column: VBoxContainer = VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	if boxed:
		var panel: PanelContainer = PanelContainer.new()
		panel.custom_minimum_size.x = 520.0
		panel.add_child(column)
		_holder.add_child(panel)
	else:
		_holder.add_child(column)
	return column


func _button(text: String, action: Callable, first: bool = false) -> Button:
	var button: Button = Button.new()
	button.text = text
	button.custom_minimum_size = Vector2(300.0, 0.0)
	button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	button.pressed.connect(func() -> void:
		clicked.emit()
		action.call())
	if first:
		button.ready.connect(button.grab_focus)
	return button


func _slider(text: String, low: float, high: float, value: float, change: Callable) -> Control:
	var row: HBoxContainer = HBoxContainer.new()
	row.add_theme_constant_override("separation", 20)
	var name_label: Label = Look.label(text, 24)
	name_label.custom_minimum_size.x = 150.0
	name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	row.add_child(name_label)
	var slider: HSlider = HSlider.new()
	slider.min_value = low
	slider.max_value = high
	slider.step = 0.05
	slider.value = value
	slider.custom_minimum_size.x = 260.0
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	slider.value_changed.connect(func(now: float) -> void:
		change.call(now)
		settings_changed.emit())
	row.add_child(slider)
	return row


func _gap(height: float) -> Control:
	var gap: Control = Control.new()
	gap.custom_minimum_size.y = height
	return gap
