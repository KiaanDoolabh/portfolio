"""
rules.py - Rule loading and application for cellular automata.

Each rule set is stored as a separate JSON file in the rules/ directory:

    rules/conway.json
    rules/highlife.json
    ...

JSON format:
{
    "name": "Display Name",
    "states": 2,
    "birth": [3],
    "survive": [2, 3],
    "board_width": 50,
    "board_height": 50
}

All rule sets use Moore neighborhood (8 neighbors).
Cells outside the board are always treated as dead.
"""

import json
import numpy as np
from pathlib import Path


# Directory containing rule set JSON files
RULES_DIR = Path(__file__).parent / "rules"


def list_rules() -> dict[str, dict]:
    """
    Discover all rule sets in the rules/ directory.

    Returns a dict mapping rule name (filename without .json) to the
    loaded rule data.
    """
    if not RULES_DIR.exists():
        raise FileNotFoundError(f"Rules directory not found: {RULES_DIR}")

    all_rules = {}
    for path in sorted(RULES_DIR.glob("*.json")):
        name = path.stem  # e.g. "conway" from "conway.json"
        with open(path, "r") as f:
            all_rules[name] = json.load(f)

    return all_rules


def load_rules(name: str = "conway") -> dict:
    """
    Load a rule set by name (matches the filename without .json).

    Parameters
    ----------
    name : Name of the rule set (e.g. "conway", "highlife", "seeds").
    """
    path = RULES_DIR / f"{name}.json"

    if not path.exists():
        available = ", ".join(p.stem for p in sorted(RULES_DIR.glob("*.json")))
        raise ValueError(
            f"Unknown rule set '{name}'. Available: {available}"
        )

    with open(path, "r") as f:
        rules = json.load(f)

    _validate_rules(rules)
    return rules


def _validate_rules(rules: dict) -> None:
    """Validate that a rules dictionary has the required structure."""
    if rules["states"] < 2:
        raise ValueError("Must have at least 2 states.")
    if not isinstance(rules["birth"], list) or not isinstance(rules["survive"], list):
        raise ValueError("'birth' and 'survive' must be lists of integers.")
    if rules["board_width"] < 1 or rules["board_height"] < 1:
        raise ValueError("Board dimensions must be positive.")


def count_neighbors(grid: np.ndarray, rules: dict) -> np.ndarray:
    """
    Count live neighbors for every cell in the grid.

    Uses Moore neighborhood (8 neighbors). Cells outside the board
    are always treated as dead (edges are zeroed out after each roll).
    """
    rows, cols = grid.shape
    alive = (grid > 0).astype(np.int32)
    neighbor_count = np.zeros_like(alive)

    # Moore neighborhood: 8 directions (N, S, E, W, NE, NW, SE, SW)
    shifts = [
        (-1, 0), (1, 0), (0, -1), (0, 1),
        (-1, -1), (-1, 1), (1, -1), (1, 1),
    ]

    for dr, dc in shifts:
        shifted = np.roll(np.roll(alive, -dr, axis=0), -dc, axis=1)

        # Zero out wrapped edges so cells outside the board are dead
        # (shifting by -dr pulls the opposite edge around, so clear that row/col)
        if dr == -1:
            shifted[0, :] = 0
        elif dr == 1:
            shifted[-1, :] = 0
        if dc == -1:
            shifted[:, 0] = 0
        elif dc == 1:
            shifted[:, -1] = 0

        neighbor_count += shifted

    return neighbor_count


def step(grid: np.ndarray, rules: dict) -> np.ndarray:
    """
    Compute the next generation of the grid according to the loaded rules.

    Returns a new grid (does not modify the input).
    """
    neighbors = count_neighbors(grid, rules)
    new_grid = np.zeros_like(grid)

    birth = set(rules["birth"])
    survive = set(rules["survive"])

    # Cells that are currently alive and survive
    alive_mask = grid > 0
    survive_mask = alive_mask & np.isin(neighbors, list(survive))
    new_grid[survive_mask] = 1

    # Dead cells that are born
    dead_mask = ~alive_mask
    birth_mask = dead_mask & np.isin(neighbors, list(birth))
    new_grid[birth_mask] = 1

    return new_grid
