
extends CharacterBody2D

@export var speed: float = 200.0
@export var step_interval: float = 0.30

@onready var animated_sprite: AnimatedSprite2D = $AnimatedSprite2D
@onready var footstep_player: AudioStreamPlayer2D = $AudioStreamPlayer2D

var step_timer: float = 0.0
var start_position = Vector2.ZERO


# -----------------------------------
# START
# -----------------------------------

func _ready():
	collision_layer = 2
	collision_mask = 1


# -----------------------------------
# MOVEMENT
# -----------------------------------

func _physics_process(delta):
	var direction = Input.get_vector(
		"move_left",
		"move_right",
		"move_up",
        "move_down"
	)

	velocity = direction * speed
	move_and_slide()

	# ----------------------------
	# ANIMATION
	# ----------------------------

	if direction == Vector2.ZERO:
		animated_sprite.play("idle")
	else:
		animated_sprite.play("walk")

	# ----------------------------
	# FOOTSTEP SOUND
	# ----------------------------

	# Only play footsteps when actually moving.
	if direction != Vector2.ZERO and velocity.length() > 0 and not is_on_wall():
		step_timer -= delta

		if step_timer <= 0.0:
			footstep_player.play()
			step_timer = step_interval
	else:
		step_timer = 0.0

	# ----------------------------
	# FACE LEFT / RIGHT
	# ----------------------------

	if direction.x < 0:
		animated_sprite.flip_h = true
	elif direction.x > 0:
		animated_sprite.flip_h = false


# -----------------------------------
# SET START
# -----------------------------------

func set_start_position(new_position):
	start_position = new_position
	global_position = new_position


# -----------------------------------
# RESPAWN
# -----------------------------------

func respawn():
	global_position = start_position
	velocity = Vector2.ZERO
	step_timer = 0.0
