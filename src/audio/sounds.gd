class_name Sounds
extends Node
## Plays the sounds. A few players take turns, so one sound does not cut off another.

const VOICES: int = 10
const SHOTS: Dictionary[StringName, AudioStream] = {
	&"launch": preload("res://assets/audio/launch.wav"), &"plunk": preload("res://assets/audio/plunk.wav"),
	&"clonk": preload("res://assets/audio/clonk.wav"), &"splash": preload("res://assets/audio/splash.wav"),
	&"thud": preload("res://assets/audio/thud.wav"), &"quack": preload("res://assets/audio/quack.wav"),
	&"gurgle": preload("res://assets/audio/gurgle.wav"), &"gold": preload("res://assets/audio/gold.wav"),
	&"full": preload("res://assets/audio/full.wav"), &"start": preload("res://assets/audio/start.wav"),
	&"streak": preload("res://assets/audio/streak.wav"), &"lost": preload("res://assets/audio/lost.wav"),
	&"over": preload("res://assets/audio/over.wav"), &"tick": preload("res://assets/audio/tick.wav"),
	&"click": preload("res://assets/audio/click.wav"),
}
const POND: AudioStreamOggVorbis = preload("res://assets/audio/pond.ogg")
const MUSIC: AudioStreamOggVorbis = preload("res://assets/audio/music.ogg")

var _voices: Array[AudioStreamPlayer] = []
var _next: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for _i: int in VOICES:
		var voice: AudioStreamPlayer = AudioStreamPlayer.new()
		add_child(voice)
		_voices.append(voice)
	_loop(POND, -8.0)
	_loop(MUSIC, -13.0)


## pitch 1 is as recorded. volume in decibels.
func play(sound: StringName, pitch: float = 1.0, volume: float = 0.0) -> void:
	var voice: AudioStreamPlayer = _voices[_next]
	_next = (_next + 1) % VOICES
	voice.stream = SHOTS[sound]
	voice.pitch_scale = pitch
	voice.volume_db = volume
	voice.play()


## Ends all sounds. The mixer lets go of them a moment later, and they would count as leaked if the game quit before.
func fall_silent() -> void:
	for player: AudioStreamPlayer in find_children("*", "AudioStreamPlayer", true, false):
		player.stop()
	await get_tree().create_timer(0.15, true, false, true).timeout


## 0 is silent, 1 is full.
static func set_volume(share: float) -> void:
	AudioServer.set_bus_mute(0, share <= 0.001)
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(share, 0.001)))


func _loop(stream: AudioStreamOggVorbis, volume: float) -> void:
	stream.loop = true
	var player: AudioStreamPlayer = AudioStreamPlayer.new()
	player.stream = stream
	player.volume_db = volume
	add_child(player)
	player.play()
