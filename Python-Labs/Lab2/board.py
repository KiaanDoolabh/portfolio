"""
Connect Four Board Module
Handles board state, move validation, and win detection.
"""

_EMPTY = ' '  # Used to indicate empty spaces in the board


class InvalidMoveError(ValueError):
    """Custom exception raised when a player attempts an invalid move."""
    pass


class ConnectFourBoard:
    """Represents a Connect 4 board. Handles board state and checks moves for validity."""

    def __init__(self, num_rows, num_cols):
        """
        Initialize a new board.

        Args:
            num_rows: Number of rows in the board (typically 6)
            num_cols: Number of columns in the board (typically 7)
        """
        self.num_rows = num_rows
        self.num_cols = num_cols
        self.clear()

    def clear(self):
        """Replace all pieces with empty spaces."""
        self.rows = list()
        for row in range(self.num_rows):
            self.rows.append([_EMPTY for col in range(self.num_cols)])

    def display(self):
        """Display the current board state to the console."""
        for row in range(self.num_rows):
            print(f'\t|{"|".join(self.rows[row])}|')
        # Print column numbers at the bottom for reference
        print('\t ' + ' '.join([str(col) for col in range(self.num_cols)]))

    def check_winner(self):
        """
        Check whether someone has won the game by getting 4 in a row.

        Returns:
            bool: True if there is a winner, False otherwise
        """
        # Check horizontal connections (left to right)
        for row in range(self.num_rows):
            for col in range(self.num_cols - 3):  # Stop 3 from the end
                # Check if current position and next 3 positions match and aren't empty
                if (self.rows[row][col] != _EMPTY and
                    self.rows[row][col] == self.rows[row][col + 1] ==
                    self.rows[row][col + 2] == self.rows[row][col + 3]):
                    return True

        # Check vertical connections (top to bottom)
        for row in range(self.num_rows - 3):  # Stop 3 from the bottom
            for col in range(self.num_cols):
                # Check if current position and next 3 positions downward match
                if (self.rows[row][col] != _EMPTY and
                    self.rows[row][col] == self.rows[row + 1][col] ==
                    self.rows[row + 2][col] == self.rows[row + 3][col]):
                    return True

        # Check diagonal connections (down-right direction: \)
        for row in range(self.num_rows - 3):
            for col in range(self.num_cols - 3):
                # Check diagonal going down and to the right
                if (self.rows[row][col] != _EMPTY and
                    self.rows[row][col] == self.rows[row + 1][col + 1] ==
                    self.rows[row + 2][col + 2] == self.rows[row + 3][col + 3]):
                    return True

        # Check diagonal connections (down-left direction: /)
        for row in range(self.num_rows - 3):
            for col in range(3, self.num_cols):  # Start from column 3
                # Check diagonal going down and to the left
                if (self.rows[row][col] != _EMPTY and
                    self.rows[row][col] == self.rows[row + 1][col - 1] ==
                    self.rows[row + 2][col - 2] == self.rows[row + 3][col - 3]):
                    return True

        # No winner found
        return False

    def is_full(self):
        """
        Check whether the board is completely full.

        Returns:
            bool: True if board is full, False if any empty space exists
        """
        # Iterate through every position on the board
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                # If we find any empty space, board is not full
                if self.rows[row][col] == _EMPTY:
                    return False
        # If we checked all positions and found no empty spaces, board is full
        return True

    def add_piece(self, col, symbol):
        """
        Add a piece to the specified column.

        Args:
            col: Column number where piece should be added
            symbol: Character symbol representing the player's piece

        Raises:
            InvalidMoveError: If column is out of range or full
        """
        # Validate that column number is within valid range
        if col < 0 or col >= self.num_cols:
            raise InvalidMoveError(
                f"Column {col} is out of range. "
                f"Choose a column between 0 and {self.num_cols - 1}."
            )

        # Check if the column is already full (top row occupied)
        if self.rows[0][col] != _EMPTY:
            raise InvalidMoveError(
                f"Column {col} is full. Choose a different column."
            )

        # Find the lowest empty row in the column (gravity effect)
        for row in reversed(range(self.num_rows)):
            if self.rows[row][col] is _EMPTY:
                self.rows[row][col] = symbol
                break  # Stop after placing the piece
