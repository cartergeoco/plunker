class_name Hud
extends Control
## What is on the screen during a round: the score, the clock, the streak and the charge.

const WARN_SECONDS: float = 10.0

var _score: Label = Look.outlined(Look.label("0", 64, Look.CREAM, 800), 14)
var _time: Label = Look.outlined(Look.label("", 64, Look.CREAM, 800), 14)
var _streak: Label = Look.outlined(Look.label("", 38, Look.GOLD, 800), 12)
var _hint: Label = Look.outlined(Look.label("", 26, Look.CREAM, 600), 10)
var _bonus: Label = Look.outlined(Look.label("", 34, Look.GOLD, 800), 12)
var _meter: ChargeMeter = ChargeMeter.new()
var _shown_score: float = 0.0
var _wanted_score: int = 0
var _bonus_tween: Tween


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ready() -> void:
	theme = Look.theme()
	_corner(_column([Look.outlined(Look.label("SCORE", 20, Look.FADED, 700), 8), _score], HORIZONTAL_ALIGNMENT_LEFT), Control.PRESET_TOP_LEFT)
	_corner(_column([Look.outlined(Look.label("TIME", 20, Look.FADED, 700), 8), _time, _bonus], HORIZONTAL_ALIGNMENT_RIGHT), Control.PRESET_TOP_RIGHT)
	_corner(_streak, Control.PRESET_CENTER_TOP)
	_corner(_column([_hint, _meter], HORIZONTAL_ALIGNMENT_CENTER), Control.PRESET_CENTER_BOTTOM)


func _process(delta: float) -> void:
	_shown_score = move_toward(_shown_score, _wanted_score, maxf(60.0, absf(_wanted_score - _shown_score) * 7.0) * delta)
	_score.text = str(roundi(_shown_score))


func reset() -> void:
	_shown_score = 0.0
	_wanted_score = 0
	_bonus.text = ""
	set_streak(0)


func set_score(value: int) -> void:
	_wanted_score = value


func set_time(seconds: float) -> void:
	_time.text = str(ceili(seconds))
	_time.add_theme_color_override("font_color", Look.RED if seconds <= WARN_SECONDS else Look.CREAM)


func set_streak(streak: int) -> void:
	_streak.text = "%d in a row   ×%d" % [streak, mini(streak, Tuning.MAX_MULTIPLIER)] if streak > 1 else ""
	_streak.pivot_offset = _streak.size * 0.5
	if streak > 1:
		_streak.scale = Vector2.ONE * 1.3
		create_tween().tween_property(_streak, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func add_time(seconds: float) -> void:
	_bonus.text = "+%d s" % roundi(seconds)
	_bonus.modulate.a = 1.0
	if _bonus_tween != null:
		_bonus_tween.kill()
	_bonus_tween = create_tween()
	_bonus_tween.tween_property(_bonus, "modulate:a", 0.0, 0.5).set_delay(1.2)


func set_charge(charge: float, held: bool) -> void:
	_meter.show_charge(charge, held)


func set_hint(text: String) -> void:
	_hint.text = text


func _column(rows: Array[Control], side: HorizontalAlignment) -> VBoxContainer:
	var column: VBoxContainer = VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_theme_constant_override("separation", -4 if side != HORIZONTAL_ALIGNMENT_CENTER else 12)
	for row: Control in rows:
		if row is Label:
			(row as Label).horizontal_alignment = side
		column.add_child(row)
	return column


func _corner(what: Control, preset: Control.LayoutPreset) -> void:
	add_child(what)
	what.set_anchors_and_offsets_preset(preset, Control.PRESET_MODE_MINSIZE, 28)
	what.grow_horizontal = Control.GROW_DIRECTION_BOTH if preset in [Control.PRESET_CENTER_TOP, Control.PRESET_CENTER_BOTTOM] \
			else Control.GROW_DIRECTION_BEGIN if preset == Control.PRESET_TOP_RIGHT else Control.GROW_DIRECTION_END
	if preset == Control.PRESET_CENTER_BOTTOM:
		what.grow_vertical = Control.GROW_DIRECTION_BEGIN
