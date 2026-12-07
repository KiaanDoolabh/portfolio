"""
Interactive maze game with matplotlib visualization.

This module creates a playable maze game where the player navigates
from the start (top-left corner) to the goal (bottom-right corner).
The maze is visualized top-down using matplotlib with color-coded
elements: walls, floors, the player, the goal, the player's trail,
and an optional computed solution path.

Controls:
    W / Up Arrow    - Move up
    S / Down Arrow  - Move down
    A / Left Arrow  - Move left
    D / Right Arrow - Move right
    H               - Toggle solution hint overlay
    R               - Play again (only after reaching the goal)
    Q               - Quit the game
"""

import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import ListedColormap
import numpy as np
from maze import Maze
from maze_solver import solve_maze, solve_maze_optimal


class InteractiveMaze:
    """A playable maze game with matplotlib visualization.

    The player is shown as a colored circle on a top-down maze grid.
    Walls are dark, floors are light, the goal is highlighted, and the
    player leaves a faint trail of visited cells. Pressing H reveals
    the computed DFS solution path.

    Attributes:
        size: Number of logical cells per side of the maze.
        maze: The current Maze object.
        player_r: Player's current row in the maze grid.
        player_c: Player's current column in the maze grid.
        goal_r: Goal row in the maze grid.
        goal_c: Goal column in the maze grid.
        solution: List of (row, col) tuples forming the solution path.
        show_solution: Whether the solution overlay is visible.
        game_over: Whether the player has reached the goal.
        move_count: Number of valid moves the player has made.
        trail: Set of (row, col) positions the player has visited.
    """

    def __init__(self, size=8):
        """Initialize the game with a new maze.

        Args:
            size: Number of logical cells per side (default 8).
        """
        self.size = size
        self.fig = None
        self.ax = None
        self.new_game()

    def new_game(self):
        """Generate a fresh maze and reset all game state."""
        self.maze = Maze(self.size)
        self.player_r = 2 * self.maze.start_position[0] + 1
        self.player_c = 2 * self.maze.start_position[1] + 1
        self.goal_r = 2 * self.maze.goal_position[0] + 1
        self.goal_c = 2 * self.maze.goal_position[1] + 1
        self.solution = solve_maze(self.maze)
        self.optimal_solution = solve_maze_optimal(self.maze)
        self.optimal_steps = len(self.optimal_solution) - 1
        self.show_solution = False
        self.game_over = False
        self.move_count = 0
        self.trail = {(self.player_r, self.player_c)}

    def move_player(self, dr, dc):
        """Attempt to move the player one step in the given direction.

        The move only succeeds if the target cell is in bounds and is
        a floor tile. Invalid moves (into walls or out of bounds) are
        silently ignored — the player simply stays in place.

        Args:
            dr: Row delta (-1 for up, +1 for down, 0 otherwise).
            dc: Column delta (-1 for left, +1 for right, 0 otherwise).
        """
        if self.game_over:
            return

        new_r = self.player_r + dr
        new_c = self.player_c + dc

        # Ignore moves that go out of bounds
        if new_r < 0 or new_r >= self.maze.shape[0]:
            return
        if new_c < 0 or new_c >= self.maze.shape[1]:
            return

        # Ignore moves into walls
        if not self.maze.maze[new_r, new_c]:
            return

        # Apply the move
        self.player_r = new_r
        self.player_c = new_c
        self.move_count += 1
        self.trail.add((new_r, new_c))

        # Check win condition
        if self.player_r == self.goal_r and self.player_c == self.goal_c:
            self.game_over = True

    def draw(self):
        """Render the full maze scene on self.ax.

        Draws (in order): the maze grid, the player trail, the goal
        marker, the optional solution path, the player character, a
        move counter, the START / FINISH labels, and control
        instructions along the bottom of the figure.
        """
        ax = self.ax
        ax.clear()

        rows, cols = self.maze.shape

        # --- Build the RGB image for the grid ---
        display_grid = np.ones((rows, cols, 3))
        for r in range(rows):
            for c in range(cols):
                if not self.maze.maze[r, c]:
                    # Wall colour: dark blue-grey
                    display_grid[r, c] = [0.12, 0.12, 0.18]
                else:
                    # Floor colour: light warm grey
                    display_grid[r, c] = [0.95, 0.93, 0.90]

        # Tint the player trail a soft blue
        for (tr, tc) in self.trail:
            display_grid[tr, tc] = [0.78, 0.85, 0.95]

        ax.imshow(display_grid, origin='upper', interpolation='nearest')

        # --- START label ---
        ax.text(self.player_c if not self.trail else 1, -1.2,
                'START', fontsize=9, ha='center', va='center',
                color='green', fontweight='bold')

        # --- FINISH / goal marker ---
        goal_rect = patches.FancyBboxPatch(
            (self.goal_c - 0.4, self.goal_r - 0.4), 0.8, 0.8,
            boxstyle="round,pad=0.05",
            facecolor='gold', edgecolor='orange', linewidth=1.5,
            alpha=0.8, zorder=3
        )
        ax.add_patch(goal_rect)
        ax.text(self.goal_c, self.goal_r, 'G', fontsize=11,
                ha='center', va='center', color='darkred',
                fontweight='bold', zorder=4)
        ax.text(self.goal_c, rows + 0.8, 'FINISH', fontsize=9,
                ha='center', va='center', color='red',
                fontweight='bold')

        # --- Solution path (toggled with H) ---
        if self.show_solution and self.solution:
            sol_rows = [pos[0] for pos in self.solution]
            sol_cols = [pos[1] for pos in self.solution]
            ax.plot(sol_cols, sol_rows, color='cyan', linewidth=2.5,
                    alpha=0.6, zorder=5, linestyle='--')
            # Small dots at each solution cell
            ax.scatter(sol_cols, sol_rows, color='cyan', s=8,
                       alpha=0.8, zorder=5)

        # --- Player character ---
        player_circle = patches.Circle(
            (self.player_c, self.player_r), 0.38,
            facecolor='#2196F3', edgecolor='white',
            linewidth=2, zorder=6
        )
        ax.add_patch(player_circle)
        # Small "P" label on the player
        ax.text(self.player_c, self.player_r, 'P', fontsize=9,
                ha='center', va='center', color='white',
                fontweight='bold', zorder=7)

        # --- Move counter ---
        ax.text(cols - 1, -1.2,
                f'Moves: {self.move_count}', fontsize=9,
                ha='center', va='center', color='#555555')

        # --- Title and instructions ---
        ax.set_xticks([])
        ax.set_yticks([])

        if self.game_over:
            if self.move_count == self.optimal_steps:
                win_msg = (
                    f"PERFECT! You solved it in {self.move_count} moves "
                    f"— the fewest possible!\n"
                    "Press  R  to play again  or  Q  to quit."
                )
                title_color = 'gold'
            else:
                win_msg = (
                    f"Congratulations! Solved in {self.move_count} moves. "
                    f"(Fewest possible: {self.optimal_steps})\n"
                    "Press  R  to play again  or  Q  to quit."
                )
                title_color = 'green'
            ax.set_title(win_msg, fontsize=12, color=title_color,
                         fontweight='bold', pad=12)
        else:
            ax.set_title(
                "Navigate from START to FINISH (the gold square)",
                fontsize=11, fontweight='bold', pad=12
            )

        # --- Persistent control legend at bottom of figure ---
        controls_text = (
            "Controls:   W/\u2191 = Up    S/\u2193 = Down    "
            "A/\u2190 = Left    D/\u2192 = Right    "
            "H = Show/Hide Solution    Q = Quit"
        )
        self.fig.text(
            0.5, 0.02, controls_text,
            ha='center', va='center', fontsize=9,
            color='#444444',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#f0f0f0',
                      edgecolor='#cccccc')
        )

    def run(self):
        """Open the matplotlib window and start the interactive game.

        All interaction happens through keyboard events captured by
        matplotlib. Invalid keys are silently ignored.
        """
        self.fig, self.ax = plt.subplots(figsize=(8, 8.5))
        self.fig.subplots_adjust(bottom=0.08, top=0.92)
        self.fig.canvas.manager.set_window_title('Maze Game')

        self.draw()
        self.fig.canvas.draw()

        def on_key(event):
            """Process a single key press event.

            Movement keys update the player position. H toggles the
            solution overlay. R restarts the game (only after winning).
            Q closes the window. All other keys are ignored.

            Args:
                event: A matplotlib KeyEvent object.
            """
            if event.key is None:
                return

            key = event.key.lower()

            # Quit at any time
            if key == 'q':
                plt.close(self.fig)
                return

            # After winning, only accept R (replay) or Q (quit)
            if self.game_over:
                if key == 'r':
                    # Clear the old controls text before redrawing
                    for txt in self.fig.texts[:]:
                        txt.remove()
                    self.new_game()
                    self.draw()
                    self.fig.canvas.draw()
                # Any other key is silently ignored when game is over
                return

            # Movement keys
            moved = False
            if key in ('w', 'up'):
                self.move_player(-1, 0)
                moved = True
            elif key in ('s', 'down'):
                self.move_player(1, 0)
                moved = True
            elif key in ('a', 'left'):
                self.move_player(0, -1)
                moved = True
            elif key in ('d', 'right'):
                self.move_player(0, 1)
                moved = True
            elif key == 'h':
                self.show_solution = not self.show_solution
                moved = True  # need to redraw

            # Only redraw when something changed
            if moved:
                # Clear stale figure-level text (controls banner)
                for txt in self.fig.texts[:]:
                    txt.remove()
                self.draw()
                self.fig.canvas.draw()

        self.fig.canvas.mpl_connect('key_press_event', on_key)
        plt.show()


if __name__ == "__main__":
    # Print instructions to the console as well for accessibility
    print("=" * 55)
    print("           MAZE GAME — Interactive Maze Lab")
    print("=" * 55)
    print()
    print("  Objective : Move from START to FINISH (gold square).")
    print()
    print("  Controls:")
    print("    W  or  Up Arrow     —  Move up")
    print("    S  or  Down Arrow   —  Move down")
    print("    A  or  Left Arrow   —  Move left")
    print("    D  or  Right Arrow  —  Move right")
    print("    H                   —  Show / hide solution path")
    print("    R                   —  Play again (after winning)")
    print("    Q                   —  Quit")
    print()
    print("  Invalid moves (into walls) are ignored.")
    print("  A move counter tracks your progress.")
    print("=" * 55)
    print()

    game = InteractiveMaze(size=8)
    game.run()
