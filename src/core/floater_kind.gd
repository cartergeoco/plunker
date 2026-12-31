class_name FloaterKind
extends RefCounted
## What makes a bucket a bucket. One shared object for each kind.

enum Id { BUCKET, PAIL, GOLD, DUCK }

var id: Id
## Of the opening, or of the body of a duck.
var radius: float
## Height of the rim over the water.
var rim: float
var points: int
## Apples that fit in before it sinks. 0 for what catches none.
var capacity: int
var speed: float
## Seconds that a hit adds to the round.
var bonus_seconds: float

static var _all: Dictionary[Id, FloaterKind] = {
	Id.BUCKET: FloaterKind.new(Id.BUCKET, 0.75, 0.56, 10, 3, 0.45, 0.0),
	Id.PAIL: FloaterKind.new(Id.PAIL, 0.5, 0.42, 25, 2, 0.85, 0.0),
	Id.GOLD: FloaterKind.new(Id.GOLD, 0.56, 0.44, 75, 1, 1.25, 5.0),
	Id.DUCK: FloaterKind.new(Id.DUCK, 0.42, 0.45, -20, 0, 0.7, 0.0),
}


func _init(kind: Id, mouth: float, rim_height: float, worth: int, fits: int, metres_a_second: float, seconds: float) -> void:
	id = kind
	radius = mouth
	rim = rim_height
	points = worth
	capacity = fits
	speed = metres_a_second
	bonus_seconds = seconds


static func of(kind: Id) -> FloaterKind:
	return _all[kind]
