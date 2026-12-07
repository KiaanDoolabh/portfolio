# Lab 3 — Maze Generator & Solver

An interactive maze game built in Python that generates random mazes using depth-first search, solves them with DFS and BFS algorithms, and provides a playable GUI via matplotlib.

## Project Structure

| File | Description |
|---|---|
| `maze.py` | Maze generation using randomized depth-first search. Produces an `n×n` logical maze represented on a `(2n+1)×(2n+1)` grid (to include walls between cells). |
| `maze_solver.py` | Two solving algorithms — `solve_maze()` (DFS with backtracking) and `solve_maze_optimal()` (BFS for shortest path). |
| `interactive_maze.py` | Matplotlib-based interactive game. The player navigates from START to FINISH using keyboard controls, with an optional solution hint overlay. |

## Requirements

- Python 3.10+
- NumPy
- Matplotlib (with TkAgg backend)

Install dependencies:

```bash
pip install numpy matplotlib
```

## Usage

**Play the interactive game:**

```bash
python interactive_maze.py
```

**Generate and display a maze in the terminal:**

```bash
python maze.py
```

**Solve a maze and compare DFS vs BFS step counts:**

```bash
python maze_solver.py
```

## Controls (Interactive Game)

| Key | Action |
|---|---|
| `W` / `↑` | Move up |
| `S` / `↓` | Move down |
| `A` / `←` | Move left |
| `D` / `→` | Move right |
| `H` | Toggle solution path overlay |
| `R` | New game (after winning) |
| `Q` | Quit |

## How It Works

**Maze Generation** — The maze is created by running a randomized DFS from the goal cell. Each unvisited neighbor is connected by removing the wall between them, producing a perfect maze (exactly one path between any two cells).

**DFS Solver** — Explores paths recursively, backtracking on dead ends. Finds *a* valid path but not necessarily the shortest.

**BFS Solver** — Uses a queue to explore cells layer by layer, guaranteeing the shortest path. The game compares your move count against this optimal solution.
