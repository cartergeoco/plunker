class_name CreatureRow
extends Node3D
## A place to walk around and look at all creatures: start, pause, and a name over whoever you stand in front of.
## <game> res://scenes/creatures/park.tscn, and CreatureFilm says how to get pictures and films out of it.

const HELP: String = "W A S D  or arrows  walk        Mouse  look        Shift  run        Space  jump        Esc  pause"
## What one can do with whoever is in front. The last word changes while it comes along.
const TELLS: String = "E  say hello        F  its trick        G  poke it        Q  %s"
const NEAR: float = 6.0
## So far away somebody can still be the one that is looked at, even if nobody can read a name from there.
const SEEN: float = 12.0
## More pixels than this only make a small computer hot. Larger windows show the world a little softer and the letters as sharp as ever.
const MOST_PIXELS: float = 2.4e6

@export var player: Player
@export var view: PlayerView
@export var controls: PlayerControls
@export var start: Marker3D

var save: SaveFile = SaveFile.new()
var _letters: CanvasLayer
## The box with the name of whoever is in front, and what one can do with them.
var _card: PanelContainer
var _name_plate: Label
var _about: Label
var _tells: Label
var _page: Control
var _first: Button
var _everybody: Array[Creature] = []
var _nearest: Creature
## On whose head the player stands.
var _trodden: Creature
## It makes pictures by itself: nobody plays, and nothing stops when its window is not in front.
var _works: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_everybody.assign(find_children("*", "Creature", true, false))
	for creature: Creature in _everybody:
		creature.tree_exiting.connect(_everybody.erase.bind(creature))
	save.read()
	_build_page()
	controls.sensitivity = save.sensitivity
	view.fov = save.fov
	view.motion = save.view_motion
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(save.volume, 0.001)))
	get_viewport().size_changed.connect(_spare_pixels)
	_spare_pixels()
	player.respawn(start.global_position, start.global_rotation.y)
	_go_on()
	if CreatureFilm.is_wanted():
		_works = true
		_letters.hide()
		player.hide()
		controls.active = false
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		add_child(CreatureFilm.new(self))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"pause"):
		if get_tree().paused:
			_go_on()
		else:
			_stop()
	elif event.is_action_pressed(&"respawn") and not get_tree().paused:
		player.respawn(start.global_position, start.global_rotation.y)
	var key: InputEventKey = event as InputEventKey
	if key != null and key.pressed and not key.echo and _nearest != null and not get_tree().paused:
		match key.physical_keycode:
			KEY_E:
				_nearest.greet()
			KEY_F:
				_nearest.trick()
			KEY_G:
				_nearest.hit()
			KEY_Q:
				_nearest.leader = null if _nearest.leader == player else player


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready() and not _works:
		_stop()


func _physics_process(_delta: float) -> void:
	if get_tree().paused or _works:
		return
	if player.global_position.y < -12.0:
		player.respawn(start.global_position, start.global_rotation.y)
	_look_who_is_near()
	var below: Creature = _who_is_below() if player.on_ground() else null
	if below != null and below != _trodden:
		below.hit()
	_trodden = below


func _who_is_below() -> Creature:
	for creature: Creature in _everybody:
		var above: Vector3 = player.global_position - creature.global_position
		if above.y > 0.8 and Vector2(above.x, above.z).length() < 0.7:
			return creature
	return null


func _look_who_is_near() -> void:
	_nearest = null
	var eyes: Transform3D = view.camera.global_transform
	var best: float = 0.5
	var away: float = 0.0
	for creature: Creature in _everybody:
		# Its first shape is the body. Puff flies beside the brick that he stands on.
		var way: Vector3 = (creature.get_node(^"Shape") as Node3D).global_position - eyes.origin
		if way.length() < SEEN and way.normalized().dot(-eyes.basis.z) > best:
			best = way.normalized().dot(-eyes.basis.z)
			away = way.length()
			_nearest = creature
	if away > NEAR:
		_nearest = null
	_card.visible = _nearest != null
	if _nearest != null:
		_name_plate.text = _nearest.title
		_about.text = "%s from %s. %s" % [_nearest.species, _nearest.world, _nearest.about]
		_tells.text = TELLS % ("stay here" if _nearest.leader == player else "come along")


func creatures() -> Array[Creature]:
	return _everybody


func _stop() -> void:
	get_tree().paused = true
	controls.active = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_page.show()
	_first.grab_focus()


func _go_on() -> void:
	_page.hide()
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	controls.active = true


func _spare_pixels() -> void:
	var size: Vector2 = Vector2(get_window().size)
	get_viewport().scaling_3d_scale = clampf(sqrt(MOST_PIXELS / maxf(size.x * size.y, 1.0)), 0.5, 1.0)


# ------------------------------------------------------------------------------ pages

func _build_page() -> void:
	_letters = CanvasLayer.new()
	add_child(_letters)
	_name_plate = Look.label("", 40, Look.PALE, 800)
	_about = Look.label("", 24, Look.PALE, 600)
	_tells = Look.label("", 22, Look.ACCENT, 650)
	# At the top: below are the hands of the player, and whatever an alien has in its mouth.
	_card = _boxed(BoxContainer.ALIGNMENT_BEGIN, [_name_plate, _about, _tells])
	_card.hide()
	_boxed(BoxContainer.ALIGNMENT_END, [Look.label(HELP, 22, Look.PALE, 650)])
	_page = ColorRect.new()
	(_page as ColorRect).color = Color(0.0, 0.0, 0.0, 0.45)
	_page.theme = Look.theme()
	_letters.add_child(_page)
	_page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var middle: CenterContainer = CenterContainer.new()
	_page.add_child(middle)
	middle.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel: PanelContainer = PanelContainer.new()
	middle.add_child(panel)
	var box: VBoxContainer = VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	box.custom_minimum_size.x = 420.0
	panel.add_child(box)
	box.add_child(Look.label("Paused", 40, Look.PALE, 800))
	_first = _button(box, "Resume", _go_on)
	_button(box, "Quit", func() -> void: get_tree().quit())
	_page.hide()


## Lines on a dark ground, at the top or at the bottom: signs, suns and flags behind them make letters hard to read.
func _boxed(where: BoxContainer.AlignmentMode, lines: Array[Label]) -> PanelContainer:
	var whole: VBoxContainer = VBoxContainer.new()
	whole.alignment = where
	whole.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_letters.add_child(whole)
	whole.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 24)
	var ground: PanelContainer = PanelContainer.new()
	ground.add_theme_stylebox_override("panel", Look.box(Color(Look.INK, 0.9), 10, Vector2(22.0, 8.0)))
	ground.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	whole.add_child(ground)
	var rows: VBoxContainer = VBoxContainer.new()
	rows.add_theme_constant_override("separation", 0)
	ground.add_child(rows)
	for line: Label in lines:
		rows.add_child(line)
	return ground


func _button(into: Control, text: String, action: Callable) -> Button:
	var made: Button = Button.new()
	made.text = text
	made.pressed.connect(action)
	into.add_child(made)
	return made
