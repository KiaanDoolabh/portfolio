extends CharacterBody2D
@onready var splat_player: AudioStreamPlayer2D = $AudioStreamPlayer2D


@export var speed = 90.0


var maze_generator

var current_cell = Vector2i.ZERO

var previous_cell = Vector2i(
	-1,
	-1
)

var target_cell = Vector2i.ZERO

var target_position = Vector2.ZERO


var can_attack = true


var rng = RandomNumberGenerator.new()


@onready var sprite = $AnimatedSprite2D

@onready var attack_area = $AttackArea

@onready var attack_cooldown = $AttackCooldown


# -----------------------------------
# START
# -----------------------------------

func _ready():

	rng.randomize()


	# Orcs are on Layer 3.
	collision_layer = 4


	# Orcs only physically collide
	# with maze walls on Layer 1.
	#
	# This means Orcs can pass
	# through each other.
	collision_mask = 1


	# AttackArea does not need
	# its own physical layer.
	attack_area.collision_layer = 0


	# AttackArea only looks for
	# Player on Layer 2.
	attack_area.collision_mask = 2


	attack_cooldown.timeout.connect(
		_on_attack_cooldown_timeout
	)


# -----------------------------------
# SET UP ORC
# -----------------------------------

func setup_patrol(start_cell, generator):

	maze_generator = generator

	current_cell = start_cell


	global_position = (
		maze_generator.cell_to_world(
			current_cell
		)
	)


	choose_new_target()


	sprite.play(
		"walk"
	)


# -----------------------------------
# UPDATE
# -----------------------------------

func _physics_process(_delta):


	# ----------------------------
	# CHECK FOR PLAYER
	# ----------------------------

	var player = (
		get_player_in_attack_range()
	)


	if player != null:

		velocity = Vector2.ZERO


		if can_attack:

			attack_player(
				player
			)


		return


	# ----------------------------
	# REACHED NEXT CELL
	# ----------------------------

	if (
		global_position.distance_to(
			target_position
		) < 5
	):

		previous_cell = current_cell

		current_cell = target_cell

		choose_new_target()


	# ----------------------------
	# MOVE
	# ----------------------------

	var direction = (
		global_position.direction_to(
			target_position
		)
	)


	velocity = (
		direction * speed
	)


	move_and_slide()


	# ----------------------------
	# FACE LEFT / RIGHT
	# ----------------------------

	if direction.x < 0:

		sprite.flip_h = true


	elif direction.x > 0:

		sprite.flip_h = false


	# ----------------------------
	# WALK ANIMATION
	# ----------------------------

	if sprite.animation != "walk":

		sprite.play(
			"walk"
		)


# -----------------------------------
# CHOOSE WHERE ORC GOES NEXT
# -----------------------------------

func choose_new_target():

	var neighbors = (
		maze_generator.get_open_neighbors(
			current_cell
		)
	)


	if neighbors.size() == 0:

		target_position = global_position

		return


	# If there are multiple choices,
	# avoid immediately turning around.
	if neighbors.size() > 1:

		neighbors.erase(
			previous_cell
		)


	target_cell = neighbors[
		rng.randi_range(
			0,
			neighbors.size() - 1
		)
	]


	target_position = (
		maze_generator.cell_to_world(
			target_cell
		)
	)


# -----------------------------------
# FIND PLAYER
# -----------------------------------

func get_player_in_attack_range():

	for body in attack_area.get_overlapping_bodies():


		if body.name == "Player":


			# Player is safe while inside
			# one of the wall nooks.
			if (
				maze_generator != null
				and maze_generator.is_position_in_nook(
					body.global_position
				)
			):

				continue


			return body


	return null


# -----------------------------------
# ATTACK PLAYER
# -----------------------------------

func attack_player(player):

	can_attack = false

	velocity = Vector2.ZERO


	# Face the Player before attacking
	if player.global_position.x < global_position.x:

		sprite.flip_h = true


	elif player.global_position.x > global_position.x:

		sprite.flip_h = false


	sprite.play(
		"attack"
	)


	if player.has_method(
		"respawn"
	):

		player.respawn()
	
	splat_player.play()



	attack_cooldown.start()


# -----------------------------------
# ATTACK COOLDOWN
# -----------------------------------

func _on_attack_cooldown_timeout():

	can_attack = true
