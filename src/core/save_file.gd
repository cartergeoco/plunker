class_name SaveFile
extends RefCounted
## The best score and the settings. Written to a second file first and then renamed, so that a crash in the
## middle of it leaves the old one whole.

const VERSION: int = 1

var best: int = 0
var volume: float = 0.8
var sensitivity: float = 1.0
var fullscreen: bool = false
## Of the first-person view: degrees from top to bottom, and how much the picture may move by itself.
var fov: float = 68.0
var view_motion: float = 1.0
var _path: String


func _init(path: String = "user://plunker.json") -> void:
	_path = path


## Anything missing, broken or out of range keeps its default.
func read() -> void:
	for path: String in [_path, _path + ".new"]:
		if FileAccess.file_exists(path) and _take(FileAccess.get_file_as_string(path)):
			return


func write() -> Error:
	var file: FileAccess = FileAccess.open(_path + ".new", FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	var whole: bool = file.store_string(JSON.stringify({
		"version": VERSION, "best": best, "volume": volume, "sensitivity": sensitivity, "fullscreen": fullscreen,
		"fov": fov, "view_motion": view_motion,
	}, "\t"))
	file.close()
	if not whole:
		return ERR_FILE_CANT_WRITE
	return DirAccess.rename_absolute(ProjectSettings.globalize_path(_path + ".new"), ProjectSettings.globalize_path(_path))


func _take(text: String) -> bool:
	var json: JSON = JSON.new()
	if json.parse(text) != OK or not json.data is Dictionary:
		return false
	var data: Dictionary = json.data
	# A file of a newer version may mean something else by the same names.
	if _number(data, "version", 0.0) > VERSION:
		return false
	best = maxi(0, int(_number(data, "best", best)))
	volume = clampf(_number(data, "volume", volume), 0.0, 1.0)
	sensitivity = clampf(_number(data, "sensitivity", sensitivity), 0.25, 3.0)
	fov = clampf(_number(data, "fov", fov), 55.0, 85.0)
	view_motion = clampf(_number(data, "view_motion", view_motion), 0.0, 1.0)
	fullscreen = data.get("fullscreen") is bool and data["fullscreen"]
	return true


static func _number(data: Dictionary, key: String, otherwise: float) -> float:
	var value: Variant = data.get(key)
	if (value is float or value is int) and is_finite(float(value)):
		return float(value)
	return otherwise
