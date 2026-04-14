from __future__ import annotations

from copy import deepcopy

from app.config import BOARD_SIZE, EMPTY_CELL, MOVE_PRIORITY
from app.models import Board, Move


class TicTacToe:
    """Core game logic for a 3x3 Tic-Tac-Toe board."""

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        """Reset the game to the initial empty state."""
        self.board: Board = [
            [EMPTY_CELL for _ in range(BOARD_SIZE)]
            for _ in range(BOARD_SIZE)
        ]
        self.current_player: str = "X"

    def clone(self) -> "TicTacToe":
        """Return a deep copy of the current game state."""
        cloned_game = TicTacToe()
        cloned_game.board = deepcopy(self.board)
        cloned_game.current_player = self.current_player
        return cloned_game

    def serialize(self) -> tuple[tuple[str, ...], ...]:
        """Convert board into a hashable immutable structure."""
        return tuple(tuple(row) for row in self.board)

    def is_valid_move(self, row: int, col: int) -> bool:
        """Check whether a move is within bounds and placed on an empty cell."""
        return (
            0 <= row < BOARD_SIZE
            and 0 <= col < BOARD_SIZE
            and self.board[row][col] == EMPTY_CELL
        )

    def make_move(self, row: int, col: int, player: str) -> bool:
        """Apply a move if valid. Return True if move succeeds."""
        if not self.is_valid_move(row, col):
            return False

        self.board[row][col] = player
        return True

    def get_available_moves(self) -> list[Move]:
        """Return all empty positions on the board."""
        moves: list[Move] = []

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if self.board[row][col] == EMPTY_CELL:
                    moves.append((row, col))

        return moves

    def get_ordered_moves(self) -> list[Move]:
        """Return available moves using a strong heuristic ordering."""
        available = set(self.get_available_moves())
        ordered = [move for move in MOVE_PRIORITY if move in available]

        for move in sorted(available):
            if move not in ordered:
                ordered.append(move)

        return ordered

    def check_winner(self) -> str | None:
        """Return the winner symbol if there is one, otherwise None."""
        # Rows
        for row in self.board:
            if row[0] == row[1] == row[2] != EMPTY_CELL:
                return row[0]

        # Columns
        for col in range(BOARD_SIZE):
            if (
                self.board[0][col]
                == self.board[1][col]
                == self.board[2][col]
                != EMPTY_CELL
            ):
                return self.board[0][col]

        # Diagonals
        if self.board[0][0] == self.board[1][1] == self.board[2][2] != EMPTY_CELL:
            return self.board[0][0]

        if self.board[0][2] == self.board[1][1] == self.board[2][0] != EMPTY_CELL:
            return self.board[0][2]

        return None

    def is_draw(self) -> bool:
        """Return True if the game is a draw."""
        return self.check_winner() is None and len(self.get_available_moves()) == 0

    def is_game_over(self) -> bool:
        """Return True if the game has ended by win or draw."""
        return self.check_winner() is not None or self.is_draw()