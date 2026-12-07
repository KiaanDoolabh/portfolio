extends Node2D


# -----------------------------------
# MAZE SETTINGS
# -----------------------------------

@export var columns = 14
@export var rows = 8
var exit_scene = preload("res://scenes/exit.tscn")
@export var wall_thickness = 18.0

@export var maze_left = 20.0
@export var maze_top = 20.0
@export var maze_width = 1112.0
@export var maze_height = 608.0


# -----------------------------------
# PATROL SETTINGS
# -----------------------------------

@export var patrol_scene: PackedScene
@export var patrol_count = 3


# -----------------------------------
# NOOK SETTINGS
# -----------------------------------

@export var nook_count = 8
@export var nook_opening = 56.0
@export var nook_depth = 20.0
@export var nook_wall_thickness = 8.0


# -----------------------------------
# MAZE VARIABLES
# -----------------------------------

var cell_width
var cell_height

var visited = []

var vertical_walls = []
var horizontal_walls = []

var nook_walls = []

# Stores the cells that make up the required
# path between the Player and exit.
var solution_path = []

var rng = RandomNumberGenerator.new()


# -----------------------------------
# START
# -----------------------------------

func _ready():

	rng.randomize()

	cell_width = maze_width / columns
	cell_height = maze_height / rows

	setup_grid()

	generate_maze()

	solution_path = find_solution_path()

	choose_nook_walls()

	build_walls()

	position_player()

	spawn_exit()

	spawn_patrols()

# -----------------------------------
# CREATE GRID
# -----------------------------------

func setup_grid():

	visited.clear()

	vertical_walls.clear()
	horizontal_walls.clear()

	nook_walls.clear()
	solution_path.clear()


	# Visited cells
	for y in range(rows):

		var row = []

		for x in range(columns):
			row.append(false)

		visited.append(row)


	# Vertical walls
	for y in range(rows):

		var row = []

		for x in range(columns + 1):
			row.append(true)

		vertical_walls.append(row)


	# Horizontal walls
	for y in range(rows + 1):

		var row = []

		for x in range(columns):
			row.append(true)

		horizontal_walls.append(row)


# -----------------------------------
# GENERATE MAZE
# -----------------------------------
func create_exit_marker():

	var exit_marker = Polygon2D.new()

	var size = Vector2(
		40,
		40
	)

	var half = size / 2


	exit_marker.polygon = PackedVector2Array([
		Vector2(-half.x, -half.y),
		Vector2(half.x, -half.y),
		Vector2(half.x, half.y),
		Vector2(-half.x, half.y)
	])


	exit_marker.color = Color(
		0.2,
		0.8,
		0.2
	)


	exit_marker.global_position = get_exit_position()

	exit_marker.name = "ExitMarker"

	add_child(exit_marker)
	
	
func generate_maze():

	var stack = []

	var current = Vector2i(0, 0)

	visited[0][0] = true

	stack.append(current)


	while stack.size() > 0:

		current = stack[stack.size() - 1]

		var neighbors = get_unvisited_neighbors(current)


		# Dead end, so go backwards
		if neighbors.size() == 0:

			stack.pop_back()

			continue


		# Pick random neighbor
		var next_cell = neighbors[
			rng.randi_range(
				0,
				neighbors.size() - 1
			)
		]


		remove_wall(
			current,
			next_cell
		)


		visited[next_cell.y][next_cell.x] = true

		stack.append(next_cell)


# -----------------------------------
# FIND UNVISITED NEIGHBORS
# -----------------------------------

func get_unvisited_neighbors(cell):

	var neighbors = []

	var x = cell.x
	var y = cell.y


	# Up
	if y > 0 and visited[y - 1][x] == false:

		neighbors.append(
			Vector2i(x, y - 1)
		)


	# Down
	if y < rows - 1 and visited[y + 1][x] == false:

		neighbors.append(
			Vector2i(x, y + 1)
		)


	# Left
	if x > 0 and visited[y][x - 1] == false:

		neighbors.append(
			Vector2i(x - 1, y)
		)


	# Right
	if x < columns - 1 and visited[y][x + 1] == false:

		neighbors.append(
			Vector2i(x + 1, y)
		)


	return neighbors

func spawn_exit():

	if exit_scene == null:

		print("Exit scene has not been assigned.")

		return


	var exit_instance = exit_scene.instantiate()

	add_child(exit_instance)

	exit_instance.global_position = get_exit_position()

# -----------------------------------
# REMOVE WALL
# -----------------------------------

func remove_wall(current, next_cell):


	# Right
	if next_cell.x > current.x:

		vertical_walls[
			current.y
		][
			current.x + 1
		] = false


	# Left
	elif next_cell.x < current.x:

		vertical_walls[
			current.y
		][
			current.x
		] = false


	# Down
	elif next_cell.y > current.y:

		horizontal_walls[
			current.y + 1
		][
			current.x
		] = false


	# Up
	elif next_cell.y < current.y:

		horizontal_walls[
			current.y
		][
			current.x
		] = false


# -----------------------------------
# START / EXIT
# -----------------------------------

func get_start_cell():

	return Vector2i(0, 0)


func get_exit_cell():

	return Vector2i(
		columns - 1,
		rows - 1
	)


func get_start_position():

	return cell_to_world(
		get_start_cell()
	)


func get_exit_position():

	return cell_to_world(
		get_exit_cell()
	)


# -----------------------------------
# FIND OPEN MAZE NEIGHBORS
# -----------------------------------

func get_open_neighbors(cell):

	var neighbors = []

	var x = cell.x
	var y = cell.y


	# Up
	if (
		y > 0
		and horizontal_walls[y][x] == false
	):

		neighbors.append(
			Vector2i(x, y - 1)
		)


	# Down
	if (
		y < rows - 1
		and horizontal_walls[y + 1][x] == false
	):

		neighbors.append(
			Vector2i(x, y + 1)
		)


	# Left
	if (
		x > 0
		and vertical_walls[y][x] == false
	):

		neighbors.append(
			Vector2i(x - 1, y)
		)


	# Right
	if (
		x < columns - 1
		and vertical_walls[y][x + 1] == false
	):

		neighbors.append(
			Vector2i(x + 1, y)
		)


	return neighbors


# -----------------------------------
# FIND START-TO-EXIT PATH
# -----------------------------------

func find_solution_path():

	var start_cell = get_start_cell()
	var exit_cell = get_exit_cell()

	var queue = []

	var came_from = {}


	queue.append(start_cell)

	came_from[start_cell] = start_cell


	while queue.size() > 0:

		var current = queue.pop_front()


		if current == exit_cell:
			break


		var neighbors = get_open_neighbors(
			current
		)


		for next_cell in neighbors:

			if came_from.has(next_cell):
				continue


			came_from[next_cell] = current

			queue.append(next_cell)


	# Safety check
	if came_from.has(exit_cell) == false:

		print("Could not find path to exit.")

		return []


	# Work backwards from exit to start
	var path = []

	var current = exit_cell


	while current != start_cell:

		path.append(current)

		current = came_from[current]


	path.append(start_cell)

	path.reverse()


	return path


# -----------------------------------
# CHECK SOLUTION PATH
# -----------------------------------

func is_solution_cell(cell):

	return solution_path.has(cell)


# -----------------------------------
# CHOOSE SAFE NOOK WALLS
# -----------------------------------

func choose_nook_walls():

	nook_walls.clear()

	var possible_walls = []


	# -----------------------------------
	# VERTICAL WALLS
	# -----------------------------------

	for y in range(rows):

		for x in range(1, columns):

			if vertical_walls[y][x] == false:
				continue


			var left_cell = Vector2i(
				x - 1,
				y
			)

			var right_cell = Vector2i(
				x,
				y
			)


			# Don't place nooks beside
			# start or exit.
			if left_cell == get_start_cell():
				continue

			if right_cell == get_start_cell():
				continue

			if left_cell == get_exit_cell():
				continue

			if right_cell == get_exit_cell():
				continue


			var left_on_path = is_solution_cell(
				left_cell
			)

			var right_on_path = is_solution_cell(
				right_cell
			)


			# If both cells are part of the
			# required path, don't put a nook here.
			if left_on_path and right_on_path:
				continue


			var side


			# Left is required path.
			# Make nook stick into right cell.
			if left_on_path and not right_on_path:

				side = 1


			# Right is required path.
			# Make nook stick into left cell.
			elif right_on_path and not left_on_path:

				side = -1


			# Neither cell is part of required path.
			# Either direction is okay.
			else:

				if rng.randi_range(0, 1) == 0:
					side = -1
				else:
					side = 1


			possible_walls.append({
				"type": "vertical",
				"x": x,
				"y": y,
				"side": side
			})


	# -----------------------------------
	# HORIZONTAL WALLS
	# -----------------------------------

	for y in range(1, rows):

		for x in range(columns):

			if horizontal_walls[y][x] == false:
				continue


			var top_cell = Vector2i(
				x,
				y - 1
			)

			var bottom_cell = Vector2i(
				x,
				y
			)


			if top_cell == get_start_cell():
				continue

			if bottom_cell == get_start_cell():
				continue

			if top_cell == get_exit_cell():
				continue

			if bottom_cell == get_exit_cell():
				continue


			var top_on_path = is_solution_cell(
				top_cell
			)

			var bottom_on_path = is_solution_cell(
				bottom_cell
			)


			# Don't intrude into required route
			if top_on_path and bottom_on_path:
				continue


			var side


			# Top cell is required.
			# Nook sticks downward.
			if top_on_path and not bottom_on_path:

				side = 1


			# Bottom cell is required.
			# Nook sticks upward.
			elif bottom_on_path and not top_on_path:

				side = -1


			else:

				if rng.randi_range(0, 1) == 0:
					side = -1
				else:
					side = 1


			possible_walls.append({
				"type": "horizontal",
				"x": x,
				"y": y,
				"side": side
			})


	# -----------------------------------
	# RANDOMLY PICK NOOKS
	# -----------------------------------

	while (
		nook_walls.size() < nook_count
		and possible_walls.size() > 0
	):

		var index = rng.randi_range(
			0,
			possible_walls.size() - 1
		)


		nook_walls.append(
			possible_walls[index]
		)


		possible_walls.remove_at(index)


# -----------------------------------
# FIND NOOK WALL
# -----------------------------------

func get_nook_wall(wall_type, x, y):

	for nook in nook_walls:

		if typeof(nook) != TYPE_DICTIONARY:
			continue


		if (
			nook.get("type", "") == wall_type
			and nook.get("x", -1) == x
			and nook.get("y", -1) == y
		):

			return nook


	return {}


# -----------------------------------
# BUILD WALLS
# -----------------------------------

func build_walls():


	# -----------------------------------
	# VERTICAL WALLS
	# -----------------------------------

	for y in range(rows):

		for x in range(1, columns):

			if vertical_walls[y][x]:

				var nook = get_nook_wall(
					"vertical",
					x,
					y
				)


				if not nook.is_empty():

					create_vertical_nook(
						x,
						y,
						nook.get("side", 1)
					)


				else:

					var wall_position = Vector2(
						maze_left + x * cell_width,
						maze_top
						+ y * cell_height
						+ cell_height / 2
					)


					var wall_size = Vector2(
						wall_thickness,
						cell_height
						+ wall_thickness
					)


					create_wall(
						wall_position,
						wall_size
					)


	# -----------------------------------
	# HORIZONTAL WALLS
	# -----------------------------------

	for y in range(1, rows):

		for x in range(columns):

			if horizontal_walls[y][x]:

				var nook = get_nook_wall(
					"horizontal",
					x,
					y
				)


				if not nook.is_empty():

					create_horizontal_nook(
						x,
						y,
						nook.get("side", 1)
					)


				else:

					var wall_position = Vector2(
						maze_left
						+ x * cell_width
						+ cell_width / 2,

						maze_top
						+ y * cell_height
					)


					var wall_size = Vector2(
						cell_width
						+ wall_thickness,

						wall_thickness
					)


					create_wall(
						wall_position,
						wall_size
					)


# -----------------------------------
# VERTICAL NOOK
# -----------------------------------

func create_vertical_nook(x, y, side):

	var wall_x = (
		maze_left
		+ x * cell_width
	)

	var center_y = (
		maze_top
		+ y * cell_height
		+ cell_height / 2
	)


	var total_length = (
		cell_height
		+ wall_thickness
	)


	var opening = min(
		nook_opening,
		cell_height - 10
	)


	var section_length = (
		total_length - opening
	) / 2


	# Top section
	create_wall(
		Vector2(
			wall_x,

			center_y
			- opening / 2
			- section_length / 2
		),

		Vector2(
			wall_thickness,
			section_length
		)
	)


	# Bottom section
	create_wall(
		Vector2(
			wall_x,

			center_y
			+ opening / 2
			+ section_length / 2
		),

		Vector2(
			wall_thickness,
			section_length
		)
	)


	# Back wall
	create_wall(
		Vector2(
			wall_x
			+ side * nook_depth,

			center_y
		),

		Vector2(
			nook_wall_thickness,

			opening
			+ nook_wall_thickness
		)
	)


	# Top side
	create_wall(
		Vector2(
			wall_x
			+ side * nook_depth / 2,

			center_y
			- opening / 2
		),

		Vector2(
			nook_depth
			+ nook_wall_thickness,

			nook_wall_thickness
		)
	)


	# Bottom side
	create_wall(
		Vector2(
			wall_x
			+ side * nook_depth / 2,

			center_y
			+ opening / 2
		),

		Vector2(
			nook_depth
			+ nook_wall_thickness,

			nook_wall_thickness
		)
	)


# -----------------------------------
# HORIZONTAL NOOK
# -----------------------------------

func create_horizontal_nook(x, y, side):

	var center_x = (
		maze_left
		+ x * cell_width
		+ cell_width / 2
	)

	var wall_y = (
		maze_top
		+ y * cell_height
	)


	var total_length = (
		cell_width
		+ wall_thickness
	)


	var opening = min(
		nook_opening,
		cell_width - 10
	)


	var section_length = (
		total_length - opening
	) / 2


	# Left section
	create_wall(
		Vector2(
			center_x
			- opening / 2
			- section_length / 2,

			wall_y
		),

		Vector2(
			section_length,
			wall_thickness
		)
	)


	# Right section
	create_wall(
		Vector2(
			center_x
			+ opening / 2
			+ section_length / 2,

			wall_y
		),

		Vector2(
			section_length,
			wall_thickness
		)
	)


	# Back wall
	create_wall(
		Vector2(
			center_x,

			wall_y
			+ side * nook_depth
		),

		Vector2(
			opening
			+ nook_wall_thickness,

			nook_wall_thickness
		)
	)


	# Left side
	create_wall(
		Vector2(
			center_x
			- opening / 2,

			wall_y
			+ side * nook_depth / 2
		),

		Vector2(
			nook_wall_thickness,

			nook_depth
			+ nook_wall_thickness
		)
	)


	# Right side
	create_wall(
		Vector2(
			center_x
			+ opening / 2,

			wall_y
			+ side * nook_depth / 2
		),

		Vector2(
			nook_wall_thickness,

			nook_depth
			+ nook_wall_thickness
		)
	)


# -----------------------------------
# CREATE WALL
# -----------------------------------

func create_wall(wall_position, wall_size):

	var wall = StaticBody2D.new()

	wall.position = wall_position

	wall.collision_layer = 1
	wall.collision_mask = 0

	add_child(wall)


	var collision = CollisionShape2D.new()

	var shape = RectangleShape2D.new()

	shape.size = wall_size

	collision.shape = shape

	wall.add_child(collision)


	var visual = Polygon2D.new()

	var half = wall_size / 2


	visual.polygon = PackedVector2Array([
		Vector2(-half.x, -half.y),
		Vector2(half.x, -half.y),
		Vector2(half.x, half.y),
		Vector2(-half.x, half.y)
	])


	visual.color = Color("#00137a")


	wall.add_child(visual)


# -----------------------------------
# CELL TO WORLD
# -----------------------------------

func cell_to_world(cell):

	var local_position = Vector2(
		maze_left
		+ cell.x * cell_width
		+ cell_width / 2,

		maze_top
		+ cell.y * cell_height
		+ cell_height / 2
	)


	return to_global(local_position)


# -----------------------------------
# POSITION PLAYER
# -----------------------------------

func position_player():

	var player = get_parent().get_node_or_null(
		"Player"
	)


	if player == null:

		print("Player could not be found.")

		return


	if player.has_method(
		"set_start_position"
	):

		player.set_start_position(
			get_start_position()
		)

	else:

		player.global_position = (
			get_start_position()
		)


# -----------------------------------
# PLAYER IN NOOK?
# -----------------------------------

func is_position_in_nook(global_position_to_check):

	var check_position = to_local(
		global_position_to_check
	)


	for nook in nook_walls:

		if typeof(nook) != TYPE_DICTIONARY:
			continue


		var nook_type = nook.get(
			"type",
			""
		)

		var nook_x = nook.get(
			"x",
			-1
		)

		var nook_y = nook.get(
			"y",
			-1
		)

		var side = nook.get(
			"side",
			1
		)


		# Vertical nook
		if nook_type == "vertical":

			var wall_x = (
				maze_left
				+ nook_x * cell_width
			)

			var center_y = (
				maze_top
				+ nook_y * cell_height
				+ cell_height / 2
			)


			var inside_height = (
				abs(
					check_position.y
					- center_y
				)
				< nook_opening / 2
			)


			if side == 1:

				if (
					check_position.x > wall_x
					and check_position.x
					< wall_x + nook_depth
					and inside_height
				):

					return true


			else:

				if (
					check_position.x < wall_x
					and check_position.x
					> wall_x - nook_depth
					and inside_height
				):

					return true


		# Horizontal nook
		elif nook_type == "horizontal":

			var center_x = (
				maze_left
				+ nook_x * cell_width
				+ cell_width / 2
			)

			var wall_y = (
				maze_top
				+ nook_y * cell_height
			)


			var inside_width = (
				abs(
					check_position.x
					- center_x
				)
				< nook_opening / 2
			)


			if side == 1:

				if (
					check_position.y > wall_y
					and check_position.y
					< wall_y + nook_depth
					and inside_width
				):

					return true


			else:

				if (
					check_position.y < wall_y
					and check_position.y
					> wall_y - nook_depth
					and inside_width
				):

					return true


	return false


# -----------------------------------
# SPAWN ORCS
# -----------------------------------

func spawn_patrols():

	if patrol_scene == null:

		print(
			"Patrol scene has not been assigned."
		)

		return


	var enemies_created = 0
	var attempts = 0

	var used_cells = []


	while (
		enemies_created < patrol_count
		and attempts < 100
	):

		attempts += 1


		var cell = Vector2i(
			rng.randi_range(
				0,
				columns - 1
			),

			rng.randi_range(
				0,
				rows - 1
			)
		)


		if cell == get_start_cell():
			continue


		if cell == get_exit_cell():
			continue


		if used_cells.has(cell):
			continue


		var neighbors = get_open_neighbors(
			cell
		)


		if neighbors.size() == 0:
			continue


		var enemy = patrol_scene.instantiate()

		add_child(enemy)


		enemy.setup_patrol(
			cell,
			self
		)


		used_cells.append(cell)

		enemies_created += 1
