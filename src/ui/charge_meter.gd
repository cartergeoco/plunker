class_name ChargeMeter
extends Control
## The bar that fills while the throw is charged. A notch stays where the last throw was let go.

const SIZE: Vector2 = Vector2(420.0, 26.0)

var _charge: float = 0.0
var _held: bool = false
var _last: float = -1.0


func _init() -> void:
	custom_minimum_size = SIZE
	size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func show_charge(charge: float, held: bool) -> void:
	if _held and not held:
		_last = _charge
	if held != _held or charge != _charge:
		_charge = charge
		_held = held
		queue_redraw()


func _draw() -> void:
	draw_style_box(Look.box(Look.PANEL, 13, Vector2.ZERO, Look.OAK, 3), Rect2(Vector2.ZERO, size))
	var inside: Rect2 = Rect2(Vector2.ZERO, size).grow(-6.0)
	if _held and _charge > 0.02:
		var bar: Rect2 = Rect2(inside.position, Vector2(maxf(14.0, inside.size.x * _charge), inside.size.y))
		draw_style_box(Look.box(Look.GOLD.lerp(Look.RED, smoothstep(0.45, 1.0, _charge)), 7), bar)
	if _last >= 0.0:
		var x: float = inside.position.x + inside.size.x * _last
		draw_line(Vector2(x, 3.0), Vector2(x, size.y - 3.0), Look.CREAM, 3.0)
