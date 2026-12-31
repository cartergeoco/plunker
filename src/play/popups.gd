class_name Popups
extends Node3D
## Points that rise from where they were won. The labels are used again and again.

const COUNT: int = 6
const RISE: float = 1.25
const SECONDS: float = 1.15

var _labels: Array[Label3D] = []
var _tweens: Array[Tween] = []
var _next: int = 0


func _ready() -> void:
	for _i: int in COUNT:
		var label: Label3D = Label3D.new()
		label.font = Look.heavy()
		label.font_size = 96
		label.outline_size = 26
		label.outline_modulate = Look.INK
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		label.no_depth_test = true
		label.fixed_size = true
		label.pixel_size = 0.0007
		label.visible = false
		label.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(label)
		_labels.append(label)
		_tweens.append(null)


func show_at(at: Vector3, text: String, color: Color) -> void:
	var label: Label3D = _labels[_next]
	if _tweens[_next] != null:
		_tweens[_next].kill()
	label.text = text
	label.modulate = color
	label.position = at
	label.scale = Vector3.ONE * 0.4
	label.visible = true
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(label, "scale", Vector3.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.tween_property(label, "position", at + Vector3.UP * RISE, SECONDS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(label, "modulate:a", 0.0, 0.35).set_delay(SECONDS - 0.35)
	tween.tween_property(label, "outline_modulate:a", 0.0, 0.35).from(1.0).set_delay(SECONDS - 0.35)
	tween.chain().tween_callback(label.hide)
	label.outline_modulate.a = 1.0
	_tweens[_next] = tween
	_next = (_next + 1) % COUNT
