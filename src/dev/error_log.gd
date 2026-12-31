class_name ErrorLog
extends Logger
## Collects whatever the engine reports as an error, so that a check can fail on it.

var _lock: Mutex = Mutex.new()
var _found: PackedStringArray = []


func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool,
		error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
	if error_type == Logger.ERROR_TYPE_WARNING:
		return
	_lock.lock()
	_found.append("%s (%s:%d)" % [rationale if not rationale.is_empty() else code, file.get_file(), line])
	_lock.unlock()


func found() -> PackedStringArray:
	_lock.lock()
	var copy: PackedStringArray = _found.duplicate()
	_lock.unlock()
	return copy
