"""
main.py - Entry point for the cellular automaton.

On startup, the user is shown available rule sets and prompted to pick one.
The board starts with a random seed of live cells unless a state file is given.

Usage:
    python main.py
    python main.py --state states/glider_gun.json
"""

import argparse
import numpy as np
from cell import Cell
from rules import load_rules, list_rules
from display import CellularAutomatonDisplay, load_state


def prompt_rule_name():
    """Show available rule sets and prompt the user to pick one."""
    all_rules = list_rules()

    print("=" * 50)
    print("  Cellular Automaton - Select a Rule Set")
    print("=" * 50)
    print()

    for key, data in all_rules.items():
        print(f"  {key:12s} - {data['name']}")

    print()
    while True:
        choice = input("  Enter rule set name [conway]: ").strip().lower()
        if choice == "":
            return "conway"
        if choice in all_rules:
            return choice
        print(f"  Unknown rule set '{choice}'. Try again.")


def random_seed_board(rows, cols, density=0.2):
    """Generate a random board of Cell objects."""
    board = []
    for r in range(rows):
        row = []
        for c in range(cols):
            state = Cell.ALIVE if np.random.random() < density else Cell.DEAD
            row.append(Cell(state))
        board.append(row)
    return board


def main():
    parser = argparse.ArgumentParser(
        description="Interactive Cellular Automaton with customizable rules."
    )
    parser.add_argument(
        "--state", type=str, default=None,
        help="Path to a JSON state file to pre-load.",
    )
    args = parser.parse_args()

    # Prompt user to pick a rule set
    rule_name = prompt_rule_name()
    rules = load_rules(rule_name)

    print()
    print(f"  Loaded: {rules['name']}")
    print(f"    Birth        : {rules['birth']}")
    print(f"    Survive      : {rules['survive']}")
    print(f"    Board        : {rules['board_width']}x{rules['board_height']}")
    print(f"    Boundary     : cells outside the board die")
    print()

    # Load initial state or generate random seed
    if args.state is not None:
        board, h, w = load_state(args.state)
        rules["board_height"] = h
        rules["board_width"] = w
        print(f"  Loaded state from {args.state} ({w}x{h})")
    else:
        board = random_seed_board(rules["board_height"], rules["board_width"])
        print("  Starting with random seed")

    print()

    display = CellularAutomatonDisplay(
        rules=rules,
        initial_board=board,
        interval_ms=150,
    )
    display.show()


if __name__ == "__main__":
    main()
