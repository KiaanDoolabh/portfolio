# Maze Game (Godot 4)

A 2D top-down maze game built in **Godot 4.7** by a team for **ECEN 4273 – Software Engineering** at Oklahoma State University (Fall 2026). Features were planned as tasks, built on feature branches and merged through pull requests.

> This is my copy of the team repository (originally `klayt19/software-engineering-game`), with its full commit history and branches.

## How to play

Every game builds a new random maze. Use **WASD** to move and collect the gems and other collectibles scattered around the maze. Collecting them unlocks the exit; reach it to win. Enemies wander the corridors, and one that catches you sends you back to the start. Small alcoves in the walls let you hide while an enemy passes.

## Features

| Feature | Files | Author |
|---|---|---|
| Player character: WASD movement and idle/walk animations | `scenes/player.tscn`, `scripts/player.gd` | klayt19 |
| Random maze walls and patrolling enemies | `scripts/maze_generator.gd`, `scripts/patrol_enemy.gd` | klayt19 |
| Exit that unlocks when the collectibles are gathered | `scenes/exit.tscn`, `scripts/exit.gd` | klayt19 |
| Start screen | `scenes/start_screen.tscn`, `scenes/start_screen.gd` | Grant Adamson |
| Sound effects: coin pickup, footsteps, enemy hit | `assets/sfx/` | ltinder05 |
| **Collectibles**: three types with pickup and an on-screen counter | `scripts/collectible.gd`, `scripts/collectible_manager.gd`, `scenes/collectible.tscn` | **Kiaan Doolabh** |

### My part: collectibles
- Three types (Coin, Gem, Star), each drawn in code with Godot's `_draw()` API. Coins look like they spin, gems and stars bob up and down. No sprite files are needed.
- `collectible_manager.gd` places a configurable number of each type in random maze cells, never on the start or exit cell. It counts them per type, and its `count_changed` signal keeps the HUD counter up to date.
- Pickups use `Area2D` overlap signals, so collecting one is decoupled from the player script.

## Running

Open `project.godot` in Godot 4.7 or newer and press **F5**.

## Credits

Team: klayt19, Grant Adamson, ltinder05, SpZ1, Kiaan Doolabh. The character sprites in `assets/` are third-party pixel-art packs.
