# Cellular Automaton Simulator

An interactive cellular automaton in Python. You can swap rule sets without changing the code, load saved patterns, and edit the board by clicking cells. Team midterm project for **ECEN 4293 – Python with Numerical Methods** at Oklahoma State University.

<p align="center"><img src="docs/glider_gun.png" width="460" alt="Gosper glider gun after 120 generations"></p>

## Features

- **Rule sets defined in JSON.** Each file in `rules/` holds birth/survival counts in B/S notation and the board size. Four come included:
  - Conway's Life (B3/S23)
  - HighLife (B36/S23)
  - Seeds (B2/S)
  - Day & Night
  
  To add another rule, drop in a new JSON file.
- **Vectorized neighbour counting** with NumPy over the 8-cell Moore neighbourhood. Cells past the edge count as dead.
- **Finite state machines** for each cell (`cell.py`) and for the simulation itself (`game_state.py`: setup → running ⇄ paused → stopped).
- **Interactive Matplotlib display.** Click to toggle cells, `Space` to start or pause, `R` to reset, `S` to save the board to JSON, `Q` to quit.
- **Saved patterns** in `States/`, such as a glider and the Gosper glider gun.

## Running

```bash
pip install numpy matplotlib
python main.py                                  # pick a rule set, start from a random board
python main.py --state States/glider_gun.json   # start from a saved pattern
```

## Team

| Member | Main contributions |
|---|---|
| [@klayt19](https://github.com/klayt19) | Cell and game-state FSMs |
| [@KiaanDoolabh](https://github.com/KiaanDoolabh) | JSON rule engine and rule sets (`rules.py`, `rules/`), program entry point (`main.py`) |
| [@Edward3609](https://github.com/Edward3609) | Matplotlib display, save/load and pattern templates |

`rules1.py` is an earlier version of the rule loader, kept for reference.
