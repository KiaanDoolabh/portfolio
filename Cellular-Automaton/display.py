"""
display.py - Matplotlib-based display for the cellular automaton.

Uses the Cell FSM (cell.py) for per-cell state transitions and the
GameState FSM (game_state.py) for overall application state management.

Features:
    - Animated grid using imshow (single window, no new plots per frame).
    - Click-to-toggle cells (works during SETUP and PAUSED states).
    - Keyboard controls:
        SPACE   : Start / Pause / Resume
        R       : Reset the grid to all dead (returns to SETUP)
        S       : Save current state to a JSON file
        Q / Esc : Quit
    - Load initial state from a JSON file.
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.animation import FuncAnimation
from pathlib import Path

from cell import Cell
from game_state import GameState
from rules import count_neighbors


# ── State I/O ───────────────────────────────────────────────────────────────

def save_state(board, path):
    """Save the current board state to a JSON file."""
    rows = len(board)
    cols = len(board[0])
    alive = []
    for r in range(rows):
        for c in range(cols):
            if board[r][c].is_alive():
                alive.append([r, c])
    data = {"rows": rows, "cols": cols, "alive": alive}
    with open(path, "w") as f:
        json.dump(data, f, indent=4)
    print(f"State saved to {path}")


def load_state(path):
    """Load a grid state from a JSON file and return a 2D list of Cell objects."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"State file not found: {path}")
    with open(path, "r") as f:
        data = json.load(f)
    rows, cols = data["rows"], data["cols"]
    board = [[Cell(Cell.DEAD) for _ in range(cols)] for _ in range(rows)]
    for r, c in data["alive"]:
        board[r][c] = Cell(Cell.ALIVE)
    return board, rows, cols


# ── Helper functions ────────────────────────────────────────────────────────

def board_to_array(board):
    """Convert a 2D list of Cell objects to a NumPy array for display."""
    rows = len(board)
    cols = len(board[0])
    grid = np.zeros((rows, cols), dtype=np.int32)
    for r in range(rows):
        for c in range(cols):
            grid[r][c] = board[r][c].state
    return grid


def array_to_board(grid):
    """Convert a NumPy array to a 2D list of Cell objects."""
    rows, cols = grid.shape
    board = [[Cell(int(grid[r][c])) for c in range(cols)] for r in range(rows)]
    return board


# ── Display ─────────────────────────────────────────────────────────────────

class CellularAutomatonDisplay:
    """Interactive matplotlib display for a cellular automaton."""

    def __init__(self, rules, initial_board=None, interval_ms=150):
        self.rules = rules
        self.width = rules["board_width"]
        self.height = rules["board_height"]
        self.interval_ms = interval_ms

        # Game state FSM
        self.game_state = GameState()

        # Initialize board of Cell objects
        if initial_board is not None:
            self.board = initial_board
        else:
            self.board = [[Cell(Cell.DEAD) for _ in range(self.width)]
                          for _ in range(self.height)]

        self.generation = 0

        # ── Matplotlib setup ────────────────────────────────────────────
        self.fig, self.ax = plt.subplots(figsize=(8, 8))
        self.fig.patch.set_facecolor("#1e1e2e")
        self.ax.set_facecolor("#1e1e2e")

        # Colour map: 0 = dark (dead), 1 = bright (alive)
        self.cmap = mcolors.ListedColormap(["#181825", "#89b4fa"])
        self.img = self.ax.imshow(
            board_to_array(self.board),
            cmap=self.cmap,
            vmin=0,
            vmax=1,
            interpolation="nearest",
            aspect="equal",
        )

        # Grid lines
        self.ax.set_xticks(np.arange(-0.5, self.width, 1), minor=True)
        self.ax.set_yticks(np.arange(-0.5, self.height, 1), minor=True)
        self.ax.grid(which="minor", color="#313244", linewidth=0.3)
        self.ax.tick_params(
            which="both", bottom=False, left=False,
            labelbottom=False, labelleft=False,
        )

        # Title / status bar
        self._update_title()

        # Connect events
        self.fig.canvas.mpl_connect("button_press_event", self._on_click)
        self.fig.canvas.mpl_connect("key_press_event", self._on_key)

        # Animation (using FuncAnimation so we stay in one window)
        self.anim = FuncAnimation(
            self.fig,
            self._animate,
            interval=self.interval_ms,
            cache_frame_data=False,
        )

    # ── Internal helpers ────────────────────────────────────────────────

    def _update_title(self):
        self.ax.set_title(
            f"{self.rules['name']}  |  Gen {self.generation}  |  {self.game_state.state}\n"
            f"[SPACE] start/pause  [R] reset  [S] save  [Q] quit  |  Click to toggle cells",
            fontsize=9,
            color="#cdd6f4",
            pad=10,
        )

    def _step(self):
        """Advance every cell one generation using the Cell FSM."""
        # Convert board to array for neighbor counting
        grid = board_to_array(self.board)
        neighbors = count_neighbors(grid, self.rules)

        birth_rules = self.rules["birth"]
        survival_rules = self.rules["survive"]

        # Phase 1: compute next state for every cell
        for r in range(self.height):
            for c in range(self.width):
                self.board[r][c].compute_next_state(
                    neighbors[r, c], birth_rules, survival_rules
                )

        # Phase 2: advance all cells simultaneously
        for r in range(self.height):
            for c in range(self.width):
                self.board[r][c].advance()

    def _animate(self, frame):
        """Called every frame by FuncAnimation."""
        if self.game_state.is_running():
            self._step()
            self.generation += 1
        self.img.set_data(board_to_array(self.board))
        self._update_title()
        return [self.img]

    # ── Event handlers ──────────────────────────────────────────────────

    def _on_click(self, event):
        """Toggle a cell when the user clicks on it."""
        if event.inaxes != self.ax:
            return
        # Only allow toggling during SETUP or PAUSED
        if not (self.game_state.is_setup() or self.game_state.is_paused()):
            return
        col = int(round(event.xdata))
        row = int(round(event.ydata))
        if 0 <= row < self.height and 0 <= col < self.width:
            self.board[row][col].switch()
            self.img.set_data(board_to_array(self.board))
            self.fig.canvas.draw_idle()

    def _on_key(self, event):
        """Handle keyboard input."""
        if event.key == " ":
            self.game_state.toggle_pause()
        elif event.key == "r":
            self.board = [[Cell(Cell.DEAD) for _ in range(self.width)]
                          for _ in range(self.height)]
            self.generation = 0
            self.game_state.reset()
        elif event.key == "s":
            save_state(self.board, "saved_state.json")
        elif event.key in ("q", "escape"):
            self.game_state.stop()
            plt.close(self.fig)
            return

        self.img.set_data(board_to_array(self.board))
        self._update_title()
        self.fig.canvas.draw_idle()

    # ── Public API ──────────────────────────────────────────────────────

    def show(self):
        """Display the automaton window (blocking)."""
        plt.tight_layout()
        plt.show()
