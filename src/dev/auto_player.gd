class_name AutoPlayer
extends RefCounted
## Plays by the same trigger as a person. The tests use it to prove that every round can be played, and the
## smoke run (see SmokeRun) to play the finished game on each system.

var yaw: float = 0.0
var _charge: float = -1.0


## Call once for each step of the round. aim_error in radians and charge_error make it a worse player.
func step(game: Round, aim_error: float = 0.0, charge_error: float = 0.0) -> Apple:
	if not game.trigger.held:
		if game.open() and game.trigger.ready() and game.pond.apples.is_empty() and _pick(game):
			yaw += aim_error
			_charge = clampf(_charge + charge_error, 0.0, 0.98)
			game.press()
		return null
	if game.trigger.charge >= _charge:
		return game.release(yaw)
	return null


## The charge at which the next throw is let go.
func wanted_charge() -> float:
	return _charge


## Leads the most valuable floater in reach.
func _pick(game: Round) -> bool:
	var best: float = 0.0
	for floater: Floater in game.pond.floaters:
		if floater.state != Floater.State.AFLOAT or floater.kind.points <= best:
			continue
		var at: Vector2 = floater.at
		var charge: float = 0.0
		for _step: int in 4:
			charge = Ballistics.charge_for(at.length(), floater.kind.rim)
			var ahead: float = Ballistics.flight_time(charge, floater.kind.rim) + charge * Tuning.CHARGE_SECONDS
			at = floater.at + floater.velocity * ahead
		var turn: float = atan2(at.x, -at.y)
		if absf(turn) > Tuning.MAX_YAW:
			continue
		best = floater.kind.points
		yaw = turn
		_charge = charge
	return best > 0.0
