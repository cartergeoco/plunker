class_name MedalRow
extends Control
## Three apples, of which as many are ripe as the round has earned.

const RADIUS: float = 26.0
const STEP: float = 82.0

var won: int = 0


func _init() -> void:
	custom_minimum_size = Vector2(STEP * 3.0, RADIUS * 2.0 + 26.0)


func _draw() -> void:
	for i: int in Tuning.MEDALS.size():
		var at: Vector2 = Vector2(size.x * 0.5 + (i - 1) * STEP, size.y - RADIUS - 4.0)
		var ripe: bool = i < won
		var skin: Color = Look.RED if ripe else Color(1.0, 1.0, 1.0, 0.13)
		var points: PackedVector2Array = []
		for step: int in 40:
			var angle: float = TAU * step / 40.0
			# A circle with a dip on top and a slimmer foot.
			var dip: float = 1.0 - 0.2 * exp(-pow(angle_difference(angle, -PI / 2.0) * 2.6, 2.0))
			points.append(at + Vector2(cos(angle) * (1.04 - 0.1 * maxf(0.0, sin(angle))), sin(angle)) * RADIUS * dip)
		draw_colored_polygon(points, skin)
		if ripe:
			draw_line(at + Vector2(0.0, -RADIUS * 0.76), at + Vector2(5.0, -RADIUS * 1.35), Look.OAK, 4.0, true)
			draw_circle(at + Vector2(-9.0, -8.0), 5.0, Color(1.0, 1.0, 1.0, 0.45), true, -1.0, true)
