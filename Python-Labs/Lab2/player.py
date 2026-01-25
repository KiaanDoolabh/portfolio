"""
Connect Four Player Module
Defines player types (human and CPU).
"""

from abc import ABC, abstractmethod
import random


class AbstractPlayer(ABC):
    """Abstract base class for all player types."""

    def __init__(self, symbol, name):
        """
        Initialize a player.

        Args:
            symbol: Character symbol representing this player's pieces
            name: Display name for this player
        """
        self.name = name
        self.symbol = symbol

    @abstractmethod
    def move(self, **kwargs):
        """
        Return an integer representing the column where the player intends to play a piece.

        This method must be implemented by all subclasses.
        """


class ConsolePlayer(AbstractPlayer):
    """Human player that gets moves from console input."""

    def move(self, **kwargs):
        """
        Get which column to play in from the user via text console.

        Returns:
            int: Column number chosen by the player

        Raises:
            InvalidMoveError: If input is not a valid number
        """
        from board import InvalidMoveError  # Import here to avoid circular imports

        try:
            col_input = input('Enter which column to play in: ')
            return int(col_input)  # Convert string to integer
        except ValueError:
            # Raised when int() fails to convert non-numeric input
            raise InvalidMoveError(
                f"'{col_input}' is not a valid number. "
                f"Please enter a column number."
            )


class CPUPlayer(AbstractPlayer):
    """Computer player that makes moves automatically."""

    def move(self, **kwargs):
        """
        Automatically select a column to play in using random selection.

        Args:
            **kwargs: May include 'board' parameter with current board state

        Returns:
            int: Column number chosen by the CPU
        """
        # Try to get the board from kwargs for smarter move selection
        board = kwargs.get('board', None)

        if board:
            # Build list of columns that aren't full
            valid_cols = []
            for col in range(board.num_cols):
                # Check if top row of column is empty
                if board.rows[0][col] == ' ':
                    valid_cols.append(col)

            # If there are valid columns, randomly choose one
            if valid_cols:
                col = random.choice(valid_cols)
                print(f"{self.name} plays in column {col}")
                return col

        # Fallback if no board provided: return random column
        # (This may be invalid and will be caught by error handling)
        col = random.randint(0, 6)
        print(f"{self.name} plays in column {col}")
        return col
