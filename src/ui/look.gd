class_name Look
extends RefCounted
## The colours, letters and boxes that every page shares.

const INK: Color = Color(0.07, 0.075, 0.11)
const PALE: Color = Color(0.95, 0.96, 0.92)
const ACCENT: Color = Color(0.65, 0.89, 0.18)
const PANEL: Color = Color(0.105, 0.115, 0.165, 0.94)
const EDGE: Color = Color(0.36, 0.40, 0.52)

const FONT: FontFile = preload("res://assets/fonts/Jost-Variable.ttf")

static var _weights: Dictionary[int, FontVariation] = {}
static var _theme: Theme


static func weight(value: int) -> FontVariation:
	if not _weights.has(value):
		var font: FontVariation = FontVariation.new()
		font.base_font = FONT
		font.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): value}
		_weights[value] = font
	return _weights[value]



static func box(color: Color, radius: int, margin: Vector2 = Vector2.ZERO, border: Color = Color.TRANSPARENT, width: int = 0) -> StyleBoxFlat:
	var style: StyleBoxFlat = StyleBoxFlat.new()
	style.bg_color = color
	style.set_corner_radius_all(radius)
	style.border_color = border
	style.set_border_width_all(width)
	style.content_margin_left = margin.x
	style.content_margin_right = margin.x
	style.content_margin_top = margin.y
	style.content_margin_bottom = margin.y
	return style


static func label(text: String, size: int, color: Color = PALE, font_weight: int = 500) -> Label:
	var made: Label = Label.new()
	made.text = text
	made.add_theme_font_override("font", weight(font_weight))
	made.add_theme_font_size_override("font_size", size)
	made.add_theme_color_override("font_color", color)
	made.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return made


## A label straight on the picture needs a dark edge to be read in front of anything.
static func outlined(made: Label, width: int = 10) -> Label:
	made.add_theme_color_override("font_outline_color", INK)
	made.add_theme_constant_override("outline_size", width)
	return made


static func theme() -> Theme:
	if _theme != null:
		return _theme
	_theme = Theme.new()
	_theme.default_font = weight(500)
	_theme.default_font_size = 24
	var room: Vector2 = Vector2(28.0, 11.0)
	_theme.set_stylebox("normal", "Button", box(Color(0.19, 0.21, 0.29), 10, room, EDGE, 2))
	_theme.set_stylebox("hover", "Button", box(Color(0.26, 0.29, 0.39), 10, room, ACCENT, 2))
	_theme.set_stylebox("pressed", "Button", box(Color(0.14, 0.155, 0.22), 10, room, ACCENT, 2))
	_theme.set_stylebox("focus", "Button", box(Color.TRANSPARENT, 10, room, ACCENT, 4))
	_theme.set_font("font", "Button", weight(650))
	_theme.set_font_size("font_size", "Button", 26)
	for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		_theme.set_color(state, "Button", PALE)
	_theme.set_stylebox("panel", "PanelContainer", box(PANEL, 18, Vector2(44.0, 34.0), EDGE, 3))
	_theme.set_stylebox("slider", "HSlider", box(Color(0.05, 0.055, 0.08), 5, Vector2(0.0, 5.0)))
	_theme.set_stylebox("grabber_area", "HSlider", box(EDGE, 5, Vector2(0.0, 5.0)))
	_theme.set_stylebox("grabber_area_highlight", "HSlider", box(ACCENT, 5, Vector2(0.0, 5.0)))
	return _theme
