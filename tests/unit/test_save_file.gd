extends TestCase

const PATH: String = "user://test_plunker.json"


func _clean() -> void:
	for path: String in [PATH, PATH + ".new"]:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(path))


func _put(path: String, text: String) -> void:
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()


func test_it_comes_back() -> void:
	_clean()
	var save: SaveFile = SaveFile.new(PATH)
	save.best = 420
	save.volume = 0.25
	save.fullscreen = true
	save.fov = 75.0
	save.view_motion = 0.5
	assert_eq(save.write(), OK)
	save.best = 430
	assert_eq(save.write(), OK, "over an old one")
	var other: SaveFile = SaveFile.new(PATH)
	other.read()
	assert_eq(other.best, 430)
	assert_eq(other.volume, 0.25)
	assert_eq(other.fullscreen, true)
	assert_eq(other.fov, 75.0)
	assert_eq(other.view_motion, 0.5)
	_clean()


func test_broken_files_keep_the_defaults() -> void:
	for text: String in ["", "{", "[]", "{\"best\": \"many\", \"volume\": null}", "{\"version\": 99, \"best\": 5}"]:
		_clean()
		_put(PATH, text)
		var save: SaveFile = SaveFile.new(PATH)
		save.read()
		assert_eq(save.best, 0, text)
		assert_eq(save.volume, 0.8, text)
	_clean()


func test_an_interrupted_write_is_found() -> void:
	_clean()
	_put(PATH + ".new", "{\"version\": 1, \"best\": 77}")
	var save: SaveFile = SaveFile.new(PATH)
	save.read()
	assert_eq(save.best, 77)
	_clean()


func test_values_out_of_range_are_brought_back() -> void:
	_clean()
	_put(PATH, "{\"version\": 1, \"best\": -4, \"volume\": 9, \"sensitivity\": 0, \"fov\": 500, \"view_motion\": -1}")
	var save: SaveFile = SaveFile.new(PATH)
	save.read()
	assert_eq(save.best, 0)
	assert_eq(save.volume, 1.0)
	assert_eq(save.sensitivity, 0.25)
	assert_eq(save.fov, 85.0)
	assert_eq(save.view_motion, 0.0)
	_clean()
