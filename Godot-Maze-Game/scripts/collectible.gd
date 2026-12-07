extends Area2D

@onready var coin_player: AudioStreamPlayer2D = $AudioStreamPlayer2D


# Sent when the Player picks this up.
signal collected(collectible)


# Which kind of collectible this is.
# 0 = Coin, 1 = Gem, 2 = Star
@export_enum("Coin", "Gem", "Star") var kind = 0


# Names used when printing.
const KIND_NAMES = ["Coin", "Gem", "Star"]


# Colors for each kind.
const COIN_COLOR = Color("#f5c518")
const COIN_EDGE = Color("#a8780c")

const GEM_COLOR = Color("#4fd8ff")
const GEM_EDGE = Color("#1a6fa8")

const STAR_COLOR = Color("#ff7ad9")
const STAR_EDGE = Color("#a8357f")


# True once picked up.
var is_collected = false

# Used for the animation.
var time = 0.0


# -----------------------------------
# START
# -----------------------------------

func _ready():

	# Not solid.
	collision_layer = 0


	# Only notice the Player (Layer 2).
	collision_mask = 2


	# Draw under the Player and Orcs.
	z_index = -1


	# Start the animation at a random point.
	time = randf() * TAU


	body_entered.connect(
		_on_body_entered
	)


	# Wait until the Player is moved to the
	# start before checking for the Player.
	monitoring = false

	await get_tree().physics_frame
	await get_tree().physics_frame

	set_deferred(
		"monitoring",
		true
	)


# -----------------------------------
# ANIMATION
# -----------------------------------

func _process(delta):

	time += delta

	queue_redraw()


func _draw():

	# Move up and down.
	var bob = sin(time * 3.0) * 2.0


	if kind == 0:
		draw_coin(bob)

	elif kind == 1:
		draw_gem(bob)

	else:
		draw_star(bob)


# Gold circle that looks like it spins.
func draw_coin(bob):

	# Squash sideways to look like it spins.
	var spin = max(
		abs(cos(time * 2.0)),
		0.15
	)


	draw_set_transform(
		Vector2(0, bob),
		0.0,
		Vector2(spin, 1.0)
	)


	draw_circle(
		Vector2.ZERO,
		10.0,
		COIN_EDGE
	)

	draw_circle(
		Vector2.ZERO,
		7.0,
		COIN_COLOR
	)


# Blue diamond that pulses.
func draw_gem(bob):

	# Grow and shrink a little.
	var pulse = 1.0 + sin(time * 4.0) * 0.08


	draw_set_transform(
		Vector2(0, bob),
		0.0,
		Vector2(pulse, pulse)
	)


	var outer = PackedVector2Array([
		Vector2(0, -13),
		Vector2(10, 0),
		Vector2(0, 13),
		Vector2(-10, 0)
	])

	var inner = PackedVector2Array([
		Vector2(0, -9),
		Vector2(6.5, 0),
		Vector2(0, 9),
		Vector2(-6.5, 0)
	])


	draw_colored_polygon(
		outer,
		GEM_EDGE
	)

	draw_colored_polygon(
		inner,
		GEM_COLOR
	)


	# Small shine in the corner.
	draw_circle(
		Vector2(-2, -4),
		1.5,
		Color.WHITE
	)


# Pink star that slowly turns.
func draw_star(bob):

	draw_set_transform(
		Vector2(0, bob),
		time * 1.5,
		Vector2.ONE
	)


	draw_colored_polygon(
		make_star(12.0, 5.5),
		STAR_EDGE
	)

	draw_colored_polygon(
		make_star(8.5, 3.8),
		STAR_COLOR
	)


# Makes the points of a 5-pointed star.
func make_star(outer_radius, inner_radius):

	var points = PackedVector2Array()


	for i in range(10):

		# Every other point is on the inside.
		var r = outer_radius

		if i % 2 == 1:
			r = inner_radius


		var angle = -PI / 2 + i * PI / 5

		points.append(
			Vector2(cos(angle), sin(angle)) * r
		)


	return points


# -----------------------------------
# PICK UP
# -----------------------------------

func _on_body_entered(body):

	# Already picked up.
	if is_collected:
		return


	# Only the Player can pick it up.
	if body.name != "Player":
		return


	is_collected = true
	

	coin_player.play()


	# Stop checking for the Player.
	set_deferred(
		"monitoring",
		false
	)


	# Tell the manager.
	collected.emit(self)


	# Grow and fade out, then delete.
	var tween = create_tween()

	tween.set_parallel(true)

	tween.tween_property(
		self,
		"scale",
		Vector2(1.8, 1.8),
		0.15
	)

	tween.tween_property(
		self,
		"modulate:a",
		0.0,
		0.15
	)

	tween.chain().tween_callback(
	func():
		if coin_player.playing:
			coin_player.finished.connect(
				queue_free,
				CONNECT_ONE_SHOT
			)
		else:
			queue_free.call()
)
