class_name TestCase
extends RefCounted
## Minimal test base. Every method named test_* is run on a fresh instance.

var failures: PackedStringArray = []
var checks: int = 0


func assert_eq(actual: Variant, expected: Variant, message: String = "") -> void:
	checks += 1
	if typeof(actual) != typeof(expected) or actual != expected:
		failures.append("%s expected <%s> but got <%s>" % [message, expected, actual])


func assert_true(condition: bool, message: String) -> void:
	checks += 1
	if not condition:
		failures.append(message)


func assert_false(condition: bool, message: String) -> void:
	assert_true(not condition, message)
