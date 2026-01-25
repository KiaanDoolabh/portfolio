"""
Connect Four Game Module
Main game logic and player management.
"""

from board import ConnectFourBoard, InvalidMoveError
from player import ConsolePlayer, CPUPlayer


class ConnectFourGame:
    """Represents a Connect 4 game. Manages board and players."""

    def __init__(self, rows=6, cols=7, p1_type=ConsolePlayer, p2_type=ConsolePlayer):
        """
        Initialize a new game.

        Args:
            rows: Number of rows in the board (default: 6)
            cols: Number of columns in the board (default: 7)
            p1_type: Class type for Player 1 (default: ConsolePlayer)
            p2_type: Class type for Player 2 (default: ConsolePlayer)
        """
        # Set up board with specified dimensions
        self.board = ConnectFourBoard(rows, cols)

        # Get player symbols from user input
        p1_symbol = self.get_player_symbol("Player 1")
        p2_symbol = self.get_player_symbol("Player 2")

        # Ensure players have different symbols
        while p2_symbol == p1_symbol:
            print("Player 2 can't have the same symbol as Player 1!")
            p2_symbol = self.get_player_symbol("Player 2")

        # Create player objects with their symbols
        self.player_1 = p1_type(name='Player 1', symbol=p1_symbol)
        self.player_2 = p2_type(name='Player 2', symbol=p2_symbol)

        # Initialize turn counter
        self.turn = 0

    def start(self):
        """
        Begin playing a new game.
        Players take turns until either someone wins or the board is full.
        """
        # Reset the board for a new game
        self.board.clear()

        # Main game loop - continues until board is full
        while not self.board.is_full():
            # Determine which player's turn it is (alternating)
            match self.turn % 2:
                case 0:
                    current_player = self.player_1
                case 1:
                    current_player = self.player_2

            print(f"{current_player.name}'s turn.")

            # Show current board state
            self.board.display()

            # Get and validate the player's move
            move_is_invalid = True
            while move_is_invalid:  # Keep trying until we get a valid move
                try:
                    # Get column choice from player
                    col = current_player.move(board=self.board)
                    # Attempt to place piece
                    self.board.add_piece(col, current_player.symbol)
                    move_is_invalid = False  # Move successful
                except InvalidMoveError as err:
                    # Display error message and prompt for new move
                    print(str(err))

            # Move to next turn
            self.turn += 1

            # Check if current player won
            if self.board.check_winner():
                self.board.display()  # Show final board state
                print(f'{current_player.name} wins!')
                break  # Exit the loop
        else:
            # Executed only if while loop completes without breaking (board full)
            self.board.display()  # Show final board state
            print('No winner!')

    def get_player_symbol(self, player_name):
        """
        Request a valid symbol to use for a player.

        Args:
            player_name: Name of the player to get symbol for

        Returns:
            str: Single character symbol chosen by the player
        """
        symbol_is_invalid = True
        while symbol_is_invalid:
            # Get input from user
            symbol = input(f'Enter a character to use as a symbol for {player_name}: ')
            symbol = symbol.strip()  # Remove leading and trailing whitespace

            # Reject whitespace-only input
            if not symbol:
                print('Symbol must not be a whitespace character!')
                continue

            symbol = symbol[0]  # Only keep the first character

            # Get confirmation from player
            confirmation = input(f'Use "{symbol}" for {player_name}? (y/N): ')
            symbol_is_invalid = not confirmation.lower().startswith('y')

        return symbol


if __name__ == "__main__":
    """Main entry point when running the game."""
    # Display welcome message and game mode options
    print("Welcome to Connect Four!")
    print("1. Single Player (vs CPU)")
    print("2. Two Player")

    # Get game mode selection from user
    mode_is_invalid = True
    while mode_is_invalid:
        mode = input("Select game mode (1 or 2): ").strip()
        if mode == '1':
            # Create game with CPU as Player 2
            game = ConnectFourGame(p2_type=CPUPlayer)
            mode_is_invalid = False
        elif mode == '2':
            # Create game with two human players
            game = ConnectFourGame()
            mode_is_invalid = False
        else:
            print("Invalid choice. Please enter 1 or 2.")

    # Play multiple games until user chooses to quit
    keep_playing = True
    while keep_playing:
        game.start()
        # Ask if user wants to play again
        keep_playing = input('Play again? (y/N): ').lower().startswith('y')
