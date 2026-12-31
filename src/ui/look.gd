class_name Look
extends RefCounted
## The colours, letters and boxes that every page shares.

const INK: Color = Color(0.16, 0.10, 0.06)
const CREAM: Color = Color(0.98, 0.94, 0.83)
const FADED: Color = Color(0.98, 0.94, 0.83, 0.72)
const GOLD: Color = Color(1.0, 0.79, 0.30)
const RED: Color = Color(0.91, 0.32, 0.22)
const PANEL: Color = Color(0.19, 0.125, 0.08, 0.92)
const OAK: Color = Color(0.72, 0.47, 0.26)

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


static func heavy() -> FontVariation:
	return weight(800)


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


static func label(text: String, size: int, color: Color = CREAM, font_weight: int = 500) -> Label:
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
	_theme.set_stylebox("normal", "Button", box(Color(0.36, 0.23, 0.13), 10, room, OAK, 2))
	_theme.set_stylebox("hover", "Button", box(Color(0.47, 0.30, 0.17), 10, room, GOLD, 2))
	_theme.set_stylebox("pressed", "Button", box(Color(0.28, 0.17, 0.09), 10, room, GOLD, 2))
	_theme.set_stylebox("focus", "Button", box(Color.TRANSPARENT, 10, room, GOLD, 4))
	_theme.set_font("font", "Button", weight(650))
	_theme.set_font_size("font_size", "Button", 26)
	for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		_theme.set_color(state, "Button", CREAM)
		_theme.set_color(state, "CheckButton", CREAM)
	_theme.set_stylebox("panel", "PanelContainer", box(PANEL, 18, Vector2(44.0, 34.0), OAK, 3))
	_theme.set_stylebox("focus", "CheckButton", box(Color.TRANSPARENT, 8, Vector2(6.0, 4.0), GOLD, 3))
	_theme.set_stylebox("slider", "HSlider", box(Color(0.1, 0.065, 0.04), 5, Vector2(0.0, 5.0)))
	_theme.set_stylebox("grabber_area", "HSlider", box(OAK, 5, Vector2(0.0, 5.0)))
	_theme.set_stylebox("grabber_area_highlight", "HSlider", box(GOLD, 5, Vector2(0.0, 5.0)))
	return _theme
