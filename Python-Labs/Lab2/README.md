# Connect Four

A Python implementation of the classic Connect Four game with single-player and two-player modes.

## Files

| File | Description |
|------|-------------|
| `game.py` | Main game logic - handles turns, player management, and game loop |
| `board.py` | Board state management - move validation, win detection, display |
| `player.py` | Player classes - human (ConsolePlayer) and CPU (CPUPlayer) |

## How to Play

```bash
python game.py
```

1. Select game mode (single player vs CPU or two player)
2. Choose symbols for each player
3. Take turns dropping pieces into columns (0-6)
4. First to get 4 in a row (horizontal, vertical, or diagonal) wins

## AI Usage Disclaimer

Claude AI assisted with:
- `check_winner()` - win detection logic for all directions
- `is_full()` - board full detection
- `add_piece()` - input validation
- `CPUPlayer` class - random move selection
- Error handling and game mode selection
