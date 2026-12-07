extends Area2D


var unlocked = false
var win_label = null

var collectible_manager = null

@onready var visual = $Polygon2D


func _ready():

	# The Player is on collision layer 2.
	collision_layer = 0
	collision_mask = 2

	monitoring = true


	# Make the visible exit square.
	visual.polygon = PackedVector2Array([
		Vector2(-20, -20),
		Vector2(20, -20),
		Vector2(20, 20),
		Vector2(-20, 20)
	])


	body_entered.connect(
		_on_body_entered
	)


	# Wait until the rest of Main has started.
	await get_tree().process_frame

	find_collectible_manager()

	update_exit()


func _process(_delta):

	update_exit()


# -----------------------------------
# FIND COLLECTIBLE MANAGER
# -----------------------------------

func find_collectible_manager():

	var main = get_tree().current_scene

	if main == null:
		return


	collectible_manager = main.get_node_or_null(
		"CollectibleManager"
	)


	win_label = main.get_node_or_null(
		"HUD/WinLabel"
	)


	if collectible_manager == null:
		print(
			"Exit could not find CollectibleManager."
		)


	if win_label == null:
		print(
			"Exit could not find WinLabel."
		)


# -----------------------------------
# UPDATE EXIT
# -----------------------------------

func update_exit():

	if collectible_manager == null:
		return


	# Don't unlock unless collectibles
	# were actually spawned.
	if (
		collectible_manager.total > 0
		and
		collectible_manager.collected_count
		>= collectible_manager.total
	):

		unlocked = true

		# Green = unlocked
		visual.color = Color(
			0.2,
			0.8,
			0.2
		)


	else:

		unlocked = false

		# Red = locked
		visual.color = Color(
			0.8,
			0.2,
			0.2
		)


# -----------------------------------
# PLAYER ENTERS EXIT
# -----------------------------------

func _on_body_entered(body):

	if body.name != "Player":
		return


	if collectible_manager == null:

		print(
			"Exit cannot find collectible manager."
		)

		return


	if unlocked:

		complete_level()



	else:

		var remaining = (
			collectible_manager.total
			- collectible_manager.collected_count
		)

		print(
			"Exit locked. Collectibles remaining: ",
			remaining
		)


# -----------------------------------
# LEVEL COMPLETE
# -----------------------------------

func complete_level():

	print("LEVEL COMPLETE!")


	if win_label != null:

		win_label.text = "LEVEL COMPLETE!"

		win_label.visible = true


	get_tree().paused = true
