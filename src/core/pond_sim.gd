class_name PondSim
extends RefCounted
## Everything that moves on and over the pond. It knows no nodes and no clock but step(), so the same seed and
## the same throws always give the same round, on every computer and at every frame rate.

signal surfaced(floater: Floater)
signal caught(floater: Floater, apple: Apple)
signal clonked(floater: Floater, apple: Apple)
signal duck_hit(floater: Floater, apple: Apple)
signal sinking(floater: Floater)
signal gone(floater: Floater)
## The apple is lost: in the water or on land.
signal missed(apple: Apple, in_water: bool)

## Fast apples move in smaller steps, so that none can pass through a rim.
const SUBSTEPS: int = 2

var floaters: Array[Floater] = []
var apples: Array[Apple] = []
var _random: RandomNumberGenerator = RandomNumberGenerator.new()
## Kinds that come back, and in how many seconds.
var _waiting: Array[Dictionary] = []
var _gold_in: float = Tuning.GOLD_FIRST


func _init(seed_value: int) -> void:
	_random.seed = seed_value


func fill() -> void:
	for _i: int in Tuning.BUCKETS:
		add(FloaterKind.Id.BUCKET)
	for _i: int in Tuning.PAILS:
		add(FloaterKind.Id.PAIL)
	for _i: int in Tuning.DUCKS:
		add(FloaterKind.Id.DUCK)


func add(kind: FloaterKind.Id) -> Floater:
	var floater: Floater = Floater.new(FloaterKind.of(kind), _free_place())
	floater.goal = _place()
	floaters.append(floater)
	surfaced.emit(floater)
	return floater


func throw_apple(yaw: float, charge: float) -> Apple:
	if apples.size() >= Tuning.APPLES_MAX:
		return null
	var apple: Apple = Apple.new(Ballistics.muzzle(yaw), Ballistics.direction(yaw) * Ballistics.speed(charge))
	apples.append(apple)
	return apple


func step(delta: float) -> void:
	_step_arrivals(delta)
	_step_floaters(delta)
	for _i: int in SUBSTEPS:
		_step_apples(delta / SUBSTEPS)


func _step_arrivals(delta: float) -> void:
	for i: int in range(_waiting.size() - 1, -1, -1):
		var seconds: float = _waiting[i]["seconds"] - delta
		_waiting[i]["seconds"] = seconds
		if seconds <= 0.0:
			var kind: FloaterKind.Id = _waiting[i]["kind"]
			_waiting.remove_at(i)
			add(kind)
	_gold_in -= delta
	if _gold_in <= 0.0:
		_gold_in += Tuning.GOLD_EVERY
		add(FloaterKind.Id.GOLD).stays = Tuning.GOLD_STAYS


func _step_floaters(delta: float) -> void:
	for i: int in range(floaters.size() - 1, -1, -1):
		var floater: Floater = floaters[i]
		floater.age += delta
		match floater.state:
			Floater.State.SURFACING:
				if floater.age >= Tuning.SURFACE_SECONDS:
					floater.enter(Floater.State.AFLOAT)
			Floater.State.AFLOAT:
				_drift(floater, delta)
				if floater.stays > 0.0 and floater.age >= floater.stays:
					_sink(floater)
			Floater.State.SINKING:
				if floater.age >= Tuning.SINK_SECONDS:
					floater.enter(Floater.State.GONE)
					floaters.remove_at(i)
					if floater.kind.id != FloaterKind.Id.GOLD:
						_waiting.append({"kind": floater.kind.id, "seconds": Tuning.RESPAWN_SECONDS})
					gone.emit(floater)
	_push_apart()


func _drift(floater: Floater, delta: float) -> void:
	var way: Vector2 = floater.goal - floater.at
	if way.length() < 0.6:
		floater.goal = _place()
		way = floater.goal - floater.at
	var wanted: Vector2 = way.normalized() * floater.kind.speed
	floater.velocity = floater.velocity.lerp(wanted, 1.0 - exp(-1.1 * delta))
	floater.at += floater.velocity * delta


func _push_apart() -> void:
	for i: int in floaters.size():
		for j: int in range(i + 1, floaters.size()):
			var a: Floater = floaters[i]
			var b: Floater = floaters[j]
			var apart: Vector2 = b.at - a.at
			var room: float = a.kind.radius + b.kind.radius + 0.35
			var gap: float = apart.length()
			if gap >= room:
				continue
			var way: Vector2 = apart / gap if gap > 0.001 else Vector2.RIGHT
			a.at -= way * (room - gap) * 0.5
			b.at += way * (room - gap) * 0.5
	for floater: Floater in floaters:
		floater.at = PondShape.keep_inside(floater.at, Tuning.FLOAT_AREA + 0.04)


func _step_apples(delta: float) -> void:
	for i: int in range(apples.size() - 1, -1, -1):
		var apple: Apple = apples[i]
		var before: Vector3 = apple.at
		apple.at = Ballistics.position(before, apple.velocity, delta)
		apple.velocity += Vector3.DOWN * Tuning.GRAVITY * delta
		if _touches_floater(apple, before):
			apples.remove_at(i)
			continue
		var land: float = PondShape.height(apple.at.x, apple.at.z)
		if apple.at.y <= maxf(0.0, land):
			apples.remove_at(i)
			missed.emit(apple, land < 0.0)


## True when a bucket has caught it.
func _touches_floater(apple: Apple, before: Vector3) -> bool:
	for floater: Floater in floaters:
		if floater.state != Floater.State.AFLOAT:
			continue
		var kind: FloaterKind = floater.kind
		if kind.capacity == 0:
			_touch_duck(floater, apple)
			continue
		if before.y > kind.rim and apple.at.y <= kind.rim:
			var share: float = (before.y - kind.rim) / (before.y - apple.at.y)
			var crossing: Vector3 = before.lerp(apple.at, share)
			var out: Vector2 = Vector2(crossing.x, crossing.z) - floater.at
			if out.length() < kind.radius:
				floater.apples += 1
				caught.emit(floater, apple)
				if floater.apples >= kind.capacity:
					_sink(floater)
				return true
			var tilt: Vector3 = (Vector3(out.x, 0.0, out.y).normalized() + Vector3.UP).normalized()
			# Only what flies into the rim bounces. An apple that is on its way off it would stick to it.
			if out.length() < kind.radius + Tuning.APPLE_RADIUS and apple.velocity.dot(tilt) < 0.0:
				_bounce(apple, crossing, tilt)
				clonked.emit(floater, apple)
				continue
		_touch_side(floater, apple)
	return false


func _touch_side(floater: Floater, apple: Apple) -> void:
	var out: Vector2 = Vector2(apple.at.x, apple.at.z) - floater.at
	var room: float = floater.kind.radius + Tuning.APPLE_RADIUS
	if apple.at.y >= floater.kind.rim or out.length() >= room or out.length() < 0.001:
		return
	var way: Vector2 = out.normalized()
	if Vector2(apple.velocity.x, apple.velocity.z).dot(way) >= 0.0:
		return
	var edge: Vector2 = floater.at + way * room
	_bounce(apple, Vector3(edge.x, apple.at.y, edge.y), Vector3(way.x, 0.0, way.y))
	clonked.emit(floater, apple)


func _touch_duck(floater: Floater, apple: Apple) -> void:
	if apple.hit_duck:
		return
	var out: Vector3 = apple.at - Vector3(floater.at.x, 0.2, floater.at.y)
	if out.length() >= floater.kind.radius + Tuning.APPLE_RADIUS:
		return
	apple.hit_duck = true
	_bounce(apple, apple.at, (out.normalized() + Vector3.UP * 0.5).normalized())
	duck_hit.emit(floater, apple)


func _bounce(apple: Apple, at: Vector3, normal: Vector3) -> void:
	apple.at = at
	apple.bounced = true
	if apple.velocity.dot(normal) < 0.0:
		apple.velocity = apple.velocity.bounce(normal) * Tuning.RIM_BOUNCE


func _sink(floater: Floater) -> void:
	floater.enter(Floater.State.SINKING)
	sinking.emit(floater)


## A random place where things float and that the mortar can reach.
func _place() -> Vector2:
	for _try: int in 40:
		var angle: float = _random.randf() * TAU
		var out: float = sqrt(_random.randf()) * Tuning.FLOAT_AREA
		var at: Vector2 = Tuning.POND_CENTRE + Vector2(cos(angle), sin(angle)) * Tuning.POND_RADII * out
		if at.length() >= Tuning.NEAREST_FLOATER and absf(atan2(at.x, -at.y)) < Tuning.MAX_YAW - 0.06:
			return at
	return Tuning.POND_CENTRE


## The best of some random places: the one farthest from everything else.
func _free_place() -> Vector2:
	var best: Vector2 = _place()
	var best_gap: float = -1.0
	for _try: int in 12:
		var at: Vector2 = _place()
		var gap: float = INF
		for floater: Floater in floaters:
			gap = minf(gap, floater.at.distance_to(at))
		if gap > best_gap:
			best_gap = gap
			best = at
	return best
