class_name PlayerAudio
extends Node
## What the player's own body sounds like: feet, clothes and hands. It listens to Player and PlayerView and changes
## nothing about them.
##
## What the ground is made of is written on the thing itself: metadata "surface" with "wood" or "metal". Without it the
## ground is hard, like concrete. For a new surface, add step_<name> and land_<name> in art/make_sounds.py and here.

## Every sound that starts, for the checks.
signal played(sound: StringName, volume: float)

const FOLDER: String = "res://assets/audio/player/"
const BUS: StringName = &"SFX"
const HARD: StringName = &"hard"
const SURFACE: StringName = &"surface"
const VOICES: int = 16

## How many variations of each there are.
const VARIATIONS: Dictionary[StringName, int] = {
	&"step_hard": 8, &"step_wood": 8, &"step_metal": 8,
	&"land_hard": 3, &"land_wood": 3, &"land_metal": 3,
	&"jump": 3, &"crouch": 3, &"stand": 3, &"slide_start": 2, &"dodge": 3, &"climb": 3,
}
## A little higher or lower each time, as a factor, and a little quieter, in decibels.
const PITCH_SPREAD: float = 1.05
const VOLUME_SPREAD: float = 1.2

## Decibels. Steps go from the first at a crawl to the second at a sprint.
const STEP_VOLUME: Vector2 = Vector2(-13.0, -4.0)
const STEP_CROUCHED: float = -4.0
const STEP_PITCH: Vector2 = Vector2(0.95, 1.04)
const PUSH_OFF_VOLUME: float = -9.0
const JUMP_VOLUME: float = -5.0
const CROUCH_VOLUME: float = -7.0
const SLIDE_START_VOLUME: float = -3.0
const DODGE_VOLUME: float = -4.0
const CLIMB_VOLUME: float = -4.0
const CLIMBED_VOLUME: float = -8.0
const SLIDE_LOOP_VOLUME: float = -7.0

## Seconds. No two steps are closer than this, and none comes right after a jump or a landing.
const STEP_GAP: float = 0.17
## Metres per second. Slower touchdowns are only the edge of a step, or the start of the level.
const SOFTEST_LANDING: float = 2.0
const LANDING_VOLUME: Vector2 = Vector2(-14.0, 0.0)
const LANDING_PITCH: Vector2 = Vector2(1.08, 0.9)
## An air dodge ends on the ground without a landing. It sounds like one from a small jump.
const DODGE_LANDING: float = 6.0

## How fast the scraping of a slide comes and goes, in shares of full loudness per second.
const SLIDE_RISE: float = 12.0
const SLIDE_FALL: float = 7.0
const SLIDE_PITCH: Vector2 = Vector2(0.86, 1.14)

@export var player: Player
@export var view: PlayerView

var _sounds: Dictionary[StringName, AudioStreamRandomizer] = {}
var _voices: AudioStreamPlayer
var _scrape: AudioStreamPlayer
var _scrape_share: float = 0.0
var _surface: StringName = HARD
var _since_step: float = INF
var _was_crouched: bool = false
var _was: Player.State = Player.State.AIR
var _dodged_in_air: bool = false


func _ready() -> void:
	for sound: StringName in VARIATIONS:
		_sounds[sound] = _variations(sound, VARIATIONS[sound])
	_voices = AudioStreamPlayer.new()
	var many: AudioStreamPolyphonic = AudioStreamPolyphonic.new()
	many.polyphony = VOICES
	_voices.stream = many
	_voices.bus = BUS
	add_child(_voices)
	_voices.play()
	_scrape = AudioStreamPlayer.new()
	_scrape.stream = _looped(load(FOLDER + "slide_loop.wav") as AudioStreamWAV)
	_scrape.bus = BUS
	add_child(_scrape)

	view.foot_down.connect(_on_foot_down)
	player.jumped.connect(_on_jumped)
	player.landed.connect(_on_landed)
	player.dodged.connect(_on_dodged)
	player.slide_began.connect(_play.bind(&"slide_start", SLIDE_START_VOLUME))
	player.climb_began.connect(func(_height: float) -> void: _play(&"climb", CLIMB_VOLUME))
	player.respawned.connect(_settle)
	_settle()


## The mixer lets go of a sound a moment after it is stopped. Quit before that, and the engine reports it as leaked.
func fall_silent() -> void:
	set_process(false)
	set_physics_process(false)
	_voices.stop()
	_scrape.stop()
	# By the clock on the wall, which is the mixer's: a check runs many times faster than that.
	var until: int = Time.get_ticks_msec() + 120
	while Time.get_ticks_msec() < until:
		await get_tree().process_frame


## The player has already moved in this tick, because it stands above this node.
func _physics_process(_delta: float) -> void:
	var now: Player.State = player.state
	if now != _was:
		if _was == Player.State.CLIMB and now == Player.State.GROUND:
			_step(CLIMBED_VOLUME, 1.0)
		elif _was == Player.State.DODGE and now == Player.State.GROUND and _dodged_in_air:
			_on_landed(DODGE_LANDING)
		_was = now
	if player.crouched != _was_crouched:
		_was_crouched = player.crouched
		# Sliding and climbing have the rustle of the clothes in them.
		if now != Player.State.SLIDE and now != Player.State.CLIMB:
			_play(&"crouch" if _was_crouched else &"stand", CROUCH_VOLUME)


func _process(delta: float) -> void:
	_since_step += delta
	var sliding: bool = player.state == Player.State.SLIDE
	var fast: float = clampf(inverse_lerp(player.tuning.slide_ends, player.tuning.slide_speed, player.speed()), 0.0, 1.0)
	var wanted: float = lerpf(0.3, 1.0, fast) if sliding else 0.0
	_scrape_share = move_toward(_scrape_share, wanted, (SLIDE_RISE if wanted > _scrape_share else SLIDE_FALL) * delta)
	if _scrape_share <= 0.0:
		if _scrape.playing:
			_scrape.stop()
		return
	_scrape.volume_db = SLIDE_LOOP_VOLUME + linear_to_db(_scrape_share)
	if sliding:
		_scrape.pitch_scale = lerpf(SLIDE_PITCH.x, SLIDE_PITCH.y, fast)
	if not _scrape.playing:
		_scrape.play(randf() * _scrape.stream.get_length())


func is_scraping() -> bool:
	return _scrape.playing


func _on_foot_down(_left: bool) -> void:
	if _since_step < STEP_GAP:
		return
	var pace: float = clampf(inverse_lerp(player.tuning.crouch_speed, player.tuning.sprint_speed, player.speed()), 0.0, 1.0)
	var volume: float = lerpf(STEP_VOLUME.x, STEP_VOLUME.y, pace)
	if player.crouched:
		volume += STEP_CROUCHED
	_step(volume, lerpf(STEP_PITCH.x, STEP_PITCH.y, pace))


func _on_jumped() -> void:
	_step(PUSH_OFF_VOLUME, 1.0)
	_play(&"jump", JUMP_VOLUME)


func _on_landed(speed: float) -> void:
	if speed < SOFTEST_LANDING:
		return
	# Loudness grows quickly for small drops and hardly any more for deep ones.
	var weight: float = sqrt(clampf(inverse_lerp(SOFTEST_LANDING, player.tuning.hard_landing * 1.3, speed), 0.0, 1.0))
	_look_down()
	_since_step = 0.0
	_play(StringName("land_" + _surface), lerpf(LANDING_VOLUME.x, LANDING_VOLUME.y, weight), lerpf(LANDING_PITCH.x, LANDING_PITCH.y, weight))


func _on_dodged(_direction: Vector3) -> void:
	_dodged_in_air = not player.is_on_floor()
	_play(&"dodge", DODGE_VOLUME)


func _settle() -> void:
	_was = player.state
	_was_crouched = player.crouched
	_dodged_in_air = false
	_since_step = 0.0
	_surface = HARD


func _step(volume: float, pitch: float) -> void:
	_look_down()
	_since_step = 0.0
	_play(StringName("step_" + _surface), volume, pitch)


func _play(sound: StringName, volume: float, pitch: float = 1.0) -> void:
	if not _voices.playing:
		return
	var playback: AudioStreamPlaybackPolyphonic = _voices.get_stream_playback() as AudioStreamPlaybackPolyphonic
	playback.play_stream(_sounds[sound], 0.0, volume, pitch)
	played.emit(sound, volume)


## Finds out what is under the feet. Over an edge there may be nothing, then it is still what was there before.
func _look_down() -> void:
	var from: Vector3 = player.global_position + Vector3.UP * 0.3
	var ray: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(
			from, from + Vector3.DOWN * (0.3 + player.tuning.step_height + 0.1), player.collision_mask, [player.get_rid()])
	var found: Dictionary = player.get_world_3d().direct_space_state.intersect_ray(ray)
	if found.is_empty():
		return
	var ground: Object = found["collider"]
	var surface: StringName = StringName(str(ground.get_meta(SURFACE, HARD)))
	if not VARIATIONS.has(StringName("step_" + surface)):
		push_warning("There are no steps for the surface '%s'" % surface)
		surface = HARD
	_surface = surface


## One of them each time, but never the same twice in a row.
static func _variations(sound: StringName, count: int) -> AudioStreamRandomizer:
	var made: AudioStreamRandomizer = AudioStreamRandomizer.new()
	made.playback_mode = AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS
	made.random_pitch = PITCH_SPREAD
	made.random_volume_offset_db = VOLUME_SPREAD
	for i: int in count:
		made.add_stream(-1, load("%s%s_%d.wav" % [FOLDER, sound, i + 1]) as AudioStream)
	return made


static func _looped(sound: AudioStreamWAV) -> AudioStreamWAV:
	sound.loop_mode = AudioStreamWAV.LOOP_FORWARD
	sound.loop_begin = 0
	sound.loop_end = int(sound.get_length() * sound.mix_rate)
	return sound
