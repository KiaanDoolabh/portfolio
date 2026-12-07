extends Node2D


# Puts collectibles in the maze, counts
# them, and updates the counter on screen.


# Sent when the count goes up.
signal count_changed(collected, total)


@export var collectible_scene: PackedScene

# How many of each kind to place.
@export var coin_count = 2
@export var gem_count = 2
@export var star_count = 2

@export var maze_generator_path: NodePath
@export var counter_label_path: NodePath


var maze_generator

var counter_label


# How many were placed, and how
# many were picked up, in total.
var total = 0

var collected_count = 0


# The same, but for each kind.
# [Coins, Gems, Stars]
var total_by_kind = [0, 0, 0]

var collected_by_kind = [0, 0, 0]


var rng = RandomNumberGenerator.new()


# -----------------------------------
# START
# -----------------------------------

func _ready():

	rng.randomize()


	maze_generator = get_node_or_null(
		maze_generator_path
	)

	counter_label = get_node_or_null(
		counter_label_path
	)


	if maze_generator == null:

		print(
			"CollectibleManager could not find the MazeGenerator."
		)

		return


	spawn_collectibles()

	update_label()


# -----------------------------------
# SPAWN COLLECTIBLES
# -----------------------------------

func spawn_collectibles():

	total = 0

	total_by_kind = [0, 0, 0]


	if collectible_scene == null:

		print(
			"Collectible scene has not been assigned."
		)

		return


	# List every cell except start and exit.
	var possible_cells = []


	for y in range(maze_generator.rows):

		for x in range(maze_generator.columns):

			var cell = Vector2i(x, y)


			if cell == maze_generator.get_start_cell():
				continue

			if cell == maze_generator.get_exit_cell():
				continue


			possible_cells.append(cell)


	# Make a list of which kinds to place.
	var kinds_to_place = []

	for i in range(coin_count):
		kinds_to_place.append(0)

	for i in range(gem_count):
		kinds_to_place.append(1)

	for i in range(star_count):
		kinds_to_place.append(2)


	for kind in kinds_to_place:

		# Stop if the maze is full.
		if possible_cells.size() == 0:
			break


		# Pick a random cell. Each cell is used once.
		var index = rng.randi_range(
			0,
			possible_cells.size() - 1
		)

		var cell = possible_cells[index]

		possible_cells.remove_at(index)


		# Make the collectible in the middle of the cell.
		var collectible = collectible_scene.instantiate()

		collectible.kind = kind

		add_child(collectible)


		collectible.global_position = (
			maze_generator.cell_to_world(cell)
		)


		# Count it when it gets picked up.
		collectible.collected.connect(
			_on_collectible_collected
		)


		total += 1

		total_by_kind[kind] += 1


# -----------------------------------
# PICKED UP
# -----------------------------------

func _on_collectible_collected(collectible):

	collected_count += 1

	collected_by_kind[collectible.kind] += 1


	print(
		"Picked up a %s: %d / %d" % [
			collectible.KIND_NAMES[collectible.kind],
			collected_count,
			total
		]
	)


	update_label()

	count_changed.emit(
		collected_count,
		total
	)


# -----------------------------------
# COUNTER ON SCREEN
# -----------------------------------

func update_label():

	if counter_label == null:
		return


	# Example: Coins 1/2   Gems 0/2   Stars 2/2   Total 3/6
	var names = ["Coins", "Gems", "Stars"]

	var text = ""


	for kind in range(3):

		text += "%s %d/%d   " % [
			names[kind],
			collected_by_kind[kind],
			total_by_kind[kind]
		]


	text += "Total %d/%d" % [collected_count, total]

	counter_label.text = text


	# Turn gold when all are found.
	if total > 0 and collected_count >= total:

		counter_label.text += "  -  all found!"

		counter_label.add_theme_color_override(
			"font_color",
			Color("#f5c518")
		)
