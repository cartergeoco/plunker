extends SceneTree
## Headless test runner: godot --headless --path . -s res://tests/run_tests.gd
## Only some files: ... -- test_props test_scenarios
## Every third file, starting with the second: ... -- --part=2/3

const TEST_DIR: String = "res://tests/unit"
const PART: String = "--part="


## A script that breaks only aborts the function it is in. Without this, a test that has
## already checked something would still count as passed.
class ScriptErrors extends Logger:
	var found: PackedStringArray = []


	func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool,
			error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type == Logger.ERROR_TYPE_SCRIPT:
			found.append("%s (%s:%d)" % [rationale if not rationale.is_empty() else code, file.get_file(), line])


func _init() -> void:
	var failed: int = 0
	var passed: int = 0
	var wanted: PackedStringArray = []
	var part: int = 0
	var parts: int = 1
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with(PART):
			part = argument.trim_prefix(PART).get_slice("/", 0).to_int() - 1
			parts = maxi(1, argument.get_slice("/", 1).to_int())
		else:
			wanted.append(argument)
	var errors: ScriptErrors = ScriptErrors.new()
	OS.add_logger(errors)
	var count: int = 0
	for file: String in DirAccess.get_files_at(TEST_DIR):
		if not (file.begins_with("test_") and file.ends_with(".gd")):
			continue
		if not wanted.is_empty() and not file.get_basename() in wanted:
			continue
		count += 1
		if (count - 1) % parts != part:
			continue
		var script: GDScript = load(TEST_DIR.path_join(file)) as GDScript
		if script == null or not script.can_instantiate():
			printerr("FAIL %s: does not compile" % file)
			failed += 1
			continue
		for method: Dictionary in script.get_script_method_list():
			var method_name: String = method["name"]
			if not method_name.begins_with("test_"):
				continue
			errors.found.clear()
			var case: TestCase = script.new()
			case.call(method_name)
			# A runtime error aborts the method early, so no checks is a failure too.
			if case.checks == 0:
				case.failures.append("no checks ran")
			case.failures.append_array(errors.found)
			if case.failures.is_empty():
				passed += 1
			else:
				failed += 1
				printerr("FAIL %s.%s: %s" % [file, method_name, "; ".join(case.failures)])
	print("%d passed, %d failed" % [passed, failed])
	OS.remove_logger(errors)
	quit(1 if failed > 0 else 0)
